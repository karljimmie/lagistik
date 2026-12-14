import json,sys
from playwright.sync_api import sync_playwright
ZOOM=float(__import__('os').environ.get('ZOOM','1'))
URL='file:///home/claude/familjeappen/index.html'
SIZES=[('Smal platta 880',880,600),('Platta 940',940,640),('Platta 980',980,660),('iPad Chrome liggande',1024,696),('iPad liggande',1024,768),('iPad stående',768,954),('iPad Air liggande',1180,760),('iPad Pro 12.9',1366,960),
 ('Android-platta liggande',1280,752),('Android-platta stående',800,1232),('Liten Android-platta',962,552),('Mobil 360',360,740),('Mobil 390',390,844),('Mobil 430',430,932),('Dator',1440,900)]
VIEWS=['hem','kalender','manad','inkop','mat','familj','installningar']
JS="""(()=>{const out=[];const vw=innerWidth;
 const scrollAnc=e=>{for(let p=e.parentElement;p;p=p.parentElement){const cs=getComputedStyle(p);if(/auto|scroll/.test(cs.overflowX))return p;if(p.id==='view')return null;}return null;};
 document.querySelectorAll('#view .card, #view .dropc, #view .home .card').forEach(card=>{const cr=card.getBoundingClientRect();if(!cr.width)return;
   card.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width||!r.height)return;const cs=getComputedStyle(e);if(cs.position==='absolute'&&e.closest('.srow'))return;
     const sa=scrollAnc(e);if(sa&&card.contains(sa))return;
     if(r.right>cr.right+2||r.left<cr.left-2){out.push((e.className||e.tagName)+' "'+(e.innerText||'').slice(0,18).replace(/\\n/g,' ')+'" '+Math.round(r.left-cr.left)+'..'+Math.round(r.right-cr.left)+' av '+Math.round(cr.width));}});});
 document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&r.right>vw+2&&!scrollAnc(e)&&getComputedStyle(e).position!=='fixed')out.push('UTANFÖR SKÄRM: '+(e.className||e.tagName)+' '+Math.round(r.right));});
 return [...new Set(out)].slice(0,12);})()"""
with sync_playwright() as p:
  b=p.chromium.launch();tot=0
  for name,w,h in SIZES:
    ctx=b.new_context(viewport={'width':w,'height':h},locale='sv-SE',timezone_id='Europe/Stockholm',has_touch=w<1300,is_mobile=w<500)
    pg=ctx.new_page();pg.add_init_script("window.__LAGISTIK_TEST=true;");pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
    for v in VIEWS:
      pg.goto(URL+'#'+v);pg.wait_for_timeout(250)
      if ZOOM!=1: pg.evaluate(f"document.documentElement.style.zoom='{ZOOM}'");pg.wait_for_timeout(100)
      if v=='installningar':
        res=[]
        for t in ['konto','lh','hemvy','kal','butik','utse','avis']:
          pg.locator(f'[data-act=stab][data-v={t}]').first.dispatch_event('click');pg.wait_for_timeout(150);res+= [t+': '+x for x in pg.evaluate(JS)]
      else: res=pg.evaluate(JS)
      if res: tot+=len(res);print(f'[{name} {w}x{h}] {v}:',*res[:6],sep='\n   ')
      if v=='hem' and len(sys.argv)>1: pg.screenshot(path=f'shots8/resp-{w}x{h}.png')
    ctx.close()
  print('Totalt problem:',tot);b.close()
