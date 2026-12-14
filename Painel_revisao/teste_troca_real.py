"""Teste de ponta a ponta com um cartão isolado e vídeos reais."""
import json,threading,uuid,time,urllib.request,hashlib,shutil,socket
from pathlib import Path
import painel
from substituir import save,read
root=painel.ROOT;source=root/'entregas/Andrea_10_2026-11-26'
batch=root/'Painel_revisao/runtime'/('verificacao_'+uuid.uuid4().hex[:8])
card=read(source/'delivery_manifest.json')['cortes'][0];c=dict(card,pasta='01')
dest=batch/'01';dest.mkdir(parents=True)
for name in ['corte_editado.mp4','capa_reels.png','projeto/edl.json']:
 (dest/name).parent.mkdir(exist_ok=True);shutil.copy2(source/card['pasta']/name,dest/name)
save(batch/'delivery_manifest.json',dict(programa='Teste local',cortes=[c]))
p=painel.Panel(batch)
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
url=f'http://127.0.0.1:{port}'
threading.Thread(target=painel.serve,args=(p,port),daemon=True).start()
time.sleep(1)
def get(path):return urllib.request.urlopen(url+path,timeout=10).read()
def digest(route):return hashlib.sha256(get('/media/1/'+route)).hexdigest()
before=[digest('video'),digest('capa')]
job=dict(action='edit',instruction='troque esse corte',version=0)
req=urllib.request.Request(url+'/cards/1',data=json.dumps(job).encode(),headers={'Content-Type':'application/json','Origin':url})
assert json.load(urllib.request.urlopen(req))['ok']
for _ in range(1000):
 row=json.loads(get('/cards'))[0]
 if row['status'] in ('Pronto para rever','Precisa de atenção'):break
 time.sleep(2)
print(batch,row['status'],row['note'],flush=True)
assert row['status']=='Pronto para rever',row['note']
assert all(x!=y for x,y in zip(before,[digest('video'),digest('capa')]))
assert row['caption'] and row['title']!=c['titulo_de_trabalho'] and not row['links']
again=painel.Panel(batch);assert again.folder('1')==p.folder('1') and again.state()[0]['caption']==row['caption']
print('PASSOU: POST, fila, substituição, título, legenda, capa, reprodução e persistência.',flush=True)
