from pathlib import Path
import json,sys,subprocess,numpy as np
from faster_whisper import WhisperModel
p=Path(__file__).parent
src=Path.home()/'Videos/Brutos/Nexus/Marcelo Bissuh.mp4'
m=WhisperModel('Modelos/whisper-turbo',device='cpu',compute_type='int8',cpu_threads=4)
for i,(a,b,*_) in enumerate(json.loads((p/'selecao.json').read_text(encoding='utf-8-sig')),1):
 f=p/f'refino_{i:02}.json'
 if f.exists():continue
 t=max(0,a-1.3);raw=subprocess.check_output(['Ferramentas/ffmpeg.exe','-v','error','-ss',str(t),'-t',str(b-t+1.3),'-i',str(src),'-vn','-ar','16000','-ac','1','-f','f32le','-'])
 segs,_=m.transcribe(np.frombuffer(raw,np.float32),language='pt',word_timestamps=True,beam_size=3,initial_prompt='Marcelo Bissuh, Nexus Talk, Gabriel e Afonso. IA, CVM, Banco Central, Ingresse, Anvisa, agentes de inteligência artificial, SpaceX, Anthropic, OpenAI, Nubank, Brasil e Estados Unidos.')
 rows=[dict(inicio=t+s.start,fim=t+s.end,texto=s.text,palavras=[dict(inicio=t+w.start,fim=t+w.end,texto=w.word.strip()) for w in s.words]) for s in segs]
 f.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
