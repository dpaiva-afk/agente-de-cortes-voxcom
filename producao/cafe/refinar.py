from pathlib import Path
import subprocess as sp,cv2,numpy as np,json
p=Path(__file__).resolve().parent
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def save(f,v):f.write_text(json.dumps(v,indent=2,ensure_ascii=False),encoding='utf8')
def refinar(n):
 w=p/f'render_{n:02}';c=read(w/'plano_edicao.json')[0];a,b=c['segmentos'][0];fps=c['fps']
 cmd=['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',c['fonte'],'-an','-vf','scale=320:180','-pix_fmt','bgr24','-f','rawvideo','-']
 fs=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,180,320,3)
 starts=[0]
 for j in range(1,len(fs)):
  dif=cv2.absdiff(fs[j],fs[j-1])
  if dif.mean()>21 and dif[:55].mean()>13 and j-starts[-1]>2:starts.append(j)
 det=cv2.FaceDetectorYN.create(str(next(Path('entregas').glob('Chora_Ricardo_Piloto*/projeto/assets/*yunet*.onnx'))),'',(320,180),.55)
 shots=[]
 for lo,hi in zip(starts,starts[1:]+[len(fs)]):
  frame=fs[(lo+hi)//2];faces=det.detect(frame)[1]
  centers=[] if faces is None else sorted((round(v[0]+v[2]/2),round(v[2])) for v in faces)
  shots.append([round(lo/fps,3),round(hi/fps,3),centers])
 save(w/'shots_qa.json',shots)
 print(n,shots,flush=True)


 if shots:
  from bisect import bisect_left
  old=read(w/f'cameras_{n:02}.json')
  cap=cv2.VideoCapture(c['fonte']);W=cap.get(3);cap.release();cw=c['crop'][2]
  exact=[]
  for lo,hi,faces in shots:
   mid=a+(lo+hi)/2
   previous=next((t['x'] for t in old if t['inicio']<=mid<=t['fim']),old[0]['x'])
   if faces:
    chosen=min(faces,key=lambda v:abs(v[0]*W/320-(previous+cw/2))) if len(faces)>1 else faces[0]
    x=int(max(0,min(W-cw,chosen[0]*W/320-cw/2))//2*2)
   else:x=previous
   exact.append((round(lo*fps),x))
  expr=str(exact[-1][1])
  for j in range(len(exact)-2,-1,-1):expr=f'if(lt(n,{exact[j+1][0]}),{exact[j][1]},{expr})'
  (p.parent/f'{n:02}/projeto/camera_x_expr.txt').write_text(expr,encoding='utf8')
