from fastapi.testclient import TestClient
import app as pc

client=TestClient(pc.app)

def setup_function():
    pc.TOKEN="test-secret"
    pc.ALLOWED_APPS={}

def test_agent_requires_authentication():
    assert client.get("/system").status_code==401
    assert client.get("/system",headers={"Authorization":"Bearer test-secret"}).status_code==200

def test_capabilities_are_scoped():
    result=client.get("/capabilities",headers={"Authorization":"Bearer test-secret"}).json()
    assert "system.info" in result["actions"]
    assert result["shell_execution"] is False
    assert result["admin_operations"] is False

def test_app_launch_requires_allowlist():
    response=client.post("/apps/launch",json={"app":"unknown"},headers={"Authorization":"Bearer test-secret"})
    assert response.status_code==403
