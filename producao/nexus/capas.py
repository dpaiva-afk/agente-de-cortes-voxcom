"""Renderiza o layout Nexus existente com frames originais e fonte local."""
from pathlib import Path
import json
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R=P.parent;ROOT=Path.cwd();cs=json.loads((P/'plano.json').read_text(encoding='utf8'))
from camera import faces
for c in cs:
 d=R/c['pasta'];pr=d/'projeto';im=Image.open(pr/'frame_capa.png').convert('RGB')
 if (pr/'qa_tecnico.json').exists():continue
 fs=faces(cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR))
 cx,hy,_=min(fs,key=lambda f:abs(f[0]-720)) if fs else (720,65,250)
 face_h=min(fs,key=lambda f:abs(f[0]-720))[2] if fs else 240
 w=max(380,min(900,int(face_h*3.1)))
 top=max(0,int(hy-w*.15));x=int(max(0,min(im.width-w,cx-w*.49)));scale=1080/w
 photo=im.crop((x,top,x+w,im.height)).resize((1080,round((im.height-top)*scale)),Image.Resampling.LANCZOS)
 hy-=top
 arr=np.asarray(photo).copy();hsv=cv2.cvtColor(arr,cv2.COLOR_RGB2HSV);mask=(hsv[:,:,0]>37)&(hsv[:,:,0]<87)&(hsv[:,:,1]>24);hsv[:,:,0][mask]=np.minimum(91,hsv[:,:,0][mask].astype(int)+18).astype(np.uint8);arr=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)
 # Extend only the studio background ABOVE the hair. All facial/body pixels
 # below the join use the same uniform scale, preserving real proportions.
 hair_scaled=hy*scale;shift=510-hair_scaled;join=490
 yy=np.arange(1920,dtype=np.float32);sy=np.where(yy<join,(yy/join)**2*max(1,join-shift),yy-shift)
 mx=np.broadcast_to(np.arange(1080,dtype=np.float32),(1920,1080)).copy();my=np.broadcast_to(sy[:,None],(1920,1080)).copy();bg=cv2.remap(arr,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
 alpha=np.clip((np.arange(1920)-1040)/650,0,1)[:,None,None];out=Image.fromarray(np.uint8(bg*(1-alpha)+np.array([3,14,16])*alpha));draw=ImageDraw.Draw(out)
 size=96
 while True:
  font=ImageFont.truetype(str(ROOT/'Nexus_assets/Surgena-Bold.otf'),size)
  if max(draw.textbbox((0,0),line,font=font)[2] for line in c['headline'])<980:break
  size-=1
 y=1245;boxes=[]
 for j,line in enumerate(c['headline']):
  b=draw.textbbox((0,0),line,font=font);pos=((1080-b[2]+b[0])/2,y-b[1]);draw.text(pos,line,font=font,fill='white' if j==0 else '#00DFC6');boxes.append(draw.textbbox(pos,line,font=font));y+=size+12
 out.save(d/'capa_reels.png')
 (pr/'capa_receita.json').write_text(json.dumps(dict(metodo='layout_nativo_Nexus_com_frame_original',frame_s=c['frame'],frame='frame_capa.png',crop_x=x,crop_width=w,escala_uniforme=scale,extensao_apenas_fundo_acima_cabelo=True,cabelo_alvo_y=510,fonte='Nexus_assets/Surgena-Bold.otf',font_size=size,headline=c['headline'],text_boxes=boxes),ensure_ascii=False,indent=2),encoding='utf8')
 print(c['id'],max(b[3] for b in boxes))
sheet=Image.new('RGB',(1080,4*400),'#07191b');dr=ImageDraw.Draw(sheet)
for i,c in enumerate(cs):
 pic=Image.open(R/c['pasta']/'capa_reels.png').crop((0,240,1080,1680)).resize((270,360));x=i%4*270;y=i//4*400;sheet.paste(pic,(x,y));dr.text((x+5,y+367),str(c['id']),fill='white')
sheet.save(P/'grade_capas.jpg',quality=95)
