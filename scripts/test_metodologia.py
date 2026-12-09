from pathlib import Path
import json, hashlib, mimetypes
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]; site=root/'site'; data=json.loads((site/'data/metodologia.json').read_text()); ordered=[r for g in data for r in g['resources']]; checks=0
expected=['8372','8472','8373','8345','8366','8344','8507','8512','8471','8346','8375','8470','8395','8426','8518','8431','8427','8412','8425','8508','8424','8432','8510','8422','8411','8509','8429','8477','8433','8374','8521','8528','8520']
assert [r['code'] for r in ordered]==expected; checks+=1
assert [len(g['resources']) for g in data]==[2,3,2,5,2,1,5,3,4,5,1]; checks+=1
assert sum(r['new'] for r in ordered)==13; checks+=1
for r in ordered:
 assert hashlib.sha256((site/r['src']).read_bytes()).hexdigest()==r['sha256'];checks+=1
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1280,'height':900});errors=[];missing=[];page.on('pageerror',lambda e:errors.append(str(e)))
 # Environment blocks browser navigation. Inject actual HTML/CSS/JS and image bytes.
 import base64,re
 html=(site/'index.html').read_text();html=re.sub(r'<script defer src="[^"]+"></script>','',html).replace('<link rel="stylesheet" href="style.css">','')
 page.set_content(html);page.add_style_tag(content=(site/'style.css').read_text())
 mapping={r['src']:'data:'+mimetypes.guess_type(r['src'])[0]+';base64,'+base64.b64encode((site/r['src']).read_bytes()).decode() for r in ordered}
 page.evaluate("""map=>{const desc=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{...desc,set(v){if(v.startsWith('assets/metodologia/')&&!map[v])window.missingImage=v;desc.set.call(this,map[v]||v);}});} """,mapping)
 for script in ('data/atlas.js','app.js','data/eventos.js','eventos.js','data/metodologia.js','metodologia.js'):page.add_script_tag(content=(site/script).read_text())
 page.locator('nav a[href="#metodologia"]').click();page.wait_for_selector('#metodologia:not([hidden])');page.wait_for_selector('.met-card')
 def codes():return page.locator('.met-card').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.code)')
 assert codes()==expected;checks+=1
 assert page.locator('.met-new').count()==13;checks+=1
 assert page.locator('.met-topic').count()==11;checks+=1
 for g in data:
  page.select_option('#metGroup',g['id']);assert codes()==[r['code'] for r in g['resources']];checks+=1
  for r in g['resources']:
   page.select_option('#metResource',r['code']);assert codes()==[r['code']];checks+=1
   page.locator('.met-card').click();page.wait_for_function('document.querySelector("#metImage").complete && document.querySelector("#metImage").naturalWidth > 0');assert page.locator('#metDialogTitle').inner_text()==r['title'];checks+=1
   assert page.locator('#metImage').evaluate('(im)=>[im.naturalWidth,im.naturalHeight]')==[r['width'],r['height']];checks+=1
   assert page.locator('#metOriginal').get_attribute('href')==r['src'];checks+=1
   assert page.locator('#metPrev').is_disabled() and page.locator('#metNext').is_disabled();checks+=1
   page.keyboard.press('Escape');assert not page.locator('#metDialog').is_visible();checks+=1
  page.locator('#metReset').click()
 assert codes()==expected;checks+=1
 page.fill('#metSearch','hipotesis');assert codes()==['8395','8426'];checks+=1
 page.fill('#metSearch','8509');assert codes()==['8509'];checks+=1
 page.fill('#metSearch','no-existe');assert codes()==[] and page.get_by_text('No se encontraron recursos').is_visible();checks+=1
 page.locator('#metReset').click();page.locator('[data-group="MET-04"].met-topic').click();assert codes()==['8512','8471','8346','8375','8470'];checks+=1
 page.locator('#metReset').click();page.locator('[data-code="8372"]').click();assert page.locator('#metPrev').is_disabled();checks+=1
 page.locator('#metNext').click();assert page.locator('#metDialogTitle').inner_text()==ordered[1]['title'];checks+=1
 page.locator('#metNext').click();assert page.locator('#metDialogTitle').inner_text()==ordered[2]['title'];checks+=1
 w=page.locator('#metImage').evaluate('(e)=>e.clientWidth');page.locator('#metZoomIn').click();assert page.locator('#metImage').evaluate('(e)=>e.clientWidth')>w;checks+=1
 page.locator('#metFit').click();assert page.locator('#metZoomOut').is_disabled();checks+=1
 page.locator('#metFull').click();assert page.locator('#metDialog').evaluate('(e)=>e.classList.contains("met-maximized")');checks+=1
 page.locator('#metFull').click();page.locator('#metClose').click();assert not page.locator('#metDialog').is_visible();checks+=1
 page.screenshot(path='/tmp/met_desktop.png',full_page=False)
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');checks+=1
 page.locator('[data-code="8372"]').click();assert page.locator('#metDialog').evaluate('(e)=>e.getBoundingClientRect().width <= innerWidth');checks+=1
 page.screenshot(path='/tmp/met_mobile.png');page.locator('#metClose').click();assert not errors,errors;checks+=1;assert not page.evaluate("window.missingImage || null");checks+=1
 b.close()
print(f'{checks} comprobaciones de metodología correctas; Chromium con HTML/CSS/JS y bytes reales de imágenes inyectados.')
