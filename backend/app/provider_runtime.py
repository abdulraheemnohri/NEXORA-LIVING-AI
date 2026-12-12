"""Multi-provider runtime and honest capability registry for NEXORA.

API keys are read only from environment/.env and are never returned by status APIs.
Only the three local, typed tools below are executable in this milestone.
"""
import json
import os
import shutil
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any

import httpx

from .config import settings
from .database import connect


PROVIDERS = {
    "openai": {
        "name": "OpenAI", "api": "Responses API", "key_env": "OPENAI_API_KEY",
        "model_env": "OPENAI_MODEL", "default_model": "gpt-6.2-astra",
        "capabilities": ["text", "vision", "structured_output", "function_calling", "web_search",
                         "file_search", "computer_use", "image_generation", "audio_input", "audio_output", "realtime",
                         "video_understanding", "code_interpreter", "shell", "skills", "tool_search",
                         "programmatic_tool_calling", "mcp"],
        "integrated": ["text", "function_calling"],
        "note": "Other hosted tools require their own runtime handlers and model/account support."
    },
    "anthropic": {
        "name": "Anthropic Claude", "api": "Messages API", "key_env": "ANTHROPIC_API_KEY",
        "model_env": "ANTHROPIC_MODEL", "default_model": "claude-sonnet-5-5",
        "capabilities": ["text", "vision", "structured_output", "function_calling", "web_search",
                         "web_fetch", "computer_use", "browser_use", "bash", "text_editor", "code_execution",
                         "memory", "tool_search", "advisor", "managed_agents", "context_editing",
                         "prompt_caching", "batch", "mcp"],
        "integrated": ["text", "function_calling"],
        "note": "Server tools and computer/browser use require their respective execution environments."
    },
    "gemini": {
        "name": "Google Gemini", "api": "Gemini GenerateContent API", "key_env": "GEMINI_API_KEY",
        "model_env": "GEMINI_MODEL", "default_model": "gemini-2.5-flash",
        "capabilities": ["text", "vision", "audio", "video", "function_calling", "google_search",
                         "url_context", "code_execution", "structured_output", "live_api", "embeddings",
                         "context_caching", "batch", "audio_transcription", "video_understanding"],
        "integrated": ["text", "function_calling"],
        "note": "Search grounding, URL context, code execution and Live sessions are capability-gated extensions."
    },
    "hermes": {
        "name": "Nous Hermes Agent", "api": "Local Hermes CLI/runtime",
        "capabilities": ["skills", "toolsets", "web", "browser", "terminal", "files", "code_execution",
                         "memory", "session_search", "delegation", "cron", "messaging", "vision",
                         "image_generation", "tts", "mcp", "plugins"],
        "integrated": [],
        "note": "Hermes is an agent runtime, not a model API. NEXORA detects its executable; it is not launched automatically."
    },
    "gemma": {
        "name": "Google Gemma (open weights)", "api": "NSEE local model runtime",
        "capabilities": ["local_text", "coding", "vision", "audio_input", "multilingual", "on_device",
                         "function_call_format"],
        "integrated": [],
        "note": "Model-family capabilities vary by Gemma version/variant. NSEE inference is not yet validated."
    },
    "nsee": {
        "name": "NEXORA Native Silicon Engine", "api": "Native C runtime",
        "capabilities": ["local_text", "cpu", "gpu", "npu", "dsp", "quantization", "safetensors"],
        "integrated": ["safetensors", "quantization", "cpu_reference_ops"],
        "note": "The current NSEE milestone does not yet perform transformer token generation."
    },
}

HERMES_TOOLSETS = [
    "web", "search", "terminal", "file", "browser", "vision", "image_gen", "skills",
    "tts", "todo", "memory", "session_search", "cronjob", "code_execution",
    "delegation", "clarify", "messaging", "discord", "discord_admin", "safe",
    "debugging", "moa", "kanban", "video", "computer_use",
]

