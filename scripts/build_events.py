from pathlib import Path
import json, re, zipfile, xml.etree.ElementTree as ET
from urllib.parse import urlsplit
from collections import Counter
from datetime import date
root=Path(__file__).resolve().parents[1]
source=root/'private/Alertas_Eventos_Academicos_2027_1.xlsx'
sections=['Internacional','Nacional','Yucatán-Campeche-Q. Roo']
# Observaciones internas sobre destinos que, por su texto URL, no identifican el evento o indican otra edición. No se verificaron en red.
flagged={(1,5),(1,6),(1,14),(1,17),(1,20),(1,29),(2,7),(3,7),(3,8),(3,9),(3,10),(3,11),(3,12),(3,13),(3,14),(3,16)}
shared={(1,10),(1,12),(1,13),(1,16),(1,18),(1,19),(1,22),(1,24),(1,26),(1,27),(1,30),(2,11),(2,12)}
def category(t):
    t=t.lower()
    for word,name in [('congreso','Congreso'),('conferencia','Conferencia'),('foro','Foro'),('coloquio','Coloquio'),('simposio','Simposio'),('concurso','Concurso'),('taller','Taller'),('reunión','Reunión'),('encuentro','Encuentro'),('asamblea','Asamblea'),('seminario','Seminario')]:
        if t.startswith(word):return name
    return 'Otro'
months={m:i for i,m in enumerate('ene feb mar abr may jun jul ago sep oct nov dic'.split(),1)}
def calendar_dates(text):
    if text.strip().lower()=='por confirmar': return None,None
    match=re.fullmatch(r'(\d{1,2})(?: ([a-z]{3}))?\s*[–—-]\s*(\d{1,2}) ([a-z]{3}) (\d{4})',text.strip().lower())
    if match:
        a,ma,b,mb,y=match.groups(); end=date(int(y),months[mb],int(b)); start=date(int(y),months[ma or mb],int(a))
    else:
        match=re.fullmatch(r'(\d{1,2}) ([a-z]{3}) (\d{4})',text.strip().lower())
        if not match: raise ValueError('Fecha no interpretable: '+text)
        d,m,y=match.groups(); start=end=date(int(y),months[m],int(d))
    if start>end or start.year!=2027 or end.year!=2027: raise ValueError('Intervalo fuera de calendario: '+text)
    return start.isoformat(),end.isoformat()
records=[]
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        ss=[''.join(t.text or '' for t in si.findall('.//{*}t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    for i,section in enumerate(sections,1):
        sheet=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        rel=ET.fromstring(z.read(f'xl/worksheets/_rels/sheet{i}.xml.rels'))
        targets={r.attrib['Id']:r.attrib['Target'] for r in rel}
        links={h.attrib['ref']:targets.get(h.attrib.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'),'') for h in sheet.findall('.//{*}hyperlink')}
        for row in sheet.findall('.//{*}sheetData/{*}row'):
            rn=int(row.attrib['r']); vals={}
            for c in row.findall('{*}c'):
                key=re.sub(r'\d','',c.attrib['r']); v=c.find('{*}v'); typ=c.attrib.get('t')
                vals[key]=''.join(x.text or '' for x in c.findall('.//{*}t')) if typ=='inlineStr' else ss[int(v.text)] if typ=='s' and v is not None else v.text if v is not None else ''
            if rn==1 or not all(vals.get(k) for k in ('A','B','C')):continue
            url=links.get('D'+str(rn),''); parsed=urlsplit(url)
            valid=parsed.scheme in ('https','http') and bool(parsed.netloc)
            note='No verificado externamente.'
            if (i,rn) in flagged:note='El enlace parece corresponder a otra convocatoria, edición o antecedente; verificar antes de usarlo.'
            elif (i,rn) in shared:note='Enlace general o compartido; localizar la convocatoria específica.'
            start,end=calendar_dates(vals['B'])
            records.append(dict(startDate=start,endDate=end,id=f'EV27-{i}-{rn:03}',name=vals['A'],date=vals['B'],type=vals['C'],category=category(vals['C']),url=url if valid else '',place=vals.get('E',''),state=vals.get('F',''),organizer=vals.get('G',''),scope='Internacional' if i==1 else 'Nacional',source=section,row=rn,audience='Por verificar',dateStatus='Por confirmar' if vals['B'].lower()=='por confirmar' else 'Fecha indicada en Excel',linkNote=note,linkFlag=(i,rn) in flagged or (i,rn) in shared))
assert len(records)==57==len({x['id'] for x in records})
assert Counter(x['source'] for x in records)==dict(zip(sections,[29,13,15]))
assert all(x['url'] for x in records)
assert sum(x['startDate'] is not None for x in records)==36
out=root/'site/data'; (out/'eventos.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n'); (out/'eventos.js').write_text('window.EVENTS_DATA = '+json.dumps(records,ensure_ascii=False)+';\n')
print('57 eventos:',Counter(x['source'] for x in records),Counter(x['dateStatus'] for x in records),Counter(x['category'] for x in records),'alertas de enlace:',sum(x['linkFlag'] for x in records))
