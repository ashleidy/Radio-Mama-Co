"""Descarga los logos reales de cada emisora a assets/logos/ (PNG).

Uso (desde la carpeta del proyecto, con internet):
    pip install pillow
    python scripts/fetch_logos.py            # baja los que falten
    python scripts/fetch_logos.py --force    # vuelve a bajar todos

Para cada emisora prueba, en orden:
  1) las URLs de logo directas de LOGOS (abajo),
  2) la página oficial: etiqueta og:image / apple-touch-icon / favicon grande.
Si ninguna funciona, la app usa el emoji de esa emisora (no se rompe nada).

Los logos son marcas de sus dueños; se usan solo para identificar cada emisora en la lista.
Revisa visualmente cada PNG: si alguno quedó mal, reemplázalo a mano en assets/logos/ con el
MISMO nombre de archivo (ver config/radios.py -> BRANDS[...]["logo"]).
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Falta Pillow: pip install pillow")

OUT = Path(__file__).resolve().parent.parent / "assets" / "logos"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadioMamaCo-logos/1.0"

# archivo -> (páginas oficiales, URLs directas de logo en orden de preferencia)
LOGOS: dict[str, tuple[list[str], list[str]]] = {
    "salsa_y_charanga.png": (["https://salsaycharanga.blogspot.com/"],
                             ["https://static2.mytuner.mobi/media/tvos_radios/233/salsa-y-charanga-247.693f701f.jpg"]),
    "mi_vallenatisima.png": (["https://mivallenatisima.com/"], []),
    "ciencia21.png": ([], []),                  # sin sitio verificado: agrega la URL aquí si la tienes
    "nasa_third_rock.png": (["https://www.suiteradio.net/thirdrockradio"],
                            ["https://images.squarespace-cdn.com/content/v1/63faa553a8040f1ede25d0b0/"
                             "69cdbe37-a370-4bcd-913d-846d6958816f/TRR_HeadingAsset+7%403x.png"]),
}


def get(url: str, timeout: float = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def page_icons(page: str) -> list[str]:
    try:
        html = get(page).decode("utf-8", "ignore")
    except Exception:  # noqa: BLE001
        return []
    found: list[str] = []
    for tag in re.findall(r"<(?:meta|link)\b[^>]*>", html, flags=re.I):
        low = tag.lower()
        if "og:image" in low or "apple-touch-icon" in low or 'rel="icon"' in low or "rel='icon'" in low:
            m = re.search(r'(?:content|href)\s*=\s*["\']([^"\']+)["\']', tag, flags=re.I)
            if m:
                found.append(urljoin(page, m.group(1)))
    return found


def to_png(data: bytes, dest: Path, size: int = 256) -> None:
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    if min(im.size) < 48:
        raise ValueError("imagen demasiado pequeña")
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(dest, optimize=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    missing = []
    for name, (pages, direct) in LOGOS.items():
        dest = OUT / name
        if dest.exists() and not args.force:
            print(f"= {name}: ya existe")
            continue
        candidates = list(direct) + [u for p in pages for u in page_icons(p)]
        ok = False
        for url in candidates:
            try:
                to_png(get(url), dest)
                print(f"+ {name}  <-  {url}")
                ok = True
                break
            except Exception as exc:  # noqa: BLE001
                print(f"  x {name}: {url[:70]}... ({exc})")
        if not ok:
            missing.append(name)
            print(f"! {name}: sin logo (se mostrará el emoji)")
    if missing:
        print("\nSin logo automático:", ", ".join(missing))
        print("Ponlos a mano en assets/logos/ con esos nombres.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
