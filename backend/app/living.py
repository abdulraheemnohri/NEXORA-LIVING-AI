"""Durable user-directed operating loop. No arbitrary code or shell execution."""
import asyncio
import json
from datetime import datetime, timezone
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from .config import settings
from .database import connect

router = APIRouter(prefix="/api/living", tags=["living-system"])
SAFE_ACTIONS = {"system.health", "memory.search", "memory.save"}


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def rows(sql, args=()):
    with connect() as db:
        return [dict(row) for row in db.execute(sql, args).fetchall()]


def one(sql, args=()):
    with connect() as db:
        row = db.execute(sql, args).fetchone()
        return dict(row) if row else None


def get_config():
    values = {r["key"]: r["value"] for r in rows("SELECT key,value FROM living_config")}
    return {
        "enabled": values.get("enabled", "1") == "1",
        "active_hours_per_day": int(values.get("active_hours_per_day", "22")),
        "maintenance_start": values.get("maintenance_start", "02:00"),
        "timezone": values.get("timezone", "Asia/Karachi"),
        "poll_interval_seconds": int(values.get("poll_interval_seconds", "5")),
    }


def operating_state(cfg=None, at=None):
    cfg = cfg or get_config()
    try:
        zone = ZoneInfo(cfg["timezone"])
    except (ZoneInfoNotFoundError, KeyError):
        zone = timezone.utc
    local = (at or datetime.now(timezone.utc)).astimezone(zone)
    try:
        hh, mm = (int(part) for part in cfg["maintenance_start"].split(":"))
        if hh not in range(24) or mm not in range(60):
            raise ValueError
    except (ValueError, AttributeError):
        hh, mm = 2, 0
    duration = (24 - cfg["active_hours_per_day"]) * 60
    start = hh * 60 + mm
    current = local.hour * 60 + local.minute
    maintenance = duration > 0 and ((current - start) % 1440) < duration
    return {
        "state": "active" if cfg["enabled"] and not maintenance else
                 ("maintenance" if cfg["enabled"] else "paused"),
        "local_time": local.isoformat(), "timezone": cfg["timezone"],
        "active_hours_per_day": cfg["active_hours_per_day"],
        "maintenance_start": f"{hh:02d}:{mm:02d}", "maintenance_minutes": duration,
    }


