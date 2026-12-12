# FILE: scripts/local-stack.ps1
# DOES: PowerShell shortcut for scripts/local_stack.py, the no-Docker stack (nginx + PHP + WordPress/SQLite + six services + mail sink).
# HOLDS: Passes its arguments to the Python script using the project virtual environment. Usage: .\scripts\local-stack.ps1 setup | up | down | status
$root = Split-Path -Parent $PSScriptRoot
& "$root\.venv\Scripts\python.exe" "$root\scripts\local_stack.py" @args
