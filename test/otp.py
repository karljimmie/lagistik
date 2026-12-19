import json
from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
mock=open('/home/claude/test/mock-supabase.js').read();errs=[];fails=0
def ok(c,m):
  global fails
  print(('OK  ' if c else 'FEL ')+m);fails+=0 if c else 1
def db(pg): return json.loads(pg.evaluate("localStorage.getItem('mockdb')"))
with sync_playwright() as p:
  b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,locale='sv-SE',is_mobile=True,has_touch=True)
  ctx.add_init_script('window.__LAGISTIK_TEST=true;window.__onbDemo=true;window.__mockV3=true;window.__mockV4=true;window.__LAGISTIK_POLL=1500;')
  ctx.route('**/supabase-js@2.45.4/**',lambda r:r.fulfill(status=200,content_type='application/javascript',body=mock));ctx.route('**/smhi.se/**',lambda r:r.abort())
  A=ctx.new_page();A.on('pageerror',lambda e:errs.append('A '+str(e)));A.goto(URL);A.wait_for_timeout(400)
  A.screenshot(path='shots8/login-a.png')
  ok(A.locator('#o-mail1').count()==1,'inloggningssidan har e-postfält')
  A.click('.lgg');A.wait_for_timeout(800);A.click('form[data-form=onb] button[type=submit]');A.wait_for_timeout(1500)
  fm=[m for m in db(A)['members'] if m.get('is_helper')][0]
  A.goto(URL+'#installningar');A.wait_for_timeout(300);A.click('[data-act=stab][data-v=konto]');A.wait_for_timeout(300)
  A.fill('#hinv-'+fm['id'],'mormor@icloud.com');A.click('form[data-form=hinv] button');A.wait_for_timeout(800)
  ok(any(l['invite_email']=='mormor@icloud.com' for l in db(A).get('helper_links',[])),'inbjudan med iCloud-adress sparad')
  # mormor loggar in med kod i ny flik
  M=ctx.new_page();M.on('pageerror',lambda e:errs.append('M '+str(e)));M.goto(URL);M.wait_for_timeout(400)
  M.fill('#o-mail1','  Mormor@iCloud.com ');M.click('form[data-form=otp1] button');M.wait_for_timeout(400)
  ok(M.evaluate("window.__otpSent&&window.__otpSent[0]")=='mormor@icloud.com','kod skickad till rätt adress (små bokstäver, trimmad)')
  ok(M.locator('#o-code').count()==1,'kodfält visas')
  M.screenshot(path='shots8/login-b.png')
  M.fill('#o-code','111111');M.click('form[data-form=otp2] button');M.wait_for_timeout(400)
  ok(M.locator('#o-code').count()==1,'fel kod: stannar kvar')
  M.fill('#o-code','123 456');M.click('form[data-form=otp2] button');M.wait_for_timeout(1500)
  ok(M.locator('.hv').count()==1,'rätt kod: mormor landar i hjälparvyn')
  M.screenshot(path='shots8/login-c.png')
  M.reload();M.wait_for_timeout(1200);ok(M.locator('.hv').count()==1,'inloggad även efter omladdning')
  # byt e-post-länken
  N=ctx.new_page();N.goto(URL);N.wait_for_timeout(300);N.fill('#o-mail1','x@y.se');N.click('form[data-form=otp1] button');N.wait_for_timeout(300)
  N.click('[data-act=otpback]');N.wait_for_timeout(200);ok(N.input_value('#o-mail1')=='x@y.se','Byt e-post går tillbaka med adressen ifylld')
  print('JS-fel:',errs);b.close()
