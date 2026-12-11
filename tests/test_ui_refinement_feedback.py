"""Supplemental visual feedback preserves escaped evidence, rewards and actions."""
from html.parser import HTMLParser
import pytest
from flask import render_template


@pytest.mark.parametrize('correct,truth',[(True,1),(True,0),(False,1),(False,0)])
def test_feedback_preserves_outcomes_evidence_and_reward_content(monkeypatch,correct,truth):
    import app
    def forbidden():raise AssertionError('Feedback rendering must not query DB')
    monkeypatch.setattr(app,'get_db_connection',forbidden)
    scenario=dict(subject='<script>unsafe subject</script>',is_phishing=truth,explanation='Approved evidence: <img src=x>')
    with app.app.test_request_context('/training'):
        html=render_template('training_feedback.html',scenario=scenario,is_correct=correct,user_answer=truth if correct else 1-truth,confidence_level=4,reasoning='<script>private explanation</script>',training_complete=False,reward_receipt=dict(points=100 if correct else 0,financial_loss=0 if correct else 10000,new_badges=[]),reward_session=dict(points=500,budget_remaining=100000),completion_reward=dict(bonus=0,new_badges=[]))
    assert ('Correct Answer!' if correct else 'Not Quite!') in html
    assert '&lt;script&gt;unsafe subject&lt;/script&gt;' in html and '&lt;img src=x&gt;' in html
    assert '&lt;script&gt;private explanation&lt;/script&gt;' in html and '<script>' not in html
    assert '4 out of 5' in html and 'Correct Classification' in html
    assert 'Your Explanation' in html and 'Why Is This the Correct Answer?' in html
    assert 'Training rewards' in html and '$100,000' in html
    assert 'Return to Inbox' in html and 'Return to Dashboard' in html
    assert 'View Session Results' not in html


def test_completed_feedback_and_rewards_disabled_preserve_results_access():
    import app
    with app.app.test_request_context('/training'):
        html=render_template('training_feedback.html',scenario=dict(subject='Synthetic update',is_phishing=0,explanation='Approved explanation'),is_correct=True,user_answer=0,confidence_level=3,reasoning='',training_complete=True,training_session_id=42,reward_receipt=None,reward_session=None,completion_reward=None)
    assert 'Your ten-email session is complete.' in html and 'View Session Results' in html
    assert 'Training rewards' not in html and 'Your Explanation' not in html


def test_icons_are_decorative_inert_and_consistent_across_attachment_types():
    from test_email_presentation import render
    class Tags(HTMLParser):
        def __init__(self):super().__init__();self.tags=[]
        def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
    for extension in ('doc','pdf','exe','zip'):
        html=render(dict(email_body='[[attachment:review.'+extension+'|Existing evidence.]]'))
        p=Tags();p.feed(html)
        icons=[a for t,a in p.tags if t=='svg']
        assert len(icons)==1 and icons[0].get('aria-hidden')=='true' and icons[0].get('focusable')=='false'
        assert not any(k in ('href','src','download','onclick') for t,a in p.tags for k in a)
        assert 'Inspect attachment' in html and 'Existing evidence.' in html
