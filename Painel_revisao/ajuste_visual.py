from pathlib import Path
import json,re,subprocess
import numpy as np
from edicao_local import norm,ROOT

def try_visual(folder,job,work):
    work=work.resolve()
    folder=folder.resolve()
    instruction=job['instruction'].strip()
    text=norm(instruction)
    camera='camera' in text and 'troca' in text and ('bug' in text or 'atras' in text)
    spelling=re.search(r'(?:fala|escrito|legenda)\s*:\s*([^\n.!?]+)[.!?]?\s*(?:o correto é|o certo é)\s*:?\s*([^\n.!?]+)[.!?]?$',instruction,re.I)
    if not (camera or spelling): return None
    q=folder/'projeto'
    graph=(q/'filtro_render.txt').read_text(encoding='utf8')
    edl=json.loads((q/'edl.json').read_text(encoding='utf8'))
    if len(edl['segmentos'])!=1 or not graph.startswith('[0:v]crop='):return None
    seg=edl['segmentos'][0];start=seg['entrada_segundos'];duration=seg['saida_segundos']-start
    ff=str(ROOT/'Ferramentas/ffmpeg.exe')
    changes={}
    if spelling:
        old,new=(s.strip() for s in spelling.groups())
        pattern=re.compile(r'(?<!\w)'+re.escape(old)+r'(?!\w)',re.I)
        for path in [q/'legendas.ass',folder/'legendas.srt',folder/'transcricao.txt']:
            original=path.read_text(encoding='utf-8-sig')
            result=pattern.sub(lambda _:new,original)
            if result!=original:changes[path]=result
        if q/'legendas.ass' not in changes:raise ValueError('Grafia indicada não localizada nas legendas renderizadas.')
        subtitle=work/'legendas.ass'
        subtitle.write_text(changes[q/'legendas.ass'],encoding='utf-8-sig')
    else:
        subtitle=q/'legendas.ass'
    graph=re.sub(r"ass='[^']+'","ass='"+subtitle.relative_to(ROOT).as_posix()+"'",graph,count=1)
    if camera:
        meta=json.loads((q/'validacao_tecnica.json').read_text(encoding='utf8'))
        fps=float(meta['fonte_fps'])
        expr=re.search(r"crop=(\d+):(\d+):'([^']+)'",graph)
        cuts=re.findall(r'if\(between\(t,([.\d]+),([.\d]+)\),(\d+),',expr[3]) if expr else []
        if len(cuts)<2:
            camera_file=folder.parent/'projeto'/('cameras_'+folder.name+'.json')
            if not camera_file.exists():return None
            shots=json.loads(camera_file.read_text(encoding='utf8'))
            cuts=[(c['inicio']-start,c['fim']-start,c['x']) for c in shots]
            if len(cuts)<2:return None
        thresholds=[]
        for left,right in zip(cuts,cuts[1:]):
            t=float(right[0])
            first=max(0,round(t*fps)-round(fps*.65))
            # Decode from the same initial seek as the delivery and compare consecutive source frames.
            raw=subprocess.check_output([ff,'-v','error','-ss',str(start),'-i',edl['fonte'],'-an','-vf',f'trim=start_frame={first}:end_frame={round((t+.65)*fps)+1},setpts=PTS-STARTPTS,scale=160:90','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','pipe:1'])
            frames=np.frombuffer(raw,np.uint8).reshape(-1,90,160)
            scores=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2))
            best=int(scores.argmax())
            if scores[best]<12:raise ValueError('Transição de câmera ambígua; indique o segundo para revisão.')
            thresholds.append(first+best+1)
        x=cuts[-1][2]
        for frame,cut in reversed(list(zip(thresholds,cuts))):x=f'if(lt(n,{frame}),{cut[2]},{x})'
        graph=graph[:expr.start(3)]+x+graph[expr.end(3):]
        edl['enquadramento']['trocas_quadros']=thresholds
        changes[q/'edl.json']=json.dumps(edl,ensure_ascii=False,indent=2)
    video_graph=graph.split('[1:a]')[0].strip().rstrip(';').replace('[3:v]','[2:v]')
    # Keep the delivered mix bit-for-bit.
    script=work/'video.ffgraph';script.write_text(video_graph,encoding='utf8')
    video=folder/'corte_editado.mp4';temp=work/'ajuste.mp4'
    cmd=[ff,'-v','error','-y','-ss',str(start),'-t',str(duration),'-i',edl['fonte'],'-i',str(video)]
    if '[2:v]' in video_graph:cmd+=['-i',str(q/'logo.png')]
    cmd+=['-filter_complex_threads','2','-filter_complex_script',str(script),'-map','[v]','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','20','-threads','4','-r','60','-pix_fmt','yuv420p','-c:a','copy','-t',str(duration),'-movflags','+faststart',str(temp)]
    subprocess.run(cmd,check=True)
    subprocess.run([ff,'-v','error','-xerror','-i',str(temp),'-f','null','-'],check=True)
    changes[q/'filtro_render.txt']=re.sub(r"ass='[^']+'","ass='"+(q/'legendas.ass').relative_to(ROOT).as_posix()+"'",graph,count=1)
    for path,data in changes.items():path.write_text(data,encoding='utf-8-sig' if path.suffix=='.ass' else 'utf8')
    temp.replace(video)
    message=f'Legenda corrigida para {new}.' if spelling else 'Reenquadramentos sincronizados com as trocas de câmera do bruto.'
    return 'Pronto para rever',message,[]


