"""Registra só a ponte de mídia no perfil privado do Antigravity usado pelo T3."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument('perfil', type=Path)
    args = p.parse_args()
    profile = args.perfil.resolve()
    allowed = (Path.home() / '.t3' / 'userdata' / 'providers' / 'antigravity').resolve()
    if not profile.is_relative_to(allowed) or profile == allowed or not (profile/'antigravity-acp').is_dir():
        raise ValueError('Perfil Antigravity T3 inválido.')
    dest = profile / 'config' / 'mcp_config.json'
    config = json.loads(dest.read_text(encoding='utf-8-sig')) if dest.exists() else {'mcpServers':{}}
    if not isinstance(config.get('mcpServers'), dict):
        raise ValueError('Configuração existente não pode ser mesclada com segurança.')
    config['mcpServers']['voxcom-media'] = {
        'command': str(ROOT/'.venv'/'Scripts'/'python.exe'),
        'args': [str(ROOT/'Fluxo_T3_VOXCOM'/'media_mcp.py')],
    }
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
        dest.with_suffix(f'.backup-{stamp}.json').write_bytes(dest.read_bytes())
    dest.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Ponte voxcom-media registrada no perfil privado do T3; demais servidores preservados.')


if __name__=='__main__': main()
