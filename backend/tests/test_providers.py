import asyncio

from fastapi.testclient import TestClient
from app.main import app
from app.provider_runtime import PROVIDERS, _run_tool, provider_status, tool_catalog


def test_provider_registry_exposes_capabilities_without_secrets(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-secret-value")
    status = provider_status()
    assert {item["id"] for item in status["items"]} >= {"openai", "anthropic", "gemini", "hermes", "gemma", "nsee"}
    openai = next(item for item in status["items"] if item["id"] == "openai")
    assert openai["state"] == "configured"
    assert "function_calling" in openai["capabilities"]
    assert "test-secret-value" not in str(status)
    assert "OPENAI_API_KEY" in str(status)


def test_provider_selection_and_capability_catalog():
    with TestClient(app) as client:
        original = client.get("/api/providers").json()["selected_provider"]
        selected = client.post("/api/providers/select", json={"provider": "anthropic"})
        assert selected.status_code == 200
        assert client.get("/api/providers").json()["selected_provider"] == "anthropic"
        assert client.post("/api/providers/select", json={"provider": "not-a-provider"}).status_code == 422
        capabilities = client.get("/api/capabilities").json()
        assert len(capabilities["tools"]) >= 10
        assert len(capabilities["skills"]) >= 5
        client.post("/api/providers/select", json={"provider": original})


def test_builtin_tools_are_seeded_and_enforced():
    with TestClient(app) as client:
        tools = client.get("/api/capabilities/tools").json()["items"]
        for tool_id in ("system.health", "memory.search", "memory.save"):
            item = next(t for t in tools if t["id"] == tool_id)
            assert item["installed"] and item["enabled"]
        saved = asyncio.run(_run_tool("memory_save", {"content": "provider test memory"}))
        assert saved["saved"] is True
        client.post("/api/capabilities/tools/memory.save/install", json={"enabled": False})
        try:
            try:
                asyncio.run(_run_tool("memory_save", {"content": "must be blocked"}))
                assert False, "Disabled tool unexpectedly executed"
            except PermissionError:
                pass
        finally:
            client.post("/api/capabilities/tools/memory.save/install", json={"enabled": True})


def test_skill_install_run_and_uninstall():
    with TestClient(app) as client:
        skill_id = "knowledge-manager"
        installed = client.post(f"/api/capabilities/skills/{skill_id}/install", json={"enabled": True})
        assert installed.status_code == 200 and installed.json()["installed"]
        result = client.post(f"/api/capabilities/skills/{skill_id}/run",
                             json={"prompt": "Find project lessons and suggest how to organize them."})
        assert result.status_code == 200
        assert result.json()["skill_id"] == skill_id
        removed = client.delete(f"/api/capabilities/skills/{skill_id}")
        assert removed.status_code == 200 and removed.json()["uninstalled"]


def test_unimplemented_tools_cannot_be_installed():
    with TestClient(app) as client:
        response = client.post("/api/capabilities/tools/terminal.execute/install", json={"enabled": True})
        assert response.status_code == 422


def test_skill_scope_blocks_tools_not_declared_by_skill():
    from app.provider_runtime import reset_tool_scope, set_tool_scope
    with TestClient(app):
        token = set_tool_scope(["system.health"])
        try:
            try:
                asyncio.run(_run_tool("memory_save", {"content": "out of scope"}))
                assert False, "Skill used a tool outside its declared scope"
            except PermissionError as exc:
                assert "permission scope" in str(exc)
            assert asyncio.run(_run_tool("system_health", {}))["status"] == "ok"
        finally:
            reset_tool_scope(token)
