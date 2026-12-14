import json
from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
def ok(c,m): print(('OK  ' if c else 'FEL ')+m)
errs=[]
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1024,'height':696},has_touch=True,locale='sv-SE')
  pg.add_init_script("window.__LAGISTIK_TEST=true;");pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
  pg.goto(URL+'#hem');pg.wait_for_timeout(500)
  st=lambda:json.loads(pg.evaluate("localStorage.getItem('familjeappen-v1')") or '{}')
  ok(pg.locator('.dpage').count()==3,'Tre dashboards: Idag, Veckan, Barnen')
  ok(pg.locator('#dtitle').inner_text()=='Idag','Titeln visar Idag')
  ok(not pg.locator('.rail').is_visible() or pg.evaluate("document.querySelector('.rail').getBoundingClientRect().right<=0"),'Menyn är gömd')
  pg.click('.menub');pg.wait_for_timeout(350);ok(pg.evaluate("document.querySelector('.rail').getBoundingClientRect().left>=0"),'Logotypen öppnar menyn')
  pg.click('.rscrim',position={'x':900,'y':300});pg.wait_for_timeout(350);ok(pg.evaluate("document.querySelector('.rail').getBoundingClientRect().right<=1"),'Tryck utanför stänger menyn')
  # svep
  pg.evaluate("document.getElementById('dpages').scrollLeft=document.getElementById('dpages').clientWidth");pg.wait_for_timeout(400)
  ok(pg.locator('#dtitle').inner_text()=='Veckan','Svep byter dashboard och titel')
  pg.click('[data-act=dgo][data-i="0"]');pg.wait_for_timeout(600)
  # redigera
  pg.click('#dedb');pg.wait_for_timeout(300);ok(pg.locator('.dedit').count()==1 and pg.locator('[data-act=ddel]').count()>0,'Redigeringsläge med verktyg')
  first=lambda:[t[0] for t in st()['dash'][0]['t']]
  o0=first()
  a=pg.locator('.dpage').first.locator('.dtile').nth(0).bounding_box();c=pg.locator('.dpage').first.locator('.dtile').nth(2).bounding_box()
  pg.mouse.move(a['x']+80,a['y']+80);pg.mouse.down();pg.mouse.move(c['x']+90,c['y']+90,steps=10);pg.mouse.up();pg.wait_for_timeout(300)
  o1=first();ok(o1!=o0 and o1[2]==o0[0],'Dra och släpp flyttar rutan: '+str(o1[:3]))
  n=len(o1);pg.locator('.dpage').first.locator('[data-act=ddel]').first.click(force=True);pg.wait_for_timeout(200);ok(len(first())==n-1,'Ta bort ruta')
  t0=st()['dash'][0]['t'][0][1:];pg.locator('.dpage').first.locator('[data-act=dsize]').first.click(force=True);pg.wait_for_timeout(200);ok(st()['dash'][0]['t'][0][1:]!=t0,'Ändra storlek')
  pg.click('[data-act=dlib]',force=True);pg.wait_for_timeout(200);pg.click('[data-act=dadd][data-type=hjalp]') if pg.locator('[data-act=dadd][data-type=hjalp]').count() else pg.click('[data-act=dadd][data-type=matvecka]');pg.wait_for_timeout(200)
  ok(len(first())==n,'Lägg till ruta från biblioteket')
  pg.fill('#dname','Morgon');pg.press('#dname','Tab');pg.wait_for_timeout(100);ok(st()['dash'][0]['n']=='Morgon','Byt namn på dashboard')
  pg.click('[data-act=dnew]');pg.wait_for_timeout(400);ok(len(st()['dash'])==4,'Ny dashboard skapas')
  pg.click('[data-act=drm]');pg.wait_for_timeout(300);ok(len(st()['dash'])==3,'Ta bort dashboard')
  pg.click('#dedb');pg.wait_for_timeout(200);ok(pg.locator('.dedit').count()==0,'Klar lämnar redigeringsläget')
  # långt tryck
  box=pg.locator('.dpage').first.locator('.dtile').nth(0).bounding_box()
  pg.click('[data-act=dgo][data-i="0"]');pg.wait_for_timeout(700);box=pg.locator('.dpage').first.locator('.dtile').nth(0).bounding_box();pg.mouse.move(box['x']+40,box['y']+40);pg.mouse.down();pg.wait_for_timeout(900);pg.mouse.up();pg.wait_for_timeout(300)
  ok(pg.locator('.dedit').count()==1,'Långt tryck startar redigering');pg.click('#dedb')
  pg.reload();pg.wait_for_timeout(500);ok(pg.locator('#dtitle').inner_text()=='Morgon','Dashboards sparas på enheten')
  # mobil har vanliga hemvyn
  pg.set_viewport_size({'width':390,'height':844});pg.wait_for_timeout(400);ok(pg.locator('.dpage').count()==0 and pg.locator('.home').count()==1,'Mobilen har vanliga hemvyn')
  pg.set_viewport_size({'width':1024,'height':696});pg.wait_for_timeout(400);ok(pg.locator('.dpage').count()==3,'Tillbaka till dashboards på iPad-bredd')
  pg.goto(URL+'#installningar');pg.wait_for_timeout(300);pg.locator('[data-act=stab][data-v=utse]').dispatch_event('click');pg.wait_for_timeout(200);pg.check('input[data-ch=railpin]');pg.wait_for_timeout(200)
  r=pg.evaluate("[document.body.className,document.querySelector('.rail').getBoundingClientRect().left,getComputedStyle(document.querySelector('.menub')).display]");ok(r[1]>=0 and r[2]=='none','Menyn kan visas hela tiden '+str(r))
  print('JS-fel:',errs);b.close()
