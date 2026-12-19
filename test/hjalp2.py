import json
from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
mock=open('/home/claude/test/mock-supabase.js').read();errs=[];fails=0
def ok(c,m):
  global fails
  print(('OK  ' if c else 'FEL ')+m);fails+=0 if c else 1
def db(pg): return json.loads(pg.evaluate("localStorage.getItem('mockdb')"))
with sync_playwright() as p:
  b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},locale='sv-SE')
  ctx.add_init_script('window.__LAGISTIK_TEST=true;window.__mockV3=true;window.__mockV4=true;window.__LAGISTIK_POLL=1500;')
  ctx.route('**/supabase-js@2.45.4/**',lambda r:r.fulfill(status=200,content_type='application/javascript',body=mock));ctx.route('**/smhi.se/**',lambda r:r.abort())
  # Johanna har redan en egen familj och appen öppen
  J=ctx.new_page();J.on('pageerror',lambda e:errs.append('J '+str(e)));J.add_init_script("window.__mockLoginAs='johanna';")
  J.goto(URL);J.wait_for_timeout(300);J.click('.lgg');J.wait_for_timeout(800)
  J.fill('#o-hh','Johannas familj');J.fill('#o-name','Johanna');J.fill('.orow input[data-onb=n]','Kalle')
  J.click('form[data-form=onb] button[type=submit]');J.wait_for_timeout(1500)
  ok(J.locator('text=Hjälpuppdrag').count()==0,'Johanna har ingen hjälparruta från början')
  # Jimmie skapar familj och bjuder in Johanna som hjälpare
  A=ctx.new_page();A.on('pageerror',lambda e:errs.append('A '+str(e)));A.goto(URL);A.wait_for_timeout(300);A.click('.lgg');A.wait_for_timeout(800)
  A.fill('#o-hh','Fam J');A.fill('#o-name','Jimmie');A.click('[data-act=onbadd][data-k="1"]');A.keyboard.type('Vilma')
  A.fill('.orow input[data-onb=n] >> nth=0','Vilma')
  A.click('form[data-form=onb] button[type=submit]');A.wait_for_timeout(1500)
  A.goto(URL+'#familj');A.wait_for_timeout(300);A.click('[data-act=hadd]');A.wait_for_timeout(2500)
  fm=[m for m in db(A)['members'] if m.get('is_helper')][0]
  A.goto(URL+'#installningar');A.wait_for_timeout(300);A.click('[data-act=stab][data-v=konto]');A.wait_for_timeout(300)
  A.fill('#hinv-'+fm['id'],'Johanna@x.se');A.click('form[data-form=hinv] button');A.wait_for_timeout(800)
  # Johanna kommer tillbaka till appen (utan att ladda om)
  J.evaluate("document.dispatchEvent(new Event('visibilitychange'))");J.wait_for_timeout(1500)
  ok(J.locator('text=Hjälpuppdrag').count()>=1,'Johanna får rutan Hjälpuppdrag utan att logga ut')
  ok(any(l.get('user_id') for l in db(J).get('helper_links',[])),'Inbjudan är kopplad till hennes konto')
  ok(J.locator('.onb').count()==0 and J.locator('.hv').count()==0 and any(h.get('name')=='Johannas familj' for h in db(J)['households']),'Hennes egen familj finns kvar')
  J.screenshot(path='shots8/hjalp2.png',full_page=True)
  # och efter omladdning
  J.reload();J.wait_for_timeout(1500);ok(J.locator('text=Hjälpuppdrag').count()>=1,'Rutan finns kvar efter omladdning')
  print('JS-fel:',errs);b.close()
