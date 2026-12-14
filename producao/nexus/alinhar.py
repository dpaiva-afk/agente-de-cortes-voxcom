from pathlib import Path
p=Path(__file__).parent;f=p/'plano.py';s=f.read_text(encoding='utf8')
a=s.index(' if b-a>80');s=s[:a]+""" anchors={1:('você olha para os estados unidos','de tudo isso'),2:('a gente não tem que pensar','nos estados unidos'),3:('o negócio é regido','de uma empresa'),4:('imagina que você','do que eu tenho'),5:('o que é uma','para que ela consiga ir'),6:('imagina uma farmacêutica','todo esse processo')}
 if i in anchors and (pmark:=P/f'refino_{i:02}.json').exists():
  import re
  ww=[w for r in json.loads(pmark.read_text(encoding='utf8')) for w in r['palavras']]
  norm=lambda s:re.sub(r'[^\\w]','',s.casefold())
  tokens=[norm(w['texto']) for w in ww]
  for edge,anchor in enumerate(anchors[i]):
   target=anchor.split()
   matches=[j for j in range(len(tokens)-len(target)+1) if tokens[j:j+len(target)]==target]
   if matches:
    if edge==0:a=max(0,ww[matches[0]]['inicio']-.018)
    else:
     j=matches[-1]+len(target)-1
     b=min(ww[j]['fim']+.07,ww[j+1]['inicio'] if j+1<len(ww) else ww[j]['fim']+.07)
"""+s[a:];f.write_text(s,encoding='utf8')
