# FILE: scripts/sync-logos.ps1
# DOES: Copies logos/ into the theme so a non-Docker or production build contains them.
# HOLDS: Mirrors logos/tools and logos/company into wordpress/wp-
#       content/themes/weam/assets/logos.
$root = Split-Path -Parent $PSScriptRoot
$dest = "$root\wordpress\wp-content\themes\weam\assets\logos"
foreach ($g in 'tools','company') {
    New-Item -ItemType Directory -Force -Path "$dest\$g" | Out-Null
    Copy-Item "$root\logos\$g\*" "$dest\$g" -Recurse -Force -Exclude '.gitkeep'
}
Write-Host "Logos synced to $dest" -ForegroundColor Green
