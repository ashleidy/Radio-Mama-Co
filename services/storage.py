"""Persistencia local simple (favoritos y última emisora) en un JSON."""
from __future__ import annotations

import json
import os
from pathlib import Path

from config.radios import Station, find_station


def data_dir() -> Path:
    base = os.getenv("FLET_APP_STORAGE_DATA")  # carpeta de datos en Android/iOS
    if base:
        path = Path(base)
    elif os.name == "nt":
        path = Path(os.getenv("APPDATA", str(Path.home()))) / "RadioColombia"
    else:
        path = Path.home() / ".radio_colombia"
    path.mkdir(parents=True, exist_ok=True)
    return path


class Storage:
    def __init__(self, filename: str = "radio_colombia.json"):
        self._file = data_dir() / filename
        self._data = {"favorites": [], "last": None}
        try:
            loaded = json.loads(self._file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                self._data.update(loaded)
        except (OSError, ValueError):
            pass

    def _save(self) -> None:
        try:
            tmp = self._file.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(self._file)
        except OSError:
            pass  # no guardar nunca debe tumbar la app

    # --- favoritos -------------------------------------------------------
    def favorite_keys(self) -> list[str]:
        return list(self._data.get("favorites", []))

    def is_favorite(self, station: Station) -> bool:
        return station.key in self._data.get("favorites", [])

    def toggle_favorite(self, station: Station) -> bool:
        favs = self._data.setdefault("favorites", [])
        if station.key in favs:
            favs.remove(station.key)
            state = False
        else:
            favs.append(station.key)
            state = True
        self._save()
        return state

    # --- última emisora ----------------------------------------------------
    def set_last(self, station: Station) -> None:
        self._data["last"] = {
            "brand": station.brand,
            "city": station.city,
            "stream": station.stream,
        }
        self._save()

    def get_last(self) -> Station | None:
        last = self._data.get("last")
        if not last:
            return None
        # Se resuelve contra la configuración actual (así respeta URLs reemplazadas).
        return find_station(f"{last.get('brand')}/{last.get('city')}")