_TOOL_SCOPE: ContextVar[set[str] | None] = ContextVar('nexora_tool_scope', default=None)


def set_tool_scope(allowed: list[str]):
    return _TOOL_SCOPE.set(set(allowed))


def reset_tool_scope(token):
    _TOOL_SCOPE.reset(token)


SAFE_TOOLS = {
    "system.health": {"name": "System health", "description": "Read NEXORA service health.", "risk": "read", "implemented": True},
    "memory.search": {"name": "Search memory", "description": "Search saved NEXORA knowledge.", "risk": "read", "implemented": True},
    "memory.save": {"name": "Save memory", "description": "Save a knowledge note in local memory.", "risk": "write-local", "implemented": True},
    "agents.list": {"name": "List agents", "description": "Read the local specialist-agent registry.", "risk": "read", "implemented": True},
    "workflows.list": {"name": "List workflows", "description": "Read saved workflow definitions.", "risk": "read", "implemented": True},
    "tasks.list": {"name": "List tasks", "description": "Read the persistent living task queue.", "risk": "read", "implemented": True},
    "approvals.list": {"name": "List approvals", "description": "Read pending and historical approval requests.", "risk": "read", "implemented": True},
    "models.list": {"name": "List models", "description": "Read the curated model catalog and download state.", "risk": "read", "implemented": True},
    "skills.list": {"name": "List skills", "description": "Read installed built-in skill packs.", "risk": "read", "implemented": True},
    "system.metrics": {"name": "System metrics", "description": "Read local platform and disk metrics.", "risk": "read", "implemented": True},
}

SKILL_CATALOG = [
    {"id": "research-assistant", "name": "Research assistant", "description": "Plan research, collect sources and save verified findings.", "tools": ["memory.search", "memory.save"], "status": "available"},
    {"id": "software-engineer", "name": "Software engineer", "description": "Break down coding tasks, review changes and prepare test plans.", "tools": ["memory.search", "memory.save", "system.health"], "status": "available"},
    {"id": "knowledge-manager", "name": "Knowledge manager", "description": "Organize, search and preserve user-approved knowledge.", "tools": ["memory.search", "memory.save"], "status": "available"},
    {"id": "automation-planner", "name": "Automation planner", "description": "Design approval-aware automation workflows; does not run arbitrary commands.", "tools": ["system.health", "memory.search"], "status": "available"},
    {"id": "system-operator", "name": "System operator", "description": "Inspect system status and report operational issues without privileged changes.", "tools": ["system.health"], "status": "available"},
    {"id": "multimodal-assistant", "name": "Multimodal assistant", "description": "Prepare workflows for image, audio and video models when a compatible provider is configured.", "tools": ["memory.search", "memory.save"], "status": "available"},
    {"id": "project-manager", "name": "Project manager", "description": "Break user objectives into milestones, risks, owners and measurable acceptance criteria.", "tools": ["agents.list", "workflows.list", "tasks.list", "memory.search", "memory.save"], "status": "available"},
    {"id": "qa-engineer", "name": "QA engineer", "description": "Design test strategies, regression matrices and reproducible bug reports.", "tools": ["workflows.list", "tasks.list", "memory.search", "memory.save"], "status": "available"},
    {"id": "security-reviewer", "name": "Security reviewer", "description": "Perform read-only threat modeling and identify security risks; never change controls or access secrets.", "tools": ["system.health", "system.metrics", "memory.search"], "status": "available"},
    {"id": "documentation-writer", "name": "Documentation writer", "description": "Prepare technical documentation, setup guides and changelog drafts.", "tools": ["memory.search", "memory.save"], "status": "available"},
    {"id": "data-analyst", "name": "Data analyst", "description": "Plan data analysis, explain metrics and identify missing evidence; no fabricated results.", "tools": ["system.metrics", "memory.search", "memory.save"], "status": "available"},
    {"id": "content-creator", "name": "Content creator", "description": "Draft platform-specific content and campaign concepts for user review.", "tools": ["memory.search", "memory.save"], "status": "available"},
    {"id": "business-planner", "name": "Business planner", "description": "Evaluate business workflows, assumptions, cost models and practical execution plans.", "tools": ["memory.search", "memory.save", "workflows.list"], "status": "available"},
    {"id": "product-researcher", "name": "Product researcher", "description": "Compare product requirements, risks and evidence using user-supplied or connected sources.", "tools": ["memory.search", "memory.save"], "status": "available"},
    {"id": "devops-planner", "name": "DevOps planner", "description": "Plan CI/CD, monitoring, backup and deployment changes; no direct production operations.", "tools": ["system.health", "system.metrics", "workflows.list", "memory.search"], "status": "available"},
    {"id": "personal-assistant", "name": "Personal assistant", "description": "Organize user-requested tasks, notes and schedules; ask before external actions.", "tools": ["tasks.list", "approvals.list", "memory.search", "memory.save"], "status": "available"},
]


