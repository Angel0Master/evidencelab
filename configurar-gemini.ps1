# Guarda GEMINI_API_KEY en las variables del usuario de Windows sin mostrarla.
Write-Host ''
Write-Host '============================================================' -ForegroundColor Cyan
Write-Host ' EvidenceLab - Guardar clave de Google Gemini' -ForegroundColor Cyan
Write-Host '============================================================' -ForegroundColor Cyan
Write-Host ''
Write-Host '1. Abre https://aistudio.google.com/apikey e inicia sesion con Google.'
Write-Host '2. Pulsa "Create API key" y copiala (suele empezar por AIza).'
Write-Host '3. Pegala abajo con clic derecho o Ctrl+V y pulsa Enter.'
Write-Host '   No se vera nada al pegar: es normal, la clave queda oculta.'
Write-Host ''
Write-Host 'NO pegues la clave en ningun chat.' -ForegroundColor Yellow
Write-Host ''

$secure = Read-Host 'Clave de Gemini' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr).Trim()
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
}

if ([string]::IsNullOrWhiteSpace($key)) {
    Write-Host ''
    Write-Host 'No se guardo nada: la clave quedo vacia. Vuelve a intentarlo.' -ForegroundColor Red
    exit 1
}
if ($key.Length -lt 20) {
    Write-Host ''
    Write-Host "Atencion: la clave parece demasiado corta ($($key.Length) caracteres). Revisa que la copiaste completa." -ForegroundColor Yellow
}

[Environment]::SetEnvironmentVariable('GEMINI_API_KEY', $key, 'User')
$check = [Environment]::GetEnvironmentVariable('GEMINI_API_KEY', 'User')
if ($check -eq $key) {
    Write-Host ''
    Write-Host ("Guardada correctamente. Termina en ..." + $key.Substring($key.Length - 4)) -ForegroundColor Green
    Write-Host 'Vuelve al chat y escribe: "ya guarde la clave".'
} else {
    Write-Host 'No se pudo confirmar el guardado.' -ForegroundColor Red
    exit 1
}
