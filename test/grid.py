import datetime
from playwright.sync_api import sync_playwright
errs=[];fails=0
def ok(c,m):
  global fails
  print(('OK  ' if c else 'FEL ')+m);fails+=0 if c else 1
with sync_playwright() as p:
  b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},locale='sv-SE',timezone_id='Europe/Stockholm',has_touch=True,is_mobile=True)
  pg=ctx.new_page();pg.clock.install(time=datetime.datetime(2026,12,14,15,10,tzinfo=datetime.timezone(datetime.timedelta(hours=1))))
  pg.add_init_script("window.__LAGISTIK_TEST=true;");pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
  pg.goto('file:///home/claude/familjeappen/index.html#kalender');pg.wait_for_timeout(800)
  ok(pg.locator('#gw').count()==1,'mobil visar tidsrutnät')
  ok(pg.locator('.gb').count()>3,'händelser som block')
  ok(pg.locator('.gnow').count()==1,'nu-linje idag')
  # tryck tom plats tisdag 13:00
  y=pg.evaluate("(()=>{const c=document.querySelectorAll('.gc')[1];c.scrollIntoView({block:'nearest'});const r=c.getBoundingClientRect();document.querySelector('main').scrollTop=c.closest('.gbody').offsetTop+13*48-200;return 1})()")
  pg.wait_for_timeout(200)
  pos=pg.evaluate("(()=>{const c=document.querySelectorAll('.gc')[1];const r=c.getBoundingClientRect();return [r.left+r.width/2,r.top+13*48+10]})()")
  pg.mouse.click(pos[0],pos[1]);pg.wait_for_timeout(400)
  ok(pg.evaluate("document.getElementById('f-tm')&&document.getElementById('f-tm').value")=='13:00','tom plats ger starttid 13:00')
  ok(pg.evaluate("document.getElementById('f-et').value")=='14:00','sluttid 14:00')
  pg.keyboard.press('Escape');pg.evaluate("document.getElementById('modal').classList.remove('on')");pg.wait_for_timeout(200)
  # svep
  pg.evaluate("""(()=>{const g=document.getElementById('gw');const T=(x)=>new Touch({identifier:1,target:g,clientX:x,clientY:300});
    g.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[T(300)],changedTouches:[T(300)]}));
    g.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[T(100)]}));})()""");pg.wait_for_timeout(500)
  ok(pg.evaluate("document.querySelector('.ghd b').textContent")=='21','svep vänster → nästa vecka')
  pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(500)
  ok(pg.locator('#gw').count()==0,'bred skärm behåller kolumnvyn')
  print('JS-fel:',errs);b.close()