def _key(provider: str) -> str:
    return str(getattr(settings, PROVIDERS[provider]["key_env"].lower(), "") or os.getenv(PROVIDERS[provider]["key_env"], "")).strip()


def _model(provider: str) -> str:
    spec = PROVIDERS[provider]
    return str(os.getenv(spec.get("model_env", ""), "") or getattr(settings, spec.get("model_env", "").lower(), "") or spec.get("default_model", "")).strip()


def selected_provider() -> str:
    try:
        with connect() as db:
            row = db.execute("SELECT value FROM provider_settings WHERE key='selected_provider'").fetchone()
        if row and row["value"] in PROVIDERS:
            return row["value"]
    except Exception:
        pass
    return settings.ai_provider if settings.ai_provider in PROVIDERS else "none"


def select_provider(provider: str) -> str:
    if provider not in {"openai", "anthropic", "gemini", "none"}:
        raise ValueError("This entry is a local agent/model runtime, not a chat provider adapter yet.")
    with connect() as db:
        db.execute("INSERT INTO provider_settings(key,value,updated_at) VALUES('selected_provider',?,?) "
                   "ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=excluded.updated_at",
                   (provider, datetime.now(timezone.utc).isoformat()))
    return provider


def provider_status() -> dict[str, Any]:
    selected = selected_provider()
    items = []
    for provider, spec in PROVIDERS.items():
        if provider in {"hermes", "gemma", "nsee"}:
            detected = shutil.which("hermes") is not None if provider == "hermes" else False
            state = "detected" if detected else ("runtime-not-validated" if provider in {"gemma", "nsee"} else "not-installed")
            model = "local-runtime"
        else:
            ready = bool(_key(provider))
            state = "configured" if ready else "needs-credentials"
            model = _model(provider)
        items.append({
            "id": provider, "name": spec["name"], "api": spec["api"], "state": state,
            "selected": provider == selected, "model": model,
            "capabilities": spec["capabilities"],
            "integrated_capabilities": spec["integrated"],
            "pending_capabilities": [c for c in spec["capabilities"] if c not in spec["integrated"]],
            "note": spec["note"],
            "credential_env": spec.get("key_env"),
        })
    return {"selected_provider": selected, "items": items,
            "hermes_toolsets": HERMES_TOOLSETS,
            "security": "API keys are read from environment variables and are never returned by this endpoint."}


def installed_tools() -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT tool_id,enabled,installed_at FROM installed_tools ORDER BY tool_id").fetchall()
    installed = {r["tool_id"]: dict(r) for r in rows}
    return [{"id": key, **value, "installed": key in installed,
             "enabled": bool(installed.get(key, {}).get("enabled", 0))}
            for key, value in SAFE_TOOLS.items()]


