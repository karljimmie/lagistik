import datetime
from playwright.sync_api import sync_playwright
errs=[];fails=0
def ok(c,m):
  global fails
  print(('OK  ' if c else 'FEL ')+m);fails+=0 if c else 1
with sync_playwright() as p:
  b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,locale='sv-SE',timezone_id='Europe/Stockholm',has_touch=True,is_mobile=True)
  pg=ctx.new_page();pg.add_init_script("window.__LAGISTIK_TEST=true;");pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
  pg.goto('file:///home/claude/familjeappen/index.html#inkop');pg.wait_for_timeout(600)
  pg.screenshot(path='shots8/inkop-a.png')
  bar=pg.evaluate("document.getElementById('shopbar').getBoundingClientRect().top");card=pg.evaluate("document.querySelector('.shopcard').getBoundingClientRect().top")
  ok(bar<card,'fältet ligger ovanför listan, inte över den')
  pg.tap('#sadd');pg.wait_for_timeout(500)
  ok(pg.evaluate("document.body.classList.contains('typing')"),'skrivläge på')
  ok(not pg.locator('.rail').is_visible(),'menyn döljs medan man skriver')
  pg.fill('#sadd','2 ströbröd');pg.wait_for_timeout(200);pg.screenshot(path='shots8/inkop-b.png')
  pg.keyboard.press('Enter');pg.wait_for_timeout(500)
  ok(pg.evaluate("document.activeElement.id")=='sadd','fokus kvar efter tillägg')
  ok('Ströbröd' in pg.inner_text('.smsg'),'kvitto visas vid fältet: '+pg.inner_text('.smsg'))
  pg.screenshot(path='shots8/inkop-c.png')
  n=pg.evaluate("S?0:0") if False else None
  pg.click('.smsg button');pg.wait_for_timeout(300)
  ok(pg.locator('.srow .inm:text-is("Ströbröd")').count()==0,'Ångra tar bort varan')
  pg.evaluate("document.activeElement.blur()");pg.wait_for_timeout(400)
  ok(pg.locator('.rail').is_visible(),'menyn tillbaka efter')
  pg.click('[data-act=shopmode]');pg.wait_for_timeout(300)
  ok(pg.locator('#sgbox .sgs').count()==0,'Handla-läge: inga Köp igen-knappar')
  print('JS-fel:',errs);b.close()
