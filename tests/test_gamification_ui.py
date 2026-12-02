"""Offline reward UI safety: escaped text, explicit states and no active content."""
import secrets
from html.parser import HTMLParser

from gamification import CATALOG,RULES_VERSION


class Markup(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))


def test_dashboard_badge_states_progress_accessibility_and_escaping(monkeypatch):
    import app
    from flask import render_template
    monkeypatch.setattr(app.app,'secret_key',secrets.token_hex(32))
    def forbidden():raise AssertionError('UI rendering must not access a database')
    monkeypatch.setattr(app,'get_db_connection',forbidden)
    badges=[dict(code=code,name=name,description=description,target=target,unit=unit,
        progress=0,earned=False,earned_at=None) for code,name,description,target,unit in CATALOG]
    history=dict(completed_count=0,in_progress_count=0,overall=dict(response_count=0,
        accuracy_percent=None,average_response_time=None,average_confidence=None))
    rewards=dict(points=0,badges=badges,current=None,recent=[],latest_change=None)
    with app.app.test_request_context('/dashboard'):
        page=render_template('dashboard.html',username='<script>unsafe()</script>',history=history,latest=None,rewards=rewards)
    assert '&lt;script&gt;' in page and '<script>' not in page
    assert 'Locked' in page and all(name in page for code,name,*_ in CATALOG)
    parser=Markup();parser.feed(page)
    progress=[attrs for tag,attrs in parser.tags if tag=='progress']
    assert len(progress)==8 and all(attrs.get('aria-label') for attrs in progress)
    assert not any(tag in ('script','iframe','object','embed') or any(k.startswith('on') for k in attrs) for tag,attrs in parser.tags)


def test_reward_feedback_and_session_card_are_safe_fictional_text():
    from jinja2 import Environment,FileSystemLoader,select_autoescape
    macro=Environment(loader=FileSystemLoader('templates'),autoescape=select_autoescape(['html'])).get_template('gamification.html').module
    game=dict(starting_budget=100000,budget_remaining=87500,points=250,response_points=0,
        completion_bonus=250,total_loss=12500,missed_phishing=1,false_alarms=1,completed_at=True,rules_version=RULES_VERSION)
    receipt=dict(points=0,financial_loss=10000,new_badges=['<script>unsafe()</script>'])
    page=str(macro.feedback(receipt,game,dict(bonus=250,new_badges=[])))+str(macro.session_card(game))
    assert 'no real-world monetary consequences' in page and 'not cybersecurity loss estimates' in page
    assert '$10,000' in page and '$87,500' in page and '&lt;script&gt;' in page
    parser=Markup();parser.feed(page)
    assert not any(tag in ('script','form','input','iframe','object') for tag,attrs in parser.tags)
