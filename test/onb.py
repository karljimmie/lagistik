import json
from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
mock=open('/home/claude/test/mock-supabase.js').read();errs=[];fails=0
def ok(c,m):
  global fails
  print(('OK  ' if c else 'FEL ')+m);fails+=0 if c else 1
def db(pg): return json.loads(pg.evaluate("localStorage.getItem('mockdb')"))
with sync_playwright() as p:
  b=p.chromium.launch()
  for w in (390,1024):
    ctx=b.new_context(viewport={'width':w,'height':844},device_scale_factor=2 if w<500 else 1,locale='sv-SE')
    ctx.add_init_script('window.__LAGISTIK_TEST=true;window.__mockV3=true;window.__mockV4=true;window.__LAGISTIK_POLL=1500;')
    ctx.route('**/supabase-js@2.45.4/**',lambda r:r.fulfill(status=200,content_type='application/javascript',body=mock));ctx.route('**/smhi.se/**',lambda r:r.abort())
    A=ctx.new_page();A.on('pageerror',lambda e:errs.append('A '+str(e)));A.goto(URL);A.wait_for_timeout(300);A.click('.lgg');A.wait_for_timeout(800)
    ok(A.locator('select#o-p').count()==0 and A.locator('.orow').count()==1,f'{w}: fritextrader i stället för fast lista')
    ok('Gmail' not in A.inner_text('.onb'),f'{w}: ingen Gmail-text')
    A.fill('#o-hh','Familjen Test');A.fill('#o-name','Jimmie')
    A.fill('.orow input[data-onb=n]','Johanna');A.fill('.orow input[data-onb=m]','johanna@icloud.com')
    A.click('[data-act=onbadd][data-k="1"]');A.wait_for_timeout(100);A.keyboard.type('Vilma')
    A.click('[data-act=onbadd][data-k="1"]');A.wait_for_timeout(100);A.keyboard.type('Valter')
    A.click('[data-act=onbadd][data-k="0"]');A.wait_for_timeout(100);A.keyboard.type('Ta bort mig')
    A.click('.orow:nth-child(4) [data-act=onbrm]');A.wait_for_timeout(100)
    ok(A.locator('.orow').count()==3,f'{w}: rad går att ta bort, övriga värden kvar')
    ok(A.input_value('.orow:nth-child(2) input[data-onb=n]')=='Vilma',f'{w}: värden behålls vid omritning')
    A.screenshot(path=f'shots8/onb-{w}.png',full_page=True)
    A.click('form[data-form=onb] button[type=submit]');A.wait_for_timeout(1500)
    d=db(A);ms=d['members'];names=sorted(m['name'] for m in ms)
    ok(names==['Jimmie','Johanna','Valter','Vilma'],f'{w}: rätt medlemmar: {names}')
    jo=[m for m in ms if m['name']=='Johanna'][0];ok(jo.get('invite_email')=='johanna@icloud.com',f'{w}: Johanna inbjuden med iCloud')
    ok(not any(m.get('is_helper') for m in ms),f'{w}: ingen Farmor från exempeldatan')
    ctx.close()
  print('JS-fel:',errs);b.close()
