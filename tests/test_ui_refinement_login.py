"""Supplemental Phase 5 presentation and existing auth rejection contracts."""
import secrets
from unittest.mock import Mock
from html.parser import HTMLParser
import pytest
from flask import render_template
from test_ui_refinement_analytics import render
from test_performance import row,training
from performance import summarize_session,historical_performance
from mistakes import summarize_mistakes


@pytest.mark.parametrize('count',[0,1,2])
@pytest.mark.parametrize('template',['results.html','mistakes.html'])
def test_zero_single_and_recurring_labels_keep_original_threshold(monkeypatch,count,template):
    rows=[dict(row(n,0),phishing_technique='Synthetic stored technique') for n in range(1,count+1)]
    if template=='results.html':
        html=render(monkeypatch,template,result=summarize_session(training(),rows),reward_session=None)
        expected='No mistakes in this session' if count==0 else ('Not recurring in this session' if count==1 else 'Recurring in this session')
    else:
        html=render(monkeypatch,template,summary=summarize_mistakes(rows),username='Synthetic')
        expected='No mistakes recorded' if count==0 else ('Not recurring' if count==1 else 'Recurring')
        assert 'Areas for improvement' in html
        if count:assert 'Associated phishing techniques and learning objectives' in html
    assert '>'+expected+'<' in html
    assert summarize_mistakes(rows)['errors'][1]['recurring']==(count>=2)


@pytest.mark.parametrize('count',[0,1,2])
def test_unfinished_table_pluralization(monkeypatch,count):
    history=historical_performance([summarize_session(training(2,False),[row(n) for n in range(count)])])
    html=render(monkeypatch,'history.html',history=history)
    assert f'{count} '+('response' if count==1 else 'responses')+' recorded.' in html


def test_form_fields_error_semantics_and_no_credential_echo(monkeypatch):
    import app
    monkeypatch.setattr(app.app,'secret_key',secrets.token_hex(32))
    client=app.app.test_client();assert client.get('/login').status_code==200
    with client.session_transaction() as state:token=state['auth_form_token']
    response=client.post('/login',data=dict(auth_form_token=token,email='',password=''))
    assert response.status_code==400 and b'Invalid email or password.' in response.data
    assert b'role="alert"' in response.data and b'aria-describedby="login-error"' in response.data
    response=client.post('/login',data=dict(auth_form_token='wrong',email='',password=''))
    assert response.status_code==400 and b'Invalid or expired account form' in response.data
    class Fields(HTMLParser):
        def __init__(self):super().__init__();self.inputs=[]
        def handle_starttag(self,tag,attrs):
            if tag=='input':self.inputs.append(dict(attrs))
    parser=Fields();parser.feed(response.get_data(as_text=True))
    for name,autocomplete in [('email','username'),('password','current-password')]:
        field=next(x for x in parser.inputs if x.get('name')==name)
        assert field['autocomplete']==autocomplete and 'required' in field and 'value' not in field


def test_failed_login_keeps_one_parameterized_query_and_status(monkeypatch):
    import app
    monkeypatch.setattr(app.app,'secret_key',secrets.token_hex(32))
    conn=Mock();conn.execute.return_value.fetchone.return_value=None
    monkeypatch.setattr(app,'get_db_connection',lambda:conn)
    client=app.app.test_client();client.get('/login')
    with client.session_transaction() as state:token=state['auth_form_token']
    email=secrets.token_hex(8)+'@example.invalid';password=secrets.token_urlsafe(24)
    response=client.post('/login',data=dict(auth_form_token=token,email=email,password=password))
    assert response.status_code==200 and b'Login Failed' in response.data and b'role="alert"' in response.data
    conn.execute.assert_called_once_with('SELECT * FROM users WHERE email = %s',(email,));conn.close.assert_called_once()
    assert email.encode() not in response.data and password.encode() not in response.data
    with client.session_transaction() as state:assert 'user_id' not in state


def test_points_are_formatted_without_changing_values(monkeypatch):
    from test_ui_refinement_analytics import render
    result=summarize_session(training(),[row(1)])
    game=dict(points=1250,response_points=1000,completion_bonus=250,starting_budget=100000,budget_remaining=100000,total_loss=0,missed_phishing=0,false_alarms=0,completed_at=True,rules_version='fixture')
    html=render(monkeypatch,'results.html',result=result,reward_session=game)
    assert '1,250' in html and '1,000 classification points + 250 completion bonus' in html
    assert game['points']==1250 and result['response_count']==1
