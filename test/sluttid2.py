from playwright.sync_api import sync_playwright
URL='file:///home/claude/familjeappen/index.html'
def ok(c,m): print(('OK  ' if c else 'FEL ')+m)
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},locale='sv-SE');pg.add_init_script("window.__LAGISTIK_TEST=true;")
  pg.route('**/supabase-js@2.45.4/**',lambda r:r.abort());pg.route('**/smhi.se/**',lambda r:r.abort())
  pg.goto(URL+'#hem');pg.wait_for_timeout(300);pg.click('[data-act=add]');pg.wait_for_timeout(300)
  # som iPhone: bara change-händelse
  def setv(sel,v,ev='change'):pg.evaluate(f"(()=>{{const i=document.querySelector('{sel}');i.value='{v}';i.dispatchEvent(new Event('{ev}',{{bubbles:true}}));}})()")
  setv('#f-tm','17:30');ok(pg.input_value('#f-et')=='18:30','Bara change (iPhone): sluttid 18:30')
  setv('#f-tm','18:00');ok(pg.input_value('#f-et')=='19:00','Flyttad start flyttar sluttiden: 19:00')
  setv('#f-et','20:00');setv('#f-tm','18:30');ok(pg.input_value('#f-et')=='20:30','Längden behålls som i Google Kalender: 20:30')
  setv('#f-tm','23:30');ok(pg.input_value('#f-et')=='23:59','Inte förbi midnatt')
  b.close()
