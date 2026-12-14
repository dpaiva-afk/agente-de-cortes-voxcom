from datetime import datetime, timedelta, timezone
import json,time,urllib.request,hashlib
TZ=timezone(timedelta(hours=-3))
def scheduled(m,profile,start,end):
    args=dict(profileId=profile,startDate=start,endDate=end,limit=100)
    while True:
        page=m.call("list_scheduled_posts",**args)
        yield from page["schedules"]
        part=page.get("responsePage") or {}
        if part.get("hasMore"):
            args["responseCursor"]=part["nextCursor"];continue
        args.pop("responseCursor",None)
        cursor=page.get("nextCursor")
        if not cursor:break
        args["cursor"]=cursor

def calendar_worker(panel):
    from mlabs_local import MLabs
    while True:
        try:
            profile=next(iter(panel.plan.values()))["profile"]
            now=datetime.now(TZ);start=now.replace(hour=0,minute=0,second=0,microsecond=0);end=start+timedelta(days=14)
            rows=[]
            with MLabs() as m:
                for offset in range(0,14,2):
                    a=start+timedelta(days=offset);b=a+timedelta(days=2,microseconds=-1)
                    rows.extend([x["scheduledAt"],x["channelSourceKey"]] for x in scheduled(m,profile,a.isoformat(),b.isoformat()))
            path=panel.db.parent/"agenda_grade.json";tmp=path.with_suffix(".tmp")
            tmp.write_text(json.dumps(dict(profile=profile,start=str(start.date()),end=str((end-timedelta(days=1)).date()),checked=now.isoformat(),rows=rows)),encoding="utf8");tmp.replace(path)
        except Exception as exc:print("Consulta de agenda:",type(exc).__name__,flush=True)
        time.sleep(120)

def availability(panel,db,key,cfg):
    path=panel.db.parent/"agenda_grade.json"
    if not path.exists():return {}
    data=json.loads(path.read_text(encoding="utf-8-sig"))
    if data["profile"]!=cfg.get("profile"):return {}
    now=datetime.now(TZ)
    if abs((now-datetime.fromisoformat(data["checked"].replace("Z","+00:00"))).total_seconds())>600:return {}
    days=set()
    approved_days=[]
    for other in panel.cards:
        if key==other:continue
        item=panel.config(other,db)
        guest=lambda k: str(panel.cards[k].get("convidado","")).strip().casefold()
        if item.get("profile")!=cfg.get("profile") or (guest(key) and guest(other) and guest(key)!=guest(other)):continue
        row=db.execute("select status,job from cards where id=?",(other,)).fetchone()
        date=item.get("date")
        if row["status"] in ("Na fila","Agendando") and row["job"]:
            date=json.loads(row["job"]).get("date") or date
        if date:
            local_day=datetime.fromisoformat(date.replace("Z","+00:00")).astimezone(TZ).date()
            days.add(local_day)
            job=json.loads(row["job"] or "{}")
            if item.get("posts") or (job.get("action")=="schedule" and row["status"] in ("Na fila","Agendando","Agendado")):
                approved_days.append(local_day)
    if approved_days:
        cfg["suggestFrom"]=(max(approved_days)+timedelta(days=1)).isoformat()
    occupied={}
    for dt,ch in data["rows"]:
        t=datetime.fromisoformat(dt.replace("Z","+00:00")).astimezone(TZ).strftime("%Y-%m-%dT%H:%M")
        occupied.setdefault(t,[]).append(ch)
    slots={}
    day=now.date()
    while day.isoformat()<=data["end"]:
        if day not in days:
            for clock in cfg["slots"]:
                stamp=day.isoformat()+"T"+clock
                if datetime.fromisoformat(stamp).replace(tzinfo=TZ)>now:slots[stamp]=occupied.get(stamp,[])
        day+=timedelta(days=1)
    return slots

def upload(m,file,channels,mime):
    with file.open("rb") as f:digest=hashlib.file_digest(f,"sha256").hexdigest()
    u=m.call("prepare_media_upload",filename=file.name,sizeBytes=file.stat().st_size,sha256=digest,channels=channels,mimeType=mime)
    with file.open("rb") as f:
        headers={**u["headers"],"Content-Length":str(file.stat().st_size)}
        req=urllib.request.Request(u["uploadUrl"],data=f,headers=headers,method="PUT")
        with urllib.request.urlopen(req,timeout=300) as res:res.read()
    for i in range(100):
        result=m.call("get_media_upload",uploadId=u["uploadId"])
        if result["state"]=="completed":return result["media"]
        if result["state"] not in ("pending","processing"):raise ValueError("Falha ao processar a mídia.")
        time.sleep(2)
    raise ValueError("Upload pendente no mLabs.")

def new_schedule(m,folder,cfg,job,caption):
    profile=cfg["profile"];channels=job["channels"];date=job["date"]
    def check():
        t=datetime.fromisoformat(date)
        if t<=datetime.now(TZ):raise ValueError("O horário já passou.")
        for x in scheduled(m,profile,(t-timedelta(seconds=1)).isoformat(),(t+timedelta(seconds=59)).isoformat()):
            if x["channelSourceKey"] in channels and datetime.fromisoformat(x["scheduledAt"].replace("Z","+00:00")).replace(second=0,microsecond=0)==t.replace(second=0,microsecond=0):raise ValueError("Vaga ocupada no mLabs. Escolha outra no calendário.")
    check();collabs=[]
    for handle in job["collabs"]:
        matches=m.call("search_social_users",profileId=profile,channelSourceKey="instagram_reels",q="@"+handle)["results"]
        user=next((u for u in matches if u["username"].casefold()==handle.casefold()),None)
        if not user:raise ValueError("Colaborador não encontrado: @"+handle)
        collabs.append(dict(channelSourceKey="instagram_reels",collabName=handle,collabId=user["collabId"]))
    media=upload(m,folder/"corte_editado.mp4",channels,"video/mp4")
    image=upload(m,folder/"capa_reels.png",channels,"image/png");check()
    scheduled_posts=m.call("create_post",profileId=profile,channels=channels,scheduledAt=date,status="scheduled",content=caption,videoObjects=[dict(videoId=media["videoId"],imageId=image["imageId"],position=0)],collabs=collabs,requestId=job["token"])["schedules"]
    posts=[dict(id=x["id"],channel=x["channelSourceKey"],url=x["scheduleLink"]["url"]) for x in scheduled_posts if x["status"]=="scheduled" and datetime.fromisoformat(x["scheduledAt"].replace("Z","+00:00"))==datetime.fromisoformat(date)]
    if {p["channel"] for p in posts}!=set(channels):raise ValueError("Confirmação parcial. Confira a agenda antes de reenviar.")
    job["verified"]=dict(date=date,posts=posts,channels=channels,collabs=job["collabs"])
    return "Agendado","Confirmado no mLabs.",[p["url"] for p in posts]
