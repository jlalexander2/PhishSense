"""Phase 6 presentation preserves registration and HTTP error semantics."""
import secrets
from unittest.mock import Mock
import pytest
import psycopg
from werkzeug.exceptions import BadRequest,Conflict,ServiceUnavailable
from werkzeug.security import check_password_hash


@pytest.fixture
def client(monkeypatch):
    import app
    monkeypatch.setattr(app.app,'secret_key',secrets.token_hex(32))
    monkeypatch.setitem(app.app.config,'TESTING',True)
    monkeypatch.setattr(app,'get_db_connection',lambda:pytest.fail('Unexpected database access'))
    return app.app.test_client()


def form(client):
    assert client.get('/register').status_code==200
    with client.session_transaction() as state:return state['auth_form_token']


def test_registration_fields_and_invalid_form_preserve_guards(client):
    token=form(client)
    html=client.get('/register').get_data(as_text=True)
    for name in ('username','email','password','auth_form_token'):assert f'name="{name}"' in html
    assert 'name="study_group"' not in html and 'name="participant_id"' not in html
    response=client.post('/register',data=dict(auth_form_token=token,username='',email='',password=''))
    assert response.status_code==400 and b'Enter a valid username, email, and password within the field limits.' in response.data
    assert b'role="alert"' in response.data
    response=client.post('/register',data=dict(auth_form_token='invalid'))
    assert response.status_code==400 and b'Invalid or expired account form' in response.data


@pytest.mark.parametrize('duplicate',[False,True])
def test_registration_uses_original_insert_hash_close_and_status(client,monkeypatch,duplicate):
    import app
    token=form(client);conn=Mock()
    if duplicate:conn.execute.side_effect=psycopg.errors.UniqueViolation
    monkeypatch.setattr(app,'get_db_connection',lambda:conn)
    password=secrets.token_urlsafe(24);email=secrets.token_hex(8)+'@example.invalid'
    response=client.post('/register',data=dict(auth_form_token=token,username='Synthetic public account',email=email,password=password,study_group='experimental',participant_id='999'))
    assert response.status_code==200
    assert (b'Registration Failed' if duplicate else b'Registration Successful!') in response.data
    conn.execute.assert_called_once();query,params=conn.execute.call_args.args
    assert 'INSERT INTO users (username, email, password_hash)' in query
    assert 'study_group' not in query and 'participant_id' not in query
    assert params[:2]==('Synthetic public account',email)
    assert params[2].startswith('pbkdf2:sha256:') and check_password_hash(params[2],password)
    conn.close.assert_called_once()
    if duplicate:conn.commit.assert_not_called()
    else:conn.commit.assert_called_once()
    assert email.encode() not in response.data and password.encode() not in response.data


@pytest.mark.parametrize('path,method,status',[('/missing-ui-page','get',404),('/login','delete',405)])
def test_framework_error_codes_headers_and_csp_stay_intact(client,path,method,status):
    response=getattr(client,method)(path)
    assert response.status_code==status and b'PhishSense' in response.data
    assert b'ui-system' in response.data
    assert "script-src 'none'" in response.headers['Content-Security-Policy']
    assert response.headers['Cache-Control']=='no-store'
    if status==405:assert {'GET','POST'}.issubset(set(response.headers['Allow'].replace(' ','').split(',')))


@pytest.mark.parametrize('error',[BadRequest(),Conflict(),ServiceUnavailable()])
def test_http_renderer_preserves_status_message_and_headers(client,error):
    import app
    with app.app.test_request_context('/missing-ui-page'):
        response=app.styled_http_error(error)
    assert response.status_code==error.code and error.description in response.get_data(as_text=True)


def test_oversize_request_still_rejected_before_account_lookup(client):
    response=client.post('/register',data={'email':'x'*70000})
    assert response.status_code==413 and b'Request Entity Too Large' in response.data


def test_system_message_is_escaped_without_new_database_work(client):
    import app
    with app.app.test_request_context('/'):
        html,status=app.system_notice('<script>untrusted</script>',409)
    assert status==409 and '&lt;script&gt;untrusted&lt;/script&gt;' in html
    assert '<script>' not in html


@pytest.mark.parametrize('testing',[True,False])
def test_unexpected_exception_propagation_or_generic_500_is_preserved(client,monkeypatch,testing):
    import app
    marker=secrets.token_urlsafe(24)
    def failure():raise RuntimeError(marker)
    monkeypatch.setattr(app,'get_db_connection',failure)
    monkeypatch.setitem(app.app.config,'TESTING',testing)
    monkeypatch.setattr(app.app.logger,'disabled',True)
    with client.session_transaction() as state:state['user_id']=1
    if testing:
        with pytest.raises(RuntimeError):client.get('/dashboard')
    else:
        response=client.get('/dashboard')
        assert response.status_code==500 and marker.encode() not in response.data
        assert b'Internal Server Error' in response.data and b'ui-system' in response.data
