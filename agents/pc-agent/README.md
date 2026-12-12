# NEXORA PC Agent

Runs as a separate local companion on Windows or Linux. It reports host metrics, lists processes and can launch only explicitly configured applications.

## Install
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env`, generate a random token, and set it as `LIVING_AGENT_TOKEN`. Add app names and exact executable paths to `LIVING_ALLOWED_APPS` as JSON, e.g. `{"notepad":"C:/Windows/System32/notepad.exe"}`. Load the environment variables before launching:
```bash
uvicorn app:app --host 127.0.0.1 --port 8765
```
All endpoints require `Authorization: Bearer <token>`. Keep the service bound to loopback. Do not expose it to a LAN or internet without TLS, pairing, rate limits and an audited access-control layer.

## Safety
There is no arbitrary shell, PowerShell, script, file deletion, registry editing, credential access or administrator action. Application launch uses a configured absolute executable path and `shell=False`. Process data may contain usernames; keep the API private.
