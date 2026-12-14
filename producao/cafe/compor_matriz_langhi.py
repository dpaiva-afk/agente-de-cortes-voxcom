from pathlib import Path
import json, unicodedata,urllib.request
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
p=Path(__file__).resolve().parent
r=Path('Formatos_1_a_5/referencias')
def load(f):return Image.open(f).convert('RGB').resize((1080,1920),Image.Resampling.LANCZOS)
ref=load(next(r.glob('*2026-11-30*')));brava=load(next(r.glob('*brava*')))
glyph={}
def row(img,box,letters,blue=False):
 a=np.asarray(img.crop(box)).astype(float)
 v=(a[:,:,2]-a[:,:,0]) if blue else a.min(2)
 mask=np.uint8(np.clip((v-38)/192,0,1)*255)
 runs=np.flatnonzero(np.diff(np.r_[False,(mask>140).any(axis=0),False])).reshape(-1,2)
 assert len(runs)==len(letters),(runs,letters)
 for c,(l,h) in zip(letters,runs):
  m=Image.fromarray(mask[:,l:h]);m=m.crop(m.getbbox());glyph.setdefault(c,m)
row(ref,(553,317,1033,451),'SOTEMMEDO')
row(ref,(553,461,1032,623),'QUEMTEM')
row(ref,(559,643,1044,849),'DIVIDA',True)
row(brava,(569,419,1006,554),'JOGADOR')
row(brava,(577,566,1011,715),'PIORQUE')
row(brava,(614,718,795,957),'CL',True)
q=np.array(brava.crop((920,717,1032,957))).astype(float);glyph['?']=Image.fromarray(np.uint8(np.clip((q[:,:,2]-q[:,:,0]-35)/195,0,1)*255));glyph['?']=glyph['?'].crop(glyph['?'].getbbox())
font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',240)
def line(s):
 out=Image.new('L',(2200,255));x=0
 for c in s:
  if c==' ':x+=21;continue
  d=unicodedata.normalize('NFD',c);base=d[0];g=glyph.get(base)
  if g is None:
   a,b,e,f=font.getbbox(base);g=Image.new('L',(e-a,f-b));ImageDraw.Draw(g).text((-a,-b),base,font=font,fill=255)
   w=round(160*g.width/g.height*.67) if base!='.' else 17
  else:
   w=round(160*g.width/g.height*(.81 if base in 'AIVGPJRCL?' else 1))
  gh=17 if base=='.' else 160
  patch=g.resize((max(2,w),gh),Image.Resampling.LANCZOS);out.paste(patch,(x,200-gh))
  dr=ImageDraw.Draw(out)
  if '\u0301' in d:dr.polygon([(x+w*.38,35),(x+w*.55,15),(x+w*.91,15),(x+w*.67,35)],fill=255)
  if '\u0302' in d:dr.line([(x+2,34),(x+w*.5,15),(x+w-2,34)],fill=255,width=8)
  if '\u0303' in d:dr.line([(x+4,31),(x+w*.32,22),(x+w*.66,31),(x+w-3,21)],fill=255,width=7)
  if '\u0327' in d:dr.line([(x+w*.57,197),(x+w*.48,211),(x+w*.67,215),(x+w*.38,225)],fill=255,width=8)
  x+=w+6
 return out.crop((0,0,x,235))
rgb=np.array(ref).astype(float);zone=rgb[854:911,561:1049];mask=Image.fromarray(np.uint8(np.clip((zone[:,:,2]-zone[:,:,0]-55)/175,0,1)*255));blue=tuple(np.median(rgb[660:810,565:1038][(rgb[660:810,565:1038,2]>200)&(rgb[660:810,565:1038,0]<20)],axis=0).astype(int))
det=cv2.FaceDetectorYN.create(str(next(Path('entregas').glob('Chora_Ricardo_Piloto*/projeto/assets/*yunet*.onnx'))),'',(640,360),.65)
bg=np.asarray(load(p/'fundo_langhi.png')).astype(float);yy,xx=np.indices((1920,1080),dtype='float32')
sheet=Image.new('RGB',(6*288,2*554),(23,24,26));label=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24)
def tile(im,col,row,lab):
 x=col*288;y=row*554;sheet.paste(im.resize((288,512),Image.Resampling.LANCZOS),(x,y+38));ImageDraw.Draw(sheet).text((x+10,y+4),lab,font=label,fill='white')
for i in (0,1):tile(ref,0,i,'MATRIZ')
for n,title in enumerate(json.loads((p/'headlines.json').read_text())[:10],1):
 j=[2,4,3,0,4,3,4,1,2,3][n-1];f=cv2.imread(str(p/f'render_{n:02}/op_{j}.jpg'));H,W=f.shape[:2];v=max(det.detect(cv2.resize(f,(640,360)))[1],key=lambda z:z[2]*z[3]);x,y,w,h=v[:4]*[W/640,H/360,W/640,H/360]
 k=max(325/w,(1920-666)/(H-y));sx=(xx-270)/k+x+w/2;sy=(yy-666)/k+y
 a=cv2.remap(f[:,:,::-1],sx.astype('f'),sy.astype('f'),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype(float)
 alpha=np.clip(sy/95,0,1);alpha=alpha*alpha*(3-2*alpha)
 # Subdue studio highlights behind type; retain the source microphone below it.
 shading=1-.68*np.clip((xx-450)/140,0,1)*np.clip((1050-yy)/140,0,1)
 im=Image.fromarray(np.uint8(np.clip((a*alpha[:,:,None]+bg*(1-alpha[:,:,None]))*shading[:,:,None],0,255)))
 ls=title.split('|'); baselines=[447,609,846]
 for i,s in enumerate(ls):
  g=line(s); k2=min([.83,.90,1.26][i],486/g.width);dest=(round(g.width*k2),round(g.height*k2));im.paste(blue if i==2 else (250,249,247),(558,baselines[i]-round(200*k2)),g.resize(dest,Image.Resampling.LANCZOS))
 im.paste(blue,(561,855),mask.resize((min(488,dest[0]),56),Image.Resampling.LANCZOS))
 path=p.parent/f'{n:02}/capa_reels.png';tmp=path.with_suffix('.nova.png');im.save(tmp);tmp.replace(path);tile(im,(n-1)%5+1,(n-1)//5,f'{n:02}  LANGHI')
 assert urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f'http://127.0.0.1:9402/media/{n}/capa').read()==path.read_bytes()
sheet.save(p/'Langhi_com_matriz.jpg',quality=96)


