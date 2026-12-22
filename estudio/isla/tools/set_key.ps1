# Guarda tu clave de ElevenLabs en Windows (variable de usuario ELEVENLABS_API_KEY) sin mostrarla en pantalla.
Write-Host ""
Write-Host "=== Clave de ElevenLabs ===" -ForegroundColor Cyan
Write-Host "Pega tu clave UNA sola vez y presiona Enter. No se vera mientras la pegas (es normal)."
$s = Read-Host "Clave" -AsSecureString
$p = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
$k = ([Runtime.InteropServices.Marshal]::PtrToStringBSTR($p)).Trim().Trim('"').Trim("'")
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($p)
if ($k.Length -lt 20) { Write-Host "La clave parece incompleta (tiene $($k.Length) caracteres). No se guardo nada." -ForegroundColor Yellow; exit 1 }
Write-Host ("Recibida: empieza por " + $k.Substring(0, 3) + "..., " + $k.Length + " caracteres. Probando con ElevenLabs...")

function Test-Eleven($url) {
  try { Invoke-RestMethod -Uri $url -Headers @{ "xi-api-key" = $k } -TimeoutSec 30 | Out-Null; return "ok" }
  catch {
    $body = "$($_.ErrorDetails.Message)"
    if ($body -match 'missing_permissions') { return "sin_permiso" }
    if ($body -match 'invalid_api_key') { return "invalida" }
    return "error: " + $_.Exception.Message + " " + $body
  }
}

$voces = Test-Eleven "https://api.elevenlabs.io/v1/voices"
$modelos = Test-Eleven "https://api.elevenlabs.io/v1/models"
if ($voces -eq "invalida" -or $modelos -eq "invalida") {
  Write-Host "ElevenLabs dice que la clave NO existe o fue borrada. No se guardo." -ForegroundColor Red
  Write-Host "Copia la clave nueva completa desde ElevenLabs (Developers > API Keys) y vuelve a correr este formulario."
} elseif ($voces -eq "ok" -or $voces -eq "sin_permiso" -or $modelos -eq "ok" -or $modelos -eq "sin_permiso") {
  [Environment]::SetEnvironmentVariable("ELEVENLABS_API_KEY", $k, "User")
  Write-Host "Listo: clave guardada." -ForegroundColor Green
  if ($voces -ne "ok") {
    Write-Host "Aviso: la clave no tiene permiso para LEER VOCES. Para listar tus voces, edita la clave en ElevenLabs y activa 'Voices: Read' (y 'Text to Speech: Access')." -ForegroundColor Yellow
  }
  Write-Host "Vuelve al chat y escribe: listo"
} else {
  Write-Host ("No se pudo comprobar la clave: " + $voces) -ForegroundColor Red
}
$k = $null
