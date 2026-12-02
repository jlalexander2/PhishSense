"""Independent server-side rewards. Only explicitly enrolled new sessions count."""
RULES_VERSION = 'gamification-v1'
STARTING_BUDGET = 100_000
CORRECT_POINTS = 100
COMPLETION_BONUS = 250
MISSED_PHISHING_LOSS = 10_000
FALSE_ALARM_LOSS = 2_500
TABLES = ('gamification_sessions','gamification_responses','learner_achievements')
CATALOG = (
    ('first_defense','First Line of Defense','Complete your first reward-enabled training session.',1,'sessions'),
    ('phishing_detective','Phishing Detective','Correctly classify 10 phishing emails cumulatively.',10,'correct phishing'),
    ('trusted_inbox','Trusted Inbox','Correctly classify 10 legitimate emails cumulatively.',10,'correct legitimate'),
    ('perfect_defense','Perfect Defense','Achieve 100% accuracy in a completed training session.',1,'perfect sessions'),
    ('sharp_eye','Sharp Eye','Correctly classify five consecutive emails within one training session.',5,'best consecutive correct'),
    ('getting_stronger','Getting Stronger','Improve accuracy by at least 20 percentage points over your previous completed reward-enabled session.',20,'percentage points'),
    ('dedicated_defender','Dedicated Defender','Complete five reward-enabled training sessions.',5,'sessions'),
    ('corporate_guardian','Corporate Guardian','Complete a training session without losing simulated company funds.',1,'loss-free sessions'),
)


def available(conn):
    # No unqualified regclass lookup or fallback to a public/other schema.
    return conn.execute('''SELECT count(*) AS n FROM information_schema.tables
        WHERE table_schema=current_schema() AND table_name=ANY(%s)''',(list(TABLES),)).fetchone()['n']==3


def reward_values(answer, correct):
    if type(answer) is not int or answer not in (0,1) or type(correct) is not int or correct not in (0,1):
        raise ValueError('Trusted binary classification results required')
    expected=answer if correct else 1-answer
    loss=0 if correct else MISSED_PHISHING_LOSS if expected else FALSE_ALARM_LOSS
    return dict(expected_classification=expected,is_correct=correct,
                points=CORRECT_POINTS if correct else 0,financial_loss=loss)


def improved(current_correct,current_count,previous_correct,previous_count):
    return bool(current_count and previous_count and
        (current_correct*previous_count-previous_correct*current_count)*100 >=
        20*current_count*previous_count)


def enroll_new_session(conn,user_id,session_id):
    if not available(conn):return False
    return conn.execute('''INSERT INTO gamification_sessions(session_id,user_id,rules_version)
        SELECT session_id,user_id,%s FROM training_sessions
        WHERE session_id=%s AND user_id=%s AND session_type='training'
          AND completed_at IS NULL AND NOT EXISTS
            (SELECT 1 FROM training_responses WHERE session_id=%s)
        ON CONFLICT(session_id) DO NOTHING RETURNING session_id''',
        (RULES_VERSION,session_id,user_id,session_id)).fetchone() is not None


def stats(conn,user_id):
    return conn.execute('''SELECT
        COALESCE(SUM(response_points+completion_bonus),0)::bigint AS points,
        COALESCE(SUM(correct_phishing),0)::bigint AS phishing,
        COALESCE(SUM(correct_legitimate),0)::bigint AS legitimate,
        COUNT(*) FILTER (WHERE completed_at IS NOT NULL) AS completed,
        COUNT(*) FILTER (WHERE completed_at IS NOT NULL AND correct_count=10) AS perfect,
        COUNT(*) FILTER (WHERE completed_at IS NOT NULL AND budget_remaining=starting_budget) AS guardians,
        COALESCE(MAX(max_streak),0) AS streak
        FROM gamification_sessions WHERE user_id=%s AND rules_version=%s''',
        (user_id,RULES_VERSION)).fetchone()


def eligible_codes(s,improvement=False):
    conditions={
        'first_defense':s['completed']>=1,'phishing_detective':s['phishing']>=10,
        'trusted_inbox':s['legitimate']>=10,'perfect_defense':s['perfect']>=1,
        'sharp_eye':s['streak']>=5,'getting_stronger':bool(improvement),
        'dedicated_defender':s['completed']>=5,'corporate_guardian':s['guardians']>=1}
    return {code for code,yes in conditions.items() if yes}


