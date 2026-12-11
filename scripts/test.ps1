# FILE: scripts/test.ps1
# DOES: Runs every automated test (all services plus the shared package).
# HOLDS: pytest from the project root using the virtual environment.
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& "$root\.venv\Scripts\python.exe" -m pytest @args
