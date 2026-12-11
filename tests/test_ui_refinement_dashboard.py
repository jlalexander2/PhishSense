"""Phase 1 presentation contracts; metrics and database operations stay upstream."""
from html.parser import HTMLParser
import pytest
from flask import render_template
from gamification import CATALOG


def render(monkeypatch,active=0,enabled=True,earned=0):
    import app
    monkeypatch.setattr(app,'get_db_connection',lambda:pytest.fail('Rendering must not query DB'))
    history=dict(completed_count=2,in_progress_count=active,overall=dict(response_count=20,accuracy_percent=75,average_response_time=12.3,average_confidence=4.25),accuracy_change_points=5)
    badges=[dict(code=code,name=name,description=description,target=target,unit=unit,progress=0,earned=i<earned,earned_at=None) for i,(code,name,description,target,unit) in enumerate(CATALOG)]
    rewards=dict(points=1750,badges=badges,current=None,recent=[],latest_change=5) if enabled else None
    if active and rewards:rewards['current']=dict(starting_budget=100000,budget_remaining=87500,points=200,response_points=200,completion_bonus=0,total_loss=12500,missed_phishing=1,false_alarms=1,completed_at=None,rules_version='fixture')
    with app.app.test_request_context('/dashboard'):
        return render_template('dashboard.html',username='<script>unsafe</script>',history=history,latest=dict(session_id=1),rewards=rewards)


@pytest.mark.parametrize('active,enabled,earned',[(0,True,0),(1,True,2),(1,False,0),(0,True,8)])
def test_dashboard_states_preserve_values_and_details(monkeypatch,active,enabled,earned):
    html=render(monkeypatch,active,enabled,earned)
    assert ('Resume Training' if active else 'Start Training') in html
    assert '75.0%' in html and '12.3 s' in html and '4.25 / 5' in html
    assert '&lt;script&gt;' in html and '<script>' not in html
    assert 'Recorded responses in completed sessions' in html
    assert 'Log Out' in html and 'Skip to main content' in html
    if enabled:
        assert '1,750' in html and f'{earned} of 8 achievements earned' in html
        assert all(name in html for _,name,*_ in CATALOG)
        assert '<details class="ps-details" id="achievement-details">' in html
        assert '<details class="ps-details" id="simulation-details">' in html
        assert ('$87,500' if active else 'No active budget') in html
    else:assert 'Rewards are not enabled' in html


def test_dashboard_has_safe_local_navigation_and_semantic_order(monkeypatch):
    html=render(monkeypatch)
    assert html.index('Ready to protect')<html.index('Your Training Progress')<html.index('id="achievement-heading"')<html.index('id="company-heading"')<html.index('class="ps-shortcuts"')
    class Parser(HTMLParser):
        tags=[]
        def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
    parser=Parser();parser.tags=[];parser.feed(html)
    assert sum(t=='h1' for t,a in parser.tags)==1
    assert not any(t in ('script','iframe') or any(k.startswith('on') for k in a) for t,a in parser.tags)
    assert all(not a.get('href','').startswith(('http:','https:','//')) for t,a in parser.tags)
    assert all('open' not in a for t,a in parser.tags if t=='details')
    assert any(t=='a' and a.get('aria-current')=='page' for t,a in parser.tags)

@pytest.mark.parametrize('foreground,background',[('#FFFFFF','#142B43'),('#FFFFFF','#326B9C'),('#326B9C','#FFFFFF'),('#237D68','#FFFFFF'),('#52637b','#F3F6FA')])
def test_phase1_text_palette_meets_normal_text_contrast(foreground,background):
    def luminance(value):
        parts=[int(value[i:i+2],16)/255 for i in (1,3,5)]
        return sum(weight*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for weight,x in zip((.2126,.7152,.0722),parts))
    a,b=luminance(foreground),luminance(background)
    assert (max(a,b)+.05)/(min(a,b)+.05)>=4.5
