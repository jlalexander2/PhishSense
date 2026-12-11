"""Regression checks for two axe-observed accessibility defects, no DB access."""
from html.parser import HTMLParser
from pathlib import Path
import re
import secrets
import pytest
from performance import summarize_session,historical_performance
from test_performance import training,row


@pytest.mark.parametrize('file',['training.html','inbox.html','training_feedback.html'])
def test_small_company_label_meets_45_to_one_contrast(file):
    css=Path('templates',file).read_text()
    def color(selector,property):
        block=re.search(re.escape(selector)+r'\s*\{([^}]+)\}',css,re.S).group(1)
        return re.search(r'(?<![\w-])'+property+r':\s*(#[0-9a-fA-F]{6})',block).group(1)
    def luminance(hex):
        channels=[int(hex[i:i+2],16)/255 for i in (1,3,5)]
        linear=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in channels]
        return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
    foreground=luminance(color('.company-label','color'));background=luminance(color('body','background'))
    ratio=(max(foreground,background)+.05)/(min(foreground,background)+.05)
    assert ratio>=4.5


@pytest.mark.parametrize('template,count',[('results.html',3),('history.html',2)])
def test_readonly_table_regions_are_named_and_keyboard_focusable(monkeypatch,template,count):
    import app
    from flask import render_template
    monkeypatch.setattr(app.app,'secret_key',secrets.token_hex(32))
    def forbidden():raise AssertionError('Accessibility rendering must remain offline')
    monkeypatch.setattr(app,'get_db_connection',forbidden)
    result=summarize_session(training(1,True),[row(1)])
    with app.app.test_request_context('/'):
        html=render_template(template,result=result,reward_session=None,history=historical_performance([result]))
    class Scrolls(HTMLParser):
        def __init__(self):super().__init__();self.regions=[]
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if a.get('class')=='scroll':self.regions.append(a)
    parser=Scrolls();parser.feed(html)
    assert len(parser.regions)==count
    assert len({r.get('aria-label') for r in parser.regions})==count
    assert all(r.get('tabindex')=='0' and r.get('role')=='region' and r.get('aria-label') for r in parser.regions)


def test_login_preview_label_has_supported_group_semantics(monkeypatch):
    import app
    from flask import render_template
    monkeypatch.setattr(app.app,'secret_key',secrets.token_hex(32))
    with app.app.test_request_context('/login'):html=render_template('login.html')
    class Preview(HTMLParser):
        found=[]
        def handle_starttag(self,tag,attrs):
            values=dict(attrs)
            if values.get('class')=='preview':self.found.append(values)
    parser=Preview();parser.found=[];parser.feed(html)
    assert len(parser.found)==1
    assert parser.found[0].get('role')=='group' and parser.found[0].get('aria-label')=='Training preview'
