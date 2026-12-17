"""Catálogo de emisoras de Radio Colombia.

Todo lo relacionado con emisoras vive aquí: la UI nunca contiene URLs.

Para reemplazar una URL que dejó de funcionar sin tocar este archivo, crea
`config/stream_overrides.json` con el formato:

    {"Olímpica Stereo/Bogotá": "https://nueva-url..."}

La clave es "<Emisora>/<Ciudad>" (exactamente como aparece en RADIOS).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

NATIONAL_LABEL = "Nacional"
OVERRIDES_FILE = Path(__file__).with_name("stream_overrides.json")

RADIOS = {
    "Bésame": {
        "Pereira": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/BESAME_PEREIRA_FMAAC_SC",
            "frequency": "93.7 FM",
        },
    },

    "Olímpica Stereo": {
        "Bogotá": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_BOGOTAAAC_SC",
            "frequency": "105.9 FM",
        },

        "Medellín": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_MEDELLINAAC_SC",
            "frequency": "104.9 FM",
        },


        "Barranquilla": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_BARRANQUILLAAAC_SC",
            "frequency": "92.1 FM",
        },

        "Pereira": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_PEREIRAAAC_SC",
            "frequency": "102.7 FM",
        },

        "Montería": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_MONTERIAAAC_SC",
            "frequency": "90.5 FM",
        },

        "Armenia": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_ARMENIAAAC_SC",
            "frequency": "",
        },

        "Valledupar": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/OLP_VALLEDUPARAAC_SC",
            "frequency": "93.7 FM",
        },
    },

    "Caracol Radio": {
        "Nacional": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/CARACOL_RADIOAAC_SC?csegid=2000",
            "frequency": "",
        },
    },

    "Blu Radio": {
        "Nacional": {
            "stream": "https://playerservices.streamtheworld.com/api/livestream-redirect/BLURADIO_ADP_SC",
            "frequency": "",
        },
    },

    "RCN": {

        "La FM Medellín": {
            "stream": "https://mdstrm.com/audio/632c9d81bc02c60329991f25/live.m3u8",
            "frequency": "",
        },

        "La Mega Medellín": {
            "stream": "https://mdstrm.com/audio/632cb48f613bac0856b931ab/live.m3u8",
            "frequency": "",
        },

        "El Sol Bogotá": {
            "stream": "https://mdstrm.com/audio/632c9b89aa9ace684913b815/live.m3u8",
            "frequency": "",
        },

        "Fantástica Medellín": {
            "stream": "https://mdstrm.com/audio/632cb5dd08346a0889655d9d/live.m3u8",
            "frequency": "",
        },
    },

    # ---- Radio colombiana (nuevas) -------------------------------------



    "Salsa y Charanga": {
        "Nacional": {
            "stream": "https://stream.zeno.fm/3wxfyaqc1rhvv",
            "frequency": "",
        },
    },

    "Mi Vallenatísima": {
        "Nacional": {
            "stream": "https://streaming.radiosenlinea.com.ar:10865/stream",
            "frequency": "",
        },
    },


    # ---- Ciencia, educación y tecnología -------------------------------

    "Radio Ciencia 21": {
        "Miami, EE. UU.": {
            "stream": "https://listen.radioking.com/radio/655060/stream/718681",
            "frequency": "",
        },
    },

    "NASA Third Rock Radio": {
        "EE. UU.": {
            "stream": "http://rfcm.streamguys1.com/thirdrock-icy",
            "frequency": "",
        },
    },
}

# Presentación de cada emisora (orden = orden en la pantalla principal).
#   emoji         : icono de la lista
#   color         : color de acento
#   logo          : (opcional) archivo dentro de assets/, p. ej. "logos/besame.png".
#                   Si no existe, se muestra el emoji.
#   entry_is_name : True si la clave de cada entrada ya es el nombre completo
#                   (p. ej. "La FM Medellín" dentro de RCN).
GROUP_COLOMBIA = "Radio colombiana"
GROUP_SCIENCE = "Ciencia, educación y tecnología"

BRANDS = {
    "Bésame": {"emoji": "❤️", "color": "#EC407A", "logo": "logos/besame.png", "group": GROUP_COLOMBIA},
    "Olímpica Stereo": {"emoji": "🔥", "color": "#FB8C00", "logo": "logos/olimpica.png", "group": GROUP_COLOMBIA},
    "RCN": {"emoji": "📻", "color": "#AB47BC", "logo": "logos/rcn.png", "entry_is_name": True,
            "group": GROUP_COLOMBIA},
    "Caracol Radio": {"emoji": "🟡", "color": "#FDD835", "logo": "logos/caracol.png", "group": GROUP_COLOMBIA},
    "Blu Radio": {"emoji": "🔵", "color": "#1E88E5", "logo": "logos/blu.png", "group": GROUP_COLOMBIA},
    "Salsa y Charanga": {"emoji": "💃", "color": "#D81B60", "logo": "logos/salsa_y_charanga.png",
                         "group": GROUP_COLOMBIA},
    "Mi Vallenatísima": {"emoji": "🪗", "color": "#43A047", "logo": "logos/mi_vallenatisima.png",
                         "group": GROUP_COLOMBIA},
    "Radio Ciencia 21": {"emoji": "🧪", "color": "#3949AB", "logo": "logos/ciencia21.png",
                         "name_only": True, "group": GROUP_SCIENCE},
    "NASA Third Rock Radio": {"emoji": "🚀", "color": "#1565C0", "logo": "logos/nasa_third_rock.png",
                              "name_only": True, "group": GROUP_SCIENCE},
}
DEFAULT_BRAND = {"emoji": "📻", "color": "#22D3EE"}


@dataclass(frozen=True)
class Station:
    brand: str
    city: str
    stream: str
    frequency: str = ""

    @property
    def key(self) -> str:
        return f"{self.brand}/{self.city}"

    @property
    def meta(self) -> dict:
        return brand_meta(self.brand)

    @property
    def display_name(self) -> str:
        """Nombre completo: 'Bésame Pereira', 'Caracol Radio', 'La FM Medellín'."""
        if self.meta.get("entry_is_name"):
            return self.city
        if self.meta.get("name_only") or self.city == NATIONAL_LABEL:
            return self.brand
        return f"{self.brand} {self.city}"

    @property
    def subtitle(self) -> str:
        """Ciudad y frecuencia para listas compactas."""
        parts = []
        if not self.meta.get("entry_is_name") and self.city != NATIONAL_LABEL:
            parts.append(self.city)
        if self.frequency:
            parts.append(self.frequency)
        return " · ".join(parts)


def brand_meta(brand: str) -> dict:
    return {**DEFAULT_BRAND, **BRANDS.get(brand, {})}


def _load_overrides() -> dict[str, str]:
    try:
        data = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
        return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def get_stations() -> list[Station]:
    overrides = _load_overrides()
    out: list[Station] = []
    for brand, cities in RADIOS.items():
        for city, info in cities.items():
            key = f"{brand}/{city}"
            out.append(Station(brand, city, overrides.get(key, info["stream"]), info.get("frequency", "")))
    return out


def get_brands() -> list[str]:
    """Emisoras en el orden de BRANDS; las que no estén ahí van al final."""
    ordered = [b for b in BRANDS if b in RADIOS]
    return ordered + [b for b in RADIOS if b not in ordered]


def get_groups() -> list[tuple[str, list[str]]]:
    """[(título de sección, [emisoras])] en el orden de BRANDS. Para la pantalla principal."""
    groups: dict[str, list[str]] = {}
    for b in get_brands():
        groups.setdefault(brand_meta(b).get("group", GROUP_COLOMBIA), []).append(b)
    order = [GROUP_COLOMBIA, GROUP_SCIENCE]
    ordered = [(g, groups[g]) for g in order if g in groups]
    return ordered + [(g, v) for g, v in groups.items() if g not in order]


def stations_of(brand: str) -> list[Station]:
    return [s for s in get_stations() if s.brand == brand]


def find_station(key: str) -> Station | None:
    return next((s for s in get_stations() if s.key == key), None)
