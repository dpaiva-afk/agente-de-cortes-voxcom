from pathlib import Path
import cv2,numpy as np
SOURCE=Path.home()/'Videos/Brutos/Nexus/Marcelo Bissuh.mp4'
cap=cv2.VideoCapture(str(SOURCE))
def at(t):
 cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,fr=cap.read()
 if not ok:raise ValueError(t)
 return fr
def signature(fr):return cv2.resize(fr,(96,54))[:13].astype('float32')
refs=[(name,signature(at(t))) for name,ts in [('guest',[152,563,1796]),('hosts',[2344,4399]),('wide',[15,974,3714])] for t in ts]
def classify(fr):
 sig=signature(fr);return min(refs,key=lambda x:np.abs(sig-x[1]).mean())[0]
model=str(next(Path('entregas/Chora_Ricardo_Hosts_Piloto_2026-11-16').rglob('face_detection_yunet*.onnx')))
det=cv2.FaceDetectorYN.create(model,'',(960,540),0.65)
def faces(fr):
 _,fs=det.detect(cv2.resize(fr,(960,540)))
 return [] if fs is None else sorted([(float(2*(f[0]+f[2]/2)),float(2*f[1]),float(2*f[3])) for f in fs],key=lambda x:x[0])
def shot_crop(kind,person,t):
 defaults={'guest':720,'hosts':480 if person=='left' else 1450,'wide':345 if person=='guest' else 1200 if person=='left' else 1590}
 x=defaults[kind];fs=faces(at(t))
 if fs:x,y,h=min(fs,key=lambda f:abs(f[0]-x))
 else:y,h=(85,260) if kind!='wide' else (290,100)
 height=1080 if kind=='guest' else (930 if kind=='hosts' else 640)
 top=max(0,min(1080-height,int(y-height*.12)))
 width=int(height*9/16)//2*2
 return (width,height,int(max(0,min(1920-width,x-width/2)))//2*2,int(top)//2*2)
