$ErrorActionPreference = "Stop"

$root = "D:\Nexus project"
$server = Join-Path $PSScriptRoot "server.py"

if ((Get-Location).Path.TrimEnd("\") -ne $root) {
    throw "Run from D:\Nexus project"
}

if (!(Test-Path $server)) {
    throw "NEXUS web server file missing."
}

Write-Host "Starting NEXUS X local website..."
Write-Host "Open http://127.0.0.1:8765 in your browser."

py -3.12 $server
