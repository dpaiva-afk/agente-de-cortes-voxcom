"""Prepara áudio nativo e cópias lentas contendo cada quadro, sem alterar o corte."""
import argparse
import hashlib
import json
import math
import subprocess
import wave
from pathlib import Path

import av

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / 'Ferramentas' / 'ffmpeg.exe'


def relative(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def run(args):
    result=subprocess.run([str(FFMPEG), '-nostdin', '-v', 'error', '-y', *map(str,args)],
                          timeout=900, capture_output=True)
    if result.returncode:
        raise ValueError('ffmpeg: '+result.stderr.decode(errors='replace')[-1800:])


def hashfile(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576), b''): h.update(b)
    return h.hexdigest()


def timestamps(path):
    result=[]
    with av.open(str(path)) as container:
        stream=container.streams.video[0]
        nominal=float(stream.average_rate or 30)
        for i,frame in enumerate(container.decode(stream)):
            if frame.pts is None: raise ValueError('Vídeo sem PTS: revisão temporal bloqueada.')
            result.append(float(frame.pts*frame.time_base))
    if not result: raise ValueError('Vídeo sem quadros.')
    origin=result[0]
    pts=[round(x-origin,9) for x in result]
    if any(b<=a for a,b in zip(pts,pts[1:])):
        raise ValueError('PTS não crescentes: revisão bloqueada.')
    duration=pts[-1]+(pts[-1]-pts[-2] if len(pts)>1 else 1/nominal)
    return pts, duration


def audio_duration(path):
    with av.open(str(path)) as c:
        if not c.streams.audio: raise ValueError('Fonte sem áudio.')
        s=c.streams.audio[0]
        if s.duration is not None: return float(s.duration*s.time_base)
        if c.duration is not None: return c.duration/av.time_base
    raise ValueError('Não foi possível determinar o limite do áudio original.')


def audio_parts(source, dest, prefix, start, end):
    files=[]
    for i in range(math.ceil((end-start)/30)):
        a=start+i*30; b=min(a+30,end)
        path=dest/f'{prefix}_{i:03d}.wav'
        # Original decoded signal: no ASR, no gain, no resampling/downmix.
        run(['-i',source,'-ss',a,'-t',b-a,'-vn','-c:a','pcm_s16le',path])
        with wave.open(str(path),'rb') as w:
            actual=w.getnframes()/w.getframerate()
            if actual<=0: raise ValueError('Janela de áudio vazia.')
        if path.stat().st_size>20*1024*1024:
            raise ValueError('Áudio excede 20 MiB; dividir manualmente sem reduzir a qualidade.')
        files.append({'path':relative(path),'name':path.name,'type':'file','mimeType':'audio/wav',
                      'sizeBytes':path.stat().st_size,'sha256':hashfile(path),
                      'origem':relative(source),'inicio_original_s':a,'fim_original_s':min(b,a+actual)})
    return files


