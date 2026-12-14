"""Prepara o retorno rastreável do parecer Gemini ao editor, sem editar mídia."""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import qa

ROOT = Path(__file__).resolve().parent.parent


def decidir(hashes, pacote, relatorio, codigo_portao, rodada):
    if hashes != pacote.get('hashes') or hashes != relatorio.get('hashes'):
        return 'versao_alterada_repreparar'
    if codigo_portao == 0:
        return 'apto_revisao_humana'
    if relatorio.get('ocorrencias'):
        return 'limite_rodadas_revisao_humana' if rodada >= 3 else 'devolver_ao_editor'
    return 'pendente_cobertura_ou_provedor'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pasta_corte', type=Path)
    p.add_argument('--rodada', type=int, choices=range(1, 4), default=1)
    a = p.parse_args()
    cut = a.pasta_corte.resolve()
    if not cut.is_relative_to(ROOT / 'entregas'):
        raise ValueError('Corte precisa estar dentro de entregas/.')
    folder = cut / 'projeto' / 'qa_gemini'
    pacote = qa.read(folder / 'pacote.json')
    report_path = folder / 'relatorio.json'
    report = qa.read(report_path)
    hashes, _ = qa.snapshot(cut)
    check = subprocess.run([sys.executable, str(ROOT / 'Fluxo_T3_VOXCOM/qa.py'),
                            'conferir', str(cut)], cwd=ROOT,
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
    state = decidir(hashes, pacote, report, check.returncode, a.rodada)
    result = {
        'versao': 2, 'data_utc': datetime.now(timezone.utc).isoformat(),
        'pasta_corte': cut.relative_to(ROOT).as_posix(), 'rodada': a.rodada,
        'estado': state, 'hashes': hashes,
        'parecer_original': report_path.relative_to(ROOT).as_posix(),
        'parecer_sha256': qa.digest(report_path),
        'codigo_portao': check.returncode,
        'saida_portao': check.stdout + check.stderr,
        'ocorrencias': report.get('ocorrencias', []),
        'limitacoes': report.get('limitacoes', []),
        'cobertura': report.get('cobertura', {}),
        'aprovacao_humana': False, 'publicacao_autorizada_por_este_retorno': False,
    }
    message = (
        f"RETORNO GEMINI AO EDITOR — {result['pasta_corte']} — R{a.rodada}\n"
        f"Estado: {state}\nParecer: {result['parecer_original']}\n"
        f"SHA256 do parecer: {result['parecer_sha256']}\n\n"
        'Leia o parecer original e CICLO_REVISAO.txt. Verifique se a autorização\n'
        'desta tarefa inclui correções. Confirme cada ocorrência contra áudio e\n'
        'imagem; registre divergências. Se autorizado, corrija fontes, renderize,\n'
        'sincronize os artefatos e faça nova revisão Gemini dos novos hashes.\n'
        'Versão alterada exige novo pacote; cobertura parcial não permite aprovação.\n'
        'Falha de provedor exige salvar ponto de retomada; não repetir em cascata.\n'
        'Apto à revisão humana exige qa.py conferir=0. Não publicar/agendar.\n\n'
        + json.dumps({'ocorrencias': result['ocorrencias'],
                      'limitacoes': result['limitacoes']}, ensure_ascii=False, indent=2)
    )
    output = folder / 'retorno_editor.json'
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
        (folder / f'retorno_editor_anterior_{stamp}.json').write_bytes(output.read_bytes())
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    (folder / 'retorno_editor.txt').write_text(message, encoding='utf-8')
    print(state)
    print(output.relative_to(ROOT).as_posix())
    return 0 if state == 'apto_revisao_humana' else 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'PENDENTE: {exc}', file=sys.stderr)
        sys.exit(2)
