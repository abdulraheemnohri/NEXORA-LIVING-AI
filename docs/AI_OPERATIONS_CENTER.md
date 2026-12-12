# NEXORA LIVING AI — Living Operations Loop

The living operations loop adds durable user-directed task management and a continuously running local control-plane worker.

## Runtime lifecycle
- FastAPI startup initializes SQLite and starts one asynchronous worker loop.
- Each tick writes a heartbeat, checks the operating schedule, and claims at most one queued task.
- Queue state is persisted in SQLite and queued tasks survive process restarts.
- Shutdown cancels the worker cleanly; queued work resumes on next startup.
- Default schedule: 22 active hours per day, with a 2-hour maintenance window beginning at 02:00 Asia/Karachi. Configure 24-hour operation if preferred.
- Maintenance pauses task execution, not API availability or task persistence.

## Built-in task registry
Only deterministic local actions are executable:
- `system.health`: control-plane health.
- `memory.search`: search explicit memory notes.
- `memory.save`: save a supplied knowledge note.

Arbitrary shell commands, generated code, external network actions, file-system automation and unrestricted browser control are rejected. Approval-pending tasks remain in `awaiting_approval`; approval queues the task but does not expand the action allow-list.

## API
- `GET /api/living/status`: operating state, heartbeat, queue counts and capability boundaries.
- `GET /api/living/config`, `PUT /api/living/config`: schedule and worker configuration.
- `GET /api/living/tasks`, `POST /api/living/tasks`: inspect and enqueue tasks.
- `POST /api/living/tasks/{id}/decision?decision=approved|rejected`: approval gate.
- `POST /api/living/tasks/{id}/cancel`: cancel queued work.
- `GET /api/living/audit`: task lifecycle audit events.

## Capability boundary
This is a self-managing control-plane loop, not biological life or a general-purpose autonomous agent. Model inference remains unavailable until NSEE model integration is implemented and validated. The worker cannot invent objectives or act outside user-submitted tasks and the safe built-in registry. Continuous operation requires a powered host and an OS service supervisor.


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

## Self-growth and skill lifecycle
- Users can define reusable declarative skills from the safe built-in action registry.
- Skill lifecycle: draft → static dry-run test → explicit user approval → activation → user-triggered run.
- Static testing validates action names, parameter shapes and bounds; it does not execute the skill.
- Active skills can only compose `system.health`, `memory.search` and `memory.save` until additional adapters are implemented and independently permissioned.
- Skills cannot install arbitrary code, alter the trusted policy kernel (System 1), or expand their own permissions.
- Running an active skill enqueues its steps into the persistent task queue; the operating scheduler processes them.

## Scheduled maintenance
During the configured maintenance window, the worker pauses task execution and performs one daily SQLite `PRAGMA quick_check` plus `PRAGMA optimize`. The run is recorded in the maintenance ledger and exposed through `GET /api/living/maintenance`. The check is idempotent per local calendar day.
