"""Diagnóstico de streams: `python check_streams.py`.

Para cada emisora abre la URL directamente (siguiendo redirecciones), lee los
primeros bytes y comprueba que lo recibido sea audio y no una página HTML.
Para HLS (.m3u8) también baja la primera lista/segmento.

Limitación: valida lo que ve Python (red, DNS, TLS, formato). No garantiza que
el reproductor de Flet decodifique el códec; para eso, prueba también en la app
o con VLC (ver README).
"""
from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from urllib.parse import urljoin

from config.radios import Station, get_stations

USER_AGENT = "Mozilla/5.0 (RadioColombia diagnostics)"
MIN_AUDIO_BYTES = 4096


@dataclass
class Result:
    station: Station
    ok: bool
    detail: str


def _open(url: str, timeout: float):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Icy-MetaData": "0"})
    return urllib.request.urlopen(req, timeout=timeout)


def check_stream(url: str, timeout: float = 10.0, _depth: int = 0) -> tuple[bool, str]:
    try:
        with _open(url, timeout) as resp:
            final = resp.geturl()
            ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            status = resp.status
            is_playlist = final.split("?")[0].lower().endswith(".m3u8") or "mpegurl" in ctype

            if is_playlist:
                body = resp.read(200_000).decode("utf-8", "replace")
                if not body.lstrip().startswith("#EXTM3U"):
                    return False, f"HTTP {status}: no es una lista HLS válida"
                if _depth >= 3:
                    return False, "HLS: demasiados niveles de listas"
                target = next((ln.strip() for ln in body.splitlines() if ln.strip() and not ln.startswith("#")), None)
                if not target:
                    return False, "HLS: la lista no tiene segmentos"
                ok, detail = check_stream(urljoin(final, target), timeout, _depth + 1)
                return ok, f"HLS → {detail}"

            if "text/html" in ctype:
                return False, f"HTTP {status}: responde HTML, no audio"
            data = resp.read(MIN_AUDIO_BYTES)
            if len(data) < 1024:
                return False, f"HTTP {status}: solo llegaron {len(data)} bytes"
            return True, f"HTTP {status}, {ctype or 'sin content-type'}, {len(data)} bytes"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code} {exc.reason}"
    except urllib.error.URLError as exc:
        return False, f"sin conexión: {exc.reason}"
    except (TimeoutError, OSError) as exc:
        return False, f"{type(exc).__name__}: {exc}"


def run_checks(stations: list[Station], timeout: float = 10.0) -> list[Result]:
    def one(station: Station) -> Result:
        ok, detail = check_stream(station.stream, timeout)
        return Result(station, ok, detail)

    with ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(one, stations))


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Prueba los streams de Radio Colombia")
    parser.add_argument("--only", help="filtra por texto (p. ej. 'Olímpica' o 'Medellín')")
    parser.add_argument("--timeout", type=float, default=10.0, help="segundos por stream (10)")
    args = parser.parse_args(argv)

    stations = get_stations()
    if args.only:
        needle = args.only.lower()
        stations = [s for s in stations if needle in s.display_name.lower() or needle in s.key.lower()]

    results = run_checks(stations, args.timeout)
    width = max((len(r.station.display_name) for r in results), default=10) + 2
    for r in results:
        mark = "OK   " if r.ok else "ERROR"
        print(f"{r.station.display_name:<{width}} → {mark}  {r.detail}")
        if not r.ok and r.station.stream.startswith("http://"):
            print(f"{'':<{width}}   (URL HTTP sin cifrar: Android la bloquea por defecto)")
    failed = sum(not r.ok for r in results)
    print(f"\n{len(results) - failed}/{len(results)} OK")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
