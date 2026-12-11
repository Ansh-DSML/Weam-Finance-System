# FILE: scripts/bootstrap-env.ps1
# DOES: Creates the Python virtual environment and installs requirements.txt.
# HOLDS: Checks Python 3.11+, makes .venv, upgrades pip, installs requirements.txt, prints the
#       activation command.
param([string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot))
$ErrorActionPreference = 'Stop'
Set-Location $ProjectRoot

function Find-Python {
    foreach ($c in @(@('py','-3'), @('python'), @('python3'))) {
        try {
            $v = & $c[0] $c[1..($c.Length-1)] -c "import sys;print('%d.%d'%sys.version_info[:2])" 2>$null
            if ($LASTEXITCODE -eq 0 -and [version]$v -ge [version]'3.11') { return ,$c }
        } catch { }
    }
    throw "Python 3.11+ was not found. Install it first: winget install Python.Python.3.12"
}

$py = Find-Python
Write-Host "Using: $($py -join ' ')" -ForegroundColor Cyan
& $py[0] $py[1..($py.Length-1)] -m venv .venv
$venvPy = Join-Path $ProjectRoot '.venv\Scripts\python.exe'
& $venvPy -m pip install --upgrade pip
& $venvPy -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }
Write-Host "`nEnvironment ready. Activate with:  .\.venv\Scripts\Activate.ps1" -ForegroundColor Green
