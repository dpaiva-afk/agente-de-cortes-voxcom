import json,sys,subprocess,html,hashlib
from pathlib import Path
import av,cv2,numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;R=P.parent;ROOT=Path.cwd()
PLAN=json.loads((P/'plano.json').read_text(encoding='utf8'))
NOTICE='QA audiovisual pendente — prévia não aprovada. Gemini não recebeu percepção acústica; cobertura de revisão audiovisual integral: 0.'
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def technical(c):
 d=R/c['pasta'];pr=d/'projeto';v=d/'corte_editado.mp4'
 with av.open(str(v)) as f:
  s=f.streams.video[0];a=f.streams.audio[0]
  first=next(f.decode(s)); assert first.width==1080 and first.height==1920
  meta=dict(video_codec=s.codec_context.name,width=s.width,height=s.height,fps=str(s.average_rate),pixel_format=first.format.name,audio_codec=a.codec_context.name,duracao_video_s=float(s.duration*s.time_base),duracao_audio_s=float(a.duration*a.time_base),frames=s.frames)
 assert meta['video_codec']=='h264' and (meta['width'],meta['height'])==(1080,1920) and meta['fps'] in ('60','60/1')
 assert abs(meta['duracao_video_s']-sum(q['fim']-q['inicio'] for q in c['intervalos']))<.06
 assert abs(meta['duracao_video_s']-meta['duracao_audio_s'])<.1
 cap=cv2.VideoCapture(str(v));frameimgs=[]
 for t in [0,1/60,3,meta['duracao_video_s']/2,meta['duracao_video_s']-2]:
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,im=cap.read();assert ok
  frameimgs.append(im)
 cover=np.asarray(Image.open(d/'capa_reels.png').convert('RGB'))
 mae=float(np.abs(cv2.cvtColor(frameimgs[0],cv2.COLOR_BGR2RGB).astype(float)-cover.astype(float)).mean())
 second=float(np.abs(cv2.cvtColor(frameimgs[1],cv2.COLOR_BGR2RGB).astype(float)-cover.astype(float)).mean())
 meta.update(capa_primeiro_frame_mae=mae,segundo_frame_mae_contra_capa=second,verificacao_tecnica='estrutura, duração, codecs, capa no primeiro quadro e retorno no segundo',qa_audiovisual='pendente',aprovacao=False)
 assert mae<12 and second>15
 sheet=Image.new('RGB',(1200,465),'#061719');dr=ImageDraw.Draw(sheet)
 for i,im in enumerate(frameimgs):
  pic=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB));pic.thumbnail((240,427));sheet.paste(pic,(i*240,0));dr.text((i*240+5,435),['Capa / quadro 1','Vídeo / quadro 2','3 segundos','Meio','Final -2s'][i],fill='white')
 sheet.save(pr/'conferencia_tecnica.jpg');cap.release();write(pr/'qa_tecnico.json',meta)
 return meta

