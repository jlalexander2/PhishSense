"""Optional Playwright worker: local HTTP only, no database imports or trace secrets."""
import argparse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--port',type=int,required=True)
    parser.add_argument('--chrome',default='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    parser.add_argument('--axe-script',type=Path)
    parser.add_argument('--registration-check',action='store_true')
    parser.add_argument('--resume-check',action='store_true')
    args=parser.parse_args()
    fixture=json.loads(args.fixture.read_text());base='http://127.0.0.1:'+str(args.port)
    output=args.output;output.mkdir(mode=0o700,parents=True,exist_ok=True)
    report=dict(status='incomplete',groups={},attachment_cases=0,external_requests=0,downloads=0,accessibility=[],
                checks=[],browser='Chrome',limitations=['Not a full WCAG certification or human screen-reader usability test.'])
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            # Exact local asset allowlist for static fixtures; no arbitrary paths.
            if self.path in ('/static/learner.css','/static/mail.css'):
                body=(Path(__file__).resolve().parents[1]/self.path.lstrip('/')).read_bytes()
                self.send_response(200);self.send_header('Content-Type','text/css; charset=utf-8')
                self.send_header('Content-Security-Policy',fixture['csp']);self.end_headers()
                self.wfile.write(body);return
            try:index=int(self.path.strip('/'));body=fixture['rendered_cases'][index]['html']
            except (ValueError,IndexError):self.send_error(404);return
            self.send_response(200)
            self.send_header('Content-Security-Policy',fixture['csp'])
            self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers()
            self.wfile.write(body.encode())
        def log_message(self,*args):pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    fixture_base='http://127.0.0.1:'+str(server.server_port)
    from playwright.sync_api import sync_playwright
    def screenshot(page,name):page.screenshot(path=str(output/(name+'.png')),full_page=True)
    def audit(page,name):
        if args.axe_script is None:return
        page.evaluate(args.axe_script.read_text())
        findings=page.evaluate("""async () => { const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}); return {violations:r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:r.incomplete.length,manual_checks:r.incomplete.map(v=>({id:v.id,nodes:v.nodes.map(n=>({target:n.target,checks:[...n.any,...n.all,...n.none].map(c=>({id:c.id,message:c.message}))}))})),passes:r.passes.length,version:axe.version}; }""")
        report['accessibility'].append(dict(screen=name,**findings))
    def mobile(page,name):
        page.set_viewport_size({'width':320,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),'Page overflows 320px viewport'
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),'Page overflows mobile viewport'
        assert page.locator('h1').count()==1
        audit(page,name)
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(output/(name+'_top.png')),full_page=False,animations='disabled',scale='css')
        page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)')
        page.screenshot(path=str(output/(name+'_bottom.png')),full_page=False,animations='disabled',scale='css')
        page.evaluate('window.scrollTo(0,0)')
        page.set_viewport_size({'width':1280,'height':900})
    def tab_to(page,toggle):
        page.locator('header a').first.focus()
        for _ in range(page.locator('a,button,input:not([type=hidden]),select,textarea,summary').count()+2):
            page.keyboard.press('Tab')
            if toggle.evaluate('el=>el===document.activeElement'):return
        raise AssertionError('Inspection control is not reachable with Tab')
    def inspect(page):
        assert page.locator('.email-body script, .email-body iframe, .email-body object, .email-body embed, .email-body img').count()==0
        for container in page.locator('details.email-attachment').all():
            toggle=container.locator('summary')
            assert not container.evaluate('el=>el.open')
            tab_to(page,toggle);assert toggle.evaluate('el=>el===document.activeElement')
            toggle.press('Enter');assert container.evaluate('el=>el.open')
            assert container.locator('.attachment-preview').is_visible()
            toggle.press('Space');assert not container.evaluate('el=>el.open')
            toggle.press('Enter');assert container.evaluate('el=>el.open')
        for container in page.locator('.email-link-inspection').all():
            toggle=container.locator('summary');tab_to(page,toggle);toggle.press('Enter')
            assert container.evaluate('el=>el.open')
            assert container.locator('.email-link-destination').is_visible()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=args.chrome,headless=True,chromium_sandbox=True,args=['--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run'])
            report['browser_version']=browser.version
            allowed={base,fixture_base}
            def restrict(route):
                url=route.request.url
                if any(url==origin or url.startswith(origin+'/') for origin in allowed):route.continue_()
                else:report['external_requests']+=1;route.abort()
            def download(item):report['downloads']+=1;item.cancel()
            context=browser.new_context(viewport={'width':1280,'height':900},accept_downloads=False)
            context.route('**/*',restrict)
            page=context.new_page();page.on('download',download)
            # All real corpus attachment presentations plus hostile synthetic text.
            for index,case in enumerate(fixture['rendered_cases']):
                assert page.goto(fixture_base+'/'+str(index)).status==200
                inspect(page)
                audit(page,'attachment-fixture-'+str(index))
                if case['attachments']:
                    ax=context.new_cdp_session(page).send('Accessibility.getFullAXTree')['nodes']
                    assert any(any(prop.get('name')=='expanded' for prop in node.get('properties',[])) for node in ax)
                    report['attachment_cases']+=1
                    if index in fixture['screenshot_cases']:screenshot(page,'attachment_fixture_'+str(index))
            context.close();report['checks'].append('All corpus/hostile attachment fixtures: native keyboard disclosure, escaped content, no navigation/downloads; expanded state in accessibility tree.')
            if args.registration_check:
                import secrets
                regcontext=browser.new_context(viewport={'width':1280,'height':900},accept_downloads=False)
                regcontext.route('**/*',restrict);regpage=regcontext.new_page();regpage.on('download',download)
                username='UIReview-'+secrets.token_hex(6);email=secrets.token_hex(8)+'@example.invalid';password=secrets.token_urlsafe(24)
                def fill_registration():
                    regpage.locator('#username').fill(username);regpage.locator('#email').fill(email);regpage.locator('#password').fill(password)
                assert regpage.goto(base+'/register').status==200
                assert regpage.locator('input[name=study_group],input[name=participant_id]').count()==0
                audit(regpage,'registration_initial');screenshot(regpage,'registration_initial');mobile(regpage,'registration_mobile')
                regpage.get_by_role('button',name='Create Account',exact=True).click()
                assert regpage.locator('#username').evaluate('e=>e.validity.valueMissing')
                fill_registration();regpage.locator('input[name=auth_form_token]').evaluate("e=>e.value='invalid-review-token'")
                with regpage.expect_navigation() as navigation:regpage.get_by_role('button',name='Create Account',exact=True).click()
                assert navigation.value.status==400
                assert 'Invalid or expired account form' in regpage.get_by_role('alert').inner_text()
                assert regpage.locator('#password').input_value()==''
                audit(regpage,'registration_expired');mobile(regpage,'registration_expired_mobile')
                regpage.goto(base+'/register');fill_registration()
                with regpage.expect_navigation() as navigation:regpage.get_by_role('button',name='Create Account',exact=True).click()
                assert navigation.value.status==200
                assert regpage.get_by_role('heading',name='Registration Successful!',exact=True).is_visible()
                assert password not in regpage.content() and email not in regpage.content()
                audit(regpage,'registration_success');screenshot(regpage,'registration_success');mobile(regpage,'registration_success_mobile')
                regpage.goto(base+'/register');fill_registration()
                with regpage.expect_navigation() as navigation:regpage.get_by_role('button',name='Create Account',exact=True).click()
                assert navigation.value.status==200
                assert regpage.get_by_role('heading',name='Registration Failed',exact=True).is_visible()
                assert 'That username or email is already registered.' in regpage.get_by_role('alert').inner_text()
                assert regpage.locator('#password').input_value()==''
                audit(regpage,'registration_duplicate');screenshot(regpage,'registration_duplicate');mobile(regpage,'registration_duplicate_mobile')
                assert regpage.goto(base+'/missing-phase6-review-page').status==404
                assert regpage.get_by_role('heading',name='Not Found',exact=True).is_visible()
                audit(regpage,'system_404');screenshot(regpage,'system_404');mobile(regpage,'system_404_mobile')
                response=regpage.request.delete(base+'/login');assert response.status==405
                assert {'GET','POST'}.issubset(set(response.headers['allow'].replace(' ','').split(',')))
                # Render the actual API response body; this is not a DELETE navigation.
                regpage.set_content(response.text());audit(regpage,'system_405_api_body');screenshot(regpage,'system_405_api_body')
                regcontext.close();report['checks'].append('Optional registration: native/expired form validation, successful public signup, duplicate rejection, no credential echo; styled 404 and 405 body/Allow header.')
            for group,credential_file in fixture['accounts'].items():
                fields=dict(line.split(': ',1) for line in Path(credential_file).read_text().splitlines() if ': ' in line)
                context=browser.new_context(viewport={'width':1280,'height':900},accept_downloads=False)
                context.route('**/*',restrict);page=context.new_page();page.on('download',download)
                page.goto(base+'/dashboard');assert urlsplit(page.url).path=='/login'
                assert page.goto(base+'/login').status==200
                audit(page,group+'-login')
                assert page.locator('#email').evaluate('el=>el.labels.length')>0
                assert page.locator('#password').evaluate('el=>el.labels.length')>0
                page.locator('#email').fill(fields['Login email']);page.locator('#password').fill(fields['Password'])
                page.get_by_role('button',name='Log In').click();page.wait_for_url('**/dashboard')
                assert fields['Username'] in page.locator('body').inner_text()
                screenshot(page,group+'_dashboard_initial');mobile(page,group+'_dashboard_mobile')
                assert page.goto(base+'/inbox').status==200
                screenshot(page,group+'_inbox');audit(page,group+'-inbox')
                for i in range(10):
                    links=page.locator('a.email-row');assert links.count()==1
                    links.first.click();assert urlsplit(page.url).path=='/training'
                    subject=page.locator('.email-header .email-subject').inner_text().strip()
                    scenario=fixture['scenarios'][subject]
                    assert scenario['source_id'] not in page.content()
                    assert page.locator('input[name=scenario_id]').count()==0
                    assert page.locator('#reasoning').evaluate('el=>el.labels.length')>0
                    assert page.locator('#confidence_level').evaluate('el=>el.labels.length')>0
                    assert not page.locator('#reasoning').evaluate('el=>el.checkValidity()')
                    inspect(page)
                    if i==0:screenshot(page,group+'_training_inspection');mobile(page,group+'_training_mobile')
                    truth=scenario['truth'];answer=truth if group=='experimental' else 1-truth
                    page.locator('input[name=user_answer][value="'+str(answer)+'"]').check()
                    page.locator('#reasoning').fill('Synthetic Milestone 9 browser reasoning.');page.locator('#confidence_level').select_option('4')
                    page.get_by_role('button',name='Submit Answer').click()
                    expected='Correct Answer!' if group=='experimental' else 'Not Quite!'
                    assert page.get_by_role('heading',name=expected,exact=True).is_visible()
                    if i==0:screenshot(page,group+'_feedback');mobile(page,group+'_feedback_mobile')
                    if args.resume_check and i==4:
                        page.get_by_role('link',name='Log Out',exact=False).click()
                        page.get_by_role('button',name='Log Out',exact=True).click()
                        page.goto(base+'/login')
                        page.locator('#email').fill(fields['Login email']);page.locator('#password').fill(fields['Password'])
                        page.get_by_role('button',name='Log In',exact=True).click();page.wait_for_url('**/dashboard')
                        page.goto(base+'/inbox')
                        assert '5 of 10 Emails Reviewed' in page.locator('body').inner_text()
                        assert page.locator('a.email-row').count()==1
                        report['checks'].append(group+': real logout/login after five responses restores in-progress inbox without resetting progress')
                    if i<9:page.goto(base+'/inbox')
                page.get_by_role('link',name='View Session Results').click()
                result_url=page.url
                assert page.get_by_role('heading',name='Session Results',exact=True).is_visible()
                assert ('100.0%' if group=='experimental' else '0.0%') in page.locator('body').inner_text()
                screenshot(page,group+'_results');mobile(page,group+'_results_mobile')
                page.goto(base+'/history');screenshot(page,group+'_history');mobile(page,group+'_history_mobile')
                page.goto(base+'/dashboard');screenshot(page,group+'_dashboard_completed')
                page.goto(base+'/mistakes');assert page.locator('h1').count()>0
                audit(page,group+'-mistakes')
                page.goto(base+'/logout');page.locator('form button[type=submit]').click();page.wait_for_url(base+'/')
                page.goto(base+'/dashboard');assert urlsplit(page.url).path=='/login'
                report['groups'][group]=dict(completed=True,results_path=urlsplit(result_url).path+'?'+urlsplit(result_url).query)
                context.close()
            assert report['external_requests']==report['downloads']==0
            if any(row['violations'] for row in report['accessibility']):
                report['status']='failed-accessibility'
                raise AssertionError('Accessibility violations recorded in private report')
            report['status']='passed';browser.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5)
        (output/'browser_report.json').write_text(json.dumps(report,indent=2))
    print('Browser verification passed; report and synthetic screenshots saved privately.')


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('Browser verification stopped:',type(error).__name__)
        print('Code locations:',[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(error.__traceback__)[-3:]])
        raise SystemExit(1)
