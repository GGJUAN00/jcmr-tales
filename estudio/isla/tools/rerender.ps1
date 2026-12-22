# Vuelve a renderizar solo algunos tramos de un video ya hecho y lo monta de nuevo.
#   powershell -File isla/tools/rerender.ps1 -Project isla/projects/bruma-largo -Ranges "222-503,1622-1685" [-Samples 24]
# Los fotogramas viejos de esos tramos se mueven a frames_reemplazados/ (no se borran).
param([string]$Project, [string]$Ranges, [int]$Samples = 24)
$ErrorActionPreference = 'Continue'
$name = Split-Path $Project -Leaf
$blend = "$Project/$name.blend"
$out = "public/isla/$name/frames"
$bak = "public/isla/$name/frames_reemplazados"
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
New-Item -ItemType Directory -Force $bak | Out-Null
$list = $Ranges.Split(',') | ForEach-Object { $a, $b = $_.Split('-'); [pscustomobject]@{ a = [int]$a; b = [int]$b } }
$total = ($list | ForEach-Object { $_.b - $_.a + 1 } | Measure-Object -Sum).Sum
foreach ($r in $list) {
  for ($f = $r.a; $f -le $r.b; $f++) {
    $p = "$out/{0:D4}.jpg" -f $f
    if (Test-Path $p) { Move-Item $p ("$bak/{0:D4}.jpg" -f $f) -Force }
  }
}
node isla/tools/progreso.mjs stage render running "Re-render de $total fotogramas corregidos en $($list.Count) tramos"
$i = 0
foreach ($r in $list) {
  $i++
  node isla/tools/progreso.mjs cmd "blender -b --gpu-backend opengl $name.blend -P render_blend.py -- --frames $($r.a)-$($r.b) --samples $Samples"
  for ($try = 1; $try -le 3; $try++) {
    & $blender -b --gpu-backend opengl $blend -P isla/blender/render_blend.py -- --out $out --frames "$($r.a)-$($r.b)" --samples $Samples 2>&1 |
      Select-String '\[isla\]|Error' | ForEach-Object { $_.Line }
    $miss = 0
    for ($f = $r.a; $f -le $r.b; $f++) { if (-not (Test-Path ("$out/{0:D4}.jpg" -f $f))) { $miss++ } }
    if ($miss -eq 0) { break }
    node isla/tools/progreso.mjs log render "reintento del tramo $($r.a)-$($r.b) ($miss pendientes)"
  }
  node isla/tools/progreso.mjs log render "tramo $i de $($list.Count) listo ($($r.a)-$($r.b))"
}
$n = (Get-ChildItem $out -Filter *.jpg).Count
node isla/tools/progreso.mjs stage render done "$n fotogramas HD (corregidos: $total)"
node isla/tools/progreso.mjs stage montaje running "Montando el video corregido"
node isla/timeline2.mjs $Project
$mp4 = "out/$name.mp4"
node isla/tools/progreso.mjs cmd "npx remotion render src/index.ts Isla $mp4 --crf=18 --codec=h264"
npx remotion render src/index.ts Isla $mp4 "--props=$Project/timeline.json" --crf=18 --codec=h264 --pixel-format=yuv420p --audio-codec=aac --concurrency=4 "--browser-executable=$edge" 2>&1 | Select-Object -Last 3
if (Test-Path $mp4) {
  node isla/tools/progreso.mjs stage montaje done "$mp4 corregido"
  node isla/tools/progreso.mjs cmd "listo: $mp4"
} else {
  node isla/tools/progreso.mjs stage montaje error 'Remotion no produjo el MP4'
}
