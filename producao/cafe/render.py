import math
from pathlib import Path
import json,subprocess,re,sys,datetime
from PIL import Image
import av
R=Path.cwd(); P=Path(sys.argv[1]).resolve(); FF=R/'Ferramentas/ffmpeg.exe'
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def run(cmd,log):
 with log.open('w',encoding='utf8') as f:subprocess.run(cmd,check=True,stderr=f)
def stamp(t,ass=False):
 u=100 if ass else 1000;n=round(t*u);h,n=divmod(n,3600*u);m,n=divmod(n,60*u);s,n=divmod(n,u)
 return f'{h}:{m:02}:{s:02}.{n:02}' if ass else f'{h:02}:{m:02}:{s:02},{n:03}'
def volume(f,d,start=0):
 p=subprocess.run([str(FF),'-hide_banner','-ss',str(start),'-i',str(f),'-t',str(d),'-vn','-af','volumedetect','-f','null','-'],capture_output=True)
 s=p.stderr.decode('utf8','replace');return {k:float(re.search(k+r'_volume: ([\-\d.]+) dB',s).group(1)) for k in ['mean','max']}
for c in json.loads((P/'plano_edicao.json').read_text(encoding='utf8')):

 f=R/c['pasta'];q=f/'projeto';q.mkdir(parents=True,exist_ok=True)
 data=json.loads((P/'contextos'/f"{c['numero']:02}"/'palavras.json').read_text(encoding='utf8'))
 segs=[];words=[];offset=0
 for a,b in c['segmentos']:
  segs.append(dict(entrada_segundos=a,saida_segundos=b,destino_inicio=offset))
  for s in data:
   for w in s['palavras']:
    if w['fim']>a and w['inicio']<b and w['fim']<=b+.03:words.append(dict(inicio=max(0,w['inicio']-a+offset),fim=w['fim']-a+offset,texto=w['texto'].strip()))
  offset+=b-a
 dur=offset
 # Every audio input is the original source. Social references are never inputs here.
 inp=[str(FF),'-v','error','-y'];filters=[]
 for i,(a,b) in enumerate(c['segmentos']):
  inp+=['-ss',str(a),'-t',str(b-a),'-i',str(R/c['fonte'])]
  filters.extend([f'[{i}:v]setpts=PTS-STARTPTS[v{i}]',f'[{i}:a]asetpts=PTS-STARTPTS[a{i}]'])
 filters.append(''.join(f'[v{i}][a{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=1[v][a]')
 start,end=c['segmentos'][0]
 direct=['-ss',str(start),'-t',str(end-start),'-i',str(c['fonte'])]
 if c.get('montagem_camera'):
  direct=['-i',str(q/c['montagem_camera'])]
 run([str(FF),'-v','error','-y',*direct,'-vn','-ac','2','-ar','48000','-c:a','pcm_s16le',str(q/'voz.wav')],q/'voz.log')
 save(q/'palavras_asr.json',words)
 if (q/'palavras_revisadas.json').exists():words=json.loads((q/'palavras_revisadas.json').read_text(encoding='utf8'))
 fixes={'deus':'Deus','jesus':'Jesus','cristo':'Cristo','brasil':'Brasil','maria':'Maria','instagram':'Instagram','whatsapp':'WhatsApp','tiktok':'TikTok','harvard':'Harvard','ferrari':'Ferrari','lamborghini':'Lamborghini','são':'São','paulo':'Paulo','andré':'André','mackenzie':'Mackenzie','chatgpt':'ChatGPT','google':'Google'}
 fixes.pop('são',None); fixes.update({'android':'Android','ios':'iOS','windows':'Windows','mac':'Mac','rousseau':'Rousseau','jean-jacques':'Jean-Jacques','piaget':'Piaget','catequésio':'catequese','bullying':'bullying','fênix':'fênix','cariani':'Cariani','pavarotti':'Pavarotti'})
 fixes.update({'antiprocratinação':'antiprocrastinação','relmo':'realm'})
 fixes.update({'natal':'Natal','hélio':'Hélio','fundação':'Fundação','getúlio':'Getúlio','vargas':'Vargas','felipe':'Felipe','ferri':'Ferri','lásaro':'Lásaro','lázaro':'Lásaro','silvio':'Silvio','santos':'Santos','belo':'Belo','horizonte':'Horizonte','barça':'Barsa','bing':'Bing'})
 fixes.update({'bom cfo':'bom CFO','cnpj':'CNPJ','cfo':'CFO','ceo':'CEO','xp':'XP'})
 fixes.update({'andréa':'Andréa','vermonha':'Vermont','vermont':'Vermont','chile':'Chile','calcutá':'Calcutá','bia':'Bia','teresa':'Teresa','adão':'Adão','madre':'Madre','cordilheira':'Cordilheira'})
 fixes.update({'marte':'Marte','terra':'Terra','méxico':'México','pemex':'Pemex','yucatán':'Yucatán','golfo':'Golfo'})
 fixes.update({'pix':'Pix','jojo':'Jojo','todinho':'Todynho','tiago':'Thiago','reginho':'Reginho','toninho':'Toninho','ouro':'Ouro'})
 fixes.update({'curry':'Curry','186m':'1,86 m'})
 fixes.update({'roberta':'Roberta','a roberta':'a Roberta','ninja':'Ninja','annales':'Annales','braudel':'Braudel','twitter':'Twitter','youtube':'YouTube','charles':'Charles','dickens':'Dickens','nabucodonosor':'Nabucodonosor','aristóteles':'Aristóteles','daniel':'Daniel','bíblia':'Bíblia','hiit':'HIIT','notebooklm':'NotebookLM','são paulo':'São Paulo'})
 fixes.update({'rosemary':'Rosemary','jorge':'Jorge','luis':'Luis','borges':'Borges','funes':'Funes','roman polanski':'Roman Polanski','elon musk':'Elon Musk'})
 if c['numero']==27:fixes.update({'manuel':'Immanuel','kant':'Kant','copos':'escopo'})
 if c['numero']==1:fixes['ia']='IA'
 if c['numero']==2:fixes['são']='São'
 if c.get('grafias'):fixes.update(c['grafias'])
 cleaned=[]
 for w in words:
  z=re.sub(r'(?<!\d),|,(?!\d)|[.;:!…“”"]','',w['texto']).strip().lower()
  if not z:continue
  text=fixes.get(z.rstrip('?'),z.rstrip('?'))+('?' if z.endswith('?') else '')
  item=dict(inicio=w['inicio'],fim=w['fim'],texto=text)
  if cleaned and (text.startswith('-') or cleaned[-1]['texto'].endswith('-') or text=='%'):
   cleaned[-1]['texto']+=text;cleaned[-1]['fim']=w['fim']
  else:cleaned.append(item)
 words=cleaned
 for j in range(1,len(words)-1):
  if words[j]['texto']=='IA' and words[j-1]['texto']=='eu' and words[j+1]['texto']=='gastar':words[j]['texto']='ia'
 groups=[];buf=[]
 for w in words:
  if buf and (len(buf)>=4 or len(' '.join(x['texto'] for x in buf)+' '+w['texto'])>29 or w['inicio']-buf[-1]['fim']>.18):groups.append(buf);buf=[]
  buf.append(w)
 if buf:groups.append(buf)
 ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Fala,Helvetica Compressed,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,30,30,0,1
Style: Assinatura,Helvetica,39,&H20DADADA,&H20DADADA,&H80000000,&H80000000,-1,0,0,0,100,100,0,0,1,1,1,5,20,20,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 ass+=f'Dialogue: 2,0:00:00.00,{stamp(dur,True)},Assinatura,,0,0,0,,{{\\pos(540,1032)}}@cafecomferri.cast\n';srt=[]
 for i,g in enumerate(groups):
  a=math.ceil(g[0]['inicio']*100)/100;b=math.floor(min(dur,g[-1]['fim'])*100)/100
  if i+1<len(groups):b=min(b,groups[i+1][0]['inicio'])
  if b<=a:continue
  txt=' '.join(w['texto'] for w in g)
  ass+=f'Dialogue: 0,{stamp(a,True)},{stamp(b,True)},Fala,,0,0,0,,{{\\pos(544,966)\\c&H000000&\\blur1.5}}{txt}\n'
  ass+=f'Dialogue: 1,{stamp(a,True)},{stamp(b,True)},Fala,,0,0,0,,{{\\pos(540,960)}}{txt}\n'
  srt.append(f'{len(srt)+1}\n{stamp(a)} --> {stamp(b)}\n{txt}\n')
 if c.get('cor_legenda_ass'):
  ass=ass.replace('Style: Fala,Helvetica Compressed,62,&H00FFFFFF,&H00FFFFFF,',f"Style: Fala,Helvetica Compressed,62,{c['cor_legenda_ass']},{c['cor_legenda_ass']},")
 (q/'legendas.ass').write_text(ass,encoding='utf-8-sig');(f/'legendas.srt').write_text('\n'.join(srt),encoding='utf8');(f/'transcricao.txt').write_text(' '.join(w['texto'] for w in words)+'\n',encoding='utf8')
 music_start=c.get('musica_inicio',0)
 vv=volume(q/'voz.wav',dur);mv=volume(R/c['musica'],dur,music_start);vg=min(-18-vv['mean'],-2-vv['max']);mg=vv['mean']+vg-c['gap_db']-mv['mean']
 save(q/'mixagem.json',dict(voz=vv,musica=mv,voz_ganho_db=vg,musica_ganho_db=mg,ducking=False,ganho_fixo=True,alvo_diferenca_media_db=c['gap_db'],revisao_escuta='pendente'))
 args=[str(FF),'-v','error','-y',*direct,'-i',str(q/'voz.wav'),'-stream_loop','-1','-ss',str(music_start),'-i',str(R/c['musica'])]
 x,y,cw,ch=c['crop'];af=(q/'legendas.ass').relative_to(R).as_posix()
 cameras=json.loads((P/f"cameras_{c['numero']:02}.json").read_text(encoding='utf8'))
 xexpr=str(x)
 for shot in reversed(cameras):
  sx=shot['x']
  a=shot['inicio']-c['segmentos'][0][0];b=shot['fim']-c['segmentos'][0][0]
  xexpr=f'if(between(t,{a:.5f},{b:.5f}),{sx},{xexpr})'
 frame_crop=q/'camera_x_expr.txt'
 if frame_crop.exists():xexpr=frame_crop.read_text(encoding='utf8').strip()
 filt=[f"[0:v]crop={cw}:{ch}:'{xexpr}':{y},scale=1080:1920:flags=lanczos,setsar=1,ass='{af}':fontsdir='Formatos_1_a_5/fontes'[sub]"]
 if c.get('foto_superior'):
  pic=c['foto_superior']
  filt[0]=(f"movie='{pic}',scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,setsar=1[top];"
           f"[0:v]crop=1216:1080:120:0,scale=1080:960,setsar=1[bot];[top][bot]vstack,ass='{af}':fontsdir='Formatos_1_a_5/fontes'[sub]")
 if c.get('patrocinador',c['formato']) in (4,5):
  fmt=c.get('patrocinador',c['formato']);logo=next((R/'Formatos_1_a_5/logos').glob(f'formato_{fmt}_*.png'));im=Image.open(logo).convert('RGBA');im=im.crop(im.getbbox());im.thumbnail({4:(494,150),5:(277,113)}[fmt],Image.Resampling.LANCZOS);im.save(q/'logo.png');args+=['-i',str(q/'logo.png')];px,py={4:(293,1523),5:(402,1541)}[fmt];filt.append(f'[sub][3:v]overlay={px}:{py}[v]')
 else:filt.append('[sub]null[v]')
 filt.extend([f'[1:a]atrim=duration={dur},asetpts=PTS-STARTPTS,volume={vg:.4f}dB[voice]',f'[2:a]atrim=duration={dur},asetpts=PTS-STARTPTS,volume={mg:.4f}dB,afade=t=in:d=0.25,afade=t=out:st={max(0,dur-.5)}:d=0.5[music]','[voice][music]amix=inputs=2:duration=first:normalize=0[a]'])
 insert_file=q/'inserto_capa.json'
 if insert_file.exists():
  ins=json.loads(insert_file.read_text(encoding='utf8'))
  still=f"movie='{ins['arquivo']}',scale=1080:1920,setsar=1[cartela];"
  overlay=f"setsar=1[cam];[cam][cartela]overlay=enable='gte(n,{ins['inicio_quadro']})*lt(n,{ins['fim_exclusivo']})',ass="
  filt[0]=still+filt[0].replace("setsar=1,ass=",overlay,1)
 script=q/'filtro_render.txt';script.write_text(';\n'.join(filt),encoding='utf8')
 args+=['-filter_complex_threads','2','-filter_complex_script',str(script),'-map','[v]','-map','[a]','-r','60','-t',str(dur),'-c:v','libx264','-preset','superfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(f/'corte_editado.mp4')]
 save(q/'edl.json',dict(fonte=c['fonte'],formato=c['formato'],segmentos=segs,musica=dict(arquivo=c['musica'],ganho_db=mg,ganho_fixo=True,ducking=False,fades_extremidades_segundos=[.25,.5]),voz_ganho_db=vg,enquadramento=dict(crop=c['crop'],estavel=True,movimento_artificial=False),referencia=c['referencia'],limites_estado=c['limites_estado']))
 save(q/'comando_render.json',args);print('RENDER',c['numero'],dur,flush=True);run(args[:-1]+[str(q/'render_novo.mp4')],q/'render.log');(q/'render_novo.mp4').replace(f/'corte_editado.mp4')
 with av.open(str(f/'corte_editado.mp4')) as cont:
  s=cont.streams.video[0];meta=dict(largura=s.width,altura=s.height,fps=str(s.average_rate),duracao=cont.duration/1e6,video=s.codec_context.name,audio=cont.streams.audio[0].codec_context.name)
 save(q/'validacao_tecnica.json',dict(metadados=meta,fonte_fps=c['fps'],revisao_audiovisual='parcial; escuta e cobertura visual integral pendentes'))
 print('EXPORTADO',c['numero'],flush=True)












