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
'@
$ES_CONTINUOUS = [uint32]'0x80000000'
$ES_SYSTEM_REQUIRED = [uint32]'0x00000001'
$ctlFile = Join-Path $studio 'isla/control.json'

[Isla.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
Start-Sleep -Seconds 3
[Isla.Power]::PostMessage(0xFFFF, 0x0112, 0xF170, 2) | Out-Null   # apagar la pantalla
Start-Sleep -Seconds 4                                              # deja asentar el clic que activó el modo
$baseline = [Isla.Power]::LastInput()
$reason = 'panel'
while ($true) {
  Start-Sleep -Milliseconds 700
  if ([Isla.Power]::LastInput() -ne $baseline) { $reason = 'teclado/mouse'; break }   # la persona volvió
  $ctl = Get-Content $ctlFile -Raw -ErrorAction SilentlyContinue | ConvertFrom-Json
  if ($ctl -and -not $ctl.night) { $reason = 'panel'; break }
  [Isla.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
}
[Isla.Power]::SetThreadExecutionState($ES_CONTINUOUS) | Out-Null    # vuelve el ahorro de energía normal
$ctl = Get-Content $ctlFile -Raw | ConvertFrom-Json
$ctl.night = $false
$ctl | ConvertTo-Json | Set-Content -Path $ctlFile -Encoding UTF8
node isla/tools/progreso.mjs log control "modo noche terminado ($reason): todo vuelve a la normalidad"
