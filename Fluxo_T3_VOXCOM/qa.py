"""Prepara tarefa e confere consistência da revisão; nunca chama modelos."""
import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ('corte_editado.mp4', 'capa_reels.png', 'transcricao.txt',
         'legendas.srt', 'projeto/edl.json', 'projeto/voz.wav', 'projeto/legendas.ass')
CHECKS = ('audio_final_integral', 'video_final_integral',
          'contexto_bruto_todos_segmentos', 'legenda_renderizada_integral',
          'animacao_temporal_verificada')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def snapshot(cut):
    paths = {name: cut / name for name in FILES}
    for name, path in paths.items():
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f'Arquivo obrigatório ausente/vazio: {name}')
    edl = read(paths['projeto/edl.json'])
    source = ROOT / edl.get('fonte', '')
    music = ROOT / edl.get('musica', {}).get('arquivo', '')
    if not source.is_file() or not music.is_file():
        raise ValueError('EDL precisa apontar ao bruto e à música reais, relativos à raiz.')
    if edl.get('formato') not in range(1, 9):
        raise ValueError('Formato obrigatório: 1 a 8.')
    gain = edl.get('musica', {}).get('ganho_db')
    if isinstance(gain, bool) or not isinstance(gain, (int, float)) or not math.isfinite(gain):
        raise ValueError('Ganho real da música obrigatório na EDL.')
    segments = edl.get('segmentos', [])
    if not segments:
        raise ValueError('EDL sem segmentos.')
    for seg in segments:
        a, b = seg.get('entrada_segundos'), seg.get('saida_segundos')
        if (isinstance(a, bool) or isinstance(b, bool)
                or not isinstance(a, (int, float)) or not isinstance(b, (int, float))
                or not math.isfinite(a) or not math.isfinite(b) or not 0 <= a < b):
            raise ValueError('Segmento inválido na EDL.')
    paths['bruto_original'] = source
    paths['musica_original'] = music
    return {name: digest(path) for name, path in paths.items()}, edl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('acao', choices=['preparar', 'conferir'])
    parser.add_argument('pasta_corte', type=Path)
    args = parser.parse_args()
    cut = args.pasta_corte.resolve()
    if not cut.is_relative_to(ROOT / 'entregas'):
        raise ValueError('A pasta do corte deve estar dentro de entregas/.')
    hashes, edl = snapshot(cut)
    qa = cut / 'projeto' / 'qa_gemini'
    if args.acao == 'preparar':
        qa.mkdir(parents=True, exist_ok=True)
        package = {
            'estado': 'pendente', 'criado_utc': datetime.now(timezone.utc).isoformat(),
            'pasta_corte': cut.relative_to(ROOT).as_posix(), 'hashes': hashes,
            'formato': edl['formato'], 'fonte': edl['fonte'],
            'segmentos': edl['segmentos'],
            'revisor': 'Gemini via Antigravity; confirmar modelo e mídia real',
            'tarefa': 'Fluxo_T3_VOXCOM/PROMPT_REVISOR.txt',
            'contexto': 'Ouvir bruto antes/depois de todos os segmentos; usar cerca de 2 s ou mais se necessário.',
        }
        target = qa / 'pacote.json'
        if target.exists():
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
            (qa / f'pacote_anterior_{stamp}.json').write_bytes(target.read_bytes())
        report = qa / 'relatorio.json'
        if report.exists():
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
            report.rename(qa / f'relatorio_anterior_{stamp}.json')
        target.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding='utf-8')
        print('Pacote preparado; revisão Gemini PENDENTE. Nenhuma mídia enviada.')
        return 0
    package = read(qa / 'pacote.json')
    report = read(qa / 'relatorio.json')
    problems = []
    planpath = package.get('plano_midia')
    if not planpath:
        problems.append('Plano de mídia real ausente: executar preparar_midia.py.')
    else:
        planfile=(ROOT/planpath).resolve()
        if not planfile.is_relative_to(cut):
            raise ValueError('Plano de mídia fora da pasta do corte.')
        plan=read(planfile)
        if abs(report.get('evidencias',{}).get('duracao_final_segundos',0)-plan.get('duracao_final_segundos',0))>0.002:
            problems.append('Duração declarada difere da mídia inspecionada.')
        transport=report.get('transporte_validado',{})
        planhash=digest(planfile)
        if planhash!=package.get('plano_midia_sha256') or planhash!=transport.get('plano_midia_sha256'):
            problems.append('Plano de mídia alterado ou não confirmado pelo revisor.')
        if plan.get('video_sha256')!=hashes['corte_editado.mp4']:
            problems.append('Cópias de revisão não correspondem ao MP4 final.')
        for item in [*plan.get('audio_nativo',[]),*plan.get('copias_temporais',[])]:
            f=(ROOT/item['path']).resolve()
            if not f.is_relative_to(cut) or digest(f)!=item['sha256']:
                problems.append('Mídia de revisão ausente/alterada: '+item['path'])
        actual_audio=transport.get('audio_nativo_anexos',[])
        audio_by_path={x.get('path'):x for x in actual_audio if isinstance(x,dict)}
        for expected in plan.get('audio_nativo',[]):
            observed=audio_by_path.get(expected['path'],{})
            if observed.get('sha256')!=expected['sha256'] or not observed.get('attachmentId'):
                problems.append('Áudio sem comprovante de anexo nativo: '+expected['path'])
        expected_visual={x['path'] for x in plan.get('copias_temporais',[])}
        if expected_visual!=set(transport.get('copias_temporais_inspecionadas',[])):
            problems.append('Alguma cópia temporal não foi inspecionada.')
        if transport.get('frames_fonte_inspecionados')!=plan.get('frames_fonte_total'):
            problems.append('Cobertura temporal não abrange todos os quadros do MP4.')
    if hashes != package.get('hashes') or hashes != report.get('hashes'):
        problems.append('Arquivos mudaram ou relatório não corresponde aos hashes atuais.')
    if report.get('modelo_documental_nao_e_revisao') is not False:
        problems.append('Relatório ainda é modelo ou não declara revisão real.')
    if report.get('estado') != 'aprovado_para_revisao_humana':
        problems.append('Gemini não aprovou para revisão humana.')
    if 'gemini' not in str(report.get('modelo', '')).lower():
        problems.append('Modelo Gemini não identificado.')
    if not report.get('provedor') or not report.get('data_utc'):
        problems.append('Origem/data da revisão ausentes.')
    if any(report.get('cobertura', {}).get(key) is not True for key in CHECKS):
        problems.append('Cobertura audiovisual incompleta.')
    evidence = report.get('evidencias', {})
    if not all(evidence.get(key) for key in ('meio_audio', 'meio_video', 'meio_animacao',
                                           'intervalos_final_segundos', 'segmentos_bruto_verificados',
                                           'duracao_final_segundos')):
        problems.append('Evidências de percepção/cobertura ausentes.')
    if report.get('ocorrencias') != [] or report.get('limitacoes') != []:
        problems.append('Ocorrências/limitações ainda pendentes ou campos ausentes.')
    duration = evidence.get('duracao_final_segundos')
    intervals = evidence.get('intervalos_final_segundos', [])
    end = 0.0
    try:
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
            raise ValueError('Duração inválida.')
        for a, b in sorted(intervals):
            if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in (a, b)):
                raise ValueError('Intervalo inválido.')
            if not 0 <= a < b <= duration + 0.001 or a > end + 0.001:
                raise ValueError('Intervalos não cobrem o vídeo inteiro.')
            end = max(end, b)
        if end < duration - 0.001:
            raise ValueError('Fim do vídeo não revisado.')
        if sorted(evidence.get('segmentos_bruto_verificados', [])) != list(range(len(edl['segmentos']))):
            raise ValueError('Contexto de algum segmento não revisado.')
    except (ValueError, TypeError):
        problems.append('Intervalos/cobertura do relatório não cobrem toda a edição e todos os segmentos.')
    if problems:
        print('PENDENTE:\n- ' + '\n- '.join(problems))
        return 2
    print('Relatório consistente com arquivos atuais: apto para revisão humana. Não autoriza publicação.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f'PENDENTE: {exc}', file=sys.stderr)
        sys.exit(2)
