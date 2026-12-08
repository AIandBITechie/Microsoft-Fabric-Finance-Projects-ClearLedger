"""Offline structure and field-reference checks. Not a native Power BI runtime test."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
model=json.loads((ROOT/'powerbi/ClearLedger.SemanticModel/model.bim').read_text())['model']
tables={t['name']:{c['name'] for c in t['columns']} for t in model['tables']};measures={m['name'] for t in model['tables'] for m in t.get('measures',[])}
def walk(obj):
 if isinstance(obj,dict):
  for kind in ['Column','Measure']:
   if kind in obj:
    f=obj[kind];table=f['Expression']['SourceRef']['Entity'];assert table in tables
    assert f['Property'] in (tables[table] if kind=='Column' else measures),(table,f['Property'])
  for v in obj.values():walk(v)
 elif isinstance(obj,list):
  for v in obj:walk(v)
count=0
for path in (ROOT/'powerbi').rglob('visual.json'):
 obj=json.loads(path.read_text());walk(obj);p=obj['position'];assert p['x']>=0 and p['y']>=0 and p['x']+p['width']<=1440 and p['y']+p['height']<=960;count+=1
for path in (ROOT/'fabric/notebooks').glob('*.ipynb'):
 obj=json.loads(path.read_text())
 for i,cell in enumerate(obj['cells']):
  if cell['cell_type']=='code':compile(''.join(cell['source']),str(path)+':'+str(i),'exec')
for rel in model['relationships']:assert rel['fromColumn'] in tables[rel['fromTable']] and rel['toColumn'] in tables[rel['toTable']]
for path in ROOT.rglob('*.md'):
 for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
  if '://' not in link and not link.startswith('#'):
   assert (path.parent/link.split('#')[0]).exists(),(path,link)
print('PASS:',count,'visual field references, report bounds, relationships, notebook syntax and local documentation links')