def prepare(video, dest, edl=None, include_audio=True):
    video=video.resolve(); dest=dest.resolve()
    if not video.is_relative_to(ROOT) or not dest.is_relative_to(ROOT):
        raise ValueError('Somente caminhos dentro da raiz VOXCOM.')
    dest.mkdir(parents=True,exist_ok=True)
    pts,duration=timestamps(video)
    # Each ORIGINAL frame is held for one second. view_file's 1 fps therefore
    # receives every original frame. Audio is kept separately at normal speed.
    run(['-i',video,'-map','0:v:0','-an','-vf','setpts=N/TB,scale=720:-2',
         '-r','1','-fps_mode','cfr','-c:v','libx264','-preset','veryfast',
         '-crf','18','-g','1','-pix_fmt','yuv420p','-f','segment',
         '-segment_time','180','-reset_timestamps','1',dest/'quadros_%04d.mp4'])
    proxies=[]; first=0
    for path in sorted(dest.glob('quadros_*.mp4')):
        proxy_pts,_=timestamps(path); count=len(proxy_pts)
        if path.stat().st_size>=95*1024*1024: raise ValueError('Cópia visual excede o limite de ingestão.')
        if any(abs((b-a)-1)>0.001 for a,b in zip(proxy_pts,proxy_pts[1:])):
            raise ValueError('Cópia visual não preserva um quadro por segundo.')
        proxies.append({'path':relative(path),'sha256':hashfile(path),'frame_inicial':first,
                        'quantidade_frames':count,'mapa_pts_original_s':pts[first:first+count],
                        'instrucao':'segundo inteiro N desta cópia = quadro frame_inicial+N do MP4 final; usar mapa PTS para timestamp final.'})
        first+=count
    if first!=len(pts): raise ValueError('Quadros perdidos/duplicados na cópia de revisão.')
    attachments=audio_parts(video,dest,'audio_final',0,duration) if include_audio else []
    context=[]
    if edl:
        clean=video.parent/'projeto'/'voz.wav'
        attachments+=audio_parts(clean,dest,'voz_sem_trilha',0,duration)
        source=(ROOT/edl['fonte']).resolve()
        if not source.is_relative_to(ROOT): raise ValueError('Bruto fora da raiz.')
        for i,seg in enumerate(edl['segmentos']):
            start=max(0,seg['entrada_segundos']-2)
            end=min(audio_duration(source),seg['saida_segundos']+2)
            if start>=end:raise ValueError('Contexto da EDL fora do bruto.')
            parts=audio_parts(source,dest,f'bruto_segmento_{i:03d}',start,end)
            attachments+=parts
            context.append({'indice_segmento':i,'origem':relative(source),
                            'inicio_s':start,'fim_s':end,'arquivos':[x['path'] for x in parts]})
    plan={'versao':2,'video_original':relative(video),'video_sha256':hashfile(video),
          'duracao_final_segundos':duration,'frames_fonte_total':len(pts),
          'metodo':'audio_nativo_t3_e_todos_quadros_em_copias_lentas_1fps',
          'audio_nativo':attachments,'contexto_bruto':context,'copias_temporais':proxies,
          'aviso':'Cópias técnicas sem áudio e em câmera lenta; jamais substituir o MP4 final por elas.',
          'estado':'preparado_aguardando_percepcao_gemini'}
    (dest/'plano_midia.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
    return plan


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pasta_corte',type=Path,nargs='?')
    p.add_argument('--teste-video',type=Path)
    a=p.parse_args()
    if a.teste_video:
        out=ROOT/'Fluxo_T3_VOXCOM'/'teste_transporte'/'midia_preparada'
        if (out/'plano_midia.json').exists(): raise ValueError('Plano de teste já existe; usar cópia nova para outra rodada.')
        plan=prepare(a.teste_video,out,include_audio=False)
    else:
        import qa
        if a.pasta_corte is None: p.error('Informe a pasta do corte.')
        cut=a.pasta_corte.resolve()
        if not cut.is_relative_to(ROOT/'entregas'): raise ValueError('Corte deve estar em entregas/.')
        hashes,edl=qa.snapshot(cut)
        package=qa.read(cut/'projeto/qa_gemini/pacote.json')
        if hashes!=package['hashes']: raise ValueError('Execute qa.py preparar para a versão atual.')
        # Versioned destination prevents obsolete files from entering a new round.
        key=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()[:16]
        out=cut/'projeto/qa_gemini'/f'midia_{key}'
        if (out/'plano_midia.json').exists():
            plan=qa.read(out/'plano_midia.json')
            for item in [*plan['audio_nativo'],*plan['copias_temporais']]:
                if hashfile(ROOT/item['path'])!=item['sha256']: raise ValueError('Mídia técnica mudou; revisão bloqueada.')
        else: plan=prepare(cut/'corte_editado.mp4',out,edl)
        package['plano_midia']=relative(out/'plano_midia.json')
        package['plano_midia_sha256']=hashfile(out/'plano_midia.json')
        (cut/'projeto/qa_gemini/pacote.json').write_text(json.dumps(package,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'plano':relative(out/'plano_midia.json'),'frames':plan['frames_fonte_total'],
                      'copias_visuais':len(plan['copias_temporais']),'audios':len(plan['audio_nativo'])},ensure_ascii=False))


if __name__=='__main__': main()
