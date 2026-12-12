from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.living import operating_state, process_next_task


def test_living_status_defaults_to_22_hours():
    with TestClient(app) as client:
        result = client.get("/api/living/status")
        assert result.status_code == 200
        assert result.json()["operating"]["active_hours_per_day"] == 22
        assert result.json()["worker"]["enabled"] is True
        assert "memory.save" in result.json()["safe_actions"]


def test_22_hour_schedule_maintenance_window():
    cfg = {"enabled": True, "active_hours_per_day": 22,
           "maintenance_start": "02:00", "timezone": "Asia/Karachi"}
    maintenance = operating_state(cfg, datetime(2026, 12, 12, 21, 0, tzinfo=timezone.utc))
    active = operating_state(cfg, datetime(2026, 12, 12, 23, 0, tzinfo=timezone.utc))
    assert maintenance["state"] == "maintenance"
    assert active["state"] == "active"


def test_living_queue_approval_and_safe_action():
    with TestClient(app) as client:
        unsafe = client.post("/api/living/tasks", json={
            "title": "Unsafe", "instruction": "Run shell",
            "action": "shell.exec", "parameters": {"command": "whoami"}})
        assert unsafe.status_code == 422
        client.put("/api/living/config", json={"enabled": True, "active_hours_per_day": 24, "maintenance_start": "02:00", "timezone": "Asia/Karachi", "poll_interval_seconds": 5})
        pending = client.post("/api/living/tasks", json={
            "title": "Save fact", "instruction": "Save after approval",
            "action": "memory.save", "parameters": {"content": "living-system-test-fact"},
            "requires_approval": True})
        assert pending.status_code == 200
        task_id = pending.json()["id"]
        assert pending.json()["status"] == "awaiting_approval"
        approved = client.post(f"/api/living/tasks/{task_id}/decision",
                               params={"decision": "approved"})
        assert approved.json()["status"] == "queued"
        done = process_next_task()
        assert done["id"] == task_id and done["status"] == "completed"
        assert done["result"]["saved"] is True
        events = client.get("/api/living/audit").json()["items"]
        assert any(e["event"] == "task.completed" for e in events)


def test_living_cancel_and_config_validation():
    with TestClient(app) as client:
        task = client.post("/api/living/tasks", json={
            "title": "Health check", "instruction": "Check core", "action": "system.health"})
        assert task.status_code == 200
        cancelled = client.post(f"/api/living/tasks/{task.json()['id']}/cancel")
        assert cancelled.json()["status"] == "cancelled"
        invalid = client.put("/api/living/config", json={
            "enabled": True, "active_hours_per_day": 22,
            "maintenance_start": "25:00", "timezone": "Asia/Karachi",
            "poll_interval_seconds": 5})
        assert invalid.status_code == 422


def test_interrupted_task_requires_explicit_retry():
    from app.database import connect
    from app.living import recover_interrupted_tasks
    with TestClient(app) as client:
        client.put("/api/living/config", json={"enabled": False, "active_hours_per_day": 22, "maintenance_start": "02:00", "timezone": "Asia/Karachi", "poll_interval_seconds": 5})
        task = client.post("/api/living/tasks", json={
            "title": "Crash recovery test", "instruction": "Simulate worker crash",
            "action": "system.health"})
        task_id = task.json()["id"]
        with connect() as db:
            db.execute("UPDATE living_tasks SET status='running' WHERE id=?", (task_id,))
        recover_interrupted_tasks()
        interrupted = next(x for x in client.get("/api/living/tasks").json()["items"] if x["id"] == task_id)
        assert interrupted["status"] == "interrupted"
        retried = client.post(f"/api/living/tasks/{task_id}/retry")
        assert retried.status_code == 200
        assert retried.json()["status"] == "queued"


def test_skill_growth_requires_test_approval_and_activation():
    with TestClient(app) as client:
        client.put("/api/living/config", json={"enabled": False, "active_hours_per_day": 22,
                   "maintenance_start": "02:00", "timezone": "Asia/Karachi",
                   "poll_interval_seconds": 5})
        unsafe = client.post("/api/living/skills", json={
            "name": "Unsafe skill", "description": "Must be rejected",
            "steps": [{"action": "shell.exec", "parameters": {"command": "whoami"}}]})
        assert unsafe.status_code == 422

        created = client.post("/api/living/skills", json={
            "name": "Capture project lesson", "description": "Save a project note and check health.",
            "steps": [
                {"action": "memory.save", "parameters": {"content": "NEXORA skill pipeline test", "kind": "lesson"}},
                {"action": "system.health", "parameters": {}}
            ]})
        assert created.status_code == 200
        skill_id = created.json()["id"]
        assert created.json()["status"] == "draft"
        assert client.post(f"/api/living/skills/{skill_id}/activate").status_code == 409

        tested = client.post(f"/api/living/skills/{skill_id}/test")
        assert tested.status_code == 200
        assert tested.json()["status"] == "tested"
        assert tested.json()["test_report"]["passed"] is True
        assert tested.json()["test_report"]["executed"] is False

        approved = client.post(f"/api/living/skills/{skill_id}/decision",
                               params={"decision": "approved"})
        assert approved.json()["status"] == "approved"
        active = client.post(f"/api/living/skills/{skill_id}/activate")
        assert active.json()["status"] == "active"

        queued = client.post(f"/api/living/skills/{skill_id}/run")
        assert queued.status_code == 200
        assert len(queued.json()["task_ids"]) == 2
        assert all(x["status"] == "queued" for x in client.get("/api/living/tasks").json()["items"]
                   if x["id"] in queued.json()["task_ids"])


def test_daily_maintenance_checks_sqlite_integrity():
    from app.living import run_maintenance_once
    with TestClient(app):
        result = run_maintenance_once(force=True)
        assert result["status"] == "completed"
        assert result["details"]["sqlite_integrity_check"] == "ok"
        again = run_maintenance_once(force=True)
        assert again["id"] == result["id"]