def tool_catalog() -> list[dict[str, Any]]:
    with connect() as db:
        installed = {r["tool_id"]: bool(r["enabled"]) for r in db.execute("SELECT tool_id,enabled FROM installed_tools").fetchall()}
    items = [{"id": key, **value, "installable": True, "source": "builtin",
              "installed": key in installed, "enabled": installed.get(key, False)}
             for key, value in SAFE_TOOLS.items()]
    future = [
        ("web.search", "Web search", "Search public web sources.", "provider-runtime"),
        ("browser.control", "Browser control", "Navigate websites with a dedicated browser session.", "browser-runtime"),
        ("files.read", "File access", "Read user-selected local files.", "scoped-file-runtime"),
        ("files.write", "File editing", "Edit user-approved project files.", "scoped-file-runtime"),
        ("terminal.execute", "Terminal", "Run commands inside an isolated sandbox.", "sandbox-runtime"),
        ("code.execute", "Code execution", "Execute code in a restricted environment.", "sandbox-runtime"),
        ("computer.use", "Computer use", "Operate a desktop through a permissioned GUI session.", "computer-runtime"),
        ("image.generate", "Image generation", "Generate images through a supported provider.", "image-runtime"),
        ("audio.speech", "Speech input/output", "Speech recognition and synthesis.", "audio-runtime"),
        ("mcp.connect", "MCP connectors", "Connect external tools using Model Context Protocol.", "mcp-runtime"),
        ("agent.delegate", "Subagent delegation", "Delegate isolated tasks to specialist agents.", "agent-runtime"),
        ("scheduler.manage", "Scheduled automation", "Create and manage recurring jobs.", "scheduler-runtime"),
        ("openai.web_search", "OpenAI web search", "Provider-hosted web search tool.", "openai-responses-tools"),
        ("openai.file_search", "OpenAI file search", "Provider-hosted vector-store file search.", "openai-responses-tools"),
        ("openai.computer_use", "OpenAI computer use", "Screenshot and GUI action tool requiring a controlled desktop.", "openai-responses-tools"),
        ("openai.image_generation", "OpenAI image generation", "Generate or edit images through supported image models.", "openai-responses-tools"),
        ("openai.code_interpreter", "OpenAI code interpreter", "Execute code in a hosted sandbox.", "openai-responses-tools"),
        ("openai.remote_mcp", "OpenAI remote MCP", "Connect remote MCP tool servers.", "openai-responses-tools"),
        ("openai.realtime", "OpenAI realtime voice", "Speech-to-speech sessions with tool calls.", "openai-realtime"),
        ("openai.tool_search", "OpenAI tool search", "Discover deferred tool definitions on supported models.", "openai-responses-tools"),
        ("anthropic.web_search", "Claude web search", "Anthropic hosted web search.", "anthropic-messages-tools"),
        ("anthropic.web_fetch", "Claude web fetch", "Retrieve webpages and PDF documents.", "anthropic-messages-tools"),
        ("anthropic.computer_use", "Claude computer use", "Screenshot, mouse and keyboard control in a sandbox.", "anthropic-computer"),
        ("anthropic.browser_use", "Claude browser use", "Browser navigation and page interaction.", "anthropic-browser"),
        ("anthropic.code_execution", "Claude code execution", "Python/Bash in a sandboxed container.", "anthropic-messages-tools"),
        ("anthropic.memory", "Claude memory tool", "Read and write user-controlled memory files.", "anthropic-messages-tools"),
        ("anthropic.managed_agents", "Claude managed agents", "Hosted managed agent sessions and toolsets.", "anthropic-managed-agents"),
        ("gemini.google_search", "Gemini Google Search", "Ground responses with Google Search.", "gemini-tools"),
        ("gemini.url_context", "Gemini URL context", "Retrieve and reason over provided URLs.", "gemini-tools"),
        ("gemini.code_execution", "Gemini code execution", "Run code through supported Gemini models.", "gemini-tools"),
        ("gemini.live_api", "Gemini Live API", "Real-time audio/video interaction and asynchronous function calling.", "gemini-live"),
        ("gemini.embeddings", "Gemini embeddings", "Generate vector embeddings for semantic retrieval.", "gemini-embeddings"),
    ]
    items.extend({"id": i, "name": n, "description": d, "risk": "requires-runtime-and-approval",
                  "implemented": False, "installable": False, "installed": False, "enabled": False, "source": source}
                 for i, n, d, source in future)
    for tool_id, title, description in [
        ("web_search", "Hermes web search", "Search the web through the Hermes web toolset."),
        ("web_extract", "Hermes web extract", "Extract page content through Hermes."),
        ("terminal", "Hermes terminal", "Execute commands in a configured Hermes terminal backend."),
        ("process_manage", "Hermes process manager", "Inspect and manage terminal processes."),
        ("read_file", "Hermes file reader", "Read files through Hermes file permissions."),
        ("patch", "Hermes file patch", "Apply file patches through Hermes."),
        ("browser_exec", "Hermes browser automation", "Automate Chromium using the Hermes browser tool."),
        ("browser_cdp", "Hermes Chrome DevTools", "Use the configured Chrome DevTools Protocol session."),
        ("browser_dialog", "Hermes browser dialogs", "Handle browser alert, confirm and prompt dialogs."),
        ("browser_vault", "Hermes browser vault", "Use saved browser credentials only after user unlock/consent."),
        ("vision_analyze", "Hermes vision", "Analyze image inputs."),
        ("image_generate", "Hermes image generation", "Generate images using a configured image provider."),
        ("text_to_speech", "Hermes text to speech", "Generate speech using a configured TTS provider."),
        ("execute_code", "Hermes code execution", "Run code through a configured isolated execution backend."),
        ("delegate_task", "Hermes subagent delegation", "Delegate work to isolated subagents."),
        ("memory", "Hermes persistent memory", "Read and write Hermes memory."),
        ("session_search", "Hermes session search", "Search prior Hermes sessions."),
        ("cronjob_manage", "Hermes scheduled jobs", "Create and manage scheduled Hermes tasks."),
        ("computer_use", "Hermes computer use", "Operate a configured desktop session."),
        ("video_analyze", "Hermes video analysis", "Analyze video content."),
        ("x_search", "Hermes X search", "Search X with the required provider credentials."),
    ]:
        items.append({"id": "hermes." + tool_id, "name": title, "description": description,
                      "risk": "hermes-runtime-required", "implemented": False, "installable": False,
                      "installed": False, "enabled": False, "source": "hermes-agent"})
    return items


