# Termina un video sin intervención: render HD por tramos y montaje final, con vigilancia para que nada se quede pegado.
#   powershell -File isla/tools/pipeline.ps1 -Project isla/projects/boton-13 -Frames 5317 [-Timeline timeline]
#
# Protecciones:
#  - Al empezar se quita cualquier pausa vieja que haya quedado de un video anterior.
#  - Vigilante del render: si Blender pasa $StallMin minutos sin terminar un fotograma, se cierra y se reintenta el tramo
#    desde el primer fotograma que falte (los hechos no se repiten).
#  - Pausar/Reanudar desde el panel sigue funcionando (la pausa detiene Blender; al reanudar se retoma solo).
#  - El montaje (Remotion) tiene tiempo límite y se reintenta si falla o se cuelga.
param([string]$Project, [int]$Frames, [int]$Chunk = 500, [int]$Samples = 16, [int]$Tries = 6,
      [string]$Timeline = 'timeline2', [int]$StallMin = 8, [int]$MontageMin = 50, [switch]$Full)
$ErrorActionPreference = 'Continue'
$studio = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $studio
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$name = Split-Path $Project -Leaf
$blend = "$Project/$name.blend"
$out = "public/isla/$name/frames"
$logDir = "$Project/logs"
New-Item -ItemType Directory -Force $out, $logDir | Out-Null
$ctlFile = 'isla/control.json'

function P { node isla/tools/progreso.mjs @args }
function Get-Ctl { if (Test-Path $ctlFile) { try { return (Get-Content $ctlFile -Raw | ConvertFrom-Json) } catch {} } return [pscustomobject]@{ paused = $false; night = $false } }
function Test-Paused { return [bool](Get-Ctl).paused }
function Count-Frames { return @(Get-ChildItem $out -Filter *.jpg -ErrorAction SilentlyContinue).Count }
function Missing($a, $b) { return @($a..$b | Where-Object { -not (Test-Path ("{0}/{1:D4}.jpg" -f $out, $_)) }) }

# 1) una pausa que quedó de otro video no debe frenar este
if (Test-Paused) {
  $c = Get-Ctl; $c.paused = $false; $c | ConvertTo-Json | Set-Content -Path $ctlFile -Encoding UTF8
  P log control 'Se quitó una pausa vieja que había quedado activada de otro video'
}

function Wait-Resume {
  if (Test-Paused) {
    P stage render pending 'en pausa (pulsa Reanudar en el panel)'
    while (Test-Paused) { Start-Sleep -Seconds 3 }
    P stage render running 'reanudado'
  }
}

# 2) render HD por tramos con vigilante
P stage render running "OpenGL · tramos de $Chunk · vigilante de $StallMin min"
# el fotograma 1 va aparte y sin desenfoque de movimiento: es la portada del video y antes salía barrido
if (-not (Test-Path "$out/0001.jpg")) {
  & $blender -b --gpu-backend opengl $blend -P isla/blender/render_blend.py -- --out $out --frames "1-1" --samples $Samples --no-mblur *> "$logDir/render_portada.log"
}
for ($a = 1; $a -le $Frames; $a += $Chunk) {
  $b = [math]::Min($a + $Chunk - 1, $Frames)
  $fails = 0
  while ($true) {
    Wait-Resume
    $miss = Missing $a $b
    if ($miss.Count -eq 0) { break }
    if ($fails -ge $Tries) { P stage render error "el tramo $a-$b falló $Tries veces"; exit 1 }
    $s = $miss[0]
    P cmd "blender -b --gpu-backend opengl $name.blend -P render_blend.py -- --frames $s-$b --samples $Samples"
    $log = "$logDir/render_$s-$b.log"
    $p = Start-Process -FilePath $blender -PassThru -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError "$log.err" `
      -ArgumentList (@('-b', '--gpu-backend', 'opengl', $blend, '-P', 'isla/blender/render_blend.py', '--', '--out', $out, '--frames', "$s-$b", '--samples', "$Samples", '--persist', '--ligero') + $(if ($Full) { @('--full') } else { @() }))
    $last = Count-Frames; $lastT = Get-Date; $stalled = $false
    while (-not $p.HasExited) {
      Start-Sleep -Seconds 15
      if (Test-Paused) { $lastT = Get-Date; continue }   # congelado por el panel: no es un cuelgue
      $n = Count-Frames
      if ($n -gt $last) { $last = $n; $lastT = Get-Date }
      elseif (((Get-Date) - $lastT).TotalMinutes -ge $StallMin) {
        $stalled = $true
        try { Stop-Process -Id $p.Id -Force -ErrorAction Stop } catch {}
        P log render "Blender se quedó pegado $StallMin min en el tramo ${a}-${b}; reiniciado"
        break
      }
    }
    $still = (Missing $a $b).Count
    if ($still -gt 0) { $fails++; if (-not $stalled) { P log render "reintento del tramo $a-$b ($still pendientes)" } }
  }
  P log render "tramo $a-$b listo"
}
$n = Count-Frames
if ($n -lt $Frames) { P stage render error "faltan $($Frames - $n) fotogramas"; exit 1 }
P stage render done "$n fotogramas HD (1080x1920)"

# 3) montaje final con tiempo límite y reintento
P stage montaje running 'voz + música + efectos + subtítulos → MP4'
node "isla/$Timeline.mjs" $Project
$pub = node isla/tools/publico.mjs $Project   # solo los archivos de este video: antes Remotion copiaba 7 GB
if (-not $pub) { $pub = 'public' }
$mp4 = "out/$name.mp4"
$ok = $false
for ($try = 1; $try -le 2 -and -not $ok; $try++) {
  if (Test-Path $mp4) { Remove-Item $mp4 -Force }
  P cmd "npx remotion render src/index.ts Isla $mp4 (intento $try)"
  $log = "$logDir/montaje_$try.log"
  $p = Start-Process -FilePath "cmd.exe" -PassThru -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError "$log.err" `
    -ArgumentList @('/c', 'npx', 'remotion', 'render', 'src/index.ts', 'Isla', $mp4, "--props=$Project/timeline.json", "--public-dir=$pub", '--crf=18', '--codec=h264',
                    '--pixel-format=yuv420p', '--audio-codec=aac', '--concurrency=4', "--browser-executable=`"$edge`"")
  $deadline = (Get-Date).AddMinutes($MontageMin)
  while (-not $p.WaitForExit(5000)) {
    if (Test-Paused) { $deadline = $deadline.AddSeconds(5) }   # en pausa el reloj del montaje no corre
    if ((Get-Date) -gt $deadline) { break }
  }
  if (-not $p.HasExited) {
    try { Stop-Process -Id $p.Id -Force } catch {}
    Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'remotion' -and $_.CommandLine -match [regex]::Escape($mp4) } |
      ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    P log montaje "El montaje pasó de $MontageMin min: reiniciado"
    continue
  }
  $ok = (Test-Path $mp4) -and ((Get-Item $mp4).Length -gt 1MB)
  if (-not $ok) { P log montaje "El montaje falló (intento $try); ver $log" }
}
if ($ok) {
  $mb = [math]::Round((Get-Item $mp4).Length / 1MB, 1)
  P stage montaje done "$mp4 ($mb MB) listo para Shorts y TikTok"
  P cmd "listo: $mp4"
} else {
  P stage montaje error 'Remotion no produjo el MP4'
  exit 1
}
