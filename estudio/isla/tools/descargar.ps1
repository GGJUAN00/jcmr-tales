# Copia el video final de un proyecto a Descargas\JCMR Tales y abre la carpeta con el archivo seleccionado.
#   powershell -File isla/tools/descargar.ps1 -Slug bruma-largo
param([string]$Slug)
$ErrorActionPreference = 'Stop'
$studio = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$src = Join-Path $studio "out\$Slug.mp4"
if (-not (Test-Path $src)) { Write-Output "ERROR: no existe el video final de '$Slug'"; exit 1 }
$dl = (New-Object -ComObject Shell.Application).NameSpace('shell:Downloads').Self.Path
if (-not $dl) { $dl = Join-Path $env:USERPROFILE 'Downloads' }
$dir = Join-Path $dl 'JCMR Tales'
New-Item -ItemType Directory -Force $dir | Out-Null
$dst = Join-Path $dir "$Slug.mp4"
Copy-Item $src $dst -Force
Start-Process explorer.exe "/select,`"$dst`""
Write-Output "OK: $dst"
