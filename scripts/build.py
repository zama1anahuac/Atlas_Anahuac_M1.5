from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
groups={}
for i,line in enumerate((root/'private/seleccion.psv').read_text().splitlines(),1):
    g,name,sub,*qs=line.split('|'); t=groups.setdefault(g,dict(id=g,title=name,subs=[])); t['subs'].append(dict(id=f'TE-V4-{i:06}',title=sub,questions=[dict(id=f'MAY-GEN-{i:03}-{j:02}',text=q) for j,q in enumerate(qs,1)]))
co=dict(id='LIN-CO',title='Comportamiento Organizacional',subs=[]); levels={}
for line in (root/'private/co.psv').read_text().splitlines():
    level,title,cid,concept,q=line.split('|'); sub=levels.setdefault(level,dict(id='CO-NIV-'+level,title=title,questions=[])); sub['questions'].append(dict(id=f'MAY-CO-{int(cid.split("-")[-1]):03}-01',text=q,concept=concept,conceptId=cid))
co['subs']=list(levels.values()); groups[co['id']]=co
data=list(groups.values()); assert len(data)==13 and all(len(x['subs'])==3 for x in data); qs=[q for t in data for s in t['subs'] for q in s['questions']]; assert len(qs)==81==len({q['id'] for q in qs}); out=root/'site/data'; out.mkdir(exist_ok=True); (out/'atlas.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n'); (out/'atlas.js').write_text('window.ATLAS_DATA = '+json.dumps(data,ensure_ascii=False)+';\n'); print('13 temas, 39 opciones, 81 preguntas, IDs únicos')
