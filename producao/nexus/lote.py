from pathlib import Path
import json,sys,subprocess
from produzir import PLAN,P,R,SRC,make
from conferir import technical
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
cards=[];panel={}
for c in PLAN:
 d=R/c['pasta']
 if not (d/'projeto/qa_tecnico.json').exists():
  make(c);technical(c)
 e=json.loads((d/'projeto/edl.json').read_text(encoding='utf8'))
 cards.append(dict(numero=c['id'],codigo='N%02d'%c['id'],titulo_de_trabalho=c['tema'],pasta=c['pasta'],convidado='Marcelo Bissuh',formato=8,fonte=str(SRC),trechos_do_bruto=c['intervalos'],duracao_final_seg=e['duracao_final_seg'],trilha_instagram=e['musica'],participacao_hosts=c['hosts'],arquivos_projeto=dict(edl='projeto/edl.json',voz_sem_trilha='projeto/voz.wav',legendas='projeto/legendas.ass'),estado='previa_para_revisao'))
 panel[str(c['id'])]=dict(caption=c['caption'],status='Para revisar',posts=[],collabs=[],date=None)
if len(cards)!=13:sys.exit(0)
save(R/'delivery_manifest.json',dict(programa='Nexus Talk',episodio='Marcelo Bissuh',formato=8,cortes=cards));save(P/'painel.json',panel)

