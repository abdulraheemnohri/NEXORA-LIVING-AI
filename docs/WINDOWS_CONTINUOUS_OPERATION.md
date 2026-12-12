# Windows 10/11 continuous local operation

## Install
Open PowerShell in the repository folder and run:
```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\windows\Install-Nexora.ps1
```
Requires Python 3.11+ and Node.js 20+. The installer creates a local Python virtual environment, installs backend/frontend dependencies, and registers a current-user Task Scheduler task that starts at logon. No Docker, cloud host or paid service is required.

## Control
- Dashboard: http://127.0.0.1:5173
- API: http://127.0.0.1:8000
- Stop: `powershell -ExecutionPolicy Bypass -File .\scripts\windows\Stop-Nexora.ps1`
- Uninstall startup task: `powershell -ExecutionPolicy Bypass -File .\scripts\windows\Uninstall-Nexora.ps1`

The supervisor restarts the backend or frontend process if it exits and writes logs under `data/windows-runtime/`. Task Scheduler restarts the supervisor after an unexpected exit. The local living worker defaults to 22 active hours per day and a 2-hour configurable maintenance window. The host must be powered on and the user must be logged in; this is not a Windows service running before user logon.

Keep the backend bound to localhost. The installer does not open firewall ports or expose the API to the LAN. Model inference remains unavailable until a native NSEE model adapter is implemented and validated.
