"""Safe local control-plane APIs for memories, agents, workflows, approvals and model diagnostics.

No endpoint executes arbitrary shell commands or downloads executable/model files.
Workflow actions are deliberately allow-listed.
"""
import json
import os
import platform
import shutil
import time
import urllib.request
from datetime import datetime, timezone
from typing import Any
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from .database import connect
from .config import settings
from .brain import generate

router = APIRouter(prefix="/api")

class MemoryInput(BaseModel):
    content: str = Field(min_length=1, max_length=12000)
    kind: str = Field(default="note", max_length=40)
    tags: list[str] = Field(default_factory=list, max_length=20)

class AgentInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    instructions: str = Field(min_length=1, max_length=4000)
    enabled: bool = True

class TaskInput(BaseModel):
    agent_id: int
    prompt: str = Field(min_length=1, max_length=12000)

class WorkflowInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=1000)
    steps: list[dict[str, Any]] = Field(default_factory=list, max_length=20)

class ApprovalInput(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    details: str = Field(min_length=1, max_length=4000)

def _rows(sql: str, args: tuple = ()):
    with connect() as db:
        return [dict(row) for row in db.execute(sql, args).fetchall()]

def _one(sql: str, args: tuple = ()):
    with connect() as db:
        row = db.execute(sql, args).fetchone()
        return dict(row) if row else None

def _now():
    return datetime.now(timezone.utc).isoformat()

@router.get("/memory")
def memories(q: str = "", limit: int = 100):
    limit = max(1, min(limit, 200))
    if q.strip():
        needle = f"%{q.strip()}%"
        return {"items": _rows("SELECT * FROM memories WHERE content LIKE ? OR tags LIKE ? ORDER BY updated_at DESC LIMIT ?", (needle, needle, limit))}
    return {"items": _rows("SELECT * FROM memories ORDER BY updated_at DESC LIMIT ?", (limit,))}

@router.post("/memory")
def create_memory(item: MemoryInput):
    tags = json.dumps(item.tags)
    with connect() as db:
        cur = db.execute("INSERT INTO memories(kind,content,tags,created_at,updated_at) VALUES(?,?,?,?,?)", (item.kind, item.content.strip(), tags, _now(), _now()))
        memory_id = cur.lastrowid
    return _one("SELECT * FROM memories WHERE id=?", (memory_id,))

@router.delete("/memory/{memory_id}")
def delete_memory(memory_id: int):
    with connect() as db:
        cur = db.execute("DELETE FROM memories WHERE id=?", (memory_id,))
    if not cur.rowcount:
        raise HTTPException(404, "Memory not found")
    return {"deleted": True, "id": memory_id}

@router.get("/agents")
def agents():
    return {"items": _rows("SELECT * FROM agents ORDER BY id DESC")}

@router.post("/agents")
def create_agent(item: AgentInput):
    with connect() as db:
        cur = db.execute("INSERT INTO agents(name,instructions,enabled,created_at) VALUES(?,?,?,?)", (item.name, item.instructions, int(item.enabled), _now()))
        agent_id = cur.lastrowid
    return _one("SELECT * FROM agents WHERE id=?", (agent_id,))

@router.patch("/agents/{agent_id}")
def update_agent(agent_id: int, item: AgentInput):
    with connect() as db:
        cur = db.execute("UPDATE agents SET name=?,instructions=?,enabled=? WHERE id=?", (item.name, item.instructions, int(item.enabled), agent_id))
    if not cur.rowcount:
        raise HTTPException(404, "Agent not found")
    return _one("SELECT * FROM agents WHERE id=?", (agent_id,))

@router.post("/agent-tasks")
async def create_task(item: TaskInput):
    agent = _one("SELECT * FROM agents WHERE id=?", (item.agent_id,))
    if not agent:
        raise HTTPException(404, "Agent not found")
    if not agent["enabled"]:
        raise HTTPException(409, "Agent is disabled")
    with connect() as db:
        cur = db.execute("INSERT INTO agent_tasks(agent_id,prompt,status,created_at) VALUES(?,?,?,?)", (item.agent_id, item.prompt, "running", _now()))
        task_id = cur.lastrowid
    try:
        answer, model, mode = await generate([
            {"role": "system", "content": "You are a bounded NEXORA specialist agent. Follow the agent instructions. Do not claim to execute tools or actions. Ask for approval for consequential actions.\nAgent instructions: " + agent["instructions"]},
            {"role": "user", "content": item.prompt},
        ])
        with connect() as db:
            db.execute("UPDATE agent_tasks SET status=?,result=?,model=? WHERE id=?", ("completed", answer, model, task_id))
    except Exception as exc:
        with connect() as db:
            db.execute("UPDATE agent_tasks SET status=?,result=? WHERE id=?", ("failed", str(exc)[:1000], task_id))
        raise HTTPException(502, "Agent inference failed; inspect model configuration") from exc
    return _one("SELECT * FROM agent_tasks WHERE id=?", (task_id,))

@router.get("/agent-tasks")
def tasks():
    return {"items": _rows("SELECT t.*,a.name agent_name FROM agent_tasks t JOIN agents a ON a.id=t.agent_id ORDER BY t.id DESC LIMIT 100")}

@router.get("/workflows")
def workflows():
    items = _rows("SELECT * FROM workflows ORDER BY id DESC")
    for item in items:
        item["steps"] = json.loads(item["steps"])
    return {"items": items}

@router.post("/workflows")
def create_workflow(item: WorkflowInput):
    allowed = {"memory.search", "system.health", "chat.respond"}
    for step in item.steps:
        if step.get("action") not in allowed:
            raise HTTPException(422, "Unsupported workflow action. Allowed: memory.search, system.health, chat.respond")
    with connect() as db:
        cur = db.execute("INSERT INTO workflows(name,description,steps,enabled,created_at) VALUES(?,?,?,?,?)", (item.name, item.description, json.dumps(item.steps), 1, _now()))
        workflow_id = cur.lastrowid
    result = _one("SELECT * FROM workflows WHERE id=?", (workflow_id,))
    result["steps"] = json.loads(result["steps"])
    return result

@router.delete("/workflows/{workflow_id}")
def delete_workflow(workflow_id: int):
    with connect() as db:
        cur = db.execute("DELETE FROM workflows WHERE id=?", (workflow_id,))
    if not cur.rowcount:
        raise HTTPException(404, "Workflow not found")
    return {"deleted": True}

@router.post("/workflows/{workflow_id}/run")
async def run_workflow(workflow_id: int):
    workflow = _one("SELECT * FROM workflows WHERE id=?", (workflow_id,))
    if not workflow:
        raise HTTPException(404, "Workflow not found")
    results = []
    steps = json.loads(workflow["steps"])
    for step in steps:
        action = step.get("action")
        if action == "system.health":
            results.append({"action": action, "result": {"status": "ok", "service": settings.app_name}})
        elif action == "memory.search":
            q = str(step.get("query", ""))[:200]
            results.append({"action": action, "result": memories(q=q, limit=10)})
        elif action == "chat.respond":
            prompt = str(step.get("prompt", ""))[:4000]
            if not prompt:
                raise HTTPException(422, "chat.respond step requires prompt")
            answer, model, mode = await generate([{"role": "user", "content": prompt}])
            results.append({"action": action, "model": model, "mode": mode, "result": answer})
        else:
            raise HTTPException(422, "Unsupported workflow action")
    with connect() as db:
        db.execute("INSERT INTO workflow_runs(workflow_id,status,result,created_at) VALUES(?,?,?,?)", (workflow_id, "completed", json.dumps(results), _now()))
    return {"workflow_id": workflow_id, "status": "completed", "results": results}

@router.get("/workflow-runs")
def workflow_runs():
    return {"items": _rows("SELECT r.*,w.name workflow_name FROM workflow_runs r JOIN workflows w ON w.id=r.workflow_id ORDER BY r.id DESC LIMIT 100")}

@router.get("/approvals")
def approvals():
    return {"items": _rows("SELECT * FROM approvals ORDER BY id DESC LIMIT 100")}

@router.post("/approvals")
def create_approval(item: ApprovalInput):
    with connect() as db:
        cur = db.execute("INSERT INTO approvals(title,details,status,created_at) VALUES(?,?,?,?)", (item.title, item.details, "pending", _now()))
        approval_id = cur.lastrowid
    return _one("SELECT * FROM approvals WHERE id=?", (approval_id,))

@router.post("/approvals/{approval_id}/decision")
def decide_approval(approval_id: int, decision: str):
    if decision not in {"approved", "rejected"}:
        raise HTTPException(422, "Decision must be approved or rejected")
    with connect() as db:
        cur = db.execute("UPDATE approvals SET status=?,decided_at=? WHERE id=? AND status='pending'", (decision, _now(), approval_id))
    if not cur.rowcount:
        raise HTTPException(404, "Pending approval not found")
    return _one("SELECT * FROM approvals WHERE id=?", (approval_id,))

@router.get("/hardware")
def hardware():
    from .hardware import hardware_inventory
    return hardware_inventory()

@router.get("/models")
def model_status():
    from .model_manager import catalog, download_status
    return {
        "configured": False,
        "model": "not-loaded",
        "base_url": None,
        "runtime": "NSEE native C runtime",
        "download_manager": "huggingface-hub",
        "note": "Hugging Face mini models can be catalogued and explicitly downloaded. Model execution remains disabled until the matching NSEE architecture adapter and device kernels pass validation.",
        "inference_status": "not-integrated",
        "catalog": catalog()["items"],
        "downloads": download_status()["items"],
    }

@router.post("/models/{model_id}/download")
def start_model_download(model_id: str, background_tasks: BackgroundTasks):
    from .model_catalog import MODELS
    from .model_manager import download_model, download_status, queue_download
    if model_id not in MODELS:
        raise HTTPException(404, "Model is not in the curated Hugging Face catalog")
    model = MODELS[model_id]
    if not model["download_allowed"]:
        reason = "Hugging Face access is gated; accept its terms and use HF_TOKEN." if model["gated"] else "License terms require review before download."
        raise HTTPException(403, reason)
    current = download_status()["items"].get(model_id, {})
    if current.get("status") == "downloading":
        return {"model_id": model_id, "status": "downloading"}
    queued = queue_download(model_id)
    if queued.get("status") != "queued":
        return {"model_id": model_id, **queued, "execution": "not-supported-yet"}
    background_tasks.add_task(download_model, model_id)
    return {"model_id": model_id, "status": "queued", "execution": "not-supported-yet"}

@router.get("/models/downloads")
def model_downloads():
    from .model_manager import download_status
    return download_status()

@router.post("/models/test")
def test_model():
    raise HTTPException(
        409,
        "NSEE model inference is not integrated yet. Downloaded weights are not executable until their native architecture adapter is implemented and validated.",
    )

@router.get("/system/metrics")
def system_metrics():
    total, used, free = shutil.disk_usage(".")
    memory = None
    try:
        with open("/proc/meminfo", encoding="utf-8") as handle:
            info = {line.split(":")[0]: int(line.split()[1]) for line in handle if ":" in line and len(line.split()) > 1}
        memory = {"total_mb": round(info.get("MemTotal", 0) / 1024), "available_mb": round(info.get("MemAvailable", 0) / 1024)}
    except (OSError, ValueError):
        pass
    return {"platform": platform.platform(), "python": platform.python_version(), "uptime_seconds": round(time.monotonic()), "disk": {"total_gb": round(total / 1024**3, 2), "used_gb": round(used / 1024**3, 2), "free_gb": round(free / 1024**3, 2)}, "memory": memory, "gpu": "not-detected"}


class ProviderSelection(BaseModel):
    provider: str = Field(min_length=1, max_length=32)


class CapabilityInstall(BaseModel):
    enabled: bool = True


class SkillRunInput(BaseModel):
    prompt: str = Field(min_length=1, max_length=12000)


@router.get("/providers")
def providers():
    from .provider_runtime import provider_status
    return provider_status()


@router.post("/providers/select")
def provider_select(item: ProviderSelection):
    from .provider_runtime import select_provider
    try:
        selected = select_provider(item.provider)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {"selected_provider": selected}


@router.post("/providers/test")
async def provider_test():
    try:
        answer, model, mode = await generate([
            {"role": "system", "content": "Reply with a short provider connectivity confirmation."},
            {"role": "user", "content": "Reply exactly: NEXORA provider connection OK."},
        ])
    except Exception as exc:
        raise HTTPException(502, f"Provider request failed: {str(exc)[:500]}") from exc
    if mode in {"setup", "needs-credentials", "needs-model", "unavailable"}:
        raise HTTPException(409, answer)
    return {"ok": True, "provider": mode, "model": model, "response": answer}


@router.get("/capabilities")
def capabilities():
    from .provider_runtime import provider_status, tool_catalog, skill_catalog
    return {"providers": provider_status(), "tools": tool_catalog(), "skills": skill_catalog()}


@router.get("/capabilities/tools")
def capabilities_tools():
    from .provider_runtime import tool_catalog
    return {"items": tool_catalog()}


@router.post("/capabilities/tools/{tool_id}/install")
def capabilities_tool_install(tool_id: str, item: CapabilityInstall):
    from .provider_runtime import install_tool
    try:
        return install_tool(tool_id, item.enabled)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.delete("/capabilities/tools/{tool_id}")
def capabilities_tool_uninstall(tool_id: str):
    from .provider_runtime import uninstall_tool
    try:
        return {"id": tool_id, "uninstalled": uninstall_tool(tool_id)}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/capabilities/skills")
def capabilities_skills():
    from .provider_runtime import skill_catalog
    return {"items": skill_catalog()}


@router.post("/capabilities/skills/{skill_id}/install")
def capabilities_skill_install(skill_id: str, item: CapabilityInstall):
    from .provider_runtime import install_skill
    try:
        return install_skill(skill_id, item.enabled)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.delete("/capabilities/skills/{skill_id}")
def capabilities_skill_uninstall(skill_id: str):
    from .provider_runtime import uninstall_skill
    try:
        return {"id": skill_id, "uninstalled": uninstall_skill(skill_id)}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.post("/capabilities/skills/{skill_id}/run")
async def capabilities_skill_run(skill_id: str, item: SkillRunInput):
    from .provider_runtime import get_skill
    skill = get_skill(skill_id)
    if not skill:
        raise HTTPException(404, "Skill not found")
    if not skill["installed"] or not skill["enabled"]:
        raise HTTPException(409, "Install and enable this skill before running it")
    messages = [
        {"role": "system", "content": (
            "You are executing a user-requested NEXORA skill. "
            "Skill: " + skill["name"] + ". " + skill["description"] +
            " Use only registered tools. Never claim an action occurred without tool confirmation. "
            "Ask for explicit approval before external, destructive, financial or privileged operations."
        )},
        {"role": "user", "content": item.prompt},
    ]
    from .provider_runtime import set_tool_scope, reset_tool_scope
    scope_token = set_tool_scope(skill["tools"])
    try:
        answer, model, mode = await generate(messages)
    except Exception as exc:
        raise HTTPException(502, f"Skill inference failed: {str(exc)[:500]}") from exc
    finally:
        reset_tool_scope(scope_token)
    return {"skill_id": skill_id, "status": mode, "model": model, "result": answer}
