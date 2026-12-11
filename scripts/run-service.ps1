# FILE: scripts/run-service.ps1
# DOES: Starts one microservice locally with auto-reload, without Docker.
# HOLDS: Sets PYTHONPATH to services/common plus the service, then runs uvicorn from the virtual
#       environment.
param(
    [Parameter(Mandatory)][ValidateSet('lead','calculator','integrations','reconciliation','assistant','notify')][string]$Name,
    [int]$Port = 0
)
$root = Split-Path -Parent $PSScriptRoot
$ports = @{ lead = 8001; calculator = 8002; integrations = 8003; reconciliation = 8004; assistant = 8005; notify = 8006 }
if ($Port -eq 0) { $Port = $ports[$Name] }
$env:PYTHONPATH = "$root\services\common;$root\services\$Name"
Set-Location "$root\services\$Name"
& "$root\.venv\Scripts\python.exe" -m uvicorn "${Name}_service.main:app" --reload --port $Port
