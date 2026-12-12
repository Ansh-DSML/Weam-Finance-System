# FILE: scripts/dev-up.ps1
# DOES: Starts the full Docker stack (WordPress, databases, services, mail catcher).
# HOLDS: Creates .env from .env.example if missing, runs docker compose up --build, prints the
#       local URLs.
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if (-not (Test-Path .env)) { & "$root\.venv\Scripts\python.exe" scripts\gen_env.py }   # strong random secrets, nothing to edit
docker compose up -d --build
Write-Host "`nSite:     http://localhost:8080`nMail:     http://localhost:8025`nFirst run: .\scripts\wp-bootstrap.ps1" -ForegroundColor Green
