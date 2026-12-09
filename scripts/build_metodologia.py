"""Genera el catálogo a partir del índice docente y los originales locales."""
from pathlib import Path
import json, hashlib
from PIL import Image
root=Path(__file__).resolve().parents[1]
index=json.loads((root/'private/metodologia_indice.json').read_text())
assets=root/'site/assets/metodologia'
expected=[r['code'] for g in index for r in g['resources']]
assert len(index)==11 and len(expected)==len(set(expected))==33
files={p.stem:p for p in assets.iterdir() if p.suffix.lower() in ('.jpg','.png')}
assert set(files)==set(expected)
for g in index:
 for r in g['resources']:
  p=files[r['code']]
  with Image.open(p) as im:
   r['width'],r['height']=im.size; im.verify()
  r['src']=p.relative_to(root/'site').as_posix()
  r['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
text=json.dumps(index,ensure_ascii=False,indent=2)+'\n'
(root/'site/data/metodologia.json').write_text(text)
(root/'site/data/metodologia.js').write_text('window.METODOLOGIA_DATA = '+text.rstrip()+';\n')
print('11 agrupaciones, 33 recursos, '+str(sum(r['new'] for g in index for r in g['resources']))+' nuevas incorporaciones')
