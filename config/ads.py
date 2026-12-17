"""Anuncios (Google AdMob). Esta es la versión CON anuncios (banner fijo inferior).

ENABLED = True   -> muestra un banner 320x50 abajo en Android/iOS. Con False no carga publicidad.

Aquí se cambian los IDs de prueba por los tuyos de AdMob (y el App ID en pyproject.toml).
Ver GUIA_ANUNCIOS.md.
"""
ENABLED = True

# IDs de PRUEBA oficiales de Google (no generan dinero; sirven para probar sin riesgo).
# Cámbialos por tu unidad de anuncio real SOLO cuando publiques la app.
ANDROID_BANNER_UNIT_ID = "ca-app-pub-3940256099942544/6300978111"

# Banner estándar 320x50: se queda fijo abajo, fuera del área que se desplaza.
BANNER_WIDTH = 320
BANNER_HEIGHT = 50
