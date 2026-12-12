"""NEXORA PC Agent: authenticated, localhost-first, allow-listed host control.

This service intentionally has no shell/PowerShell execution endpoint.
"""
import json, os, platform, shutil, subprocess
from pathlib import Path
from typing import Optional
import psutil
from dotenv import load_dotenv
load_dotenv(Path(__file__).with_name('.env'))
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

TOKEN=os.getenv("LIVING_AGENT_TOKEN","")
HOST=os.getenv("LIVING_AGENT_HOST","127.0.0.1")
ALLOWED_APPS=json.loads(os.getenv("LIVING_ALLOWED_APPS","{}"))
app=FastAPI(title="NEXORA PC Agent",version="0.1.0")

def authorize(value: Optional[str]):
    if not TOKEN:
        raise HTTPException(503,"Set LIVING_AGENT_TOKEN before starting the PC agent")
    if value != f"Bearer {TOKEN}":
        raise HTTPException(401,"Invalid or missing PC agent token")

class LaunchRequest(BaseModel):
    app: str = Field(min_length=1,max_length=80)

@app.get("/health")
def health(authorization: Optional[str]=Header(default=None)):
    authorize(authorization)
    return {"status":"ok","agent":"pc-agent","platform":platform.platform()}

@app.get("/capabilities")
def capabilities(authorization: Optional[str]=Header(default=None)):
    authorize(authorization)
    return {"platform":platform.system(),"actions":["system.info","process.list","disk.info","app.launch"],"apps":sorted(ALLOWED_APPS),"shell_execution":False,"admin_operations":False}

@app.get("/system")
def system_info(authorization: Optional[str]=Header(default=None)):
    authorize(authorization)
    vm=psutil.virtual_memory(); disk=shutil.disk_usage(Path.home())
    return {"hostname":platform.node(),"platform":platform.platform(),"python":platform.python_version(),"cpu_count":psutil.cpu_count(),"cpu_percent":psutil.cpu_percent(interval=0.2),"memory":{"total":vm.total,"available":vm.available,"percent":vm.percent},"home_disk":{"total":disk.total,"free":disk.free}}

@app.get("/processes")
def processes(authorization: Optional[str]=Header(default=None),limit:int=50):
    authorize(authorization)
    items=[]
    for p in psutil.process_iter(["pid","name","username","memory_info"]):
        try:
            x=p.info; items.append({"pid":x["pid"],"name":x["name"],"user":x["username"],"memory_bytes":x["memory_info"].rss if x["memory_info"] else 0})
        except (psutil.NoSuchProcess,psutil.AccessDenied): continue
    return {"items":sorted(items,key=lambda x:x["memory_bytes"],reverse=True)[:max(1,min(limit,100))]}

@app.post("/apps/launch")
def launch(req:LaunchRequest,authorization: Optional[str]=Header(default=None)):
    authorize(authorization)
    executable=ALLOWED_APPS.get(req.app)
    if not executable: raise HTTPException(403,"Application is not in the user-configured allow-list")
    path=Path(executable).expanduser()
    if not path.is_absolute() or not path.exists(): raise HTTPException(404,"Configured executable does not exist")
    subprocess.Popen([str(path)],shell=False,close_fds=True)
    return {"launched":req.app,"executable":str(path)}

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host=HOST,port=int(os.getenv("LIVING_AGENT_PORT","8765")))
