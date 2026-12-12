# NEXORA LIVING AI — Project Status

Updated: 2026-12-12
Working branch: `feature/native-silicon-engine`
Pull request: [#5](https://github.com/abdulraheemnohri/NEXORA-LIVING-AI/pull/5)

## Product definition

NEXORA is a user-directed, local-first AI operating system intended to behave like a continuously managed digital organization. It receives explicit user objectives, plans work through specialized agents, retains knowledge, monitors its runtime, and grows reusable capabilities under a trusted permission boundary.

The system must never invent authority. System 1 (trusted policy/control plane) is not self-modifiable by System 2 (replaceable model intelligence). Model, skill and runtime changes require validation and the appropriate user approval.

## Implemented

### Living control plane
- FastAPI lifespan starts and stops a persistent asynchronous worker.
- SQLite-backed durable task queue with queued, approval-pending, running, completed, failed, interrupted and cancelled states.
- Heartbeat and operating status APIs.
- Default 22 active hours per day with a 2-hour maintenance window at 02:00 in Asia/Karachi.
- Schedule can be configured for 1–24 active hours, timezone, worker interval and pause/enable.
- Queue survives process restart. In-flight tasks are marked interrupted and are not automatically replayed; retry requires an explicit user action.
- Daily maintenance runs SQLite quick integrity check and PRAGMA optimize once per local calendar day during the maintenance window.
- Audit events record task, approval, skill and maintenance lifecycle changes.

### User-directed task execution
The only executable built-in actions at this milestone are:
- `system.health`
- `memory.search`
- `memory.save`

Unknown actions are rejected. Arbitrary shell, PowerShell, generated code, network actions and unrestricted browser/file operations are not available to the living worker.

### Controlled self-growth
- Declarative skill definitions can be created and stored with versions.
- Skill lifecycle: draft → static validation → explicit approval → activation → user-triggered run.
- Static validation does not execute the skill.
- Active skills can only compose the current safe built-in actions.
- Running a skill enqueues its steps in the durable task queue.
- Skills cannot install arbitrary code or change System 1 permissions.

### Windows continuous local operation
- Windows PowerShell installer creates a current-user Task Scheduler startup task.
- Supervisor starts the FastAPI backend and Vite frontend and restarts child processes if they exit.
- Stop/uninstall scripts are included.
- Logs and process manifest are written under `data/windows-runtime/`.
- Requires the host to be powered on and the user to be logged in; this is not a Windows service running before logon.

### Native model runtime foundation
- Portable C11 reference operators and bounded arena.
- Safetensors header parser and bounded random-access tensor reader.
- Symmetric INT8 quantization and reference INT8 matrix multiplication.
- Curated Hugging Face mini-model catalog and explicit download manager.
- No llama.cpp or Qualcomm QNN inference path.


### Multi-provider intelligence and capability registry
- Provider manager exposes OpenAI Responses API, Anthropic Messages API and Gemini GenerateContent API adapters.
- Shared function-calling loop can invoke only the installed local tools: `system.health`, `memory.search` and `memory.save`.
- Provider credentials are read from backend environment variables; status endpoints never return secret values.
- Sixteen built-in skill packs are seeded into the local registry: research assistant, software engineer, knowledge manager, automation planner, system operator and multimodal assistant.
- Safe local tools can be installed, disabled and uninstalled; disabled tools are rejected at execution time.
- Provider capability inventory tracks upstream features separately from NEXORA-integrated features.
- Hermes toolsets and major tools are catalogued as runtime-pending; no third-party Hermes plugin or skill is silently installed.
- Gemma 4 E2B, E4B, 12B Unified and 26B A4B checkpoints are listed with modalities, context sizes and hardware warnings. They are downloadable by explicit user action but are not executable by NSEE yet.

## Not yet implemented

- A verified native transformer inference runtime and model token generation.
- Qwen2/Qwen3 config importer, tokenizer and graph builder.
- General natural-language task planning connected to executable NSEE inference.
- General code-writing or code-installing self-growth pipeline.
- System 1 cryptographic policy receipts, signed skill bundles and full rollback.
- Native Android model runtime/JNI integration.
- Hexagon v81/HVX/HMX kernels, on-chip MoE fusion and device-verified DMA.
- Gated DeltaNet kernels and 20B Engram/UFS storage streaming.
- Remote device pairing, authentication/TLS gateway and secure multi-device task relay.
- Offline wake-word, neural STT/TTS and autonomous browser execution.

The 8 MB fused MoE and 20B Engram streaming requirements remain hardware-specific targets, not delivered capabilities.

## Current verification

CI workflow covers backend tests, frontend TypeScript build/tests, PC-agent tests, native C build/tests and Windows PowerShell syntax validation. Check the latest [Actions runs](https://github.com/abdulraheemnohri/NEXORA-LIVING-AI/actions).

## Immediate next milestones

1. Native safetensors shard index and OS-specific bounded file adapter.
2. Qwen2-family config and tokenizer parser in native C.
3. Qwen2.5-0.5B graph importer and reference CPU inference.
4. Differential model output tests and memory/latency profiling.
5. Add packed INT4 kernels and calibrated quantization.
6. Integrate model inference into the living planner only after validation.
7. Expand skill actions through typed, isolated, reviewed adapters.
8. Add authenticated device pairing before any LAN/remote operation.

## Operating safety

Do not expose the API beyond localhost until authentication, TLS, per-device identity and firewall rules are implemented. Do not treat model downloads as executable inference capability. Do not activate a new backend or skill solely because it was downloaded or proposed.
