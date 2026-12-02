"""Learner-owned session results; calculated from recorded outcomes, never rewritten."""
from collections import Counter
from statistics import mean

from mistakes import summarize_mistakes

LEVELS = ('beginner', 'intermediate', 'advanced')


def measurements(responses):
    count = len(responses)
    confidence = Counter(r['confidence_level'] for r in responses)
    return dict(
        response_count=count,
        correct_count=sum(r['is_correct'] for r in responses),
        accuracy_percent=100 * sum(r['is_correct'] for r in responses) / count if count else None,
        average_response_time=mean(r['response_time'] for r in responses) if count else None,
        average_confidence=mean(r['confidence_level'] for r in responses) if count else None,
        confidence_distribution=[dict(level=i, count=confidence[i]) for i in range(1, 6)],
    )


def difficulty_measurements(responses):
    return [dict(level=level, **measurements([
        r for r in responses if r['difficulty_at_response'] == level])) for level in LEVELS]


def summarize_session(training_session, responses):
    """Keep actual presented difficulty and stored correctness, including legacy data."""
    ordered = sorted(responses, key=lambda r: r['response_id'])
    result = dict(training_session)
    result.update(measurements(ordered))
    result['is_complete'] = training_session['completed_at'] is not None
    result['by_difficulty'] = difficulty_measurements(ordered)
    result['responses'] = [dict(r, position=i + 1,
        expected_answer=r['user_answer'] if r['is_correct'] else 1-r['user_answer'])
        for i, r in enumerate(ordered)]
    result['mistakes'] = summarize_mistakes(ordered)
    # Descriptive associations only; no diagnosis or adaptive-rule changes.
    result['practice_areas'] = [e for e in result['mistakes']['errors'] if e['count']]
    return result


def historical_performance(summaries):
    completed = sorted((s for s in summaries if s['is_complete']),
                       key=lambda s: (s['completed_at'], s['session_id']))
    measurable = [s for s in completed if s['response_count']]
    all_responses = [r for s in completed for r in s['responses']]
    result = dict(completed_sessions=completed, completed_count=len(completed),
                  in_progress=[s for s in summaries if not s['is_complete']],
                  overall=measurements(all_responses),
                  by_difficulty=difficulty_measurements(all_responses),
                  average_session_accuracy=mean(s['accuracy_percent'] for s in measurable) if measurable else None,
                  accuracy_change_points=None)
    if len(measurable) >= 2:
        result['accuracy_change_points'] = measurable[-1]['accuracy_percent']-measurable[-2]['accuracy_percent']
    return result


RESPONSE_QUERY = '''SELECT r.*, s.subject, s.phishing_technique, s.learning_objectives
    FROM training_responses r
    JOIN training_sessions ts ON ts.session_id=r.session_id
    JOIN training_scenarios s ON s.scenario_id=r.scenario_id
    WHERE ts.user_id=%s AND ts.session_type='training' '''


def session_results(conn, user_id, session_id):
    training = conn.execute('''SELECT * FROM training_sessions
        WHERE session_id=%s AND user_id=%s AND session_type='training' ''',
        (session_id, user_id)).fetchone()
    if training is None:
        return None
    rows = conn.execute(RESPONSE_QUERY+' AND r.session_id=%s ORDER BY r.response_id',
                        (user_id, session_id)).fetchall()
    return summarize_session(training, rows)


def learner_history(conn, user_id):
    sessions = conn.execute('''SELECT * FROM training_sessions
        WHERE user_id=%s AND session_type='training' ORDER BY started_at, session_id''',
        (user_id,)).fetchall()
    responses = conn.execute(RESPONSE_QUERY+' ORDER BY r.response_id', (user_id,)).fetchall()
    grouped = {s['session_id']: [] for s in sessions}
    for row in responses:
        grouped[row['session_id']].append(row)
    return historical_performance([summarize_session(s, grouped[s['session_id']]) for s in sessions])


