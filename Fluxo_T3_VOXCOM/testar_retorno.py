"""Valida retorno ao editor e bloqueios sem tocar em entregas reais."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import retorno_editor as r


def main():
    h = {'corte_editado.mp4': 'fixture'}
    pacote = {'hashes': h}
    erro = {'hashes': h, 'ocorrencias': [{'categoria': 'legenda'}]}
    assert r.decidir(h, pacote, erro, 2, 1) == 'devolver_ao_editor'
    assert r.decidir(h, pacote, erro, 2, 3) == 'limite_rodadas_revisao_humana'
    assert r.decidir({'corte_editado.mp4': 'mudou'}, pacote, erro, 0, 1) == 'versao_alterada_repreparar'
    assert r.decidir(h, pacote, {'hashes': h}, 2, 1) == 'pendente_cobertura_ou_provedor'
    assert r.decidir(h, pacote, {'hashes': h}, 0, 1) == 'apto_revisao_humana'
    with tempfile.TemporaryDirectory(prefix='voxcom_retorno_') as tmp:
        root = Path(tmp)
        cut = root / 'entregas' / 'fixture'
        folder = cut / 'projeto' / 'qa_gemini'
        folder.mkdir(parents=True)
        (folder / 'pacote.json').write_text(json.dumps(pacote))
        rp = folder / 'relatorio.json'
        rp.write_text(json.dumps(erro))
        original = rp.read_bytes()
        with patch.object(r, 'ROOT', root), patch.object(r.qa, 'snapshot', return_value=(h, {})), \
             patch.object(r.subprocess, 'run', return_value=subprocess.CompletedProcess([], 2, 'PENDENTE', '')), \
             patch.object(sys, 'argv', ['retorno_editor.py', str(cut)]), contextlib.redirect_stdout(io.StringIO()):
            assert r.main() == 2
            assert r.main() == 2
        saved = json.loads((folder / 'retorno_editor.json').read_text(encoding='utf-8'))
        assert saved['estado'] == 'devolver_ao_editor' and saved['aprovacao_humana'] is False
        assert saved['parecer_sha256'] == r.qa.digest(rp)
        assert rp.read_bytes() == original
        assert list(folder.glob('retorno_editor_anterior_*.json'))
        assert (folder / 'retorno_editor.txt').is_file()
    print('6 cenários OK: retorno, limite, versão alterada, parcial, portão e integração/arquivo original preservado.')


if __name__ == '__main__':
    main()
