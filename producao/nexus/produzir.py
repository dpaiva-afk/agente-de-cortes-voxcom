"""Produção local autorizada; nenhuma revisão Gemini ou publicação é executada."""
import json,re,subprocess,sys,math,hashlib,difflib
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;R=P.parent;ROOT=Path.cwd();F=ROOT/'Ferramentas/ffmpeg.exe';SRC=Path.home()/'Videos/Brutos/Nexus/Marcelo Bissuh.mp4'
PLAN=json.loads((P/'plano.json').read_text(encoding='utf8'))
ROWS=json.loads((P/'palavras.json').read_text(encoding='utf8'))
LIMIT='Prévia para revisão humana. Conferência audiovisual integral pendente.'
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def run(args,log):
 with open(log,'w',encoding='utf8') as out:subprocess.run([str(F),'-nostdin','-hide_banner','-y',*map(str,args)],stdout=out,stderr=out,check=True)
def frame(t,path):
 if not path.exists():run(['-ss',t,'-i',SRC,'-frames:v','1',path],P/'frame.log')
 return Image.open(path).convert('RGB')
from camera import SOURCE,at,classify,shot_crop
SRC=SOURCE
def shots(a,b):
 raw=subprocess.check_output([str(F),'-v','error','-ss',str(a),'-t',str(b-a),'-i',str(SRC),'-vf','fps=8,scale=96:54','-f','rawvideo','-pix_fmt','bgr24','-'])
 ims=np.frombuffer(raw,dtype=np.uint8).reshape(-1,54,96,3)
 out=[];prev=None
 for i,im in enumerate(ims):
  k=classify(im)
  if k==prev:continue
  t=a+i/8
  if out:
   lo=max(a,t-.20);hi=min(b,t+.20)
   for j in range(6):
    mid=(lo+hi)/2
    if classify(at(mid))==prev:lo=mid
    else:hi=mid
   t=min(b,round(hi*60)/60);out[-1]['fim']=t
  out.append(dict(inicio=t if out else a,fim=b,camera=k));prev=k
 return [s for s in out if s['fim']-s['inicio']>.01]
def tm(s,ass=False):
 m=100 if ass else 1000;n=round(max(0,s)*m)
 return f'{n//(3600*m):01}' + f':{n//(60*m)%60:02}:{n//m%60:02}'+('.' if ass else ',')+f'{n%m:0{2 if ass else 3}}'
HEADER='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Nexus,Inter 18pt SemiBold,67,&H000FC7F4,&H000FC7F4,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
proper={'ia':'IA','ias':'IAs','brasil':'Brasil','gabriel':'Gabriel','afonso':'Afonso','thiago':'Thiago','google':'Google','ibm':'IBM','api':'API','apis':'APIs','gitlab':'GitLab','copilot':'Copilot','chatgpt':'ChatGPT','claude':'Claude','lovable':'Lovable','finops':'FinOps','cto':'CTO','cfo':'CFO','cio':'CIO','bacen':'Bacen','excel':'Excel','bi':'BI','ti':'TI'}
def caption(w):
 text=re.sub(r'(?<!\d)[.,]|[.,](?!\d)|[!;:"…]','',w)
 names={'Estados','Unidos','SpaceX','Anthropic','OpenAI','Apple','Microsoft','Banco','Brasil','Petrobras','Embraer','IA','Central','Legislativo','LLM','AI','Nomos','Sentinela','Bitcoin','Blu-ray','Teseu','GO','Go','DeepMind','Google','YouTube','Manaus','Ingresse','São','Paulo'}
 return ' '.join(t if t.rstrip('?') in names else t.lower() for t in text.split())
