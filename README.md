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
- android: Kotlin + Jetpack Compose companion.
- scripts: Linux install/start/stop.

No cloud account or API key is required for base setup. Keep the API on localhost unless authentication, TLS and firewall rules are configured. Arbitrary shell execution is intentionally disabled.
