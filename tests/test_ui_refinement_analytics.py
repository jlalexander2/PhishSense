"""Phase 4 render contracts preserve metrics, history scopes and safe reasoning."""
import pytest
from flask import render_template
from performance import summarize_session,historical_performance
from mistakes import summarize_mistakes
from test_performance import row,training


def render(monkeypatch,template,**values):
    import app
    def forbidden():raise AssertionError('Analytics rendering must not query DB')
    monkeypatch.setattr(app,'get_db_connection',forbidden)
    with app.app.test_request_context('/'):
        return render_template(template,**values)


@pytest.mark.parametrize('state',['empty','in_progress','zero_responses','completed'])
def test_results_states_keep_information(monkeypatch,state):
    result=None if state=='empty' else summarize_session(training(1,state!='in_progress'),[] if state=='zero_responses' else [row(1,seconds=12,confidence=3)])
    html=render(monkeypatch,'results.html',result=result,reward_session=None)
    assert 'Session Results' in html and 'ui-analytics' in html
    expected={'empty':'Your results start here','in_progress':'is still in progress','zero_responses':'no recorded responses','completed':'100.0%'}[state]
    assert expected in html
    if state=='completed':
        assert '12.0 s' in html and '3.00 / 5' in html and 'Synthetic reasoning' in html
        assert all(x in html for x in ('Performance by difficulty','Confidence measurements','Your classification outcomes','response times include'.capitalize()))


def test_session_and_cumulative_mistake_scope_remain_distinct(monkeypatch):
    rows=[row(1,0),row(2,0),row(3,0)];rows[0]['user_answer']=0
    result=summarize_session(training(),rows)
    html=render(monkeypatch,'results.html',result=result,reward_session=None)
    assert 'Recurring in this session' in html and 'Not recurring in this session' in html
    assert 'View your cumulative mistake patterns' in html
    html=render(monkeypatch,'mistakes.html',summary=summarize_mistakes(rows),username='Synthetic')
    assert '>Recurring<' in html and '>Not recurring<' in html
    assert 'at <strong>2 occurrences' in html and 'do not add to or reset' in html
    assert 'aria-label="Mistake metadata associations table"' not in html  # No unsupported metadata manufactured.


@pytest.mark.parametrize('populated',[False,True])
def test_history_retains_completed_and_in_progress_separation(monkeypatch,populated):
    completed=summarize_session(training(1,True),[row(1,seconds=18,confidence=2)])
    pending=summarize_session(training(2,False),[row(2,0)])
    history=historical_performance([completed,pending] if populated else [])
    html=render(monkeypatch,'history.html',history=history)
    if populated:
        assert '100.0%' in html and '18.0 s' in html and '2.00 / 5' in html
        assert '1 recorded responses across completed sessions' in html
        assert 'In-progress sessions' in html and 'Session 2' in html
        assert 'each nonempty session weighted equally' in html and 'not a controlled measure of learning' in html
    else:assert 'No completed sessions yet' in html


def test_subject_reasoning_and_metadata_stay_escaped(monkeypatch):
    data=row(1,0);data.update(subject='<img src=x>',reasoning='<script>unsafe</script>',phishing_technique='<iframe>')
    result=summarize_session(training(),[data])
    html=render(monkeypatch,'results.html',result=result,reward_session=None)
    assert '&lt;img src=x&gt;' in html and '&lt;script&gt;unsafe&lt;/script&gt;' in html
    html=render(monkeypatch,'mistakes.html',summary=summarize_mistakes([data]),username='Synthetic')
    assert '&lt;iframe&gt;' in html and '<iframe>' not in html
    assert 'tabindex="0" role="region" aria-label="Mistake metadata associations table"' in html


def test_session_reward_cards_use_only_existing_loaded_values(monkeypatch):
    result=summarize_session(training(),[row(1)])
    game=dict(points=950,starting_budget=100000,budget_remaining=85000,response_points=700,completion_bonus=250,total_loss=15000,missed_phishing=1,false_alarms=2,completed_at=True,rules_version='fixture')
    html=render(monkeypatch,'results.html',result=result,reward_session=game)
    assert 'Session points earned</span><strong>950' in html
    assert 'Remaining fictional company budget</span><strong>$85,000' in html
    assert 'These rewards apply to this session only.' in html
    assert '700 classification points + 250 completion bonus' in html
    assert 'Return to Dashboard' in html
    no_rewards=render(monkeypatch,'results.html',result=result,reward_session=None)
    assert 'Session reward summary' not in no_rewards


def test_history_explicit_statuses_and_pending_table_preserve_scope(monkeypatch):
    history=historical_performance([summarize_session(training(1),[row(1)]),summarize_session(training(2,False),[row(2,0)])])
    html=render(monkeypatch,'history.html',history=history)
    assert 'session-status completed">Completed' in html
    assert 'session-status pending">In progress' in html
    assert 'aria-label="In-progress sessions table"' in html
    assert '1 response recorded.' in html and '100.0%' in html
    assert '<th scope="row"><a href="/results?session_id=2">Session 2' in html
