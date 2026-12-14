from pathlib import Path
import subprocess as sp,json,sys,re
from frases import sentences
from refinar import refinar
p=Path(__file__).resolve().parent;b=p.parent
sys.path.insert(0,'Painel_revisao')
from substituir import camera
def save(f,data):
 f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
src=next((Path.home()/'Videos/Brutos').glob('*/Luiz Philippe*.mp4'));ss=sentences(p/'luiz.jsonl')
items=json.loads((p/'escolhas.json').read_text('utf-8-sig'));cards=json.loads((b/'delivery_manifest.json').read_text('utf8'))['cortes'] if (b/'delivery_manifest.json').exists() else [];panel=json.loads((p/'painel.json').read_text('utf8')) if (p/'painel.json').exists() else {}
for n,(first,last,title,headline,body,track) in enumerate(items,1):
 if len(sys.argv)>1 and n not in map(int,sys.argv[1:]):continue
 ws=[w for s in ss[first:last+1] for w in s['w'] if w['fim']>w['inicio']]
 assert not re.search(r'\b(lula|xandão|moraes|morais|stf|supremo)\b',' '.join(w['texto'] for w in ws),re.I)
 a=max(0,ws[0]['inicio']-.045);z=ws[-1]['fim']+.14
 d=b/f'{n:02}';w=p/f'render_{n:02}';w.mkdir(exist_ok=True);(d/'projeto').mkdir(parents=True,exist_ok=True)
 crop,fps,_=camera(src,a,z,w,n)
 music=next(Path('Musicas').rglob(track+'*.mp3'));fmt=(2,4,5)[(n-1)%3]
 plan=dict(numero=n,fonte=str(src),segmentos=[[a,z]],crop=crop,fps=fps,formato=fmt,musica=str(music),musica_inicio=8,gap_db=21,pasta=d.relative_to(Path.cwd()).as_posix(),referencia='Entrevista original de Luiz Philippe',limites_estado='Revisão humana pendente',grafias={'ia':'ia','são':'são','santos':'Santos','luiz':'Luiz','brasil':'Brasil','constituição':'Constituição','congresso':'Congresso','união':'União','portugal':'Portugal','estados':'estados'})
 save(w/'plano_edicao.json',[plan]);save(w/'contextos'/f'{n:02}'/'palavras.json',[dict(palavras=ws)]);refinar(n)
 from faster_whisper import WhisperModel
 import numpy as np
 waveform=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(a),'-t',str(z-a),'-i',str(src),'-vn','-ar','16000','-ac','1','-f','f32le','-']),np.float32)
 model=WhisperModel('Modelos/whisper-turbo',device='cpu',compute_type='int8',cpu_threads=5)
 segments,_=model.transcribe(waveform,language='pt',beam_size=3,word_timestamps=True,initial_prompt='Luiz Philippe de Orléans e Bragança. Política brasileira. Câmara dos Deputados.')
 refined=[dict(inicio=t.start,fim=t.end,texto=t.word.strip()) for seg in segments for t in seg.words]
 if refined:
  assert not re.search(r'\b(lula|xandão|moraes|morais|stf|supremo)\b',' '.join(t['texto'] for t in refined),re.I)
  save(d/'projeto/palavras_revisadas.json',refined)
 sp.run([sys.executable,'producao/cafe/render.py',str(w)],check=True)
 cap=title+'\n\n'+body+'\n\nSiga o perfil @cafecomferri.cast para mais cortes como este!'
 (d/'legenda_post.txt').write_text(cap,'utf8');panel[str(n)]=dict(caption=cap,status='Para revisar · conferência audiovisual integral pendente',posts=[])
 cards.append(dict(numero=n,pasta=d.name,convidado='Luiz Philippe de Orléans e Bragança',titulo_de_trabalho=title,formato=fmt,duracao_final_seg=round(z-a,2),trechos_do_bruto=[dict(inicio=a,fim=z)]))
 save(b/'delivery_manifest.json',dict(programa='Café com Ferri Podcast',cortes=cards));save(p/'painel.json',panel)

