"""Barra inferior fija con un banner de AdMob (solo Android/iOS y solo si config.ads.ENABLED).

- Va FUERA del área con scroll y debajo del mini reproductor: nunca tapa ni se mezcla con
  los controles de la radio.
- Es un banner estático 320x50 (sin pantalla completa, sin interstitial, sin sonido).
- Si el anuncio no carga (sin internet, sin inventario), la barra se oculta sola y no deja hueco.
- En Windows/web devuelve None: no se muestra nada.
"""
from __future__ import annotations

import logging

import flet as ft

from config import ads
from ui import theme

log = logging.getLogger("radio_colombia.ads")


def build_ad_bar(page: ft.Page) -> ft.Control | None:
    if not ads.ENABLED:
        return None
    try:
        if page.web or not page.platform.is_mobile():
            return None
        import flet_ads as fta   # solo se importa en la versión con anuncios
    except Exception as exc:  # noqa: BLE001
        log.warning("Anuncios desactivados: %s", exc)
        return None

    bar = ft.Container(
        height=ads.BANNER_HEIGHT + 8,
        alignment=ft.Alignment.CENTER,
        bgcolor=theme.alpha(theme.SURFACE, 0.55),
        border_radius=ft.BorderRadius.all(12),
        padding=ft.Padding.symmetric(vertical=4),
    )

    def on_error(e) -> None:
        log.info("Banner sin anuncio: %s", getattr(e, "data", ""))
        bar.visible = False
        theme.safe_update(bar)

    bar.content = fta.BannerAd(
        unit_id=ads.ANDROID_BANNER_UNIT_ID,
        width=ads.BANNER_WIDTH,
        height=ads.BANNER_HEIGHT,
        on_error=on_error,
    )
    return bar
