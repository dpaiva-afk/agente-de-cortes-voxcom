from pathlib import Path
import json,re
def sentences(src):
 out=[];buf=[]
 for line in src.read_text(encoding='utf8').splitlines():
  for w in json.loads(line)['w']:
   buf.append(w)
   if re.search(r'[.!?…]["”]?$',w['texto']) or len(buf)>=70:
    out.append(dict(t=' '.join(x['texto'] for x in buf),w=buf));buf=[]
 if buf:out.append(dict(t=' '.join(x['texto'] for x in buf),w=buf))
 return out
if __name__=='__main__':
 import sys
 p=Path(__file__).resolve().parent
 for key in sys.argv[1].split(','):
  s=sentences(p/(key+'.jsonl'));print(key,len(s))
  for j in range(int(sys.argv[2]),min(int(sys.argv[3]),len(s)),int(sys.argv[4]) if len(sys.argv)>4 else 1):print(j,s[j]['t'])
