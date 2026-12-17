"""Ajustes del reproductor (motor mpv).

MPV_PROFILES se prueba en orden cuando hay que reconectar: el intento 1 usa el
perfil 0, el 2 el perfil 1, etc. (el último se repite). Referencia de opciones:
https://mpv.io/manual/stable/#options

Se identifica la app con un User-Agent propio; no se simula ni se modifica el
contenido del stream.
"""

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadioColombia/0.1"

# Resistencia a cortes de red (los directos de streamtheworld a veces tardan o se
# cuelgan unos segundos). Todo está en mpv/ffmpeg, no cambia el contenido.
_RECONNECT = "reconnect=1,reconnect_streamed=1,reconnect_on_network_error=1,reconnect_delay_max=3"
_BASE = {
    "user-agent": USER_AGENT,
    "network-timeout": 10,          # s sin datos antes de dar el stream por caído (mpv: 60)
    "cache": "yes",
    "cache-secs": 20,               # colchón de audio: tapa microcortes
    "demuxer-readahead-secs": 20,
}

MPV_PROFILES: list[dict] = [
    # 0) Normal: colchón + reconexión interna de ffmpeg.
    {**_BASE, "stream-lavf-o": _RECONNECT},
    # 1) Igual, sin metadatos ICY intercalados (como check_streams.py).
    {**_BASE, "stream-lavf-o": "icy=0," + _RECONNECT},
]