def subtitles(c,pr,d):
 words=[];offset=0
 refined=P/f"refino_{c['id']:02}.json"
 rows=json.loads(refined.read_text(encoding='utf8')) if refined.exists() else ROWS
 for part in c['intervalos']:
  for s in rows:
   for w in s['palavras']:
    if part['inicio'] <= (w['inicio']+w['fim'])/2 < part['fim']:
     q=dict(w);q['inicio']=max(0,w['inicio']-part['inicio']+offset);q['fim']=min(offset+part['fim']-part['inicio'],w['fim']-part['inicio']+offset)
     if words and (q['texto'].startswith('-') or q['texto'].strip()=='%'):
      words[-1]['texto']+=q['texto'].strip();words[-1]['fim']=q['fim']
     else:words.append(q)
  offset+=part['fim']-part['inicio']
 # Correções tipográficas/ASR documentais são propostas, sem inventar escuta.
 replacements={'Anomus':'Nomos','Anomis':'Nomos','NOMUS':'Nomos','Nomus':'Nomos','Anomos':'Nomos','modelos de A':'modelos de IA','uma 40':'umas 40','Tezeu':'Teseu','Teseo':'Teseu','cartão pensado':'cartão perfurado','blu ray':'Blu-ray','Ingress':'Ingresse','Ingrece':'Ingresse'}
 proper.update({'marcelo':'Marcelo','bitcoin':'Bitcoin','ethereum':'Ethereum','bissuh':'Bissuh','blockchain':'blockchain','pix':'Pix','binance':'Binance'})
 changes=[]
 for old,new in replacements.items():
  tokens=old.lower().split();i=0
  while i<=len(words)-len(tokens):
   if [re.sub(r'[,.?!]','',w['texto']).lower() for w in words[i:i+len(tokens)]]==tokens:
    group=words[i:i+len(tokens)];changes.append(dict(original=' '.join(w['texto'] for w in group),proposta=new,inicio=group[0]['inicio'],estado='conferencia_audio_pendente'))
    words[i:i+len(tokens)]=[dict(inicio=group[0]['inicio'],fim=group[-1]['fim'],texto=new)]
   i+=1
 if c['id']==9:
  for j in range(1,len(words)):
   if words[j-1]['texto'].lower()=='ponto' and words[j]['texto'].rstrip(',.?!') in ('A','B'):
    words[j]['texto']=words[j]['texto'].replace('A','§1').replace('B','§2')
 groups=[];g=[]
 for w in words:
  protected=bool(g and (g[-1]['texto'].lower().strip(',.?!'),w['texto'].lower().strip(',.?!')) in [('inteligência','artificial'),('são','paulo'),('base','44'),('apple','store'),('estados','unidos'),('banco','central'),('banco','do'),('do','brasil')])
  if g and not protected and (len(' '.join(x['texto'] for x in g+[w]))>26 or len(g)>=5 or w['inicio']-g[-1]['fim']>.45):groups.append(g);g=[]
  g.append(w)
 if g:groups.append(g)
 ass=[HEADER];srt=[]
 for i,g in enumerate(groups):
  a=g[0]['inicio'];b=min(offset,g[-1]['fim']+.07,groups[i+1][0]['inicio'] if i+1<len(groups) else offset)
  if b<=a:continue
  t=caption(' '.join(w['texto'] for w in g)).replace('§1','A').replace('§2','B');t=re.sub(r'(\d)\s+%',r'\1%',t)
  ass.append(f'Dialogue: 0,{tm(a,True)},{tm(b,True)},Nexus,,0,0,0,,{{\\an5\\pos(543,964)\\1c&H000000&\\bord0\\shad0\\blur3}}{t}\n')
  ass.append(f'Dialogue: 1,{tm(a,True)},{tm(b,True)},Nexus,,0,0,0,,{{\\an5\\pos(540,960)\\bord0\\shad0}}{t}\n')
  srt.append(f'{len(srt)+1}\n{tm(a)} --> {tm(b)}\n{t}\n')
 (pr/'legendas.ass').write_text(''.join(ass),encoding='utf-8-sig');(d/'legendas.srt').write_text('\n'.join(srt),encoding='utf8')
 for w in words:w['texto']=w['texto'].replace('§1','A').replace('§2','B')
 txt=re.sub(r'\s+([,.?!;:])',r'\1',' '.join(w['texto'] for w in words))
 (d/'transcricao.txt').write_text(txt+'\n',encoding='utf8');save(pr/'correcoes_asr_propostas.json',changes);save(pr/'palavras_edicao.json',words)
 return offset
