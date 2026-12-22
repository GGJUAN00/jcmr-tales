# Render HD desde la escena guardada (.blend), por tramos, con reintentos y avisos en la consola del estudio.
# powershell -File isla/tools/render_hd2.ps1 -Project isla/projects/bruma-largo -Frames 4467 -Chunk 300 -Samples 24
param([string]$Project, [int]$Frames, [int]$Chunk = 300, [int]$Samples = 24, [int]$Tries = 4)
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$name = Split-Path $Project -Leaf
$blend = "$Project/$name.blend"
$out = "public/isla/$name/frames"
node isla/tools/progreso.mjs stage render running "Blender abre la escena guardada y renderiza por tramos de $Chunk fotogramas"
for ($a = 1; $a -le $Frames; $a += $Chunk) {
  $b = [math]::Min($a + $Chunk - 1, $Frames)
  for ($k = 1; $k -le $Tries; $k++) {
    $missing = @($a..$b | Where-Object { -not (Test-Path ("{0}/{1:D4}.jpg" -f $out, $_)) })
    if ($missing.Count -eq 0) { break }
    $s = $missing[0]
    node isla/tools/progreso.mjs cmd "blender -b $name.blend -P render_blend.py -- --frames $s-$b --samples $Samples"
    if ($k -gt 1) { node isla/tools/progreso.mjs log render "reintento $k del tramo $s-$b" }
    & $blender -b --gpu-backend opengl $blend -P isla/blender/render_blend.py -- --out $out --frames "$s-$b" --samples $Samples 2>&1 |
      Select-String "isla\]|Error|EXCEPTION" | ForEach-Object { $_.Line }
  }
  node isla/tools/progreso.mjs log render "tramo $a-$b listo"
}
$n = @(Get-ChildItem $out -Filter *.jpg).Count
if ($n -ge $Frames) { node isla/tools/progreso.mjs stage render done "$n fotogramas HD" } else { node isla/tools/progreso.mjs stage render error "faltan $($Frames - $n) fotogramas" }
"[listo] $n de $Frames fotogramas $(Get-Date -Format HH:mm:ss)"
