from pathlib import Path
import cv2,subprocess,json,numpy as np
from faster_whisper import WhisperModel
p=Path(__file__).parent;src=Path.home()/'Videos/Brutos/Nexus/Marcelo Bissuh.mp4';cap=cv2.VideoCapture(str(src));dur=cap.get(7)/cap.get(5);print(dur,cap.get(3),cap.get(4),flush=True)
m=WhisperModel(str(next(Path('Modelos/cache_triagem').glob('*/snapshots/*'))),device='cpu',compute_type='int8',cpu_threads=8)
for a in range(0,int(dur)+1,300):
 raw=subprocess.check_output(['Ferramentas/ffmpeg.exe','-v','error','-ss',str(a),'-t','300','-i',str(src),'-vn','-ar','16000','-ac','1','-f','f32le','-'])
 if not raw:continue
 ss,_=m.transcribe(np.frombuffer(raw,np.float32),language='pt',word_timestamps=True,beam_size=1,vad_filter=True)
 rows=[dict(inicio=a+s.start,fim=a+s.end,texto=s.text.strip(),palavras=[dict(inicio=a+w.start,fim=a+w.end,texto=w.word.strip()) for w in s.words]) for s in ss];(p/f'parte_{a:05}.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')


