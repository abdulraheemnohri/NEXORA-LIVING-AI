# NEXORA LIVING AI

Local-first AI platform: Linux-hosted FastAPI backend, React control center, and native Android companion.

## Linux installation
Requirements: Linux, Python 3.11+, Node.js 20+, npm, git.
```bash
git clone https://github.com/abdulraheemnohri/NEXORA-LIVING-AI.git
cd NEXORA-LIVING-AI
git checkout feature/linux-react-android-foundation
chmod +x install.sh start.sh stop.sh
./install.sh
./start.sh
```
React: http://127.0.0.1:5173 · API: http://127.0.0.1:8000/docs

The API works in setup mode without a model. For local inference, run a local OpenAI-compatible endpoint (e.g. llama.cpp server), then configure `LLM_BASE_URL=http://127.0.0.1:8080/v1` and `LLM_MODEL=local-model` in `backend/.env`.

## Components
- backend: FastAPI, SQLite conversation memory, local model adapter.
- frontend: React + TypeScript + Vite.
- android: Kotlin + Jetpack Compose companion.\n- agents/pc-agent: authenticated Windows/Linux host agent with scoped telemetry and allow-listed app launch.\n- browser-extension: user-triggered Chrome/Edge companion for active-tab display and URL navigation.
- scripts: Linux install/start/stop.

No cloud account or API key is required for base setup. Keep the API on localhost unless authentication, TLS and firewall rules are configured. Arbitrary shell execution is intentionally disabled.


## AI Operations Center
The React dashboard includes:
- Specialist agents with instruction profiles and model-backed task runs.
- A workflow builder with a strict allow-list: `system.health`, `memory.search`, `chat.respond`.
- Explicit knowledge notes with search and delete.
- Human approval queue (decisions are recorded, not automatically executed).
- Local model endpoint diagnostics.
- Browser-native voice input/output when supported.
- Live Linux host telemetry for disk and available memory.

See [AI Operations Center documentation](docs/AI_OPERATIONS_CENTER.md).

## Verification
```bash
cd backend && pytest -q
cd ../frontend && npm install && npm test && npm run build
```

## Capability boundaries
Model downloading, GPU/NPU telemetry, always-on wake word, offline neural STT/TTS, vision inference, semantic vector memory, remote authentication, arbitrary tool execution, and 3D avatar rendering are not included in this milestone. The project reports unavailable capabilities rather than simulating them. Keep the API on localhost until authentication and TLS are implemented.
\n\nUniversal device control architecture: [docs/UNIVERSAL_CONTROL_ARCHITECTURE.md](docs/UNIVERSAL_CONTROL_ARCHITECTURE.md). PC agent setup: [agents/pc-agent/README.md](agents/pc-agent/README.md). Browser extension: load the `browser-extension` folder as an unpacked extension in Chrome/Edge developer mode.\n