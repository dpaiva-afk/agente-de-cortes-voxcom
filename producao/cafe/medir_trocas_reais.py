import json,cv2,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
for n,a,b in [(25,2138.29,2187.81),(26,1778.56,1800.85),(30,1142.2,1163.74)]:
 c=json.loads((p/f'render_{n}/plano_edicao.json').read_text('utf8'))[0];cap=cv2.VideoCapture(c['fonte']);fps=cap.get(5);cap.set(cv2.CAP_PROP_POS_MSEC,a*1000);prev=None;res=[]
 for i in range(round((b-a)*fps)):
  ok,f=cap.read()
  if not ok:break
  im=cv2.resize(f,(100,60)).astype(float)
  if prev is not None and abs(im-prev).mean()>19:res.append((round(i/fps,3),round(abs(im-prev).mean(),1)))
  prev=im
 print(n,res)
