$ErrorActionPreference = "Continue"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"
$Python = Join-Path $Backend ".venv\Scripts\python.exe"
$Npm = (Get-Command npm.cmd -ErrorAction Stop).Source
$Runtime = Join-Path $Root "data\windows-runtime"
New-Item -ItemType Directory -Force -Path $Runtime | Out-Null
$Manifest = Join-Path $Runtime "processes.json"
$Log = Join-Path $Runtime "supervisor.log"
$BackendOut = Join-Path $Runtime "backend.out.log"
$BackendErr = Join-Path $Runtime "backend.err.log"
$FrontendOut = Join-Path $Runtime "frontend.out.log"
$FrontendErr = Join-Path $Runtime "frontend.err.log"
$BackendProcess = $null
$FrontendProcess = $null
$PID | Set-Content (Join-Path $Runtime "supervisor.pid")

function Write-State {
    $backendPid = $null
    $frontendPid = $null
    if ($BackendProcess) { $backendPid = $BackendProcess.Id }
    if ($FrontendProcess) { $frontendPid = $FrontendProcess.Id }
    @{
        supervisor = $PID
        backend = $backendPid
        frontend = $frontendPid
        updated_at = (Get-Date).ToString("o")
    } | ConvertTo-Json | Set-Content $Manifest
}
function Start-Backend {
    if (-not (Test-Path $Python)) { throw "Virtual environment missing. Run Install-Nexora.ps1." }
    $script:BackendProcess = Start-Process -FilePath $Python -ArgumentList @("-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000") -WorkingDirectory $Backend -WindowStyle Hidden -PassThru -RedirectStandardOutput $BackendOut -RedirectStandardError $BackendErr
    Add-Content $Log "Started backend PID $($script:BackendProcess.Id)"
}
function Start-Frontend {
    $script:FrontendProcess = Start-Process -FilePath $Npm -ArgumentList @("run","dev","--","--host","127.0.0.1") -WorkingDirectory $Frontend -WindowStyle Hidden -PassThru -RedirectStandardOutput $FrontendOut -RedirectStandardError $FrontendErr
    Add-Content $Log "Started frontend PID $($script:FrontendProcess.Id)"
}
try {
    while ($true) {
        if (-not $BackendProcess -or $BackendProcess.HasExited) { Start-Backend }
        if (-not $FrontendProcess -or $FrontendProcess.HasExited) { Start-Frontend }
        Write-State
        Start-Sleep -Seconds 5
    }
} finally {
    foreach ($process in @($BackendProcess,$FrontendProcess)) {
        if ($process -and -not $process.HasExited) { Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue }
    }
    Remove-Item (Join-Path $Runtime "supervisor.pid") -Force -ErrorAction SilentlyContinue
    Write-State
}
