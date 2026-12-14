"""Planejamento editorial declarativo e render local de substituições do Café com Ferri."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys,unicodedata
import cv2,numpy as np
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parents[1]
FF=ROOT/'Ferramentas/ffmpeg.exe'
MATRIX=ROOT/'Formatos_1_a_5/referencias/capa_cafe_com_ferri_aprovada_2026-11-30.png'
RENDER=Path(__file__).with_name('render_cafe.py')
def read(path):
 return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');tmp.replace(path)
def norm(text):
 return ''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c))
def requested(text):
 if re.fullmatch(r'\s*(?:por favor[, ]+)?(?:faca|faz|fazer|crie|cria|quero|pegue)\s+(?:um\s+)?(?:outro|novo)\s+(?:corte|trecho)(?:\s+(?:pra mim|por favor))?[.! ]*',norm(text)):
  return True
 return bool(re.search(r'\b(troqu[eia]|trocar|troca|substitu[aie]|substituir|quero outro|pegue outro|mude o assunto)\b',norm(text)) and re.search(r'\b(corte|trecho|assunto)\b',norm(text)) and not re.search(r'\b(musica|trilha|legenda|capa|fonte|cor|logo)\b',norm(text)))
def model(prompt,work,label,images=()):
 output=work/(label+'.txt')
 command=[shutil.which('codex') or 'codex','exec','--skip-git-repo-check','--sandbox','read-only','--cd',str(work),'-o',str(output)]
 for image in images:command+=['-i',str(image)]
 with (work/(label+'.log')).open('wb') as log:
  subprocess.run(command+['-'],input=prompt.encode('utf8'),stdout=log,stderr=subprocess.STDOUT,timeout=1200,check=True)
 return output.read_text(encoding='utf-8-sig').strip()
def transcribe(src,a,b):
 from faster_whisper import WhisperModel
 raw=subprocess.check_output([str(FF),'-v','error','-ss',str(a),'-i',str(src),'-t',str(b-a),'-vn','-ac','1','-ar','16000','-f','f32le','pipe:1'])
 engine=WhisperModel(str(ROOT/'Modelos/whisper-turbo'),device='cpu',compute_type='int8',cpu_threads=8)
 seg,_=engine.transcribe(np.frombuffer(raw,dtype=np.float32),language='pt',word_timestamps=True)
 return [dict(inicio=w.start+a,fim=w.end+a,texto=w.word.strip()) for s in seg for w in s.words]
def camera(src,a,b,P,n):
 R=ROOT
 cap=cv2.VideoCapture(str(src));W=int(cap.get(3));H=int(cap.get(4));fps=cap.get(5);cw=round(H*9/16/2)*2
 raw=subprocess.check_output([str(FF),'-v','error','-ss',str(a),'-i',str(src),'-t',str(b-a),'-an','-vf','fps=2,scale=320:180','-pix_fmt','bgr24','-f','rawvideo','pipe:1']);fs=np.frombuffer(raw,np.uint8).reshape(-1,180,320,3)
 det=cv2.FaceDetectorYN.create(str(next((R/'entregas').glob('Chora_Ricardo_Piloto*/projeto/assets/*yunet*.onnx'))),'',(320,180),.63)
 starts=[0]
 for i in range(1,len(fs)):
  d=np.abs(fs[i].astype('float32')-fs[i-1]); 
  if d.mean()>24 and d[:70].mean()>15:starts.append(i)
 shots=[];cover=None;best=-1
 for lo,hi in zip(starts,starts[1:]+[len(fs)]):
  k=(lo+hi-1)//2; faces=det.detect(fs[k])[1];cx=.40*320
  if faces is not None:
   left=sorted(faces,key=lambda v:v[0]); face=left[0] if len(left)>=3 else max(faces,key=lambda v:v[2]*v[3]);cx=face[0]+face[2]/2
   score=(hi-lo)**.1*face[2] if len(faces)==1 and cx<180 else -1
   if score>best:best=score;cover=(a+k/2,cx/320*W)
  x=int(max(0,min(W-cw,cx/320*W-cw/2))//2*2);shots.append(dict(inicio=a+lo/2,fim=a+hi/2 if hi<len(fs) else b,x=x))
 if cover is None:cover=(a+(b-a)/2,W*.39)

 cap.set(cv2.CAP_PROP_POS_MSEC,1000*cover[0]);ok,frame=cap.read();cap.release()
 if not ok:raise ValueError('Não foi possível extrair o frame de capa.')
 framepath=P/'frame.jpg';cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,98])[1].tofile(str(framepath))
 save(P/f'cameras_{n:02}.json',shots)
 return [shots[0]['x'],0,cw,H],fps,framepath
def run(panel,key,job,work):
 card=panel.cards[key];folder=panel.folder(key)
 edl=read(folder/'projeto/edl.json');src=Path(edl['fonte']).resolve();n=int(key)
 if edl['formato'] not in (2,4,5):return None
 # Exclude source intervals of current and earlier versions, including other batches.
 used=[]
 for f in (ROOT/'entregas').rglob('edl.json'):
  try:
   item=read(f)
   if Path(item['fonte']).resolve()==src:used.extend((s['entrada_segundos'],s['saida_segundos']) for s in item['segmentos'])
  except (ValueError,KeyError,TypeError):continue
 capture=cv2.VideoCapture(str(src));duration=capture.get(7)/capture.get(5);capture.release()
 # Select from separate parts of the episode. The exact spoken boundaries are chosen below.
 windows=[a for a in range(15,int(duration)-80,85) if all(a+80<=start or a>=end for start,end in used)]
 if not windows:raise ValueError('Os intervalos disponíveis deste bruto já estão em uso.')
 import random
 rng=random.Random(job['token']);rng.shuffle(windows)
 cache=panel.batch/'projeto'/'janelas_revisao'/hashlib.sha256(f'{src}:{src.stat().st_mtime_ns}'.encode()).hexdigest()[:16]
 passages=[]
 for a in windows[:3]:
  cached=cache/f'{a}.json'
  if not cached.exists():save(cached,transcribe(src,a,a+80))
  passages.append(read(cached))
 passages=[w for w in passages if len(w)>35]
 if not passages:raise ValueError('Não foi localizada fala suficiente nas janelas deste bruto.')
 lines=['JANELA '+str(i)+' '+ ' '.join(f"{j}({v['inicio']-ws[0]['inicio']:.1f}s):{v['texto']}" for j,v in enumerate(ws)) for i,ws in enumerate(passages)]
 prompt=('Você é editor do Café com Ferri. Sem usar ferramentas, escolha das janelas reais abaixo um trecho inédito do convidado, com abertura compreensível, desenvolvimento e conclusão completos. Evite política, contextos truncados e fala solta. Respeite o pedido editorial. Retorne só JSON com janela, primeira, ultima (índices inteiros inclusivos), titulo, headline (3 linhas em caixa alta separadas por |), legenda (gancho, parágrafo sobre a fala e CTA do @cafecomferri.cast). Pedido: '+job['instruction']+'\nTemas do lote a evitar: '+', '.join(v['titulo_de_trabalho'] for v in panel.cards.values())+'\n'+'\n'.join(lines))
 prompt+='\nConvidado deste episódio: '+str(card.get('convidado',''))+'. Escolha 25 a 70 segundos, com exemplo ou explicação completa. O número antes do parêntese é o índice da palavra e o valor em segundos é o tempo. Inclua o nome correto na legenda.'
 for attempt in range(3):
  result=model(prompt,work,f'selecao_{attempt}').strip().removeprefix('```json').removesuffix('```').strip()
  try:
   sel=json.loads(result);i,a,b=(sel[k] for k in ('janela','primeira','ultima'))
   if not(0<=i<len(passages) and 0<=a<b<len(passages[i])):raise ValueError('índices fora da janela')
   words=passages[i][a:b+1];start=max(0,words[0]['inicio']-.05);end=words[-1]['fim']+.10
   if end-start<18:raise ValueError(f'trecho muito curto ({end-start:.1f}s)')
   if not all(isinstance(sel[k],str) and sel[k].strip() for k in ('titulo','headline','legenda')):raise ValueError('texto incompleto')
   break
  except (ValueError,KeyError,TypeError,IndexError) as exc:
   prompt+='\nRefaça a seleção: '+str(exc)
 else:raise ValueError('Não foi possível validar a seleção editorial após três tentativas.')
 rev=panel.batch/'revisoes'/job['token'];p=rev/'projeto';dest=rev/f'{n:02}';p.mkdir(parents=True)
 crop,fps,frame=camera(src,start,end,p,n)
 plan=dict(numero=n,fonte=str(src),convidado=card.get('convidado',''),tema=sel['titulo'],segmentos=[[start,end]],musica=edl['musica']['arquivo'],musica_inicio=12,formato=edl['formato'],crop=crop,fps=fps,pasta=dest.relative_to(ROOT).as_posix(),referencia='Bruto original',limites_estado='Aguardando revisão humana')
 save(p/'plano_edicao.json',[plan]);save(p/'contextos'/f'{n:02}'/'palavras.json',[dict(palavras=words)])

 subprocess.run([sys.executable,str(RENDER),str(p)],cwd=ROOT,check=True,timeout=3600)
 cover=model('Use a ferramenta nativa image_gen uma vez, sem shell. Faça capa 9:16 exatamente na composição, nitidez, cores e tipografia da primeira referência, com o convidado real da segunda foto. Use esta headline exata (| indica quebra de linha): '+sel['headline']+'. Duas linhas brancas, última azul e pincel. Retorne só o caminho absoluto do PNG gerado.',work,'capa',[MATRIX,frame])
 path=Path(cover.strip().strip("`"));root=Path.home()/'.codex/generated_images'
 if not path.resolve().is_relative_to(root.resolve()) or not path.is_file():raise ValueError('O gerador não devolveu a capa aprovada em arquivo.')
 with Image.open(path) as im:ImageOps.fit(im.convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS).save(dest/'capa_reels.png')
 subprocess.run([str(FF),'-v','error','-xerror','-i',str(dest/'corte_editado.mp4'),'-f','null','-'],check=True)
 new=dict(card,titulo_de_trabalho=sel['titulo'],pasta=dest.relative_to(panel.batch).as_posix(),duracao_final_seg=end-start,fonte=str(src),trechos_do_bruto=[[start,end]],historico_local=[],revisao='Substituição pronta para revisão humana.')
 return dict(card=new,caption=sel['legenda'])

