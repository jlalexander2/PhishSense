"""Read-only browser review of two-completed-session synthetic UI examples.

Requires optional isolated Playwright tooling and an existing TEST review server.
No database imports, external resources, credential logs or training starts.
"""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.verify_ui_refinement_phase1 import private_text
from playwright.sync_api import sync_playwright


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--axe-script',type=Path,required=True)
    parser.add_argument('--port',type=int,default=5010)
    args=parser.parse_args()
    if not 1024<=args.port<=65535:raise ValueError('Loopback port required')
    import os
    folder=args.state.parent
    if folder.stat().st_uid!=os.getuid() or folder.stat().st_mode&0o077:raise ValueError('Private state directory required')
    json.loads(private_text(args.state))
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    accounts={}
    for file in folder.glob('P-*.txt'):
        fields=dict(line.split(': ',1) for line in private_text(file).splitlines() if ': ' in line)
        accounts[fields['Group']]=fields
    if set(accounts)!={'experimental','control'}:raise ValueError('Both synthetic conditions required')
    base=f'http://127.0.0.1:{args.port}'
    report=dict(status='incomplete',external_requests=0,downloads=0,checks=[],accessibility=[])
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',chromium_sandbox=True)
            for group,credential in accounts.items():
                context=browser.new_context(viewport={'width':1280,'height':900},accept_downloads=False)
                def route(request):
                    if request.request.url.startswith(base+'/'):request.continue_()
                    else:report['external_requests']+=1;request.abort()
                context.route('**/*',route)
                page=context.new_page()
                def download(item):report['downloads']+=1;item.cancel()
                page.on('download',download)
                assert page.goto(base+'/login').status==200
                page.locator('#email').fill(credential['Login email']);page.locator('#password').fill(credential['Password'])
                page.get_by_role('button',name='Log In').click();page.wait_for_url('**/dashboard')
                assert page.locator('.ps-metric').filter(has=page.get_by_text('Completed sessions',exact=True)).locator('dd').inner_text()=='2'
                assert page.locator('.ps-metric').filter(has=page.get_by_text('Recorded responses in completed sessions',exact=True)).locator('dd').inner_text()=='20'
                def audit(label):
                    page.evaluate(args.axe_script.read_text())
                    data=page.evaluate("""async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {violations:r.violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)})),incomplete:r.incomplete.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))}}""")
                    report['accessibility'].append(dict(screen=group+'_'+label,**data));assert not data['violations']
                audit('dashboard')
                for screen,heading in [('results','Session Results'),('history','Training History'),('mistakes','My Mistake Patterns')]:
                    assert page.goto(base+'/'+screen).status==200
                    assert page.get_by_role('heading',name=heading,exact=True).is_visible()
                    if screen=='results':
                        expected='70.0%' if group=='experimental' else '100.0%'
                        assert page.locator('.card').filter(has_text='Classification accuracy').locator('strong').inner_text()==expected
                        assert page.locator('.reward-summary .card').filter(has_text='Session points earned').locator('strong').inner_text()==('950' if group=='experimental' else '1,250')
                        assert page.locator('.reward-summary .card').filter(has_text='Remaining fictional company budget').locator('strong').inner_text()==('$85,000' if group=='experimental' else '$100,000')
                        summary=page.locator('details > summary').first;summary.focus();summary.press('Enter')
                        assert 'Synthetic visual-review response' in page.locator('details').first.inner_text()
                        summary.press('Space');assert not page.locator('details').first.evaluate('e=>e.open')
                    if screen=='history':
                        expected='85.0%' if group=='experimental' else '50.0%'
                        assert page.locator('.card').filter(has_text='Overall response accuracy').locator('strong').inner_text()==expected
                        assert page.locator('div[aria-label="Completed sessions table"] tbody tr').count()==2
                        assert page.locator('.session-status.completed').count()==2
                    if screen=='mistakes' and group=='experimental':
                        assert page.locator('article[data-error-type="missed_phishing"] .status').inner_text()=='Not recurring'
                        assert page.locator('article[data-error-type="false_alarm"] .status').inner_text()=='Recurring'
                    for width in (1280,390,320):
                        page.set_viewport_size({'width':width,'height':900})
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                        for region in page.locator('.scroll,.table-wrap').all():
                            assert region.get_attribute('tabindex')=='0' and region.get_attribute('aria-label')
                            if width==320 and region.evaluate('e=>e.scrollWidth>e.clientWidth'):
                                region.evaluate('e=>e.scrollLeft=0');region.focus()
                                for _ in range(6):page.keyboard.press('ArrowRight')
                                page.wait_for_function('e=>e.scrollLeft>0',arg=region.element_handle(),timeout=3000)
                        audit(screen+'_'+str(width))
                        page.screenshot(path=str(args.output/(group+'_'+screen+'_'+str(width)+'.png')),full_page=True)
                    page.set_viewport_size({'width':1280,'height':900})
                page.goto(base+'/history');page.locator('div[aria-label="Completed sessions table"] tbody a').last.click()
                assert page.get_by_role('heading',name='Session Results',exact=True).is_visible()
                assert page.locator('.card').filter(has_text='Classification accuracy').locator('strong').inner_text()==('100.0%' if group=='experimental' else '0.0%')
                report['checks'].append(group+': two-session metrics, historical navigation, reasoning, recurrence and keyboard table pan')
                context.close()
            browser.close()
        assert report['external_requests']==report['downloads']==0
        report['status']='passed'
    finally:(args.output/'report.json').write_text(json.dumps(report,indent=2))
    print('Phase 4 read-only browser verification passed; private evidence saved.')


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('Phase 4 browser checks stopped:',type(error).__name__)
        # Recognized categories only; never print form call logs/credentials.
        print('Browser error category:','ambiguous_locator' if 'strict mode violation' in str(error) else type(error).__name__)
        print('Code locations:',[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(error.__traceback__) if Path(x.filename).name==Path(__file__).name])
        raise SystemExit(1)
