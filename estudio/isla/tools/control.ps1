# Control del estudio desde el panel: pausar / reanudar TODO el trabajo y modo de trabajo nocturno.
#   powershell -File isla/tools/control.ps1 -Action pause|resume|night-on|night-off
# Pausar CONGELA (no cierra) cada proceso del estudio que esté trabajando: Blender (render y storyboard),
# el montaje de Remotion (node, compositor, navegador sin ventana), ffmpeg y los scripts de voces, música y efectos.
# Reanudar los descongela y siguen exactamente donde iban; no se pierde ni un fotograma.
param([ValidateSet('pause', 'resume', 'night-on', 'night-off')][string]$Action)
$studio = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $studio
$ctlFile = Join-Path $studio 'isla/control.json'
$ctl = if (Test-Path $ctlFile) { Get-Content $ctlFile -Raw | ConvertFrom-Json } else { [pscustomobject]@{ paused = $false; night = $false } }
if (-not ($ctl.PSObject.Properties.Name -contains 'suspended')) { $ctl | Add-Member suspended @() }
function Save-Ctl { $ctl | ConvertTo-Json | Set-Content -Path $ctlFile -Encoding UTF8 }

Add-Type -Namespace Estudio -Name Proc -MemberDefinition @'
[DllImport("ntdll.dll")] public static extern int NtSuspendProcess(System.IntPtr h);
[DllImport("ntdll.dll")] public static extern int NtResumeProcess(System.IntPtr h);
'@

# Procesos del estudio: todo Blender, y node / cmd / ffmpeg / compositor / navegador de Remotion que
# trabajen sobre esta carpeta. Nunca la app de Claude, ni PowerShell (el vigilante del pipeline sigue
# despierto para saber que es una pausa y no un cuelgue), ni el navegador normal del usuario.
function Get-StudioProcs {
  $esc = [regex]::Escape($studio)
  Get-CimInstance Win32_Process | Where-Object {
    $n = $_.Name.ToLower(); $c = "$($_.CommandLine)"
    if ($_.ProcessId -eq $PID) { return $false }
    if ($n -eq 'blender.exe') { return $true }
    if ($n -in @('node.exe', 'cmd.exe', 'ffmpeg.exe', 'ffprobe.exe', 'remotion.exe') -and ($c -match $esc -or $c -match 'remotion')) { return $true }
    if ($n -like '*compositor*') { return $true }
    if ($n -in @('msedge.exe', 'chrome.exe', 'chrome-headless-shell.exe') -and $c -match 'remotion') { return $true }
    return $false
  }
}

switch ($Action) {
  'pause' {
    $ctl.paused = $true
    $done = @()
    foreach ($p in Get-StudioProcs) {
      try {
        $h = (Get-Process -Id $p.ProcessId -ErrorAction Stop).Handle
        [void][Estudio.Proc]::NtSuspendProcess($h)
        $done += $p.ProcessId
      } catch {}
    }
    $ctl.suspended = @($ctl.suspended) + $done | Select-Object -Unique
    Save-Ctl
    node isla/tools/progreso.mjs log control "PAUSADO desde el panel: $($done.Count) procesos congelados (Blender, montaje, voces o música). Nada se pierde."
  }
  'resume' {
    $ids = @($ctl.suspended) + @(Get-StudioProcs | ForEach-Object { $_.ProcessId }) | Select-Object -Unique
    $n = 0
    foreach ($id in $ids) {
      try {
        $h = (Get-Process -Id $id -ErrorAction Stop).Handle
        [void][Estudio.Proc]::NtResumeProcess($h)
        $n++
      } catch {}
    }
    $ctl.paused = $false
    $ctl.suspended = @()
    Save-Ctl
    node isla/tools/progreso.mjs log control "REANUDADO desde el panel: $n procesos siguen donde iban"
  }
  'night-on' {
    $ctl.night = $true; Save-Ctl
    $running = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'nightguard\.ps1' }
    if (-not $running) {
      Start-Process powershell -WindowStyle Hidden -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $PSScriptRoot 'nightguard.ps1'))
    }
    node isla/tools/progreso.mjs log control 'MODO NOCHE: pantalla apagada, el equipo no se suspende hasta terminar'
  }
  'night-off' {
    $ctl.night = $false; Save-Ctl
    node isla/tools/progreso.mjs log control 'modo noche desactivado'
  }
}