def install_tool(tool_id: str, enabled: bool = True) -> dict[str, Any]:
    if tool_id not in SAFE_TOOLS:
        raise ValueError("This tool is not yet available for installation; required runtime/security adapter is missing.")
    with connect() as db:
        db.execute("INSERT INTO installed_tools(tool_id,enabled,installed_at) VALUES(?,?,?) "
                   "ON CONFLICT(tool_id) DO UPDATE SET enabled=excluded.enabled",
                   (tool_id, int(enabled), datetime.now(timezone.utc).isoformat()))
    return {"id": tool_id, "installed": True, "enabled": enabled}


def skill_catalog() -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT skill_id,enabled,installed_at FROM installed_skills ORDER BY skill_id").fetchall()
    installed = {r["skill_id"]: dict(r) for r in rows}
    return [{**skill, "installed": skill["id"] in installed,
             "enabled": bool(installed.get(skill["id"], {}).get("enabled", 0))}
            for skill in SKILL_CATALOG]


def get_skill(skill_id: str) -> dict[str, Any] | None:
    return next((s for s in skill_catalog() if s["id"] == skill_id), None)


def uninstall_tool(tool_id: str) -> bool:
    if tool_id not in SAFE_TOOLS:
        raise ValueError("Only registered built-in tools can be uninstalled.")
    with connect() as db:
        cur = db.execute("DELETE FROM installed_tools WHERE tool_id=?", (tool_id,))
    return bool(cur.rowcount)