def complete_training_session(conn, user_id, session_id, fallback_ids=()):
    """Idempotently finalize exactly the planned ten emails, in the save transaction.

    No backfills or read-triggered writes. Caller commits with the tenth response.
    """
    training = conn.execute('''SELECT * FROM training_sessions
        WHERE session_id=%s AND user_id=%s AND session_type='training' FOR UPDATE''',
        (session_id, user_id)).fetchone()
    if training is None:
        return False
    if training['completed_at'] is not None:
        return True
    expected = training['scenario_ids'] if training['scenario_ids'] is not None else list(fallback_ids)
    if len(expected) != 10 or len(set(expected)) != 10:
        return False
    rows = conn.execute('SELECT scenario_id FROM training_responses WHERE session_id=%s',
                        (session_id,)).fetchall()
    if len(rows) != 10 or {r['scenario_id'] for r in rows} != set(expected):
        return False
    conn.execute('''UPDATE training_sessions SET completed_at=CURRENT_TIMESTAMP
        WHERE session_id=%s AND user_id=%s AND completed_at IS NULL''', (session_id, user_id))
    return True


def dashboard_summary(conn, user_id):
    """Dashboard-only projection; detailed history/results remain unchanged.

    SQL returns counts and at most two session accuracy rows, never reasoning or
    scenario metadata. Stream only response times through statistics.mean to keep
    its existing floating-point semantics without retaining all response rows.
    """
    row = conn.execute('''
        WITH sessions AS (
            SELECT ts.session_id, ts.completed_at,
                   COUNT(r.response_id) AS n,
                   COALESCE(SUM(r.is_correct),0) AS correct,
                   COALESCE(SUM(r.confidence_level),0) AS confidence_sum
            FROM training_sessions ts
            LEFT JOIN training_responses r ON r.session_id=ts.session_id
            WHERE ts.user_id=%s AND ts.session_type='training'
            GROUP BY ts.session_id,ts.completed_at
        )
        SELECT COUNT(*) FILTER (WHERE completed_at IS NOT NULL) AS completed_count,
               COUNT(*) FILTER (WHERE completed_at IS NULL) AS in_progress_count,
               COALESCE(SUM(n) FILTER (WHERE completed_at IS NOT NULL),0) AS response_count,
               COALESCE(SUM(correct) FILTER (WHERE completed_at IS NOT NULL),0) AS correct_count,
               COALESCE(SUM(confidence_sum) FILTER (WHERE completed_at IS NOT NULL),0) AS confidence_sum,
               (SELECT session_id FROM sessions WHERE completed_at IS NOT NULL
                ORDER BY completed_at DESC,session_id DESC LIMIT 1) AS latest_session_id,
               (SELECT json_agg(recent ORDER BY completed_at,session_id) FROM (
                   SELECT session_id,completed_at,n,correct FROM sessions
                   WHERE completed_at IS NOT NULL AND n>0
                   ORDER BY completed_at DESC,session_id DESC LIMIT 2
                ) recent) AS recent
        FROM sessions
    ''', (user_id,)).fetchone()
    count, correct = int(row['response_count']), int(row['correct_count'])
    average_time = None
    if count:
        # Session-pooler connection, ordinary request transaction; cursor closes
        # before the connection. Only one bounded batch of numeric rows is live.
        with conn.cursor(name='dashboard_response_times') as cursor:
            cursor.itersize = 128
            cursor.execute('''SELECT r.response_time FROM training_responses r
                JOIN training_sessions ts ON ts.session_id=r.session_id
                WHERE ts.user_id=%s AND ts.session_type='training'
                  AND ts.completed_at IS NOT NULL ORDER BY r.response_id''', (user_id,))
            average_time = mean(r['response_time'] for r in cursor)
    recent = row['recent'] or []
    change = None
    if len(recent) == 2:
        change = (100*recent[1]['correct']/recent[1]['n'] -
                  100*recent[0]['correct']/recent[0]['n'])
    return dict(completed_count=row['completed_count'],in_progress_count=row['in_progress_count'],
        latest=dict(session_id=row['latest_session_id']) if row['latest_session_id'] is not None else None,
        accuracy_change_points=change,
        overall=dict(response_count=count,correct_count=correct,
            accuracy_percent=100*correct/count if count else None,
            average_response_time=average_time,
            average_confidence=int(row['confidence_sum'])/count if count else None))
