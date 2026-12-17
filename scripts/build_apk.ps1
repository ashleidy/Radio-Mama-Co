# Genera el APK (CON anuncios) de RADIO MAMÁ CO con notificación y servicio en primer plano.
# Uso (PowerShell, con el entorno virtual activado, desde la carpeta del proyecto):
#     .\scripts\build_apk.ps1
$ErrorActionPreference = "Continue"
$env:PYTHONIOENCODING = "utf-8"      # evita errores de acentos (MAMÁ) en Windows

pip install -U "flet[all]" flet-video flet-ads flet-android-notifications

Write-Host "1/4 Primer build (puede terminar con error de Gradle; es normal la primera vez)..."
flet build apk --split-per-abi -v

Write-Host "2/4 Parchando el Android generado (receptores y servicio de notificaciones)..."
flet-android-notifications-patch --project-root build/flutter

Write-Host "3/4 Cambiando el tipo de servicio a reproducción de medios..."
$manifest = "build/flutter/android/app/src/main/AndroidManifest.xml"
(Get-Content $manifest -Raw -Encoding UTF8) -replace 'foregroundServiceType="specialUse"', 'foregroundServiceType="mediaPlayback"' |
    Set-Content $manifest -Encoding UTF8
Select-String -Path $manifest -Pattern "foregroundServiceType"

Write-Host "4/4 Build final..."
flet build apk --split-per-abi -v

Write-Host "Listo. Los APK están en build\apk"
