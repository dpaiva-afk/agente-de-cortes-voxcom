"""Painel local. Uso: python Painel_revisao/painel.py entregas/LOTE"""
from grade import availability, calendar_worker, new_schedule, TZ
from mlabs_local import MLabs
import argparse
import hashlib
import json
import mimetypes
import os
import re
import shutil
import sqlite3
import subprocess
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BUSY = {"Na fila", "Editando", "Agendando"}
CHANNELS = ("facebook","instagram_reels","tiktok_business")

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

class Panel:
    def __init__(self, batch):
        self.batch = batch.resolve()
        manifest = load(batch / "delivery_manifest.json")
        self.cards = {str(c["numero"]): c for c in manifest["cortes"]}
        config = batch / "projeto/painel.json"
        overrides = load(config) if config.exists() else {}
        programs = load(Path(__file__).with_name("programas.json"))
        self.plan = {}
        for key in self.cards:
            custom = overrides.get(key, {})
            name = custom.get("profileName", manifest.get("programa", "")).strip().casefold()
            defaults = {}
            for profile_name, program in programs.items():
                if name in {alias.casefold() for alias in [profile_name, *program["aliases"]]}:
                    defaults = {field: program[field] for field in ("profile", "channels", "slots")}
                    defaults["profileName"] = profile_name
                    break
            self.plan[key] = {**defaults, **custom}
        config.parent.mkdir(exist_ok=True)
        self.db = batch / "projeto/revisao.sqlite"
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS cards(id TEXT PRIMARY KEY, caption TEXT, status TEXT, version INTEGER, job TEXT, note TEXT, links TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS confirmed_plans(id TEXT PRIMARY KEY,data TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS confirmed_dates(id TEXT PRIMARY KEY,date TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS revisoes_ativas(id TEXT PRIMARY KEY,card TEXT NOT NULL)")
            for revision in db.execute("SELECT id,card FROM revisoes_ativas"):
                self.cards[revision["id"]] = json.loads(revision["card"])
            for key in self.cards:
                cfg = self.plan.get(key, {})
                db.execute("INSERT OR IGNORE INTO cards VALUES(?,?,?,0,'','','[]')",
                           (key,cfg.get("caption",""),cfg.get("status","Para revisar")))
            db.execute("UPDATE cards SET status='Conferir execução', note='O painel reiniciou durante a execução. Confira o resultado antes de reenviar.' WHERE status IN ('Editando','Agendando')")
    def config(self,key,db):
        cfg=dict(self.plan.get(key,{}))
        row=db.execute("SELECT date FROM confirmed_dates WHERE id=?",(key,)).fetchone()
        if row: cfg["date"]=row["date"]
        confirmed=db.execute("SELECT data FROM confirmed_plans WHERE id=?",(key,)).fetchone()
        if confirmed: cfg.update(json.loads(confirmed["data"]))
        cfg.setdefault("channels",[])
        cfg.setdefault("collabs",[])
        cfg.setdefault("slots",[])
        return cfg
    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.db, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()
    def folder(self,key):
        folder=(self.batch / self.cards[key]["pasta"]).resolve()
        if not folder.is_relative_to(self.batch): raise ValueError("Pasta inválida")
        return folder
    def state(self):
        with self.connect() as db:
            rows=db.execute("SELECT * FROM cards ORDER BY CAST(id AS INTEGER)").fetchall()
            plans={r["id"]:self.config(r["id"],db) for r in rows}
            for key,cfg in plans.items():cfg["calendar"]=availability(self,db,key,cfg)
        return [dict(id=r["id"], title=self.cards[r["id"]]["titulo_de_trabalho"],caption=r["caption"],
                     status=r["status"],version=r["version"],note=r["note"],plan=plans[r["id"]],
                     links=json.loads(r["links"]),mediaVersion=(self.folder(r["id"])/"corte_editado.mp4").stat().st_mtime_ns.__str__()) for r in rows]
    def change(self,key,data):
        op=data["action"]
        if op not in {"caption","edit","schedule"}: raise ValueError("Ação inválida")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            r=db.execute("SELECT * FROM cards WHERE id=?",(key,)).fetchone()
            if not r or r["version"]!=data.get("version"): raise ValueError("O cartão mudou. Atualize e confira.")
            if r["status"] in BUSY: raise ValueError("Este corte já está na fila.")
            caption=str(data.get("caption",r["caption"])).strip()
            cfg=self.config(key,db)
            date=cfg.get("date")
            if op=="schedule":
                if cfg.get("status")=="Publicado" or r["status"]=="Publicado":raise ValueError("Este corte já foi publicado.")
                mode=data.get("mode","existing")
                if mode not in {"existing","regular","extra"}:raise ValueError("Modo inválido.")
                if mode=="regular":
                    if not cfg["slots"]:raise ValueError("Grade habitual indisponível.")
                    stamp=data.get("local")
                    options=availability(self,db,key,cfg)
                    if stamp not in options or set(options[stamp]).intersection(data.get("channels",[])):raise ValueError("Vaga indisponível. Atualize o calendário.")
                    date=datetime.fromisoformat(stamp).replace(tzinfo=TZ).isoformat()
                if mode=="extra":
                    local=datetime.strptime(data["local"],"%Y-%m-%dT%H:%M")
                    date=local.replace(tzinfo=timezone(timedelta(hours=-3))).isoformat()
                channels=data.get("channels",cfg["channels"])
                if not isinstance(channels,list) or not channels or any(c not in CHANNELS for c in channels):
                    raise ValueError("Selecione pelo menos uma rede disponível.")
                channels=list(dict.fromkeys(channels))
                handles=data.get("collabs",cfg["collabs"]) if "instagram_reels" in channels else []
                if not isinstance(handles,list): raise ValueError("Lista de colaboradores inválida.")
                handles=list(dict.fromkeys(str(h).strip().lstrip("@").lower() for h in handles))
                if len(handles)>3 or any(not re.fullmatch(r"[a-z0-9._]{1,30}",h) for h in handles):
                    raise ValueError("Informe até três @ válidos do Instagram.")
                different=set(channels)!=set(cfg["channels"]) or set(handles)!=set(cfg["collabs"])
                if not caption or not cfg.get("channels") or not cfg.get("profile") or (not date and mode!="regular"):
                    raise ValueError("Preencha a legenda e configure a programação deste corte no lote.")
                if date and datetime.fromisoformat(date.replace("Z","+00:00"))<=datetime.now(timezone.utc):
                    raise ValueError("A data programada já passou.")
                if date and r["status"] in {"Publicado","Agendado"} and not different and caption==r["caption"] and cfg.get("date") and datetime.fromisoformat(date.replace("Z","+00:00"))==datetime.fromisoformat(cfg["date"].replace("Z","+00:00")): raise ValueError("Este corte já foi programado.")
            instruction=str(data.get("instruction","")).strip()
            if op=="edit" and not instruction: raise ValueError("Escreva o ajuste.")
            second=None if data.get("second") is None else float(data["second"])
            if second is not None and not 0 <= second <= 86400: raise ValueError("Tempo inválido.")
            status="Para revisar" if op=="caption" else "Na fila"
            job=json.dumps(dict(action=op,instruction=instruction,second=second,date=date,token=uuid.uuid4().hex),ensure_ascii=False)
            if op=="schedule":
                job=json.dumps(dict(json.loads(job),channels=channels,collabs=handles,mode=mode,previous=cfg),ensure_ascii=False)
            db.execute("UPDATE cards SET caption=?,status=?,version=version+1,job=?,note='' WHERE id=?",(caption,status,job,key))
    def worker(self):
        while True:
            with self.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                row=db.execute("SELECT * FROM cards WHERE status='Na fila' ORDER BY rowid LIMIT 1").fetchone()
                if row:
                    job=json.loads(row["job"])
                    db.execute("UPDATE cards SET status=?,version=version+1 WHERE id=?",("Editando" if job["action"]=="edit" else "Agendando",row["id"]))
            if not row:
                threading.Event().wait(1);continue
            try:
                status,note,links=self.run_job(row,job)
            except Exception as exc:
                status,note,links="Precisa de atenção",str(exc)[:1200],[]
            with self.connect() as db:
                if job.get("replacement"):
                    revision = job["replacement"]
                    db.execute("INSERT OR REPLACE INTO revisoes_ativas VALUES(?,?)",(row["id"],json.dumps(revision["card"])))
                    db.execute("UPDATE cards SET caption=? WHERE id=?",(revision["caption"],row["id"]))
                    self.cards[row["id"]] = revision["card"]
                if status=="Agendado" and job.get("date"):
                    if job.get("verified"):
                        db.execute("INSERT OR REPLACE INTO confirmed_plans VALUES(?,?)",(row["id"],json.dumps(job["verified"])))
                    db.execute("INSERT OR REPLACE INTO confirmed_dates VALUES(?,?)",(row["id"],job["date"]))
                db.execute("UPDATE cards SET status=?,note=?,links=?,version=version+1 WHERE id=?",(status,note,json.dumps(links),row["id"]))
    def run_job(self,row,job):
        key=row["id"];folder=self.folder(key);cfg=dict(self.plan.get(key,{}))
        cfg.update(job.get("previous",{}))

        if job.get("date"):cfg["date"]=job["date"]
        for field in ("channels","collabs"):
            if field in job:cfg[field]=job[field]
        log=self.db.parent/"pedidos_revisao"/job["token"];log.mkdir(parents=True)
        files=[folder/name for name in ("corte_editado.mp4","capa_reels.png")]
        def fingerprint():
            sums=[]
            for file in files:
                with file.open("rb") as stream:
                    sums.append(hashlib.file_digest(stream,"sha256").hexdigest())
            return sums
        if job["action"]=="schedule" and not cfg.get("posts"):
            with MLabs() as m:return new_schedule(m,folder,cfg,job,row["caption"])
        if job['action']=='edit':
            from substituir import requested, run
            if requested(job["instruction"]):
                replacement = run(self,key,job,log)
                if replacement:
                    job["replacement"] = replacement
                    return "Pronto para rever","Novo trecho, capa e legenda disponíveis para revisão.",[]
            from ajuste_visual import try_visual
            visual=try_visual(folder,job,log)
            if visual:return visual
            from edicao_local import try_music
            edited=try_music(folder,job)
            if edited:return edited
        before=fingerprint()
        if job["action"]=="edit":
            task="Edite apenas este corte local e seus arquivos de entrega. Confira o resultado e deixe para revisão humana. Nunca agende, publique ou altere outros cortes. "+("Ajuste geral do corte. " if job.get("second") is None else f"Ponto de referência: {job['second']} segundos. ")+job["instruction"]
        else:
            task=("O operador clicou Aprovar e agendar neste corte e autorizou somente a programação especificada. "
                  f"Modo de horário: {job.get('mode','existing')}. Em existing com registros existentes, leia os IDs no mLabs e preserve o horário real atual mesmo que o plano local esteja desatualizado. Se as redes divergirem, pare e explique. "
                  "Em regular, consulte agora o calendário completo paginado do perfil no mLabs. A partir de agora em Brasília, percorra as datas e os slots habituais do plano em ordem cronológica. Escolha o primeiro horário futuro livre simultaneamente nas redes selecionadas, respeitando as restrições do lote. Se o período estiver cheio, avance a consulta. Em caso de disputa, releia e tente a próxima vaga. Se a leitura falhar, pare sem escrever. "
                  "As redes e colaboradores selecionados são a lista final. Antes de qualquer escrita, localize todos os registros deste corte, confirme o perfil e resolva cada @ exato com search_social_users. Se algum não resolver, pare e informe. "
                  "Atualize os registros das redes selecionadas; crie somente as redes selecionadas ausentes. Retire da agenda somente registros futuros deste mesmo corte e perfil em redes desmarcadas após confirmar as selecionadas. Nunca apague publicação já publicada. Ao limpar colaboradores, confirme a remoção pelo campo Colaborador no Reels. "
                  "Além de links, devolva date em ISO com fuso e posts como lista de objetos id (ext_ real), channel e url conferidos no mLabs. "
                  "Use o MCP mLabs. Confira se a data e hora escolhidas estão livres em todos os canais; se outro post ocupar o horário, informe o conflito sem remanejar terceiros. Consulte a agenda atual dos canais. Se já houver registros correspondentes, atualize os mesmos IDs com os arquivos da pasta e a legenda aprovada. "
                  "Nunca duplique nem substitua publicação já publicada ou alheia. Em conflito ou falha ambígua, confira o calendário e reporte. "
                  "Use a capa e o vídeo locais e os colaboradores no Reels. Confira após a escrita todos os canais, mídia, data, legenda e colaboradores. "
                  "Devolva links reais dos agendamentos confirmados. Plano e legenda: "+json.dumps([cfg,row["caption"]],ensure_ascii=False))
        prompt=f"Raiz do projeto: {ROOT}. Lote: {self.batch}. Pasta específica: {folder}. Leia AGENTS.md. {task}\nResponda em JSON com ok (booleano), resumo em português e links (lista de URLs)."
        result=log/"resultado.txt"
        command=[shutil.which("codex") or "codex","exec","--skip-git-repo-check","--sandbox","workspace-write","--cd",str(ROOT),"-o",str(result),"-"]
        with (log/"execucao.log").open("wb") as output:
            run=subprocess.run(command,input=prompt.encode("utf8"),stdout=output,stderr=subprocess.STDOUT,timeout=7200,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if run.returncode or not result.exists(): raise ValueError(f"O executor encerrou sem confirmação. Consulte {log.name}/execucao.log.")
        raw=result.read_text(encoding="utf8").strip().removeprefix("```json").removesuffix("```").strip()
        report=json.loads(raw);note=str(report["resumo"])
        if report.get("ok") is not True: raise ValueError(note)
        if job["action"]=="edit":
            if before==fingerprint(): raise ValueError("O executor respondeu, mas o vídeo e a capa continuam iguais. "+note)
            return "Pronto para rever",note,[]
        links=[s for s in report.get("links",[]) if re.fullmatch(r"https://publish\.mlabs\.io/schedule/\d+/edit",s)]
        if len(set(links))!=len(cfg["channels"]): raise ValueError("Confirmação incompleta no mLabs. "+note)
        posts=report.get("posts",[])
        if (len(posts)!=len(links) or {v["channel"] for v in posts}!=set(cfg["channels"])
                or {v["url"] for v in posts}!=set(links) or any(not str(v["id"]).startswith("ext_") for v in posts)):
            raise ValueError("Confira os registros por rede no mLabs. "+note)
        verified_date=datetime.fromisoformat(report["date"].replace("Z","+00:00"))
        if verified_date.tzinfo is None:raise ValueError("Horário do mLabs sem fuso.")
        job["date"]=verified_date.isoformat()
        job["verified"]=dict(date=job["date"],posts=posts,channels=cfg["channels"],collabs=cfg["collabs"])
        return "Agendado",note,links

def serve(panel,port):
    host=f"127.0.0.1:{port}"
    class Handler(BaseHTTPRequestHandler):
        def reply(self,value,code=200):
            b=json.dumps(value,ensure_ascii=False).encode()
            self.send_response(code);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(b)
        def do_POST(self):
            if self.headers.get("Host")!=host or self.headers.get("Origin")!="http://"+host or self.headers.get_content_type()!="application/json":return self.send_error(403)
            m=re.fullmatch(r"/cards/(\d+)",self.path)
            if not m:return self.send_error(404)
            try:
                size=int(self.headers.get("Content-Length",0))
                if not 0<size<=32000:raise ValueError("Pedido muito longo.")
                panel.change(m[1],json.loads(self.rfile.read(size)));self.reply({"ok":True})
            except (ValueError,KeyError,TypeError) as exc:self.reply({"error":str(exc)},409)
        def do_GET(self):
            if self.headers.get("Host")!=host:return self.send_error(403)
            path=urlsplit(self.path).path
            if path=="/cards":return self.reply(panel.state())
            if path=="/":f=Path(__file__).with_name("index.html")
            else:
                m=re.fullmatch(r"/media/(\d+)/(video|capa)",path)
                if not m or m[1] not in panel.cards:return self.send_error(404)
                f=panel.folder(m[1])/("corte_editado.mp4" if m[2]=="video" else "capa_reels.png")
            if not f.is_file():return self.send_error(404)
            size=f.stat().st_size;start,end=0,size-1
            header=self.headers.get("Range")
            if header:
                r=re.fullmatch(r"bytes=(\d+)-(\d*)",header)
                if not r:return self.send_error(416)
                start=int(r[1]);end=min(end,int(r[2])) if r[2] else end
                if start>end:return self.send_error(416)
            self.send_response(206 if header else 200)
            if header:self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
            self.send_header("Accept-Ranges","bytes");self.send_header("Content-Type",mimetypes.guess_type(f.name)[0] or "application/octet-stream")
            self.send_header("Content-Length",str(end-start+1));self.end_headers()
            try:
                with f.open("rb") as stream:
                    stream.seek(start);remaining=end-start+1
                    while remaining:
                        block=stream.read(min(remaining,262144))
                        if not block:break
                        self.wfile.write(block);remaining-=len(block)
            except (ConnectionError,OSError):pass
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    threading.Thread(target=calendar_worker,args=(panel,),daemon=True).start()
    threading.Thread(target=panel.worker,daemon=True).start()
    server.serve_forever()

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("batch",type=Path);parser.add_argument("--port",type=int,default=8876)
    args=parser.parse_args()
    lockdir=args.batch.resolve()/"projeto"
    lockdir.mkdir(exist_ok=True)
    with (lockdir/"painel.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name=="nt":
                import msvcrt
                msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:
            parser.exit(1,"Este lote já tem um painel em execução.\n")
        serve(Panel(args.batch),args.port)

