# Hoja de contacto: junta los JPG de una carpeta en una cuadrícula con el número de frame.
# powershell -File isla/tools/contact.ps1 -Dir isla/projects/piloto/stills -Out isla/projects/piloto/storyboard.jpg -Cols 7 -W 270
param([string]$Dir, [string]$Out, [int]$Cols = 7, [int]$W = 270)
Add-Type -AssemblyName System.Drawing
$files = Get-ChildItem -LiteralPath $Dir -Filter *.jpg | Sort-Object Name
$first = [System.Drawing.Image]::FromFile($files[0].FullName)
$H = [int]($W * $first.Height / $first.Width); $first.Dispose()
$rows = [math]::Ceiling($files.Count / $Cols)
$bmp = New-Object System.Drawing.Bitmap ($Cols * $W), ($rows * $H)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object System.Drawing.Font 'Arial', 14, ([System.Drawing.FontStyle]::Bold)
$i = 0
foreach ($f in $files) {
  $img = [System.Drawing.Image]::FromFile($f.FullName)
  $x = ($i % $Cols) * $W; $y = [math]::Floor($i / $Cols) * $H
  $g.DrawImage($img, $x, $y, $W, $H)
  $g.FillRectangle([System.Drawing.Brushes]::Black, $x, $y, 60, 22)
  $g.DrawString($f.BaseName, $font, [System.Drawing.Brushes]::White, $x + 3, $y + 2)
  $img.Dispose(); $i++
}
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Jpeg)
$g.Dispose(); $bmp.Dispose()
"hoja: $Out"