def gain(track):
 f=P/'musicas_loudness.json';cache=json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
 if track.name not in cache:
  r=subprocess.run([str(F),'-hide_banner','-i',str(track),'-af','loudnorm=I=-32:TP=-8:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='replace',check=True)
  cache[track.name]=json.JSONDecoder().raw_decode(r.stderr[r.stderr.rfind('{'):])[0];save(f,cache)
 return -32-float(cache[track.name]['input_i'])
def prepare(c):
 d=R/c['pasta'];pr=d/'projeto';pr.mkdir(parents=True,exist_ok=True)
 frame(c['frame'],pr/'frame_capa.png');dur=subtitles(c,pr,d)
 (d/'legenda_post.txt').write_text(c['caption']+'\n',encoding='utf8')
 (d/'revisao.txt').write_text(LIMIT+'\nParticipação principal dos hosts: '+str(c['hosts'])+'\nTrilha em ganho fixo; sem ducking.\n',encoding='utf8')
 return d,pr,dur
def make(c):
 if sum(q['fim']-q['inicio'] for q in c['intervalos'])>80.000001:raise ValueError('Nexus Talk: limite de 80 segundos por corte.')
 d,pr,dur=prepare(c)
 if not (d/'capa_reels.png').exists():raise ValueError('Capa obrigatória ausente '+str(d))
 track=ROOT/'Musicas/Músicas de fundo'/c['musica'];gdb=gain(track)
 a=c['inicio'];b=c['fim'];parts=c['intervalos']
 if len(parts)==1:run(['-ss',a,'-t',dur,'-i',SRC,'-vn','-af','loudnorm=I=-16:TP=-3:LRA=9','-ar','48000','-ac','2','-c:a','pcm_s16le',pr/'voz.wav'],pr/'voz.log')
 else:
  f='[0:a]asplit='+str(len(parts))+''.join(f'[a{i}]' for i in range(len(parts)))+';'
  for i,q in enumerate(parts):f+=f"[a{i}]atrim=start={q['inicio']-a}:end={q['fim']-a},asetpts=PTS-STARTPTS[q{i}];"
  f+=''.join(f'[q{i}]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-3:LRA=9[voice]'
  run(['-ss',a,'-t',b-a,'-i',SRC,'-filter_complex',f,'-map','[voice]','-ar','48000','-ac','2','-c:a','pcm_s16le',pr/'voz.wav'],pr/'voz.log')
 allshots=[]
 for q in parts:allshots.extend(shots(q['inicio'],q['fim']))
 # The source begins this edit on a short guest reaction before the wide shot.
 # Preserve that source image and its exact transition instead of cropping empty set.
 if False:
  first=allshots[0]
  allshots=[{**first,'fim':2760.216666666667,'camera':'guest'},
            {**first,'inicio':2760.216666666667},*allshots[1:]]
 ss=[]
 for s in allshots:
  boundaries={s['inicio'],s['fim']}
  for f in c['falantes']:
   for t in [f['inicio'],f['fim']]:
    if s['inicio']<t<s['fim']:boundaries.add(t)
  bd=sorted(boundaries)
  for x,y in zip(bd,bd[1:]):
   person='guest'
   for f in c['falantes']:
    if f['inicio']<=(x+y)/2<f['fim']:person=f['pessoa']
   z={**s,'inicio':x,'fim':y,'falante_planejado':person}
   crop=shot_crop(s['camera'],person,(x+y)/2)
   z['crop']=crop
   if s['camera']=='hosts' and person=='guest':z['limitacao']='Bruto mostra hosts durante fala planejada do convidado; conferir atribuição audiovisual.'
   ss.append(z)
 save(pr/'cameras.json',ss)
 fg=[]
 if len(ss)>1:fg.append('[0:v]split='+str(len(ss))+''.join(f'[s{i}]' for i in range(len(ss))))
 for i,s in enumerate(ss):
  w,h,x,y=s['crop'];label=f'[s{i}]' if len(ss)>1 else '[0:v]'
  fg.append(f"{label}trim=start={s['inicio']-a:.7f}:end={s['fim']-a:.7f},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1[v{i}]")
 fg.append(''.join(f'[v{i}]' for i in range(len(ss)))+f'concat=n={len(ss)}:v=1:a=0[base]' if len(ss)>1 else '[v0]null[base]')
 ass=(pr/'legendas.ass').relative_to(ROOT).as_posix()
 fg.extend([f"[base]fps=60,ass='{ass}':fontsdir='Nexus_assets'[sub]",'[sub][3:v]overlay=0:0:eof_action=repeat[brand]',"[brand][4:v]overlay=0:0:enable='eq(n,0)':eof_action=repeat,format=yuv420p[v]",f'[2:a]atrim=duration={dur},asetpts=PTS-STARTPTS,volume={gdb:.4f}dB,afade=t=in:d=0.35,afade=t=out:st={dur-.5}:d=0.5[music]',f'[1:a]atrim=duration={dur},asetpts=PTS-STARTPTS[voice]','[voice][music]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.97:level=0[a]'])
 (pr/'filtros.ffscript').write_text(';'.join(fg),encoding='utf8')
 edl={**c,'fonte':str(SRC),'formato':8,'duracao_final_seg':dur,'musica':{'arquivo':track.relative_to(ROOT).as_posix(),'ganho_db':gdb},'segmentos':[{'entrada_segundos':p['inicio'],'saida_segundos':p['fim']} for p in parts],'mixagem':{'voz_alvo_lufs':-16,'musica_alvo_lufs':-32,'ducking':False,'fades_somente_extremidades':True},'capa_primeiro_quadro':True,'qa':'pendente','limitacao_revisao':LIMIT}
 save(pr/'edl.json',edl)
 print('RENDER',c['id'],c['tema'],round(dur,2),'s',len(ss),'planos',flush=True)
 run(['-ss',a,'-t',b-a,'-i',SRC,'-i',pr/'voz.wav','-stream_loop','-1','-i',track,'-i',ROOT/'entregas/Nexus_bruto_4_cortes_2026-11-09/projeto/logo_nexus_overlay.png','-i',d/'capa_reels.png','-filter_complex_threads','3','-filter_complex_script',pr/'filtros.ffscript','-map','[v]','-map','[a]','-t',dur,'-r','60','-c:v','libx264','-preset','veryfast','-crf','20','-threads','6','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',d/'corte_editado.mp4'],pr/'render.log')
 print('RENDER CONCLUÍDO',c['id'],flush=True)
if __name__=='__main__':
 for c in PLAN:
  if len(sys.argv)>1 and sys.argv[1].isdigit() and c['id']!=int(sys.argv[1]):continue
  if '--assets' in sys.argv:prepare(c)
  else:make(c)


