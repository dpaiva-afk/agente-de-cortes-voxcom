"""Ponte MCP local: áudio binário e quadros consecutivos, sem ASR nem API extra."""
import hashlib
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / 'Ferramentas' / 'ffmpeg.exe'
CACHE = ROOT / 'Fluxo_T3_VOXCOM' / 'runtime_qa'


def media_path(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError('Arquivo deve existir dentro da raiz VOXCOM.')
    if path.suffix.lower() not in {'.mp4', '.mov', '.mkv', '.webm', '.wav', '.mp3', '.flac', '.m4a'}:
        raise ValueError('Somente arquivos de áudio/vídeo são permitidos.')
    return path


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def txt(value):
    return {'type': 'text', 'text': json.dumps(value, ensure_ascii=False)}


def audit(path, method, details):
    CACHE.mkdir(exist_ok=True)
    with (CACHE / 'transporte.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps({'utc': datetime.now(timezone.utc).isoformat(),
                            'arquivo': path.relative_to(ROOT).as_posix(),
                            'metodo': method, **details}, ensure_ascii=False) + '\n')


def info(path):
    cap = cv2.VideoCapture(str(path))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        return {'arquivo': path.relative_to(ROOT).as_posix(), 'sha256': sha(path),
                'fps_nominal': fps, 'frames_reportados': frames,
                'duracao_nominal_s': frames / fps if fps else None,
                'largura': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'altura': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'observacao': 'Índices identificam quadros decodificados; timestamps nominais não substituem PTS em VFR.'}
    finally:
        cap.release()


def audio(path, start, duration):
    if not (math.isfinite(start) and math.isfinite(duration) and start >= 0 and 0 < duration <= 30):
        raise ValueError('Áudio: início >= 0 e duração entre 0 e 30 segundos.')
    key=hashlib.sha256((str(path)+str(path.stat().st_mtime_ns)+str(start)+str(duration)).encode()).hexdigest()[:24]
    dest=CACHE/'audio'; dest.mkdir(parents=True,exist_ok=True)
    output=dest/f'{key}.wav'
    subprocess.run([str(FFMPEG), '-nostdin', '-v', 'error', '-y', '-i', str(path),
                             '-ss', str(start), '-t', str(duration), '-vn',
                             '-c:a', 'pcm_s16le', str(output)],
                            capture_output=True, timeout=60, check=True)
    if output.stat().st_size < 100:
        raise ValueError('Não há áudio no intervalo solicitado.')
    metadata = {'inicio_s': start, 'duracao_solicitada_s': duration,
                'arquivo_para_anexar':output.relative_to(ROOT).as_posix(),
                'transporte': 'Enviar WAV como ANEXO NATIVO pelo upload oficial T3, não como texto/MCP AudioContent.',
                'bytes': output.stat().st_size, 'sem_transcricao': True,
                'audio_payload_sha256': sha(output)}
    audit(path, 'preparar_audio', metadata)
    return [txt(metadata)]