def award_badges(conn,user_id,session_id,improvement=False):
    eligible=eligible_codes(stats(conn,user_id),improvement)
    if not eligible:return []
    awarded={r['achievement_code'] for r in conn.execute("""INSERT INTO learner_achievements
        (user_id,achievement_code,rules_version,trigger_session_id)
        SELECT %s,code,%s,%s FROM unnest(%s::text[]) AS candidate(code)
        ON CONFLICT(user_id,achievement_code) DO NOTHING RETURNING achievement_code""",
        (user_id,RULES_VERSION,session_id,sorted(eligible)))}
    return [name for code,name,*_ in CATALOG if code in awarded]


def record_response(conn,user_id,response_id):
    """Caller owns transaction; never accept reward amounts/class from the browser."""
    if not available(conn):return None
    row=conn.execute('''SELECT r.response_id,r.session_id,r.user_answer,r.is_correct
        FROM training_responses r JOIN training_sessions ts USING(session_id)
        JOIN gamification_sessions g ON g.session_id=ts.session_id AND g.user_id=ts.user_id
        WHERE r.response_id=%s AND ts.user_id=%s AND ts.session_type='training'
          AND g.rules_version=%s''',(response_id,user_id,RULES_VERSION)).fetchone()
    if row is None:return None
    # Serialize a learner's rewards across all simultaneous sessions.
    conn.execute('SELECT user_id FROM users WHERE user_id=%s FOR UPDATE',(user_id,))
    game=conn.execute('''SELECT * FROM gamification_sessions
        WHERE session_id=%s AND user_id=%s FOR UPDATE''',(row['session_id'],user_id)).fetchone()
    existing=conn.execute('SELECT * FROM gamification_responses WHERE response_id=%s',(response_id,)).fetchone()
    if existing:return dict(existing,new_badges=[])
    if game['completed_at'] is not None:raise ValueError('Reward session already completed')
    prior=conn.execute('''SELECT count(*) AS n FROM training_responses
        WHERE session_id=%s AND response_id<%s''',(row['session_id'],response_id)).fetchone()['n']
    if prior!=game['answered_count']:raise ValueError('Reward response order mismatch')
    values=reward_values(row['user_answer'],row['is_correct'])
    before=game['budget_remaining'];after=before-values['financial_loss']
    receipt=conn.execute('''INSERT INTO gamification_responses(response_id,session_id,
        rules_version,expected_classification,is_correct,points,financial_loss,budget_before,budget_after)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(response_id) DO NOTHING RETURNING *''',
        (response_id,row['session_id'],RULES_VERSION,values['expected_classification'],values['is_correct'],
         values['points'],values['financial_loss'],before,after)).fetchone()
    if receipt is None:return dict(conn.execute('SELECT * FROM gamification_responses WHERE response_id=%s',(response_id,)).fetchone(),new_badges=[])
    streak=game['current_streak']+1 if row['is_correct'] else 0
    conn.execute('''UPDATE gamification_sessions SET budget_remaining=%s,
        response_points=response_points+%s,answered_count=answered_count+1,
        correct_count=correct_count+%s,correct_phishing=correct_phishing+%s,
        correct_legitimate=correct_legitimate+%s,current_streak=%s,max_streak=GREATEST(max_streak,%s)
        WHERE session_id=%s''',(after,values['points'],row['is_correct'],
        int(row['is_correct'] and values['expected_classification']==1),
        int(row['is_correct'] and values['expected_classification']==0),streak,streak,row['session_id']))
    return dict(receipt,new_badges=award_badges(conn,user_id,row['session_id']))


