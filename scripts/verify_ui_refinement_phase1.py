"""Optional Playwright UI checks on an already-running disposable review server.

No database driver, schema operations, external navigation or credential logging.
Starts one unanswered training session per synthetic account to check Resume state.
"""
import argparse
import json
import os
from pathlib import Path
import stat
from playwright.sync_api import sync_playwright


def private_text(path):
    fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd) as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode & 0o077 or info.st_size>8192:
            raise ValueError('Private bounded regular file required')
        return f.read()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--axe-script',type=Path,required=True)
    parser.add_argument('--port',type=int,default=5010)
    args=parser.parse_args()
    if not 1024<=args.port<=65535:raise ValueError('Unprivileged loopback port required')
    folder=args.state.parent
    if folder.stat().st_uid!=os.getuid() or folder.stat().st_mode & 0o077:raise ValueError('Private directory required')
    json.loads(private_text(args.state))
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    accounts={}
    for file in folder.glob('P-*.txt'):
        values=dict(line.split(': ',1) for line in private_text(file).splitlines() if ': ' in line)
        accounts[values['Group']]=values
    if set(accounts)!={'experimental','control'}:raise ValueError('Both synthetic review conditions required')
    base=f'http://127.0.0.1:{args.port}'
    report=dict(status='incomplete',external_requests=0,downloads=0,checks=[],accessibility=[])
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',chromium_sandbox=True)
        for group,credentials in accounts.items():
            context=browser.new_context(viewport={'width':1280,'height':900},accept_downloads=False)
            def route(request):
                if request.request.url.startswith(base+'/'):request.continue_()
                else:report['external_requests']+=1;request.abort()
            context.route('**/*',route)
            page=context.new_page()
            def download(item):report['downloads']+=1;item.cancel()
            page.on('download',download)
            assert page.goto(base+'/login').status==200
            page.locator('#email').fill(credentials['Login email']);page.locator('#password').fill(credentials['Password'])
            page.get_by_role('button',name='Log In').click();page.wait_for_url('**/dashboard')
            def audit(label):
                page.evaluate(args.axe_script.read_text())
                data=page.evaluate("""async()=>{let r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {violations:r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})),incomplete:r.incomplete.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))}}""")
                report['accessibility'].append(dict(screen=group+'_'+label,**data))
                assert not data['violations']
            cta=page.locator('.ps-primary');assert cta.count()==1
            assert ' '.join(cta.inner_text().split()) in ('Start Training →','Resume Training →')
            assert page.locator('#achievement-details').get_attribute('open') is None
            audit('desktop_empty');page.screenshot(path=str(args.output/(group+'_desktop.png')),full_page=True)
            page.get_by_role('link',name='View achievement details').click()
            assert page.locator('#achievement-details').evaluate('e=>e.open')
            assert page.get_by_role('heading',name='First Line of Defense',exact=True).is_visible()
            audit('achievement_details')
            toggle=page.locator('#achievement-details > summary');toggle.focus();toggle.press('Space')
            assert not page.locator('#achievement-details').evaluate('e=>e.open')
            toggle.press('Enter');assert page.locator('#achievement-details').evaluate('e=>e.open')
            page.get_by_role('link',name='View simulation details').click();assert page.locator('#simulation-details').evaluate('e=>e.open')
            audit('simulation_details')
            page.goto(base+'/dashboard');page.keyboard.press('Tab');assert page.locator('.ps-skip').evaluate('e=>e===document.activeElement')
            page.keyboard.press('Enter');assert page.locator('#learner-main').evaluate('e=>e===document.activeElement')
            for width in (320,390,768):
                page.set_viewport_size({'width':width,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert page.get_by_role('link',name='Log Out',exact=False).is_visible()
                audit('mobile_'+str(width))
                page.screenshot(path=str(args.output/(group+'_width_'+str(width)+'.png')),full_page=True)
            page.set_viewport_size({'width':1280,'height':900})
            page.locator('.ps-primary').click();assert page.url.startswith(base+'/inbox') or page.url.startswith(base+'/training')
            page.goto(base+'/dashboard');assert page.get_by_role('link',name='Resume Training',exact=False).is_visible()
            assert '$100,000' in page.locator('.ps-two-column').inner_text()
            assert 'Recorded responses in completed sessions' in page.locator('body').inner_text()
            audit('resume');page.screenshot(path=str(args.output/(group+'_resume.png')),full_page=True)
            page.get_by_role('link',name='Log Out',exact=False).click()
            assert page.get_by_role('heading',name='Log Out',exact=True).is_visible()
            page.get_by_role('button',name='Log Out',exact=True).click()
            page.goto(base+'/dashboard');assert page.url.startswith(base+'/login')
            report['checks'].append(group+': initial/resume/real budget, disclosures, keyboard, skip link, responsive layout, logout')
            context.close()
        browser.close()
    assert report['external_requests']==report['downloads']==0
    report['status']='passed';(args.output/'report.json').write_text(json.dumps(report,indent=2))
    print('Phase 1 browser checks passed; evidence saved privately.')


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('Phase 1 browser checks stopped:',type(error).__name__)
        print('Code locations:',[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(error.__traceback__)[-3:]])
        raise SystemExit(1)
