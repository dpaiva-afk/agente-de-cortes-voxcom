from pathlib import Path
import argparse,json,subprocess
import numpy as np
from faster_whisper import WhisperModel
p=argparse.ArgumentParser();p.add_argument('arquivo');p.add_argument('saida');a=p.parse_args()
r=Path(__file__).resolve().parent
m=WhisperModel(str(r/'Modelos/whisper-turbo'),device='cpu',compute_type='int8')
# Decode with the bundled ffmpeg. This avoids the incompatible PyAV
# metadata_errors argument used by faster-whisper's file decoder here.
# This mono 16 kHz signal is only for ASR; final editing still uses the source.
decoded=subprocess.run([str(r/'Ferramentas/ffmpeg.exe'),'-nostdin','-v','error',
    '-i',a.arquivo,'-f','f32le','-ac','1','-ar','16000','pipe:1'],
    stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
audio=np.frombuffer(decoded,dtype='<f4')
if audio.size == 0:
    raise ValueError('Arquivo sem áudio decodificável')
segments,info=m.transcribe(audio,language='pt',word_timestamps=True,vad_filter=True)
data=[dict(inicio=s.start,fim=s.end,texto=s.text,palavras=[dict(inicio=w.start,fim=w.end,texto=w.word) for w in (s.words or [])]) for s in segments]
Path(a.saida).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('Rascunho ASR salvo; conferir ouvindo o áudio original antes de editar')
