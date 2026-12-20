from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
errs=[]
def ok(c,m): print(('OK  ' if c else 'FEL ')+m)
with sync_playwright() as p:
  b=p.chromium.launch()
  pg=b.new_page(viewport={'width':390,'height':844},locale='sv-SE',device_scale_factor=2);pg.add_init_script("window.__LAGISTIK_TEST=true;");pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
  pg.goto(URL+'#installningar');pg.wait_for_timeout(400)
  pg.evaluate("document.querySelector('[data-act=stab][data-v=utse]')&&document.querySelector('[data-act=stab][data-v=utse]').click()");pg.wait_for_timeout(300)
  ok(pg.locator('.palb').count()==6,'sex färgteman att välja')
  pg.locator('.pals').scroll_into_view_if_needed();pg.screenshot(path='shots8/tema-val.png')
  for pal in ['jord','lavendel','mocka','skog','midnatt','vinrod']:
    for th in ['light','dark']:
      pg.evaluate(f"document.querySelector('[data-act=theme][data-v={th}]').click()");pg.evaluate(f"document.querySelector('[data-act=pal][data-v={pal}]').click()");pg.wait_for_timeout(150)
      bg=pg.evaluate("getComputedStyle(document.body).backgroundColor")
      pg.goto(URL+'#hem');pg.wait_for_timeout(350);pg.screenshot(path=f'shots8/t-{pal}-{th}.png')
      pg.goto(URL+'#installningar');pg.wait_for_timeout(250);pg.evaluate("document.querySelector('[data-act=stab][data-v=utse]')&&document.querySelector('[data-act=stab][data-v=utse]').click()");pg.wait_for_timeout(150)
      print(pal,th,bg,pg.evaluate("document.querySelector('meta[name=theme-color]').content"))
  print('JS-fel:',errs);b.close()
