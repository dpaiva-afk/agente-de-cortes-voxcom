from pathlib import Path
import wave,numpy as np,json,subprocess as sp,sys
from faster_whisper import WhisperModel,BatchedInferencePipeline
from concurrent.futures import ThreadPoolExecutor
p=Path(__file__).resolve().parent
def run(pair):
 key,guest,pattern=pair;src=Path(pattern);wav=p/(key+'.wav')
 if not wav.exists():sp.run(['ffmpeg','-loglevel','error','-y','-i',str(src),'-vn','-ar','16000','-ac','1',str(wav)],check=True)
 model=WhisperModel(str(next(Path('Modelos/cache_triagem/models--Systran--faster-whisper-small/snapshots').iterdir())),device='cpu',compute_type='int8',cpu_threads=5)
 with wave.open(str(wav)) as stream:audio=np.frombuffer(stream.readframes(stream.getnframes()),np.int16).astype(np.float32)/32768.0
 segs,_=BatchedInferencePipeline(model=model).transcribe(audio,language='pt',beam_size=1,word_timestamps=True,batch_size=6)
 with (p/(key+'.jsonl')).open('w',encoding='utf8') as f:
  for s in segs:
   f.write(json.dumps(dict(t=s.text,a=s.start,z=s.end,w=[dict(inicio=w.start,fim=w.end,texto=w.word.strip()) for w in s.words]),ensure_ascii=False)+'\n');f.flush()
 print(key,'ok',flush=True)
run(('luiz','Luiz',next((Path.home()/'Videos/Brutos').glob('*/Luiz Philippe*.mp4'))))
