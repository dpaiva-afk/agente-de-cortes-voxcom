"""Testes de consistência com fixtures efêmeras; não cria entregas do usuário."""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path
import qa


def main():
    original_root=qa.ROOT
    with tempfile.TemporaryDirectory(prefix='voxcom_portao_') as temp:
        qa.ROOT=Path(temp);cut=qa.ROOT/'entregas'/'fixture';cut.mkdir(parents=True)
        for name in qa.FILES:
            p=cut/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'fixture temporaria de teste')
        (qa.ROOT/'bruto.mp4').write_bytes(b'fixture');(qa.ROOT/'musica.wav').write_bytes(b'fixture')
        edl={'formato':6,'fonte':'bruto.mp4','musica':{'arquivo':'musica.wav','ganho_db':-16},
             'segmentos':[{'entrada_segundos':1,'saida_segundos':5}]}
        (cut/'projeto/edl.json').write_text(json.dumps(edl))
        def run(action):
            sys.argv=['qa.py',action,str(cut)]
            with contextlib.redirect_stdout(io.StringIO()):return qa.main()
        assert run('preparar')==0
        folder=cut/'projeto/qa_gemini';pkg=qa.read(folder/'pacote.json')
        aud=folder/'audio.wav';aud.write_bytes(b'fixture audio')
        vid=folder/'quadros.mp4';vid.write_bytes(b'fixture video')
        plan={'video_sha256':pkg['hashes']['corte_editado.mp4'],'frames_fonte_total':120,'duracao_final_segundos':4,
              'audio_nativo':[{'path':aud.relative_to(qa.ROOT).as_posix(),'sha256':qa.digest(aud)}],
              'copias_temporais':[{'path':vid.relative_to(qa.ROOT).as_posix(),'sha256':qa.digest(vid)}]}
        pp=folder/'plano.json';pp.write_text(json.dumps(plan))
        pkg.update(plano_midia=pp.relative_to(qa.ROOT).as_posix(),plano_midia_sha256=qa.digest(pp))
        (folder/'pacote.json').write_text(json.dumps(pkg))
        report={'modelo_documental_nao_e_revisao':False,'estado':'aprovado_para_revisao_humana',
                'provedor':'antigravity','modelo':'gemini-fixture','data_utc':'TESTE',
                'hashes':pkg['hashes'],'cobertura':dict.fromkeys(qa.CHECKS,True),
                'evidencias':{'meio_audio':'fixture nativa','meio_video':'fixture temporal',
                             'meio_animacao':'fixture todos quadros','intervalos_final_segundos':[[0,4]],
                             'segmentos_bruto_verificados':[0],'duracao_final_segundos':4},
                'transporte_validado':{'plano_midia_sha256':qa.digest(pp),
                    'audio_nativo_anexos':[dict(plan['audio_nativo'][0],attachmentId='fixture-id')],
                    'copias_temporais_inspecionadas':[plan['copias_temporais'][0]['path']],
                    'frames_fonte_inspecionados':120},'ocorrencias':[],'limitacoes':[]}
        rp=folder/'relatorio.json'
        def save():rp.write_text(json.dumps(report))
        save();assert run('conferir')==0
        report['transporte_validado']['frames_fonte_inspecionados']=119;save();assert run('conferir')==2
        report['transporte_validado']['frames_fonte_inspecionados']=120
        report['transporte_validado']['audio_nativo_anexos']=[];save();assert run('conferir')==2
        report['transporte_validado']['audio_nativo_anexos']=[dict(plan['audio_nativo'][0],attachmentId='fixture-id')]
        report['cobertura']['animacao_temporal_verificada']=False;save();assert run('conferir')==2
        report['cobertura']['animacao_temporal_verificada']=True
        report['evidencias']['intervalos_final_segundos']=[[0,1],[2,4]];save();assert run('conferir')==2
        report['evidencias']['intervalos_final_segundos']=[[0,4]];save()
        vid.write_bytes(b'alterou proxy');assert run('conferir')==2
        vid.write_bytes(b'fixture video');(cut/'corte_editado.mp4').write_bytes(b'alterou final');assert run('conferir')==2
        assert run('preparar')==0 and not rp.exists()
    qa.ROOT=original_root
    print('8 cenários OK: consistente, frame ausente, áudio sem anexo, parcial, lacuna, proxy alterado, MP4 alterado, invalidação.')


if __name__=='__main__':main()
