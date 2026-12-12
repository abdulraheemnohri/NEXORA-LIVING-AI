from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        r=client.get("/api/health")
        assert r.status_code==200 and r.json()["status"]=="ok"

def test_memory_crud():
    with TestClient(app) as client:
        created=client.post("/api/memory",json={"content":"test local memory","kind":"note","tags":["test"]})
        assert created.status_code==200
        memory_id=created.json()["id"]
        assert client.get("/api/memory",params={"q":"test local memory"}).json()["items"]
        assert client.delete(f"/api/memory/{memory_id}").json()["deleted"] is True

def test_workflow_allowlist():
    with TestClient(app) as client:
        bad=client.post("/api/workflows",json={"name":"unsafe","steps":[{"action":"shell.exec","command":"rm -rf /"}]})
        assert bad.status_code==422
        good=client.post("/api/workflows",json={"name":"health-check","steps":[{"action":"system.health"}]})
        assert good.status_code==200
        run=client.post(f"/api/workflows/{good.json()['id']}/run")
        assert run.status_code==200 and run.json()["status"]=="completed"

def test_approval_decision():
    with TestClient(app) as client:
        item=client.post("/api/approvals",json={"title":"Review action","details":"Test approval"})
        assert item.status_code==200
        result=client.post(f"/api/approvals/{item.json()['id']}/decision",params={"decision":"approved"})
        assert result.status_code==200 and result.json()["status"]=="approved"