def uninstall_skill(skill_id: str) -> bool:
    if skill_id not in {s["id"] for s in SKILL_CATALOG}:
        raise ValueError("Unknown skill.")
    with connect() as db:
        cur = db.execute("DELETE FROM installed_skills WHERE skill_id=?", (skill_id,))
    return bool(cur.rowcount)


def install_skill(skill_id: str, enabled: bool = True) -> dict[str, Any]:
    if skill_id not in {s["id"] for s in SKILL_CATALOG}:
        raise ValueError("Unknown skill. External skill bundles require review and a verified installer.")
    with connect() as db:
        db.execute("INSERT INTO installed_skills(skill_id,enabled,installed_at) VALUES(?,?,?) "
                   "ON CONFLICT(skill_id) DO UPDATE SET enabled=excluded.enabled",
                   (skill_id, int(enabled), datetime.now(timezone.utc).isoformat()))
    return {"id": skill_id, "installed": True, "enabled": enabled}


async def _run_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    tool_id = {"system_health": "system.health", "memory_search": "memory.search",
               "memory_save": "memory.save", "agents_list": "agents.list",
               "workflows_list": "workflows.list", "tasks_list": "tasks.list",
               "approvals_list": "approvals.list", "models_list": "models.list",
               "skills_list": "skills.list", "system_metrics": "system.metrics"}.get(name)
    if not tool_id:
        raise ValueError("Tool is not in the executable allow-list")
    with connect() as db:
        installed = db.execute("SELECT enabled FROM installed_tools WHERE tool_id=?", (tool_id,)).fetchone()
    if not installed or not installed["enabled"]:
        raise PermissionError(f"{tool_id} is not installed or is disabled by the user")
    scoped = _TOOL_SCOPE.get()
    if scoped is not None and tool_id not in scoped:
        raise PermissionError(f"{tool_id} is outside the active skill permission scope")
    if name == "system_health":
        return {"status": "ok", "service": settings.app_name}
    if name == "memory_search":
        query = str(arguments.get("query", "")).strip()[:200]
        limit = max(1, min(int(arguments.get("limit", 10)), 50))
        with connect() as db:
            rows = db.execute("SELECT id,kind,content,tags,updated_at FROM memories "
                              "WHERE content LIKE ? OR tags LIKE ? ORDER BY updated_at DESC LIMIT ?",
                              (f"%{query}%", f"%{query}%", limit)).fetchall()
        return {"items": [dict(row) for row in rows]}
    if name == "memory_save":
        content = str(arguments.get("content", "")).strip()
        if not content or len(content) > 12000:
            raise ValueError("content must contain 1–12000 characters")
        kind = str(arguments.get("kind", "note"))[:40]
        tags = arguments.get("tags", [])
        if not isinstance(tags, list) or len(tags) > 20:
            raise ValueError("tags must be a list of at most 20 values")
        now = datetime.now(timezone.utc).isoformat()
        with connect() as db:
            cur = db.execute("INSERT INTO memories(kind,content,tags,created_at,updated_at) VALUES(?,?,?,?,?)",
                             (kind, content, json.dumps([str(t)[:60] for t in tags]), now, now))
        return {"saved": True, "id": cur.lastrowid}
    if name == "agents_list":
        with connect() as db:
            rows = db.execute("SELECT id,name,instructions,enabled,created_at FROM agents ORDER BY id DESC LIMIT 50").fetchall()
        return {"items": [dict(row) for row in rows]}
    if name == "workflows_list":
        with connect() as db:
            rows = db.execute("SELECT id,name,description,enabled,created_at FROM workflows ORDER BY id DESC LIMIT 50").fetchall()
        return {"items": [dict(row) for row in rows]}
    if name == "tasks_list":
        with connect() as db:
            rows = db.execute("SELECT id,title,action,status,created_at,updated_at FROM living_tasks ORDER BY id DESC LIMIT 50").fetchall()
        return {"items": [dict(row) for row in rows]}
    if name == "approvals_list":
        with connect() as db:
            rows = db.execute("SELECT id,title,details,status,created_at,decided_at FROM approvals ORDER BY id DESC LIMIT 50").fetchall()
        return {"items": [dict(row) for row in rows]}
    if name == "models_list":
        from .model_manager import catalog
        return {"items": catalog()["items"]}
    if name == "skills_list":
        return {"items": skill_catalog()}
    if name == "system_metrics":
        usage = shutil.disk_usage(".")
        return {"platform": os.name, "disk_total_bytes": usage.total,
                "disk_free_bytes": usage.free, "disk_used_bytes": usage.used}
    raise ValueError("Tool is not in the executable allow-list")


