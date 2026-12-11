"""Local-only Phase 5 login checks using existing private synthetic review accounts.

No database imports, training starts, trace recording or credential output.
"""
import argparse
import json
import os
from pathlib import Path
import secrets
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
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
    folder=args.state.parent
    if folder.stat().st_uid!=os.getuid() or folder.stat().st_mode&0o077:raise ValueError('Private directory required')
    json.loads(private_text(args.state));args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    accounts={}
    for file in folder.glob('P-*.txt'):
        fields=dict(x.split(': ',1) for x in private_text(file).splitlines() if ': ' in x)
        accounts[fields['Group']]=fields
    if set(accounts)!={'experimental','control'}:raise ValueError('Both synthetic conditions required')
    base=f'http://127.0.0.1:{args.port}'
    report=dict(status='incomplete',external_requests=0,downloads=0,accessibility=[],checks=[])
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',chromium_sandbox=True)
            for group,credential in accounts.items():
                context=browser.new_context(viewport={'width':1280,'height':900},accept_downloads=False)
                def route(request):
                    if request.request.url.startswith(base+'/'):request.continue_()
                    else:report['external_requests']+=1;request.abort()
                context.route('**/*',route);page=context.new_page()
                def download(item):report['downloads']+=1;item.cancel()
                page.on('download',download)
                posts=[];page.on('request',lambda request:posts.append(True) if request.method=='POST' and request.url==base+'/login' else None)
                def audit(label):
                    page.evaluate(args.axe_script.read_text())
                    findings=page.evaluate("""async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {violations:r.violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)})),incomplete:r.incomplete.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)}))}}""")
                    report['accessibility'].append(dict(screen=group+'_'+label,**findings));assert not findings['violations']
                def screenshots(label):
                    for width in (1280,390,320):
                        page.set_viewport_size({'width':width,'height':900})
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                        audit(label+'_'+str(width));page.screenshot(path=str(args.output/(group+'_'+label+'_'+str(width)+'.png')),full_page=True)
                    page.set_viewport_size({'width':1280,'height':900})
                assert page.goto(base+'/login').status==200
                screenshots('login')
                page.keyboard.press('Tab');assert page.locator('.auth-skip').evaluate('e=>e===document.activeElement')
                page.keyboard.press('Enter');assert page.locator('#login-heading').evaluate('e=>e===document.activeElement')
                page.get_by_role('button',name='Log In',exact=True).click()
                assert page.locator('#email').evaluate('e=>e.validity.valueMissing') and not posts
                page.locator('#email').fill('not-an-email');page.locator('#password').fill(secrets.token_urlsafe(24))
                page.get_by_role('button',name='Log In',exact=True).click()
                assert page.locator('#email').evaluate('e=>e.validity.typeMismatch') and not posts
                page.locator('#email').fill(credential['Login email']);page.locator('#password').fill(credential['Password']+'-incorrect')
                page.get_by_role('button',name='Log In',exact=True).click();page.get_by_role('alert').wait_for()
                assert 'Invalid email or password.' in page.get_by_role('alert').inner_text()
                assert page.locator('#email').input_value()==page.locator('#password').input_value()==''
                screenshots('invalid_credentials')
                page.locator('#email').fill(credential['Login email']);page.locator('#password').fill(credential['Password'])
                page.locator('input[name=auth_form_token]').evaluate("e=>e.value='invalid-test-token'")
                page.get_by_role('button',name='Log In',exact=True).click();page.get_by_role('alert').wait_for()
                assert 'Invalid or expired account form' in page.get_by_role('alert').inner_text()
                assert page.locator('#password').input_value()==''
                screenshots('expired_form')
                page.goto(base+'/login');page.locator('#email').fill(credential['Login email']);page.locator('#password').fill(credential['Password'])
                page.get_by_role('button',name='Log In',exact=True).click();page.wait_for_url('**/dashboard')
                assert page.locator('.ps-metric').filter(has=page.get_by_text('Completed sessions',exact=True)).locator('dd').inner_text()=='2'
                page.get_by_role('link',name='Log Out',exact=False).click();page.get_by_role('button',name='Log Out',exact=True).click()
                page.goto(base+'/dashboard');assert page.url.startswith(base+'/login')
                report['checks'].append(group+': required/email browser validation, skip focus, generic failed/expired form, private field clearing, valid login and confirmed logout')
                context.close()
            browser.close()
        assert report['external_requests']==report['downloads']==0;report['status']='passed'
    finally:(args.output/'report.json').write_text(json.dumps(report,indent=2))
    print('Phase 5 login browser verification passed; private evidence saved.')


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('Phase 5 browser checks stopped:',type(error).__name__)
        print('Code locations:',[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(error.__traceback__) if Path(x.filename).name==Path(__file__).name])
        raise SystemExit(1)
