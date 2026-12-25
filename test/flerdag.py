import datetime,json
from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
errs=[]
def ok(c,m): print(('OK  ' if c else 'FEL ')+m)
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',device_scale_factor=2,timezone_id='Europe/Stockholm')
  pg.clock.install(time=datetime.datetime(2026,12,25,12,0));pg.add_init_script("window.__LAGISTIK_TEST=true;");pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
  pg.goto(URL+'#kalender');pg.wait_for_timeout(500)
  pg.evaluate("document.querySelector('[data-act=add]')?document.querySelector('[data-act=add]').click():document.querySelector('#addb,.addb,[data-act=new]').click()");pg.wait_for_timeout(300)
  pg.fill('#f-t','Semester');pg.fill('#f-d','2026-12-27');pg.fill('#f-ed','2026-12-30')
  pg.click('#modal button[type=submit]');pg.wait_for_timeout(400)
  st=pg.evaluate("JSON.parse(localStorage.getItem('familjeappen-v1'))")
  e=[x for x in st['events'] if x['title']=='Semester'][0];ok(e['date']=='2026-12-27' and e['ed']=='2026-12-30','sparas med start- och slutdatum')
  pg.evaluate("document.querySelector('[data-act=wk][data-d=\"1\"]').click()");pg.wait_for_timeout(400)
  txt=pg.inner_text('#gw');ok(all(f'dag {i} av 4' in txt for i in (2,3,4)),'syns på alla dagar i nästa vecka med dag X av 4')
  pg.screenshot(path='shots8/flerdag-vecka.png')
  pg.evaluate("document.querySelector('[data-act=wk][data-d=\"-1\"]').click()");pg.wait_for_timeout(400)
  ok('dag 1 av 4' in pg.inner_text('#gw'),'dag 1 på söndag denna vecka')
  pg.locator('.gad',has_text='dag 1 av 4').click();pg.wait_for_timeout(300)
  ok(pg.input_value('#f-t')=='Semester' and pg.input_value('#f-ed')=='2026-12-30','öppnas med originalnamn och slutdatum')
  pg.screenshot(path='shots8/flerdag-form.png')
  pg.fill('#f-ed','2026-12-20');pg.click('#modal button[type=submit]');pg.wait_for_timeout(300)
  ok(pg.locator('#modal.on').count()==1,'slutdatum före start stoppas')
  pg.fill('#f-ed','');pg.click('#modal button[type=submit]');pg.wait_for_timeout(300)
  pg.evaluate("document.querySelector('[data-act=wk][data-d=\"1\"]').click()");pg.wait_for_timeout(300)
  ok('Semester' not in pg.inner_text('#gw'),'tömt slutdatum blir endagshändelse')
  print('JS-fel:',errs);b.close()
