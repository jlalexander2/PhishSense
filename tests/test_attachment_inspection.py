"""T50/T52: native accessible attachment disclosure, escaped and entirely inert."""
from html.parser import HTMLParser
import copy
import pytest
from test_email_presentation import render


class Elements(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))


@pytest.mark.parametrize('name,preview',[
 ('invoice.pdf','Invoice reference: INV-123.\nPayment details unchanged.'),
 ('delivery.exe','Existing approved execution request.'),
 ('packs.zip','A.pdf, B.pdf'),('payment.doc',''),
 ('<img src=x>.pdf','<script>alert(1)</script><iframe src=x></iframe>'),
])
def test_attachment_is_closed_native_disclosure_with_no_active_content(name,preview):
    body='[[attachment:'+name+'|'+preview+']]'
    # Newline token previews are intentionally unsupported by the existing parser.
    body=body.replace('\n',' ')
    html=render(dict(email_body=body))
    parser=Elements();parser.feed(html)
    details=[attrs for tag,attrs in parser.tags if tag=='details']
    assert len(details)==1 and 'open' not in details[0]
    assert any(tag=='summary' and attrs.get('class')=='attachment-toggle' for tag,attrs in parser.tags)
    assert 'Inspect attachment' in html and 'Files remain inactive.' in html
    assert not any(tag in ('a','script','iframe','img','object','embed','form','input') for tag,attrs in parser.tags)
    assert not any(key in ('href','src','download','onclick','onerror') for tag,attrs in parser.tags for key in attrs)
    if '<' in name:assert '&lt;img' in html and '&lt;script&gt;' in html


def test_rendering_depends_only_on_provided_evidence_not_answer_group_or_difficulty():
    body='[[attachment:report.pdf|Existing evidence excerpt.]]'
    expected=render(dict(email_body=body))
    for truth in (0,1):
        for group in ('experimental','control'):
            for level in ('beginner','intermediate','advanced'):
                source=dict(email_body=body,is_phishing=truth,study_group=group,difficulty_level=level,
                    source_id='reviewer-only',explanation='PRIVATE ANSWER KEY')
                before=copy.deepcopy(source)
                assert render(source)==expected and source==before
                assert 'PRIVATE ANSWER KEY' not in render(source)


def test_no_preview_invents_no_attachment_contents_or_classification():
    html=render(dict(email_body='[[attachment:document.doc]]'))
    assert 'Filename: document.doc' in html
    assert 'attachment-preview-text' not in html
    assert 'phishing' not in html.lower() and 'legitimate' not in html.lower()
