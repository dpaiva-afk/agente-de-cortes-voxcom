from pathlib import Path
import sys,json,subprocess as sp,re
from PIL import Image,ImageOps,ImageDraw
p=Path(__file__).resolve().parent;b=p.parent
def read(f):return json.loads(f.read_text('utf-8-sig'))
def write(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
m=read(b/'delivery_manifest.json');panel=read(p/'painel.json');assert len(m['cortes'])==6
s=Image.new('RGB',(6*180,320))
for card in m['cortes']:
 n=card['numero'];d=b/f'{n:02}';q=d/'projeto';seg=read(q/'edl.json')['segmentos'][0]
 card['trechos_do_bruto']=[dict(inicio=seg['entrada_segundos'],fim=seg['saida_segundos'])];card['duracao_final_seg']=read(q/'validacao_tecnica.json')['metadados']['duracao']
 panel[str(n)]['caption']=(d/'legenda_post.txt').read_text('utf8')
 txt=(d/'transcricao.txt').read_text('utf8')+' '+panel[str(n)]['caption']+' '+card['titulo_de_trabalho'];assert not re.search(r'\b(lula|xandão|moraes|morais|stf|supremo)\b',txt,re.I)
 sp.run([sys.executable,'Fluxo_T3_VOXCOM/qa.py','preparar',str(d)],check=True)
 im=Image.open(d/'capa_reels.png');assert im.size==(1080,1920)
 s.paste(im.resize((180,320),Image.Resampling.LANCZOS),((n-1)*180,0))
write(b/'delivery_manifest.json',m);write(p/'painel.json',panel);s.save(p/'capas.jpg',quality=95)
