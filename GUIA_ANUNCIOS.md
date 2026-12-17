# Guía de anuncios — RADIO MAMÁ CO (versión con anuncios)

## Cómo funciona
- La app muestra **un banner de Google AdMob (320×50)** fijo en la parte de abajo, **fuera del área que se desplaza**
  y debajo del mini reproductor. No tapa botones, no es de pantalla completa, no suena y no tiene video.
- Solo aparece en **Android/iOS**. En Windows no se muestra nada.
- Si no hay internet o AdMob no tiene anuncio para mostrar, la barra **se oculta sola** (no deja un hueco).
- Hay un banner a la vez: el de Inicio se oculta mientras estás en la pantalla de ciudades (Olímpica / RCN), que tiene el suyo.
- La radio **no cambia**: el audio sigue yendo directo al stream. Los anuncios son aparte (publicidad de Google, no de las emisoras).
- Apagar/encender: `ENABLED = True/False` en `config/ads.py`.

Estado actual: usa los **IDs de prueba oficiales de Google**. Muestran anuncios de ejemplo marcados "Test Ad" y **no generan dinero**.
Úsalos mientras pruebas. Con los de prueba no hay riesgo de que te suspendan la cuenta por clics propios.

## Pasos para poner tus anuncios reales
1. **Cuenta AdMob**: entra a https://admob.google.com con tu cuenta de Google y completa país, zona horaria, y los datos de pago/impuestos.
2. **Registrar la app**: *Apps → Agregar app → Android*. Si aún no está en Google Play, elige "No" en "¿Está la app en una tienda compatible?" (podrás vincularla después).
3. Copia el **ID de la app** (formato `ca-app-pub-1234567890123456~1234567890`, con `~`).
4. **Crear unidad de anuncio**: dentro de la app → *Unidades de anuncios → Agregar → Banner*. Ponle un nombre (ej. `banner_inferior`). Copia el **ID de la unidad** (formato `ca-app-pub-1234567890123456/1234567890`, con `/`).
5. **Pega los dos IDs** (son dos cosas distintas, no los confundas):
   - ID de la **app** (`~`) → `pyproject.toml`, línea `"com.google.android.gms.ads.APPLICATION_ID" = "..."`
   - ID de la **unidad** (`/`) → `config/ads.py`, variable `ANDROID_BANNER_UNIT_ID`
6. **Compilar** (PowerShell, en la carpeta del proyecto):
   ```powershell
   .venv\Scripts\activate
   .\scripts\build_apk.ps1
   ```
   Si solo cambias Python o `config/ads.py`, basta `flet build apk --split-per-abi -v`. Si cambias `pyproject.toml` (el ID de la app), borra la carpeta `build\` y repite el script completo.
7. Instala el APK (desinstala el anterior antes). Los anuncios reales pueden tardar de unos minutos a **24 horas** en aparecer en una app nueva; eso es normal.

## Antes de publicar en Google Play
- En Play Console → *Contenido de la app → Anuncios*: marca que **la app contiene anuncios**.
- *Seguridad de los datos*: declara que se usa el **ID de publicidad** y datos de uso/diagnóstico (AdMob los recopila).
- Necesitas una **política de privacidad** pública (URL) que mencione AdMob/Google.
- En AdMob → *Apps → Verificación de la app*: vincula la app con su ficha de Play y agrega **app-ads.txt** a tu sitio web de desarrollador (AdMob te da la línea exacta).
- Si tienes usuarios en el Espacio Económico Europeo/Reino Unido, AdMob exige el mensaje de consentimiento (UMP). `flet-ads` incluye `ConsentManager`; en Colombia no es obligatorio, pero se recomienda configurarlo en AdMob → *Privacidad y mensajes*.

## Reglas de AdMob que debes respetar
- **Nunca toques tus propios anuncios reales** ni pidas a otros que lo hagan: es la causa nº 1 de cuentas suspendidas. Para probar, usa siempre los IDs de prueba.
- No muevas el banner junto a botones que se pulsan mucho (play/stop). Ahora está separado y fijo abajo; si lo cambias, mantén esa separación.
- No pongas texto tipo "toca el anuncio" ni lo disimules como contenido de la app.
- Cambiar el banner por pantalla completa (interstitial) o sonoro va contra la idea "sin molestar": no lo actives.

## Si algo falla
| Síntoma | Causa probable |
|---|---|
| La app se cierra al abrir | Falta o está mal el `APPLICATION_ID` en `pyproject.toml` (debe llevar `~`). |
| No sale la barra | Estás en Windows/web, `ENABLED = False`, no hay internet, o AdMob aún no tiene anuncios (ver `logcat`: "Banner sin anuncio"). |
| "Test Ad" en producción | Quedaron los IDs de prueba; cámbialos por los tuyos. |
| Error al compilar con `flet-ads` | Usa la **misma versión** que `flet` (`pip show flet flet-ads`). |