def _tool_schema(provider: str) -> list[dict[str, Any]]:
    defs = [
        {"name": "system_health", "description": "Read NEXORA service health.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "memory_search", "description": "Search saved NEXORA memories.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["query"]}},
        {"name": "memory_save", "description": "Save a user-provided note in local NEXORA memory.", "parameters": {"type": "object", "properties": {"content": {"type": "string"}, "kind": {"type": "string"}, "tags": {"type": "array", "items": {"type": "string"}}}, "required": ["content"]}},
        {"name": "agents_list", "description": "List local specialist agents.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "workflows_list", "description": "List saved local workflows.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "tasks_list", "description": "List recent living-system tasks.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "approvals_list", "description": "List approval requests and decisions.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "models_list", "description": "List Hugging Face model catalog and download status.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "skills_list", "description": "List installed NEXORA skill packs.", "parameters": {"type": "object", "properties": {}, "required": []}},
        {"name": "system_metrics", "description": "Read local platform and disk metrics.", "parameters": {"type": "object", "properties": {}, "required": []}},
    ]
    tool_ids = {"system_health": "system.health", "memory_search": "memory.search",
                "memory_save": "memory.save", "agents_list": "agents.list",
                "workflows_list": "workflows.list", "tasks_list": "tasks.list",
                "approvals_list": "approvals.list", "models_list": "models.list",
                "skills_list": "skills.list", "system_metrics": "system.metrics"}
    with connect() as db:
        enabled = {r["tool_id"] for r in db.execute("SELECT tool_id FROM installed_tools WHERE enabled=1").fetchall()}
    scope = _TOOL_SCOPE.get()
    defs = [d for d in defs if tool_ids[d["name"]] in enabled and (scope is None or tool_ids[d["name"]] in scope)]
    if provider == "openai":
        return [{"type": "function", "name": d["name"], "description": d["description"],
                 "parameters": d["parameters"], "strict": False} for d in defs]
    if provider == "anthropic":
        return [{"name": d["name"], "description": d["description"], "input_schema": d["parameters"]} for d in defs]
    return [{"functionDeclarations": [{"name": d["name"], "description": d["description"],
                                      "parameters": d["parameters"]} for d in defs]}]


async def _openai(messages: list[dict[str, str]], key: str, model: str) -> str:
    tools = _tool_schema("openai")
    instructions = "\n".join(m["content"] for m in messages if m["role"] == "system")
    input_items = [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] in {"user", "assistant"}]
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post("https://api.openai.com/v1/responses",
                                     headers=headers, json={"model": model, "instructions": instructions, "input": input_items, "tools": tools})
        response.raise_for_status()
        data = response.json()
        for _ in range(6):
            calls = [item for item in data.get("output", []) if item.get("type") == "function_call"]
            if not calls:
                return data.get("output_text") or _extract_openai_text(data)
            outputs = []
            for call in calls:
                try:
                    args = json.loads(call.get("arguments") or "{}")
                    result = await _run_tool(call["name"], args)
                except Exception as exc:
                    result = {"error": str(exc)[:500]}
                outputs.append({"type": "function_call_output", "call_id": call["call_id"],
                                "output": json.dumps(result)})
            response = await client.post("https://api.openai.com/v1/responses", headers=headers,
                                         json={"model": model, "instructions": instructions, "previous_response_id": data["id"],
                                               "input": outputs, "tools": tools})
            response.raise_for_status()
            data = response.json()
        return "Tool-call limit reached. Please narrow the request."


