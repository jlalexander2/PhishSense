"""Corporate mailbox redesign preserves access branches and answer-blind rendering."""
from html.parser import HTMLParser
import pytest
from flask import render_template


class Markup(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))


def offline(monkeypatch):
    import app
    def forbidden():raise AssertionError('Template must not query DB')
    monkeypatch.setattr(app,'get_db_connection',forbidden)
    return app.app


def message(number):
    return dict(scenario_id=number,source_id='private-source-'+str(number),subject='Quarterly update',sender_name='Casey Rivera',sender_email='casey@evercrest.example',email_body='Team,\nThe quarterly update is available for review.\nCasey',is_phishing=1,difficulty_level='intermediate',explanation='PRIVATE ANSWER KEY',training_context='The quarterly review is this week.')


def test_inbox_keeps_exactly_one_available_opaque_link(monkeypatch):
    app=offline(monkeypatch)
    with app.test_request_context('/inbox'):
        html=render_template('inbox.html',username='Synthetic',emails=[message(n) for n in (1,2,3)],reviewed_ids={1},reviewed_count=1,total_count=3,sequence_locked=True,next_scenario_id=2,training_item_url=lambda n:'/training?item_ref=opaque-token')
    p=Markup();p.feed(html)
    rows=[(tag,a) for tag,a in p.tags if 'email-row' in a.get('class','').split()]
    assert len(rows)==3
    assert [tag for tag,a in rows]==['div','a','div']
    assert rows[1][1]['href']=='/training?item_ref=opaque-token'
    assert rows[2][1]['aria-disabled']=='true'
    assert '1 of 3 Emails Reviewed' in html and 'Next to review' in html
    assert 'PRIVATE ANSWER KEY' not in html and 'private-source-' not in html


@pytest.mark.parametrize('group',['experimental','control'])
def test_reading_form_metadata_and_selected_state_are_safe(monkeypatch,group):
    app=offline(monkeypatch)
    with app.test_request_context('/training'):
        html=render_template('training.html',scenario=message(3),username='Synthetic',study_group=group,form_token='opaque-form',item_ref='opaque-reference',reviewed_count=2,total_count=10)
    p=Markup();p.feed(html)
    inputs=[a for tag,a in p.tags if tag=='input']
    assert {a.get('value') for a in inputs if a.get('name')=='user_answer'}=={'0','1'}
    assert any(a.get('name')=='item_ref' and a.get('value')=='opaque-reference' for a in inputs)
    assert any(a.get('name')=='form_token' and a.get('value')=='opaque-form' for a in inputs)
    assert not any(a.get('name') in ('scenario_id','study_group','difficulty') for a in inputs)
    assert any(a.get('aria-current')=='true' and a.get('class')=='mail-selected-message' for tag,a in p.tags)
    assert any(tag=='textarea' and 'required' in a for tag,a in p.tags)
    assert '2 of 10 Emails Reviewed' in html
    assert 'Reply-To:' not in html and 'To:' in html and 'From:' in html
    assert not any(word in html for word in ('PRIVATE ANSWER KEY','private-source-','intermediate'))


def test_reading_presentation_does_not_branch_on_truth_group_or_difficulty(monkeypatch):
    app=offline(monkeypatch);pages=[]
    with app.test_request_context('/training'):
        for group,truth,level in [('control',0,'beginner'),('experimental',1,'advanced')]:
            m=message(3);m.update(is_phishing=truth,difficulty_level=level)
            pages.append(render_template('training.html',scenario=m,username='Synthetic',study_group=group,form_token='same',item_ref='same',reviewed_count=2,total_count=10))
    assert pages[0]==pages[1]


@pytest.mark.parametrize('legacy',[False,True])
def test_empty_inbox_preserves_error_and_explicit_start_action(monkeypatch,legacy):
    app=offline(monkeypatch)
    with app.test_request_context('/inbox'):
        html=render_template('inbox.html',username='Synthetic',emails=[],reviewed_ids=set(),reviewed_count=0,total_count=0,training_error='Scheduled training unavailable.',legacy_plan_missing=legacy,start_training_token='safe')
    assert 'Scheduled training unavailable.' in html
    assert ('Start a new session' in html)==legacy
    p=Markup();p.feed(html)
    if legacy:assert any(tag=='form' and a.get('method')=='POST' and a.get('action')=='/training/start' for tag,a in p.tags)