def frames(path, first, count, y, height):
    if first < 0 or not 1 <= count <= 30:
        raise ValueError('Vídeo: frame inicial >= 0 e lote de 1 a 30 quadros.')
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError('Não foi possível abrir vídeo.')
    fps = cap.get(cv2.CAP_PROP_FPS)
    # Decode consecutively from the beginning: seeking codecs can land on a keyframe.
    for _ in range(first):
        ok = cap.grab()
        if not ok:
            cap.release()
            raise ValueError('Frame inicial fora do vídeo.')
    crops, overviews, indices, pts = [], [], [], []
    try:
        for i in range(count):
            ok, frame = cap.read()
            if not ok:
                break
            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            w, h = img.size
            if not 0 <= y < h or height <= 0:
                raise ValueError('ROI da legenda fora do quadro.')
            crop = img.crop((0, y, w, min(h, y + height)))
            crop.thumbnail((540, 240))
            overview = img.copy()
            overview.thumbnail((216, 384))
            label = f'frame {first+i} | {(first+i)/fps:.4f}s nominal' if fps else f'frame {first+i}'
            for image, target in ((crop, crops), (overview, overviews)):
                tile = Image.new('RGB', (image.width, image.height + 25), '#161616')
                tile.paste(image, (0, 25))
                ImageDraw.Draw(tile).text((5, 5), label, fill='white')
                target.append(tile)
            indices.append(first+i)
            pts.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000)
    finally:
        cap.release()
    if not indices:
        raise ValueError('Nenhum quadro decodificado.')
    metadata = {'transporte': 'PNG de quadros consecutivos: sem pular frames',
                'frames': indices, 'pts_decodificador_s': pts, 'fps_nominal': fps,
                'roi': {'y': y, 'altura': height},
                'limite': 'Inspeção quadro a quadro; não é player nem comprova percepção por si só.'}
    metadata['imagens_para_abrir']=[]
    key=hashlib.sha256((str(path)+str(path.stat().st_mtime_ns)).encode()).hexdigest()[:24]
    dest=CACHE/'quadros'/key;dest.mkdir(parents=True,exist_ok=True)
    # Separate sheets keep captions readable at the model's image resolution.
    for kind, images, cols, batch in (('legenda',crops,3,9),('quadro',overviews,4,8)):
        for offset in range(0, len(images), batch):
            chunk = images[offset:offset+batch]
            tw, th = max(i.width for i in chunk), max(i.height for i in chunk)
            sheet = Image.new('RGB', (tw*min(cols,len(chunk)), th*math.ceil(len(chunk)/cols)), '#161616')
            for i, image in enumerate(chunk):
                sheet.paste(image, ((i%cols)*tw, (i//cols)*th))
            output=dest/f'{first:08d}_{count}_{y}_{height}_{kind}_{offset:03d}.png'
            sheet.save(output,'PNG')
            metadata['imagens_para_abrir'].append(output.relative_to(ROOT).as_posix())
    audit(path, 'ver_quadros', {'frames': indices, 'roi_y': y, 'roi_altura': height})
    metadata['instrucao']='Abra TODAS as imagens acima com view_file para perceber os pixels; esta lista de caminhos não é percepção.'
    return [txt(metadata)]


def schema(name, description, properties, required):
    return {'name': name, 'description': description,
            'inputSchema': {'type': 'object', 'properties': properties,
                            'required': required, 'additionalProperties': False},
            'annotations': {'readOnlyHint': True, 'destructiveHint': False}}


PATH = {'type': 'string', 'description': 'Caminho do áudio/vídeo relativo à raiz do Agente de cortes.'}
TOOLS = [
    schema('informacoes_midia', 'Identifica vídeo e hash real para revisão VOXCOM.', {'arquivo': PATH}, ['arquivo']),
    schema('preparar_audio', 'Extrai WAV real sem ASR para envio como ANEXO NATIVO oficial T3. A resposta de texto NÃO é áudio percebido.',
           {'arquivo': PATH, 'inicio_s': {'type': 'number', 'minimum': 0},
            'duracao_s': {'type': 'number', 'exclusiveMinimum': 0, 'maximum': 30}}, ['arquivo','inicio_s','duracao_s']),
    schema('ver_quadros', 'Mostra TODOS os quadros consecutivos de uma janela da animação. PNGs legíveis da legenda e quadros inteiros com índices. Não há amostragem a 1fps.',
           {'arquivo': PATH, 'frame_inicial': {'type': 'integer', 'minimum': 0},
            'quantidade': {'type': 'integer', 'minimum': 1, 'maximum': 30},
            'legenda_y': {'type': 'integer', 'minimum': 0}, 'legenda_altura': {'type': 'integer','minimum': 1}},
           ['arquivo','frame_inicial','quantidade','legenda_y','legenda_altura'])
]


def call(name, a):
    path = media_path(a['arquivo'])
    if name == 'informacoes_midia':
        return [txt(info(path))]
    if name == 'preparar_audio':
        return audio(path, float(a['inicio_s']), float(a['duracao_s']))
    if name == 'ver_quadros':
        return frames(path, int(a['frame_inicial']), int(a['quantidade']), int(a['legenda_y']), int(a['legenda_altura']))
    raise ValueError('Ferramenta inexistente.')


def main():
    for line in sys.stdin:
        try:
            req = json.loads(line)
            if 'id' not in req:
                continue
            method = req.get('method')
            if method == 'initialize':
                result = {'protocolVersion': req.get('params',{}).get('protocolVersion','2024-11-05'),
                          'capabilities': {'tools': {}}, 'serverInfo': {'name':'voxcom-media','version':'1.0.0'}}
            elif method == 'ping':
                result = {}
            elif method == 'tools/list':
                result = {'tools': TOOLS}
            elif method == 'tools/call':
                a = req['params']
                try:
                    result = {'content': call(a['name'], a.get('arguments',{})), 'isError': False}
                except Exception as e:
                    result = {'content': [txt({'erro': str(e)[:600]})], 'isError': True}
            else:
                print(json.dumps({'jsonrpc':'2.0','id':req['id'],'error':{'code':-32601,'message':'Method not found'}}),flush=True)
                continue
            print(json.dumps({'jsonrpc':'2.0','id':req['id'],'result':result},ensure_ascii=False),flush=True)
        except Exception as e:
            print(str(e), file=sys.stderr, flush=True)


if __name__ == '__main__':
    main()