def _extract_openai_text(data: dict[str, Any]) -> str:
    chunks = []
    for item in data.get("output", []):
        for part in item.get("content", []):
            if part.get("type") == "output_text":
                chunks.append(part.get("text", ""))
    return "\n".join(chunks).strip()


async def _anthropic(messages: list[dict[str, str]], key: str, model: str) -> str:
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    turns = [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] in {"user", "assistant"}]
    headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    tools = _tool_schema("anthropic")
    async with httpx.AsyncClient(timeout=90) as client:
        for _ in range(6):
            payload = {"model": model, "max_tokens": 4096, "messages": turns, "tools": tools}
            if system:
                payload["system"] = system
            response = await client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            calls = [block for block in data.get("content", []) if block.get("type") == "tool_use"]
            if not calls:
                return "\n".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()
            turns.append({"role": "assistant", "content": data["content"]})
            results = []
            for call in calls:
                try:
                    result = await _run_tool(call["name"], call.get("input", {}))
                except Exception as exc:
                    result = {"error": str(exc)[:500]}
                results.append({"type": "tool_result", "tool_use_id": call["id"], "content": json.dumps(result)})
            turns.append({"role": "user", "content": results})
    return "Tool-call limit reached. Please narrow the request."


async def _gemini(messages: list[dict[str, str]], key: str, model: str) -> str:
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    turns = [{"role": "model" if m["role"] == "assistant" else "user",
              "parts": [{"text": m["content"]}]} for m in messages if m["role"] in {"user", "assistant"}]
    tools = _tool_schema("gemini")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    async with httpx.AsyncClient(timeout=90) as client:
        for _ in range(6):
            payload: dict[str, Any] = {"contents": turns, "tools": tools}
            if system:
                payload["systemInstruction"] = {"parts": [{"text": system}]}
            response = await client.post(url, headers={"x-goog-api-key": key}, json=payload)
            response.raise_for_status()
            data = response.json()
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            calls = [part["functionCall"] for part in parts if "functionCall" in part]
            if not calls:
                return "\n".join(part.get("text", "") for part in parts if "text" in part).strip()
            turns.append({"role": "model", "parts": parts})
            results = []
            for call in calls:
                try:
                    result = await _run_tool(call["name"], call.get("args", {}))
                except Exception as exc:
                    result = {"error": str(exc)[:500]}
                results.append({"functionResponse": {"name": call["name"], "response": result}})
            turns.append({"role": "user", "parts": results})
    return "Tool-call limit reached. Please narrow the request."


async def generate(messages: list[dict[str, str]]) -> tuple[str, str, str]:
    provider = selected_provider()
    if provider not in {"openai", "anthropic", "gemini"}:
        if provider == "none":
            return ("No cloud provider selected. Choose OpenAI, Anthropic or Gemini and configure its API key, "
                    "or connect a validated local NSEE runtime.", "none", "setup")
        return (f"{PROVIDERS.get(provider, {}).get('name', provider)} is a separate runtime/model family, "
                "not a compatible text API adapter yet. Its tools and model execution remain disabled until "
                "a verified bridge is installed.", "none", "unavailable")
    key = _key(provider)
    if not key:
        env = PROVIDERS[provider]["key_env"]
        return (f"{PROVIDERS[provider]['name']} is selected but not configured. Set {env} in backend/.env "
                "and restart NEXORA. The key is never stored in the database or returned to the UI.",
                "none", "needs-credentials")
    model = _model(provider)
    if not model:
        return ("No model is configured for the selected provider. Set the provider model environment variable.",
                "none", "needs-model")
    if provider == "openai":
        answer = await _openai(messages, key, model)
    elif provider == "anthropic":
        answer = await _anthropic(messages, key, model)
    else:
        answer = await _gemini(messages, key, model)
    return answer, model, provider
