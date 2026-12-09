from pathlib import Path
import re, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];site=root/'site'; checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1280,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def check(condition):
  global checks
  assert condition, f'failed check {checks+1}'
  checks+=1
 def mount(storage=None):
  page.set_content(re.sub(r'<script defer src="[^"]+"></script>','',(site/'index.html').read_text()).replace('<link rel="stylesheet" href="style.css">',''))
  page.add_style_tag(content=(site/'style.css').read_text())
  # Storage shim only in injected test; not proof of persistence with real origin.
  page.evaluate('''v=>{const m=new Map(Object.entries(v||{}));Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v))}})}''',storage)
  for f in ('data/atlas.js','app.js','data/eventos.js','eventos.js','data/metodologia.js','metodologia.js'):page.add_script_tag(content=(site/f).read_text())
 def go(tab):
  page.locator(f'nav a[href="#{tab}"]').click();page.wait_for_selector(f'#{tab}:not([hidden])')
 def login(user,key='demo2026'):
  page.select_option('#demoUser',user);page.fill('#demoPass',key);page.locator('#loginForm button[type=submit]').click()
 def logout():page.locator('#logoutDemo').click()
 mount();go('docente');check(page.locator('#demoLogin').is_visible());check(not page.locator('#demoDashboard').is_visible());login('docente.demo','incorrecta');check('incorrecta' in page.locator('#loginStatus').inner_text());check(not page.locator('#demoDashboard').is_visible());check(page.locator('#demoPass').input_value()=='')
 page.locator('#fillDemo').click();check(page.locator('#demoPass').input_value()=='demo2026');page.locator('#loginForm button[type=submit]').click();check(page.locator('#teacherPanel').is_visible());check(not page.locator('#adminPanel').is_visible());check(page.locator('#export').is_disabled())
 go('atlas');page.select_option('#general',index=1);page.select_option('#sub',index=1);page.select_option('#question',index=1);question=page.locator('#results .qcard p').inner_text();page.locator('#results button').click();check(page.locator('#results button').is_disabled());go('docente');check(page.locator('#saved .qcard').count()==1);check(page.locator('#saved .qcard p').inner_text()==question)
 with page.expect_download() as d:page.locator('#export').click()
 check(d.value.suggested_filename=='seleccion_docente.demo.csv');check(question in d.value.path().read_text(encoding='utf-8-sig'));logout();check(not page.locator('#teacherPanel').is_visible());check(page.locator('#demoLogin').is_visible());login('nuevo.demo');check('Primero' in page.locator('#loginStatus').inner_text());page.locator('#registerDemo').click();check(page.locator('#registerDemo').is_disabled());login('nuevo.demo');check('requiere aprobación' in page.locator('#loginStatus').inner_text());login('admin.demo');check(page.locator('#adminPanel').is_visible());check(not page.locator('#teacherPanel').is_visible());check(question in page.locator('#adminProfiles').inner_text());check('Pendiente de verificación' in page.locator('#adminProfiles').inner_text());page.locator('#approveDemo').click();check('Pendiente de verificación' not in page.locator('#adminProfiles').inner_text());check(page.locator('#approveDemo').count()==0)
 with page.expect_download() as d:page.locator('#adminExport').click()
 check(d.value.suggested_filename=='selecciones_docentes_demo.csv');check('docente.demo' in d.value.path().read_text(encoding='utf-8-sig'));logout();login('nuevo.demo');check(page.locator('#teacherPanel').is_visible());check(page.locator('#saved .qcard').count()==0);go('atlas');page.select_option('#question',index=2);question2=page.locator('#results .qcard p').inner_text();page.locator('#results button').click();go('docente');check(page.locator('#saved .qcard p').inner_text()==question2);logout();login('docente.demo');check(page.locator('#saved .qcard').count()==1);check(page.locator('#saved .qcard p').inner_text()==question);page.locator('#saved .qcard button').click();check(page.locator('#saved .qcard').count()==0);logout();login('nuevo.demo');check(page.locator('#saved .qcard p').inner_text()==question2);page.locator('#clearSaved').click();check(page.locator('#saved .qcard').count()==0);logout();go('atlas');page.locator('#results button').click();page.wait_for_selector('#docente:not([hidden])');check('guardar' in page.locator('#loginStatus').inner_text());login('docente.demo');check(page.locator('#saved .qcard p').inner_text()==question2);logout();login('admin.demo');check(question2 in page.locator('#adminProfiles').inner_text());logout()
 stored=json.loads(page.evaluate("localStorage.getItem('atlas-m15-demo')"));check(stored['approved'] and stored['registered']);check(len(stored['selections']['docente.demo'])==1);check(stored['selections']['nuevo.demo']==[]);check('demo2026' not in json.dumps(stored));check('session' not in stored)
 page.screenshot(path='/tmp/atlas15/login_desktop.png');page.set_viewport_size({'width':390,'height':844});check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path='/tmp/atlas15/login_mobile.png');login('admin.demo');check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'));logout();check(not errors)
 b.close()
print(f'{checks} comprobaciones de acceso docente correctas (Chromium inyectado; almacenamiento simulado en prueba).')