class LivingConfigInput(BaseModel):
    enabled: bool = True
    active_hours_per_day: int = Field(default=22, ge=1, le=24)
    maintenance_start: str = Field(default="02:00", pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")
    timezone: str = Field(default="Asia/Karachi", min_length=1, max_length=64)
    poll_interval_seconds: int = Field(default=5, ge=1, le=60)


class LivingTaskInput(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    instruction: str = Field(min_length=1, max_length=12000)
    action: str = Field(min_length=1, max_length=40)
    parameters: dict[str, Any] = Field(default_factory=dict)
    requires_approval: bool = False


def configure(item):
    try:
        ZoneInfo(item.timezone)
    except ZoneInfoNotFoundError as exc:
        raise HTTPException(422, "Unknown IANA timezone") from exc
    values = {
        "enabled": "1" if item.enabled else "0",
        "active_hours_per_day": str(item.active_hours_per_day),
        "maintenance_start": item.maintenance_start,
        "timezone": item.timezone,
        "poll_interval_seconds": str(item.poll_interval_seconds),
    }
    with connect() as db:
        for key, value in values.items():
            db.execute(
                "INSERT INTO living_config(key,value,updated_at) VALUES(?,?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=excluded.updated_at",
                (key, value, now_utc()),
            )
    return get_config()


def audit(event, task_id, detail):
    with connect() as db:
        db.execute("INSERT INTO living_audit(event,task_id,detail,created_at) VALUES(?,?,?,?)",
                   (event, task_id, str(detail)[:2000], now_utc()))


def task_view(task_id):
    item = one("SELECT * FROM living_tasks WHERE id=?", (task_id,))
    if item:
        item["parameters"] = json.loads(item["parameters"])
        if item.get("result"):
            item["result"] = json.loads(item["result"])
    return item


def create_task(item):
    if item.action not in SAFE_ACTIONS:
        raise HTTPException(422, "Action is not in the safe built-in registry")
    if item.action == "memory.save" and not str(item.parameters.get("content", "")).strip():
        raise HTTPException(422, "memory.save requires parameters.content")
    if item.action == "memory.search" and not str(item.parameters.get("query", "")).strip():
        raise HTTPException(422, "memory.search requires parameters.query")
    status = "awaiting_approval" if item.requires_approval else "queued"
    with connect() as db:
        cur = db.execute(
            """INSERT INTO living_tasks(title,instruction,action,parameters,status,created_at,updated_at)
               VALUES(?,?,?,?,?,?,?)""",
            (item.title.strip(), item.instruction.strip(), item.action,
             json.dumps(item.parameters), status, now_utc(), now_utc()),
        )
        task_id = cur.lastrowid
    audit("task.created", task_id, f"{item.action}:{status}")
    return task_view(task_id)


def decide_task(task_id, decision):
    if decision not in {"approved", "rejected"}:
        raise HTTPException(422, "Decision must be approved or rejected")
    next_status = "queued" if decision == "approved" else "cancelled"
    with connect() as db:
        cur = db.execute(
            "UPDATE living_tasks SET status=?,updated_at=? WHERE id=? AND status='awaiting_approval'",
            (next_status, now_utc(), task_id),
        )
    if not cur.rowcount:
        raise HTTPException(404, "Awaiting-approval task not found")
    audit(f"task.{decision}", task_id, "User decision recorded")
    return task_view(task_id)



class SkillInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    steps: list[dict[str, Any]] = Field(min_length=1, max_length=10)


def skill_view(skill_id):
    item = one("SELECT * FROM living_skills WHERE id=?", (skill_id,))
    if item:
        item["definition"] = json.loads(item["definition"])
        if item.get("test_report"):
            item["test_report"] = json.loads(item["test_report"])
    return item


def validate_skill_steps(steps):
    errors = []
    if not isinstance(steps, list) or not 1 <= len(steps) <= 10:
        return ["A skill must contain between 1 and 10 steps"]
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            errors.append(f"Step {index + 1}: expected an object")
            continue
        action = step.get("action")
        params = step.get("parameters", {})
        if action not in SAFE_ACTIONS:
            errors.append(f"Step {index + 1}: action is not in the safe built-in registry")
            continue
        if not isinstance(params, dict):
            errors.append(f"Step {index + 1}: parameters must be an object")
            continue
        if action == "memory.save":
            content = str(params.get("content", "")).strip()
            tags = params.get("tags", [])
            if not content:
                errors.append(f"Step {index + 1}: memory.save requires parameters.content")
            if len(content) > 12000:
                errors.append(f"Step {index + 1}: memory.save content exceeds 12000 characters")
            if not isinstance(tags, list) or len(tags) > 20:
                errors.append(f"Step {index + 1}: memory.save tags must be a list of at most 20 items")
        if action == "memory.search":
            query = str(params.get("query", "")).strip()
            if not query:
                errors.append(f"Step {index + 1}: memory.search requires parameters.query")
            if len(query) > 200:
                errors.append(f"Step {index + 1}: memory.search query exceeds 200 characters")
            try:
                limit = int(params.get("limit", 10))
                if not 1 <= limit <= 50:
                    raise ValueError
            except (TypeError, ValueError):
                errors.append(f"Step {index + 1}: memory.search limit must be between 1 and 50")
    return errors


def create_skill(item):
    errors = validate_skill_steps(item.steps)
    if errors:
        raise HTTPException(422, "; ".join(errors))
    with connect() as db:
        cur = db.execute(
            "INSERT INTO living_skills(name,description,definition,status,version,created_at,updated_at) VALUES(?,?,?,'draft',1,?,?)",
            (item.name.strip(), item.description.strip(), json.dumps(item.steps), now_utc(), now_utc()),
        )
        skill_id = cur.lastrowid
    audit("skill.created", None, f"skill_id={skill_id}")
    return skill_view(skill_id)


def test_skill(skill_id):
    item = skill_view(skill_id)
    if not item:
        raise HTTPException(404, "Skill not found")
    if item["status"] not in {"draft", "tested"}:
        raise HTTPException(409, "Only draft skills can be tested")
    errors = validate_skill_steps(item["definition"])
    report = {"passed": not errors, "mode": "static-dry-run", "steps_checked": len(item["definition"]),
              "errors": errors, "executed": False, "note": "No action was executed during validation."}
    status = "tested" if not errors else "draft"
    with connect() as db:
        db.execute("UPDATE living_skills SET status=?,test_report=?,updated_at=? WHERE id=?",
                   (status, json.dumps(report), now_utc(), skill_id))
    audit("skill.tested", None, f"skill_id={skill_id};passed={not errors}")
    return skill_view(skill_id)


def decide_skill(skill_id, decision):
    if decision not in {"approved", "rejected"}:
        raise HTTPException(422, "Decision must be approved or rejected")
    item = skill_view(skill_id)
    if not item or item["status"] != "tested" or not item["test_report"] or not item["test_report"].get("passed"):
        raise HTTPException(409, "Only a successfully tested skill can be approved")
    next_status = "approved" if decision == "approved" else "rejected"
    with connect() as db:
        db.execute("UPDATE living_skills SET status=?,updated_at=? WHERE id=?",
                   (next_status, now_utc(), skill_id))
    audit(f"skill.{decision}", None, f"skill_id={skill_id}")
    return skill_view(skill_id)


def activate_skill(skill_id):
    item = skill_view(skill_id)
    if not item:
        raise HTTPException(404, "Skill not found")
    if item["status"] != "approved":
        raise HTTPException(409, "Skill requires successful tests and user approval before activation")
    with connect() as db:
        db.execute("UPDATE living_skills SET status='active',updated_at=? WHERE id=?",
                   (now_utc(), skill_id))
    audit("skill.activated", None, f"skill_id={skill_id};version={item['version']}")
    return skill_view(skill_id)


def run_skill(skill_id):
    item = skill_view(skill_id)
    if not item:
        raise HTTPException(404, "Skill not found")
    if item["status"] != "active":
        raise HTTPException(409, "Only active skills can be run")
    created = []
    with connect() as db:
        for index, step in enumerate(item["definition"]):
            cur = db.execute(
                """INSERT INTO living_tasks(title,instruction,action,parameters,status,created_at,updated_at)
                   VALUES(?,?,?,?, 'queued', ?, ?)""",
                (f"{item['name']} · step {index + 1}", item["description"], step["action"],
                 json.dumps(step.get("parameters", {})), now_utc(), now_utc()),
            )
            created.append(cur.lastrowid)
    audit("skill.run_requested", None, f"skill_id={skill_id};task_ids={created}")
    return {"skill_id": skill_id, "status": "queued", "task_ids": created}



def recover_interrupted_tasks():
    """Never replay a possibly side-effecting task automatically after a crash."""
    with connect() as db:
        interrupted = db.execute("SELECT id FROM living_tasks WHERE status='running'").fetchall()
        if interrupted:
            db.execute(
                "UPDATE living_tasks SET status='interrupted',error=?,updated_at=? WHERE status='running'",
                ("Worker stopped before a completion receipt was committed; review before retry.", now_utc()),
            )
    for row in interrupted:
        audit("task.interrupted", row["id"], "Recovered at process startup; not auto-replayed")


def retry_task(task_id):
    with connect() as db:
        cur = db.execute(
            """UPDATE living_tasks SET status='queued',result=NULL,error=NULL,
               started_at=NULL,finished_at=NULL,updated_at=?
               WHERE id=? AND status IN ('failed','interrupted')""",
            (now_utc(), task_id),
        )
    if not cur.rowcount:
        raise HTTPException(409, "Only failed or interrupted tasks can be retried")
    audit("task.retried", task_id, "Explicit user retry")
    return task_view(task_id)


def cancel_task(task_id):
    with connect() as db:
        cur = db.execute(
            "UPDATE living_tasks SET status='cancelled',updated_at=? WHERE id=? AND status IN ('queued','awaiting_approval')",
            (now_utc(), task_id),
        )
    if not cur.rowcount:
        raise HTTPException(409, "Only queued or approval-pending tasks can be cancelled")
    audit("task.cancelled", task_id, "Cancelled by user")
    return task_view(task_id)


def claim_next():
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM living_tasks WHERE status='queued' ORDER BY id LIMIT 1").fetchone()
        if not row:
            return None
        cur = db.execute(
            "UPDATE living_tasks SET status='running',started_at=?,updated_at=? WHERE id=? AND status='queued'",
            (now_utc(), now_utc(), row["id"]),
        )
        if not cur.rowcount:
            return None
        return dict(db.execute("SELECT * FROM living_tasks WHERE id=?", (row["id"],)).fetchone())


def execute_builtin(action, params):
    if action == "system.health":
        return {"status": "ok", "service": settings.app_name, "runtime": "control-plane"}
    if action == "memory.search":
        q = str(params.get("query", "")).strip()[:200]
        limit = max(1, min(int(params.get("limit", 10)), 50))
        needle = f"%{q}%"
        return {"items": rows(
            "SELECT id,kind,content,tags,updated_at FROM memories WHERE content LIKE ? OR tags LIKE ? ORDER BY updated_at DESC LIMIT ?",
            (needle, needle, limit),
        )}
    if action == "memory.save":
        content = str(params.get("content", "")).strip()
        tags = params.get("tags", [])
        if not content or not isinstance(tags, list) or len(tags) > 20:
            raise ValueError("memory.save requires content and at most 20 tags")
        timestamp = now_utc()
        with connect() as db:
            cur = db.execute(
                "INSERT INTO memories(kind,content,tags,created_at,updated_at) VALUES(?,?,?,?,?)",
                (str(params.get("kind", "lesson"))[:40], content[:12000],
                 json.dumps([str(tag)[:64] for tag in tags]), timestamp, timestamp),
            )
            return {"memory_id": cur.lastrowid, "saved": True}
    raise ValueError("Action is not in the safe built-in registry")


def process_next_task():
    if operating_state()["state"] != "active":
        return None
    task = claim_next()
    if not task:
        return None
    try:
        result = execute_builtin(task["action"], json.loads(task["parameters"]))
        with connect() as db:
            db.execute(
                "UPDATE living_tasks SET status='completed',result=?,finished_at=?,updated_at=? WHERE id=?",
                (json.dumps(result), now_utc(), now_utc(), task["id"]),
            )
        audit("task.completed", task["id"], task["action"])
    except Exception as exc:
        with connect() as db:
            db.execute(
                "UPDATE living_tasks SET status='failed',error=?,finished_at=?,updated_at=? WHERE id=?",
                (str(exc)[:2000], now_utc(), now_utc(), task["id"]),
            )
        audit("task.failed", task["id"], str(exc)[:1000])
    return task_view(task["id"])



def run_maintenance_once(force=False):
    cfg = get_config()
    state = operating_state(cfg)
    if not force and state["state"] != "maintenance":
        return None
    try:
        zone = ZoneInfo(cfg["timezone"])
    except ZoneInfoNotFoundError:
        zone = timezone.utc
    day = datetime.now(zone).date().isoformat()
    existing = one("SELECT * FROM living_maintenance WHERE maintenance_day=?", (day,))
    if existing:
        existing["details"] = json.loads(existing["details"])
        return existing
    started = now_utc()
    try:
        with connect() as db:
            integrity = db.execute("PRAGMA quick_check").fetchone()[0]
            db.execute("PRAGMA optimize")
        status = "completed" if integrity == "ok" else "failed"
        details = {"sqlite_integrity_check": integrity, "optimizations": ["PRAGMA optimize"],
                   "task_execution_paused": True}
    except Exception as exc:
        status = "failed"
        details = {"error": str(exc)[:1000]}
    finished = now_utc()
    with connect() as db:
        db.execute(
            "INSERT OR IGNORE INTO living_maintenance(maintenance_day,status,details,started_at,finished_at) VALUES(?,?,?,?,?)",
            (day, status, json.dumps(details), started, finished),
        )
    audit("maintenance." + status, None, json.dumps(details))
    item = one("SELECT * FROM living_maintenance WHERE maintenance_day=?", (day,))
    if item:
        item["details"] = json.loads(item["details"])
    return item


def heartbeat():
    state = operating_state()["state"]
    with connect() as db:
        db.execute(
            "INSERT INTO living_runtime(id,last_heartbeat,state,updated_at) VALUES(1,?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET last_heartbeat=excluded.last_heartbeat,state=excluded.state,updated_at=excluded.updated_at",
            (now_utc(), state, now_utc()),
        )


def status_payload():
    cfg = get_config()
    runtime = one("SELECT * FROM living_runtime WHERE id=1")
    counts = {r["status"]: r["count"] for r in rows(
        "SELECT status,COUNT(*) AS count FROM living_tasks GROUP BY status")}
    return {
        "system": "NEXORA LIVING AI", "operating": operating_state(cfg),
        "worker": {"enabled": cfg["enabled"], "last_heartbeat": runtime["last_heartbeat"] if runtime else None},
        "queue": {key: counts.get(key, 0) for key in
                  ("queued", "awaiting_approval", "running", "completed", "failed", "interrupted", "cancelled")},
        "safe_actions": sorted(SAFE_ACTIONS),
        "last_maintenance": one("SELECT maintenance_day,status,finished_at FROM living_maintenance ORDER BY id DESC LIMIT 1"),
        "inference": "unavailable-until-nsee-model-adapter-validation",
    }


async def worker_loop():
    while True:
        try:
            heartbeat()
            if operating_state()["state"] == "maintenance":
                run_maintenance_once()
            else:
                process_next_task()
            interval = get_config()["poll_interval_seconds"]
        except Exception:
            interval = 5
        await asyncio.sleep(interval)


@router.get("/status")
def get_status():
    return status_payload()


@router.get("/config")
def config_read():
    return get_config()


@router.put("/config")
def config_write(item: LivingConfigInput):
    return configure(item)


@router.get("/tasks")
def tasks(limit: int = 100):
    limit = max(1, min(limit, 200))
    items = rows("SELECT * FROM living_tasks ORDER BY id DESC LIMIT ?", (limit,))
    for item in items:
        item["parameters"] = json.loads(item["parameters"])
        if item.get("result"):
            item["result"] = json.loads(item["result"])
    return {"items": items}


@router.post("/tasks")
def enqueue(item: LivingTaskInput):
    return create_task(item)


@router.post("/tasks/{task_id}/decision")
def decision(task_id: int, decision: str):
    return decide_task(task_id, decision)


@router.post("/tasks/{task_id}/retry")
def retry(task_id: int):
    return retry_task(task_id)


@router.post("/tasks/{task_id}/cancel")
def cancel(task_id: int):
    return cancel_task(task_id)



@router.get("/skills")
def skills_list():
    items = rows("SELECT * FROM living_skills ORDER BY id DESC LIMIT 100")
    for item in items:
        item["definition"] = json.loads(item["definition"])
        if item.get("test_report"):
            item["test_report"] = json.loads(item["test_report"])
    return {"items": items}


@router.post("/skills")
def skills_create(item: SkillInput):
    return create_skill(item)


@router.post("/skills/{skill_id}/test")
def skills_test(skill_id: int):
    return test_skill(skill_id)


@router.post("/skills/{skill_id}/decision")
def skills_decision(skill_id: int, decision: str):
    return decide_skill(skill_id, decision)


@router.post("/skills/{skill_id}/activate")
def skills_activate(skill_id: int):
    return activate_skill(skill_id)


@router.post("/skills/{skill_id}/run")
def skills_run(skill_id: int):
    return run_skill(skill_id)



@router.get("/maintenance")
def maintenance_history(limit: int = 30):
    items = rows("SELECT * FROM living_maintenance ORDER BY id DESC LIMIT ?",
                 (max(1, min(limit, 100)),))
    for item in items:
        item["details"] = json.loads(item["details"])
    return {"items": items}


@router.get("/audit")
def audit_read(limit: int = 100):
    return {"items": rows("SELECT * FROM living_audit ORDER BY id DESC LIMIT ?",
                          (max(1, min(limit, 200)),))}
