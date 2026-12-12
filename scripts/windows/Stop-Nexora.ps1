$ErrorActionPreference = "SilentlyContinue"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Runtime = Join-Path $Root "data\windows-runtime"
$TaskName = "NEXORA-LIVING-AI"
Stop-ScheduledTask -TaskName $TaskName
$Manifest = Join-Path $Runtime "processes.json"
if (Test-Path $Manifest) {
    $state = Get-Content $Manifest -Raw | ConvertFrom-Json
    foreach ($id in @($state.frontend,$state.backend,$state.supervisor)) {
        if ($id) { & taskkill.exe /PID $id /T /F | Out-Null }
    }
}
Write-Host "NEXORA background processes stopped."
