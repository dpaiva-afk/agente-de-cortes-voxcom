from pathlib import Path
import json,cv2
from PIL import Image,ImageDraw
p=Path(__file__).parent
out=Image.new('RGB',(1050,13*180));dr=ImageDraw.Draw(out)
for n in range(1,14):
 d=p.parent/f'{n:02}';shots=json.loads((d/'projeto/cameras.json').read_text(encoding='utf8'));a=shots[0]['inicio'];cap=cv2.VideoCapture(str(d/'corte_editado.mp4'));ts=[(s['inicio']+min(.15,(s['fim']-s['inicio'])/2)-a) for s in shots]+[shots[-1]['fim']-a-.25]
 for j,t in enumerate(ts):
  cap.set(cv2.CAP_PROP_POS_MSEC,1000*t);ok,fr=cap.read()
  if not ok:continue
  im=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).resize((90,160));out.paste(im,(j*120,n*180-180));dr.text((j*120,n*180-20),f'{n:02} {t:.1f}s',fill='white')
 cap.release()
out.save(p/'conferencia_trocas_13.jpg')
