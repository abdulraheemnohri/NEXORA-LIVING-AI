# AI Operations Center

The React AI Operations Center uses the FastAPI control-plane routes.

## Available capabilities
- **Knowledge memory:** explicit notes, project facts, preferences, search and delete. Conversation history remains separate.
- **Specialist agents:** user-defined instructions and model-generated task output. Agents cannot call external tools or run shell commands.
- **Workflows:** ordered allow-listed actions: `system.health`, `memory.search`, and `chat.respond`. Unsupported actions are rejected.
- **Approvals:** create and record approved/rejected decisions. Decisions do not themselves execute external actions.
- **Model diagnostics:** inspect the configured OpenAI-compatible endpoint and test its `/v1/models` route.
- **Voice:** browser-native SpeechRecognition and SpeechSynthesis when supported by the browser.
- **Host telemetry:** Linux host platform, Python version, disk and available memory. GPU/NPU utilization is not currently detected.

## Model configuration
Set these values in `backend/.env`:
```env
LLM_BASE_URL=http://127.0.0.1:8080/v1
LLM_MODEL=local-model
```
Restart the backend after changing configuration.

## Safety boundaries
- Do not expose the backend directly to the public internet.
- Do not store provider secrets in frontend/browser storage.
- No arbitrary shell, file-system, browser or network tool execution is exposed to agents/workflows.
- Model downloads and installation are not implemented by this UI.
- Approval decisions are audit records only; they are not execution grants.
- Voice processing runs in the browser. Browser support and offline availability vary.

## Android / LAN use
For a physical Android device, configure a trusted LAN address and explicit CORS origins on the backend. Do not bind to all interfaces or expose port 8000 without adding authentication, TLS and firewall restrictions.
