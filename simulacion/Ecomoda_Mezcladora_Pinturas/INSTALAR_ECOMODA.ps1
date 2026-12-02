# INSTALAR_ECOMODA.ps1 - Instala lo necesario para la oficina Ecomoda (Pixel Agents).
# NO PROBADO: escrito sin poder ejecutarlo en este equipo. Revisa los mensajes en pantalla.
$ErrorActionPreference = "Continue"
$docs = $PSScriptRoot  # carpeta donde esta este script (alli estan los personajes)
$personajes = Join-Path $docs "ecomoda_personajes"

# 1) Node.js LTS (necesario para Claude Code y para npx)
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "Instalando Node.js LTS con winget..."
    winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements
    Write-Host "Si Node quedo instalado, cierra y abre PowerShell para que reconozca 'node'."
} else { Write-Host "Node ya esta instalado: $(node --version)" }

# 2) Extension Pixel Agents en VS Code
$code = Join-Path $env:LOCALAPPDATA "Programs\Microsoft VS Code\bin\code.cmd"
if (Test-Path $code) {
    & $code --install-extension pablodelucca.pixel-agents
} else { Write-Host "No encontre code.cmd. Instala la extension a mano desde VS Code." }

# 3) Claude Code (si npm esta disponible tras instalar Node)
$npm = Get-Command npm -ErrorAction SilentlyContinue
if ($npm -and -not (Get-Command claude -ErrorAction SilentlyContinue)) {
    npm install -g @anthropic-ai/claude-code
} elseif (-not $npm) { Write-Host "npm aun no disponible: vuelve a ejecutar este script en una PowerShell nueva." }

# 4) Registrar la carpeta de personajes en la configuracion de Pixel Agents
$dir = Join-Path $env:USERPROFILE ".pixel-agents"
$cfg = Join-Path $dir "config.json"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
if (Test-Path $cfg) { $obj = Get-Content $cfg -Raw | ConvertFrom-Json } else { $obj = [pscustomobject]@{} }
$lista = @()
if ($obj.PSObject.Properties.Name -contains "externalAssetDirectories") { $lista = @($obj.externalAssetDirectories) }
if ($lista -notcontains $personajes) { $lista += $personajes }
$obj | Add-Member -NotePropertyName externalAssetDirectories -NotePropertyValue $lista -Force
$obj | ConvertTo-Json -Depth 10 | Set-Content $cfg -Encoding UTF8
Write-Host "Carpeta de personajes registrada: $personajes"
Write-Host "Listo. Abre VS Code y la carpeta ecomoda_mezcladora."
