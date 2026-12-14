"""Inicia no T3 o pedido de cortes/revisão usando as regras locais VOXCOM."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pedido',help='Pedido real: episódio, quantidade, formato e destino; ou revisão explícita de um corte.')
    p.add_argument('--modelo-editor',default='gpt-6-astra',help='Modelo Codex anunciado no catálogo do seu T3.')
    p.add_argument('--verificar',action='store_true',help='Verifica CLI e arquivos, sem iniciar edição.')
    a=p.parse_args()
    cli=Path.home()/'.t3'/'bin'/'t3.cmd'
    if not cli.is_file():raise ValueError('T3 CLI não encontrada. Abra o T3 Code para registrar o comando t3.')
    for name in ['AGENTS.md','Fluxo_T3_VOXCOM/OPERAR_NO_T3.txt','Fluxo_T3_VOXCOM/PROMPT_REVISOR_NATIVO.txt']:
        if not (ROOT/name).is_file():raise ValueError('Instrução ausente: '+name)
    if a.verificar:
        subprocess.run([str(cli),'--version'],cwd=ROOT,check=True)
        print('Raiz e instruções presentes. Nenhuma thread ou edição iniciada.')
        return
    if not a.pedido:p.error('Use --pedido com a tarefa, ou --verificar.')
    prompt=(
        'Execute o fluxo VOXCOM neste projeto. Leia AGENTS.md, COMECE_AQUI.txt, '
        'FORMULA_EDITORIAL_2026-11-09.txt, FORMATOS_VIGENTES.txt, YouTube/LEIA_PRIMEIRO.md '
        'e Fluxo_T3_VOXCOM/OPERAR_NO_T3.txt e Fluxo_T3_VOXCOM/CICLO_REVISAO.txt. Codex é o editor/coordenador; Gemini '
        'pelo Antigravity revisa usando WAVs anexados NATIVAMENTE e cópias que '
        'preservam todos os quadros. Use preparar_midia.py e o portão qa.py. '
        'Depois de cada parecer rode retorno_editor.py e processe o retorno. '
        'Trabalhe um corte/janela de cada vez, salvando cobertura e IDs para retomada. '
        'Descubra modelo Gemini atual no catálogo Antigravity. '
        'Corrija e reenvie versões quando houver defeitos e edição autorizada; limite de três rodadas, '
        'sem inventar aprovação e sem publicar/agendar. Não refaça lotes antigos '
        'fora do pedido. Pergunte só o que faltar para executar este pedido real.\n\n'
        'PEDIDO DO USUÁRIO:\n'+a.pedido)
    # The user's text travels in stdin, never interpolated into a shell command.
    result=subprocess.run([str(cli),'thread','start',str(ROOT),'-','--title',
        'VOXCOM cortes e revisão Gemini','--provider','codex','--model',a.modelo_editor,'--json'],
        input=prompt,text=True,encoding='utf-8',cwd=ROOT)
    if result.returncode:sys.exit(result.returncode)


if __name__=='__main__':main()
