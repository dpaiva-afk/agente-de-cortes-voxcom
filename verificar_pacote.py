from pathlib import Path
import hashlib,json,sys
r=Path(__file__).resolve().parent
bad=[]
for x in json.loads((r/'manifesto.json').read_text(encoding='utf8')):
 p=r/x['arquivo']
 if not p.is_file():bad.append(x['arquivo']+' AUSENTE');continue
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 if h.hexdigest()!=x['sha256']:bad.append(x['arquivo']+' ALTERADO')
print('Integridade OK' if not bad else '\n'.join(bad));sys.exit(bool(bad))
