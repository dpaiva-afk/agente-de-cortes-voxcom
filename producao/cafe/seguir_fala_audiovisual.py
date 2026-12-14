import os,sys,json,subprocess as sp
from pathlib import Path
import numpy as np,cv2,torch
from scipy.ndimage import uniform_filter1d,median_filter
d=Path(os.environ['TEMP'])/'ferri-light-asd';sys.path.insert(0,str(d))
from model.Model import ASD_Model
from loss import lossAV
from python_speech_features import mfcc
p=Path(__file__).resolve().parent;ff=str(Path('Ferramentas/ffmpeg.exe').resolve());torch.set_num_threads(4);cv2.setNumThreads(1)
state=torch.load(d/'weight/pretrain_AVA_CVPR.model',map_location='cpu');net=ASD_Model().eval();head=lossAV().eval()
for m,k in [(net,'model.'),(head,'lossAV.')]:m.load_state_dict({s[len(k):]:v for s,v in state.items() if s.startswith(k)})
det=cv2.FaceDetectorYN.create(str(next(Path('entregas').glob('Chora_Ricardo_Piloto*/projeto/assets/*yunet*.onnx'))),'',(960,540),.59)
def detect(im):
 f=det.detect(cv2.cvtColor(im,cv2.COLOR_GRAY2BGR))[1]
 return [] if f is None else sorted([(x+w/2,y+h/2,max(h,w)) for x,y,w,h,*_ in f if h>19 and y+h/2<350],key=lambda v:v[0])
def weights(a,b):
 a=a.astype('float32');b=b.astype('float32')
 with torch.inference_mode():
  v=net.forward_visual_frontend(torch.from_numpy(b)[None]);au=net.forward_audio_frontend(torch.from_numpy(a)[None]);return head(net.forward_audio_visual_backend(au,v))
def run(n):
 w=p/f'render_{n}';q=p.parent/str(n)/'projeto';c=json.loads((w/'plano_edicao.json').read_text('utf8'))[0];start,end=c['segmentos'][0];dur=end-start;src=c['fonte']
 bounds=[s[0] for s in json.loads((w/'shots_qa.json').read_text()) if s[0]<dur-.1] if n!=30 else [0,2.25]
 aud=np.frombuffer(sp.check_output([ff,'-v','error','-i',str(q/'voz.wav'),'-ar','16000','-ac','1','-f','s16le','-']),'<i2');af=mfcc(aud,16000);af=np.pad(af,((0,32),(0,0)),mode='edge')
 decisions=[];audit=[]
 for lo,hi in zip(bounds,bounds[1:]+[dur]):
  proc=sp.Popen([ff,'-v','error','-ss',str(start+lo),'-i',src,'-t',str(hi-lo),'-an','-vf','fps=25,scale=960:540','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
  tracks=[];loc=[];crops=[];i=0
  while True:
   buf=proc.stdout.read(518400)
   if len(buf)!=518400:break
   im=np.frombuffer(buf,np.uint8).reshape(540,960)
   if i==0 or i%4==0:
    fresh=detect(im)
    if not tracks and fresh:
     tracks=list(fresh);loc=[[] for _ in tracks];crops=[[] for _ in tracks]
    elif tracks:
     for j,old in enumerate(tracks):
      near=min(fresh,key=lambda z:abs(z[0]-old[0])+abs(z[1]-old[1]),default=old)
      if abs(near[0]-old[0])<max(32,old[2]*.9):tracks[j]=near
   for j,(x,y,h) in enumerate(tracks):
    # Central half of a 1.8-face-width crop; include lips and chin.
    size=max(16,int(h*.9));face=cv2.getRectSubPix(im,(size,size),(float(x),float(y+h*.20)));crops[j].append(cv2.resize(face,(112,112)));loc[j].append(float(x))
   i+=1
  proc.wait()
  if not crops:raise RuntimeError((n,lo,'no face'))
  L=len(crops[0]);scores=[]
  for seq in crops:
   seq=np.array(seq);sc=[]
   for k in range(0,L,100):
    l=max(0,k-15);r=min(L,k+115);ix=round(lo*100)+4*l
    sc.extend(weights(af[ix:ix+4*(r-l)],seq[l:r])[k-l:min(k+100,L)-l])
   scores.append(uniform_filter1d(sc,7))
  arr=np.array(scores);win=arr.argmax(0);win=median_filter(win,size=7,mode='nearest')
  if n==22 and lo<8.8:
   for j in range(L):
    if lo+j/25<8.8:win[j]=min(range(len(loc)),key=lambda k:abs(loc[k][j]-(.30 if lo>1 else .10)*960))
  # Stable center per turn, switching on speech rather than camera midpoint.
  edges=np.r_[0,np.where(np.diff(win)!=0)[0]+1,L]
  for l,r in zip(edges,edges[1:]):
   j=win[l];x=int(np.median(loc[j][l:r])*2);t=lo+l/25;decisions.append((t,max(0,min(1312,(x-304)//2*2))));audit.append([round(t,2),round(lo+r/25,2),round(x/1920,2),round(float(np.mean(arr[j,l:r])),2)])
 if not decisions:raise ValueError(n)
 def expr(seq):
  if len(seq)==1:return str(seq[0][1])
  k=len(seq)//2;return f'if(lt(n,{round(seq[k][0]*c["fps"])}),{expr(seq[:k])},{expr(seq[k:])})'
 e=expr(decisions);(q/'camera_x_expr.txt').write_text(e);(q/'falantes_audiovisual.json').write_text(json.dumps(audit))
 orig=(q/'filtro_render.txt').read_text('utf8');idx=orig.index(',scale=');filt="[0:v]crop=608:1080:'"+e+"':0"+orig[idx:];vid=filt.split('[1:a]')[0].strip().rstrip(';').replace('[3:v]','[2:v]');target=q.parent/'corte_editado.mp4';out=q/'video_falante.mp4';cmd=[ff,'-v','error','-y','-ss',str(start),'-t',str(dur),'-i',src,'-i',str(target)]
 if '[2:v]' in vid:cmd+=['-i',str(q/'logo.png')]
 cmd+=['-filter_complex_threads','2','-filter_complex',vid,'-map','[v]','-map','1:a','-c:a','copy','-r','60','-c:v','h264_nvenc','-preset','p2','-cq','19','-t',str(dur),'-movflags','+faststart',str(out)]
 if sp.run(cmd,stderr=sp.PIPE).returncode:
  pos=cmd.index('h264_nvenc');cmd[pos:pos+5]=['libx264','-threads','4','-preset','superfast','-crf','18'];sp.run(cmd,check=True)
 out.replace(target);(q/'filtro_render.txt').write_text(filt,'utf8');print('EXPORTADO',n,len(audit),flush=True)
for n in list(map(int,sys.argv[1:])) or range(22,31):run(n)
