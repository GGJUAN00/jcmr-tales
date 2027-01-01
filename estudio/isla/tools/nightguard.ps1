# Modo de trabajo nocturno: apaga la pantalla y mantiene el equipo despierto (sin suspenderse).
# NO termina cuando el video está listo: sigue así hasta que la persona mueve el mouse o toca una tecla.
# Entonces, haya terminado o no el trabajo, todo vuelve a la normalidad (pantalla y ahorro de energía de Windows).
# También termina si se pulsa "Salir del modo noche" en el panel.
$studio = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $studio
Add-Type -Namespace Isla -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
[DllImport("user32.dll")] public static extern int PostMessage(int hWnd, int hMsg, int wParam, int lParam);
[StructLayout(LayoutKind.Sequential)] public struct LASTINPUTINFO { public uint cbSize; public uint dwTime; }
[DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref LASTINPUTINFO plii);
public static uint LastInput() { var i = new LASTINPUTINFO(); i.cbSize = (uint)System.Runtime.InteropServices.Marshal.SizeOf(i); GetLastInputInfo(ref i); return i.dwTime; }
[StructLayout(LayoutKind.Sequential)] public struct POINT { public int X; public int Y; }
[DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
[DllImport("user32.dll")] public static extern short GetAsyncKeyState(int vk);
// Una tecla real: cualquier tecla o botón del mouse menos F13-F24 y las teclas "vacías" que usan los programas para
// mantener despierto el equipo (esas no cuentan como que la persona volvió).
public static bool TeclaReal() {
  for (int vk = 1; vk < 255; vk++) {
    if (vk >= 0x7C && vk <= 0x87) continue;          // F13-F24
    if (vk == 0xFF || vk == 0x07 || vk == 0x0A || vk == 0x0B || vk == 0x5E || vk == 0xE8) continue;
    if (vk == 0x10 || vk == 0xA0 || vk == 0xA1 || vk == 0x90 || vk == 0x91) continue;   // Shift, Bloq Num y Bloq Despl (los usan los «anti-suspensión»)
    if ((GetAsyncKeyState(vk) & 0x8001) != 0) return true;
  }
  return false;
}
'@
$ES_CONTINUOUS = [uint32]'0x80000000'
$ES_SYSTEM_REQUIRED = [uint32]'0x00000001'
$ctlFile = Join-Path $studio 'isla/control.json'

[Isla.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
Start-Sleep -Seconds 3
# Capa negra a pantalla completa en cada monitor: si Windows u otro programa (el montaje usa un navegador sin ventana)
# vuelve a prender el monitor, solo se ve negro. Se quita en cuanto la persona mueve el mouse o toca una tecla.
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$capas = @()
foreach ($scr in [System.Windows.Forms.Screen]::AllScreens) {
  $fm = New-Object System.Windows.Forms.Form
  $fm.FormBorderStyle = 'None'; $fm.BackColor = [System.Drawing.Color]::Black; $fm.TopMost = $true
  $fm.ShowInTaskbar = $false; $fm.StartPosition = 'Manual'; $fm.Bounds = $scr.Bounds
  $fm.Show(); $capas += $fm
}
[System.Windows.Forms.Cursor]::Hide()
[System.Windows.Forms.Application]::DoEvents()
[Isla.Power]::PostMessage(0xFFFF, 0x0112, 0xF170, 2) | Out-Null   # apagar la pantalla
Start-Sleep -Seconds 4                                              # deja asentar el clic que activó el modo
$baseline = [Isla.Power]::LastInput()
$p0 = New-Object Isla.Power+POINT
[Isla.Power]::GetCursorPos([ref]$p0) | Out-Null
[Isla.Power]::TeclaReal() | Out-Null                                 # limpia los «pulsado desde la última vez»
$reason = 'panel'
$vueltas = 0
while ($true) {
  Start-Sleep -Milliseconds 250
  [System.Windows.Forms.Application]::DoEvents()
  foreach ($fm in $capas) { if (-not $fm.TopMost) { $fm.TopMost = $true } }
  # Solo cuenta que la persona volvió si el mouse se movió de verdad (más de 40 píxeles) o tocó una tecla real.
  # Otros programas mandan movimientos de 1 píxel o teclas vacías para que el equipo no se duerma: eso se ignora.
  $p = New-Object Isla.Power+POINT
  [Isla.Power]::GetCursorPos([ref]$p) | Out-Null
  if ([Math]::Abs($p.X - $p0.X) + [Math]::Abs($p.Y - $p0.Y) -gt 40) { $reason = 'mouse'; break }
  if ([Isla.Power]::TeclaReal()) { $reason = 'teclado'; break }
  $li = [Isla.Power]::LastInput()
  if ($li -ne $baseline) {                                          # entrada falsa de otro programa: vuelve a apagar
    $baseline = $li
    Start-Sleep -Milliseconds 300
    [Isla.Power]::PostMessage(0xFFFF, 0x0112, 0xF170, 2) | Out-Null
  }
  $vueltas++
  if ($vueltas % 4 -eq 0) {
    $ctl = Get-Content $ctlFile -Raw -ErrorAction SilentlyContinue | ConvertFrom-Json
    if ($ctl -and -not $ctl.night) { $reason = 'panel'; break }
    [Isla.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
  }
  if ($vueltas % 20 -eq 0) { [Isla.Power]::PostMessage(0xFFFF, 0x0112, 0xF170, 2) | Out-Null }   # cada ~5 s, por si algo la prendió
}
foreach ($fm in $capas) { $fm.Close(); $fm.Dispose() }
[System.Windows.Forms.Cursor]::Show()
[Isla.Power]::SetThreadExecutionState($ES_CONTINUOUS) | Out-Null    # vuelve el ahorro de energía normal
$ctl = Get-Content $ctlFile -Raw | ConvertFrom-Json
$ctl.night = $false
$ctl | ConvertTo-Json | Set-Content -Path $ctlFile -Encoding UTF8
node isla/tools/progreso.mjs log control "modo noche terminado ($reason): todo vuelve a la normalidad"
