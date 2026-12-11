# FILE: scripts/wp-bootstrap.ps1
# DOES: One-time WordPress setup inside Docker: installs WP, activates the theme and plugin,
#       creates pages.
# HOLDS: Runs the wpcli container which executes infra/wordpress/bootstrap.sh.
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
docker compose --profile tools run --rm wpcli
