from pathlib import Path
import json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]; data=json.loads((root/'site/data/atlas.json').read_text()); checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1280,'height':800}); errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.set_content((root/'site/index.html').read_text().replace('<link rel="stylesheet" href="style.css">','').replace('<script defer src="data/atlas.js"></script>','').replace('<script defer src="app.js"></script>','').replace('<script defer src="data/eventos.js"></script>','').replace('<script defer src="eventos.js"></script>','').replace('<script defer src="data/metodologia.js"></script>','').replace('<script defer src="metodologia.js"></script>','')); page.add_style_tag(content=(root/'site/style.css').read_text()); page.add_script_tag(content=(root/'site/data/atlas.js').read_text()); page.add_script_tag(content=(root/'site/app.js').read_text()); page.add_script_tag(content=(root/'site/data/eventos.js').read_text()); page.add_script_tag(content=(root/'site/eventos.js').read_text()); page.add_script_tag(content=(root/'site/data/metodologia.js').read_text()); page.add_script_tag(content=(root/'site/metodologia.js').read_text()); page.locator('nav a[href="#atlas"]').click(); page.wait_for_selector('#atlas:not([hidden])');
 for t in data:
  page.select_option('#general',t['id']); assert page.locator('#sub option').count()==4; checks+=1
  for sub in t['subs']:
   page.select_option('#sub',sub['id']); assert page.locator('#results .qcard').count()==len(sub['questions']); checks+=1
   for q in sub['questions']:
    page.select_option('#question',q['id']); assert page.locator('#results .qcard p').inner_text()==q['text']; checks+=1
 page.locator('#results button').click(); page.locator('nav a[href="#docente"]').click(); page.wait_for_selector('#docente:not([hidden])'); page.locator('#fillDemo').click(); page.locator('#loginForm button[type=submit]').click(); assert page.locator('#saved .qcard').count()==1; checks+=1
 with page.expect_download() as d: page.locator('#export').click()
 assert d.value.suggested_filename.endswith('.csv'); checks+=1
 page.locator('#clearSaved').click(); assert page.locator('#saved .qcard').count()==0; checks+=1
 for tab in ['inicio','eventos','metodologia']:
  page.locator(f'nav a[href="#{tab}"]').click(); page.wait_for_selector(f'#{tab}:not([hidden])'); checks+=1
 page.locator('nav a[href="#eventos"]').click(); page.wait_for_selector('#eventos:not([hidden])')
 events=json.loads((root/'site/data/eventos.json').read_text())
 def expect(n):
  global checks
  assert page.locator('#eventResults .event-card').count()==n; checks+=1
 expect(57)
 for e in events:
  c=page.locator('[data-event-id="'+e['id']+'"]'); assert c.locator('h3').inner_text()==e['name']; assert c.locator('a').get_attribute('href')==e['url']; checks+=2
 for field,key in [('eventScope','scope'),('eventType','category'),('eventAudience','audience'),('eventRegion','source'),('eventDate','dateStatus')]:
  for value in {x[key] for x in events}:
   page.select_option('#'+field,value); expect(sum(x[key]==value for x in events))
  page.locator('#eventReset').click(); expect(57)
 for value in ['Estudiantes','Profesores','Investigadores']:
  page.select_option('#eventAudience',value); expect(0); assert 'El archivo no identifica' in page.locator('#eventResults').inner_text(); checks+=1
 page.locator('#eventReset').click(); page.select_option('#eventType','Concurso'); expect(0)
 page.locator('#eventReset').click(); page.select_option('#eventScope','Nacional'); page.select_option('#eventType','Congreso'); page.select_option('#eventDate','Por confirmar'); expect(sum(e['scope']=='Nacional' and e['category']=='Congreso' and e['dateStatus']=='Por confirmar' for e in events))
 page.locator('#eventReset').click(); page.fill('#eventSearch','merida'); expect(sum('merida' in __import__('unicodedata').normalize('NFD',' '.join(e[k] for k in ('name','place','type','state','organizer','date'))).encode('ascii','ignore').decode().lower() for e in events))
 page.locator('#eventReset').click(); expect(57)
 # Calendar: independently expand each ISO interval and verify every day and month.
 from datetime import date,timedelta
 from collections import defaultdict
 expected=defaultdict(set)
 for e in events:
  if e['startDate'] is None: assert e['endDate'] is None and e['dateStatus']=='Por confirmar'; checks+=1; continue
  a=date.fromisoformat(e['startDate']); bdate=date.fromisoformat(e['endDate'])
  while a<=bdate: expected[a.isoformat()].add(e['id']); a+=timedelta(days=1)
 for m in range(12):
  page.select_option('#calMonth',str(m)); cells=page.locator('#calDays button').evaluate_all('(nodes)=>nodes.map(n=>[n.dataset.date,Number(n.dataset.count)])')
  import calendar
  assert len(cells)==calendar.monthrange(2027,m+1)[1]; checks+=1
  assert all(n==len(expected[d]) for d,n in cells); checks+=len(cells)
  page.locator('#calShowMonth').click(); monthids=set().union(*(expected[d] for d,n in cells)); expect(len(monthids)); assert set(page.locator('#eventResults .event-card').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.eventId)'))==monthids; checks+=1
  assert page.locator('#calPrev').is_disabled()==(m==0); assert page.locator('#calNext').is_disabled()==(m==11); checks+=2
 page.select_option('#calMonth','2'); page.locator('[data-date="2027-03-30"]').click(); expect(len(expected['2027-03-30'])); assert 'EV27-1-008' in page.locator('#eventResults .event-card').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.eventId)'); checks+=1
 page.locator('#calNext').click(); assert page.locator('#calMonth').input_value()=='3'; checks+=1
 page.locator('[data-date="2027-04-03"]').click(); expect(len(expected['2027-04-03'])); assert 'EV27-1-008' in page.locator('#eventResults .event-card').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.eventId)'); checks+=1
 page.select_option('#eventScope','Nacional'); expect(0); assert page.locator('[data-date="2027-04-03"]').get_attribute('data-count')=='0'; checks+=1
 page.locator('#eventReset').click(); expect(57); page.locator('#calShowPending').click(); expect(21); assert all(e['startDate'] is None for e in events if e['id'] in page.locator('#eventResults .event-card').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.eventId)')); checks+=1
 page.locator('#calShowAll').click(); expect(57); page.locator('[data-date="2027-01-01"]').click(); expect(0); page.locator('#eventReset').click(); expect(57)
 page.locator('[data-date="2027-01-08"]').focus(); page.keyboard.press('Enter'); expect(len(expected['2027-01-08'])); assert page.locator('[data-date="2027-01-08"]').get_attribute('aria-pressed')=='true'; checks+=1
 page.locator('#eventReset').click(); expect(57)
 page.set_viewport_size({'width':390,'height':844}); assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'); checks+=1
 page.set_viewport_size({'width':390,'height':844}); page.locator('nav a[href="#atlas"]').click(); page.wait_for_selector('#atlas:not([hidden])'); assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'); checks+=1
 assert not errors,errors; checks+=1
 b.close()
print(f'{checks} comprobaciones Chromium correctas (HTML/CSS/JS inyectados, escritorio y ancho móvil simulado).')