def finalize_session(conn,user_id,session_id):
    if not available(conn):return dict(bonus=0,new_badges=[])
    conn.execute('SELECT user_id FROM users WHERE user_id=%s FOR UPDATE',(user_id,))
    game=conn.execute('''SELECT g.*,ts.completed_at AS training_completed
        FROM gamification_sessions g JOIN training_sessions ts USING(session_id,user_id)
        WHERE g.session_id=%s AND g.user_id=%s AND g.rules_version=%s FOR UPDATE OF g''',
        (session_id,user_id,RULES_VERSION)).fetchone()
    if not game or game['completed_at'] is not None:return dict(bonus=0,new_badges=[])
    receipts=conn.execute('''SELECT count(*) AS n,count(DISTINCT r.scenario_id) AS unique_scenarios
        FROM gamification_responses gr JOIN training_responses r USING(response_id,session_id)
        WHERE gr.session_id=%s''',(session_id,)).fetchone()
    if not game['training_completed'] or game['answered_count']!=10 or receipts['n']!=10 or receipts['unique_scenarios']!=10:
        return dict(bonus=0,new_badges=[])
    previous=conn.execute('''SELECT correct_count,answered_count FROM gamification_sessions
        WHERE user_id=%s AND rules_version=%s AND completed_at IS NOT NULL
        ORDER BY completed_at DESC,session_id DESC LIMIT 1''',(user_id,RULES_VERSION)).fetchone()
    conn.execute('''UPDATE gamification_sessions SET completed_at=clock_timestamp(),completion_bonus=%s
        WHERE session_id=%s AND completed_at IS NULL''',(COMPLETION_BONUS,session_id))
    better=bool(previous and improved(game['correct_count'],game['answered_count'],previous['correct_count'],previous['answered_count']))
    return dict(bonus=COMPLETION_BONUS,new_badges=award_badges(conn,user_id,session_id,better))


def session_summary(conn,user_id,session_id):
    if not available(conn) or session_id is None:return None
    return conn.execute('''SELECT g.*,g.response_points+g.completion_bonus AS points,
        g.starting_budget-g.budget_remaining AS total_loss,
        (SELECT count(*) FROM gamification_responses WHERE session_id=g.session_id AND financial_loss=10000) AS missed_phishing,
        (SELECT count(*) FROM gamification_responses WHERE session_id=g.session_id AND financial_loss=2500) AS false_alarms
        FROM gamification_sessions g JOIN training_sessions ts USING(session_id,user_id)
        WHERE g.user_id=%s AND g.session_id=%s''',(user_id,session_id)).fetchone()


def dashboard(conn,user_id):
    if not available(conn):return None
    s=stats(conn,user_id)
    earned={r['achievement_code']:r for r in conn.execute('''SELECT achievement_code,earned_at
        FROM learner_achievements WHERE user_id=%s''',(user_id,))}
    recent=conn.execute('''SELECT correct_count,answered_count FROM gamification_sessions
        WHERE user_id=%s AND rules_version=%s AND completed_at IS NOT NULL
        ORDER BY completed_at DESC,session_id DESC LIMIT 2''',(user_id,RULES_VERSION)).fetchall()
    delta=100*(recent[0]['correct_count']/recent[0]['answered_count']-recent[1]['correct_count']/recent[1]['answered_count']) if len(recent)==2 else None
    progress={'first_defense':s['completed'],'phishing_detective':s['phishing'],'trusted_inbox':s['legitimate'],
        'perfect_defense':s['perfect'],'sharp_eye':s['streak'],'getting_stronger':max(0,delta or 0),
        'dedicated_defender':s['completed'],'corporate_guardian':s['guardians']}
    badges=[dict(code=code,name=name,description=description,target=target,unit=unit,
        progress=min(progress[code],target),earned=code in earned,earned_at=earned.get(code,{}).get('earned_at'))
        for code,name,description,target,unit in CATALOG]
    active=conn.execute('''SELECT session_id FROM gamification_sessions WHERE user_id=%s
        AND rules_version=%s AND completed_at IS NULL ORDER BY session_id DESC LIMIT 1''',(user_id,RULES_VERSION)).fetchone()
    completed=conn.execute('''SELECT session_id,response_points+completion_bonus AS points,
        starting_budget-budget_remaining AS total_loss,budget_remaining,completed_at
        FROM gamification_sessions WHERE user_id=%s AND rules_version=%s AND completed_at IS NOT NULL
        ORDER BY completed_at DESC,session_id DESC LIMIT 5''',(user_id,RULES_VERSION)).fetchall()
    return dict(rules_version=RULES_VERSION,points=s['points'],badges=badges,
        current=session_summary(conn,user_id,active['session_id']) if active else None,
        recent=completed,latest_change=delta)
