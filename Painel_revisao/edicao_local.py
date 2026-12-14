from pathlib import Path
import json, re, subprocess, unicodedata
ROOT=Path(__file__).resolve().parents[1]
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))
def try_music(folder,job):
    text=norm(job["instruction"].strip()).rstrip(".!")
    swap=re.fullmatch(r"(?:troque|trocar|mude|mudar|substitua) (?:a )?(?:musica|trilha)(?: de fundo)?[, ]+(?:por |coloque |para )?(?:algo |outra |uma |mais )*(?:motivacional|inspiradora)(?: (?:do acervo|da biblioteca|mas da pasta que vc ja tem de musicas que mandei))?",text)
    volume=re.fullmatch(r"(abaixe|baixe|diminua|aumente|suba) (?:um pouco |levemente )?(?:o volume d[ao] |a )?(?:musica|trilha)(?: de fundo)?(?: um pouco| levemente)?",text)
    if not (swap or volume) or job.get("second") is not None:return None
    q=folder/"projeto";edl_path=q/"edl.json";mix_path=q/"mixagem.json"
    if not edl_path.exists() or not mix_path.exists():return None
    edl=json.loads(edl_path.read_text(encoding="utf-8-sig"));mix=json.loads(mix_path.read_text(encoding="utf-8-sig"))
    song=ROOT/edl["musica"]["arquivo"]; ff=str(ROOT/"Ferramentas/ffmpeg.exe")
    duration=sum(x["saida_segundos"]-x["entrada_segundos"] for x in edl["segmentos"])
    plan_path=folder.parent/"projeto/plano_edicao.json"
    plan=json.loads(plan_path.read_text(encoding="utf8")) if plan_path.exists() else []
    item=next((x for x in plan if (ROOT/x["pasta"]).resolve()==folder.resolve()),{})
    start=item.get("musica_inicio",0)
    if swap:
        choices=[s for s in (ROOT/"Musicas").rglob("*.mp3") if any(k in norm(s.stem) for k in ("inspiring","fighter (instrumental)","motivational","humans")) and s!=song]
        used={x.get("musica") for x in plan}
        song=min(choices,key=lambda s:(s.relative_to(ROOT).as_posix() in used,s.name))
        proc=subprocess.run([ff,"-ss",str(start),"-i",str(song),"-t",str(duration),"-af","volumedetect","-f","null","-"],capture_output=True,check=True)
        stats={k:float(re.search(k+rb"_volume: ([-.0-9]+) dB",proc.stderr)[1]) for k in (b"mean",b"max")}
        mix["musica"]={k.decode():v for k,v in stats.items()}
        gain=mix["voz"]["mean"]+mix["voz_ganho_db"]-mix.get("alvo_diferenca_media_db",18)-stats[b"mean"]
    else:gain=mix["musica_ganho_db"]+(2 if volume[1] in ("aumente","suba") else -2)
    video=folder/"corte_editado.mp4";tmp=q/("mix_"+job["token"]+".mp4")
    filters=f"[1:a]volume={mix['voz_ganho_db']}dB[v];[2:a]volume={gain}dB,afade=t=in:d=0.25,afade=t=out:st={max(0,duration-.5)}:d=0.5[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]"
    subprocess.run([ff,"-v","error","-y","-i",str(video),"-i",str(q/"voz.wav"),"-stream_loop","-1","-ss",str(start),"-i",str(song),"-filter_complex",filters,"-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(duration),"-movflags","+faststart",str(tmp)],check=True)
    subprocess.run([ff,"-v","error","-xerror","-i",str(tmp),"-map","0:a","-f","null","-"],check=True)
    tmp.replace(video)
    track=song.relative_to(ROOT).as_posix();mix["musica_ganho_db"]=gain;edl["musica"].update(arquivo=track,ganho_db=gain)
    files=[(edl_path,edl),(mix_path,mix)]
    if item:item["musica"]=track;files.append((plan_path,plan))
    manifest=folder.parent/"delivery_manifest.json"
    if manifest.exists():
        data=json.loads(manifest.read_text(encoding="utf-8-sig"))
        for cut in data["cortes"]:
            if (folder.parent/cut["pasta"]).resolve()==folder.resolve():cut["trilha_instagram"]=track
        files.append((manifest,data))
    for path,data in files:path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
    return "Pronto para rever","Trilha atualizada: "+song.stem,[]
