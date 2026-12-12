$ErrorActionPreference = "SilentlyContinue"
& (Join-Path $PSScriptRoot "Stop-Nexora.ps1")
Unregister-ScheduledTask -TaskName "NEXORA-LIVING-AI" -Confirm:$false
Write-Host "NEXORA startup task removed. Project files and model data were preserved."
