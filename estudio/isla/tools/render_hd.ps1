# Render HD por tramos, con reintentos: si Blender se cae, vuelve a arrancar y sigue donde quedó.
# powershell -File isla/tools/render_hd.ps1 -Project isla/projects/piloto -Frames 1230 -Chunk 250 -Samples 24
param([string]$Project, [int]$Frames, [int]$Chunk = 250, [int]$Samples = 24, [int]$Tries = 4)
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$name = Split-Path $Project -Leaf
$out = "public/isla/$name/frames"
for ($a = 1; $a -le $Frames; $a += $Chunk) {
  $b = [math]::Min($a + $Chunk - 1, $Frames)
  for ($k = 1; $k -le $Tries; $k++) {
    $missing = @($a..$b | Where-Object { -not (Test-Path ("{0}/{1:D4}.jpg" -f $out, $_)) })
    if ($missing.Count -eq 0) { break }
    $s = $missing[0]
    "[tramo] $s-$b (intento $k) $(Get-Date -Format HH:mm:ss)"
    & $blender -b --factory-startup -P isla/blender/render.py -- --project $Project --frames "$s-$b" --samples $Samples 2>&1 |
      Select-String "isla\]|Error" | ForEach-Object { $_.Line }
  }
}
$n = @(Get-ChildItem $out -Filter *.jpg).Count
"[listo] $n de $Frames fotogramas $(Get-Date -Format HH:mm:ss)"
