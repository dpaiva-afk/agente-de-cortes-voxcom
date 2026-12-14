import json, subprocess, shutil, queue, threading
from pathlib import Path
class MLabs:
    def __enter__(self):
        self.process=subprocess.Popen([shutil.which("codex") or "codex","app-server"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding="utf8",creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        self.events=queue.Queue()
        def read():
            try:
                for line in self.process.stdout:self.events.put(json.loads(line))
            finally:self.events.put(None)
        threading.Thread(target=read,daemon=True).start()
        self.seq=0
        try:
            self.rpc("initialize",{"clientInfo":{"name":"painel_revisao","version":"1"},"capabilities":{"experimentalApi":True}})
            self.send({"method":"initialized"})
            self.thread=self.rpc("thread/start",{"cwd":str(Path(__file__).resolve().parents[1]),"sandbox":"workspace-write","approvalPolicy":"never","ephemeral":True})["thread"]["id"]
            return self
        except Exception:
            self.__exit__();raise
    def send(self,data):
        self.process.stdin.write(json.dumps(data)+"\n");self.process.stdin.flush()
    def rpc(self,method,params):
        self.seq+=1;self.send({"id":self.seq,"method":method,"params":params})
        while True:
            event=self.events.get(timeout=150)
            if event is None:raise RuntimeError("Conexão local com o mLabs encerrada.")
            if event.get("id")==self.seq and ("result" in event or "error" in event):
                if "error" in event:raise RuntimeError(str(event["error"])[:500])
                return event["result"]
    def call(self,tool,**args):
        result=self.rpc("mcpServer/tool/call",dict(threadId=self.thread,server="mlabs",tool=tool,arguments=args))
        body=result.get("content",[])
        if result.get("isError"):raise ValueError(str(body)[:450])
        return json.loads(body[0]["text"])
    def __exit__(self,*args):
        self.process.terminate();self.process.wait(timeout=10)
