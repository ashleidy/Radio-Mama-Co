"""Tarjetas y filas de emisoras (sin lógica de reproducción)."""
from __future__ import annotations

from pathlib import Path
from typing import Callable

import flet as ft

from config.radios import Station, brand_meta
from ui import theme

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def txt(value: str, size: float, color: str = theme.TEXT, weight=None, lines: int = 2, **kw) -> ft.Text:
    """Texto que se ajusta (hasta `lines` renglones) en vez de cortarse."""
    return ft.Text(value, size=theme.fs(size), color=color, weight=weight,
                   max_lines=lines, overflow=ft.TextOverflow.ELLIPSIS, **kw)


def build_logo(meta: dict, size: int = 48) -> ft.Container:
    """Logo real de assets/logos si existe; si no, emoji sobre el color de la emisora."""
    size = theme.fs(size)
    logo = meta.get("logo")
    has_logo = bool(logo and (ASSETS / logo).exists())
    if has_logo:
        # Fondo blanco + CONTAIN: ningún logo se recorta ni se deforma, sea cuadrado o alargado.
        content = ft.Container(
            content=ft.Image(src=logo, fit=ft.BoxFit.CONTAIN),
            padding=0,
            alignment=ft.Alignment.CENTER,
        )
        bg = "#FFFFFF"
    else:
        content = ft.Text(meta["emoji"], size=size * 0.5)
        bg = theme.alpha(meta["color"], 0.16)
    return ft.Container(
        content=content,
        width=size,
        height=size,
        alignment=ft.Alignment.CENTER,
        bgcolor=bg,
        border=ft.Border.all(1, theme.alpha(meta["color"], 0.30)) if has_logo else None,
        border_radius=ft.BorderRadius.all(size * 0.3),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def heart_button(station: Station, is_fav: bool, on_toggle: Callable[[Station], None]) -> ft.IconButton:
    return ft.IconButton(
        icon=ft.Icons.FAVORITE if is_fav else ft.Icons.FAVORITE_BORDER,
        icon_color=theme.HEART if is_fav else theme.MUTED,
        icon_size=theme.fs(24),
        tooltip="Quitar de favoritos" if is_fav else "Agregar a favoritos",
        on_click=lambda e: on_toggle(station),
    )


def _card(content: ft.Control, color: str, on_click) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=theme.alpha(theme.SURFACE, 0.78),
        border_radius=ft.BorderRadius.all(18),
        border=ft.Border.all(1, theme.alpha(color, 0.35)),
        shadow=theme.card_shadow(),
        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        ink=True,
        on_click=on_click,
    )


def build_brand_card(
    brand: str,
    stations: list[Station],
    is_fav: Callable[[Station], bool],
    on_open: Callable[[str], object],
    on_toggle_fav: Callable[[Station], None],
) -> ft.Container:
    """Una emisora en la lista principal.

    Con una sola entrada (Bésame, Caracol, Blu) se reproduce al tocar y muestra
    el corazón. Con varias (Olímpica, RCN) abre una pantalla de ciudades con botón Volver.
    """
    meta = brand_meta(brand)
    single = len(stations) == 1
    if single:
        subtitle = stations[0].subtitle or "En vivo"
        trailing: ft.Control = heart_button(stations[0], is_fav(stations[0]), on_toggle_fav)
    else:
        subtitle = f"{len(stations)} emisoras · toca para elegir"
        trailing = ft.Icon(ft.Icons.CHEVRON_RIGHT, color=theme.MUTED, size=theme.fs(28))

    async def click(e):
        await on_open(brand)

    row = ft.Row(
        [
            build_logo(meta, 48),
            ft.Column(
                [txt(brand, 16, weight=ft.FontWeight.W_600), txt(subtitle, 12, theme.MUTED)],
                spacing=2,
                expand=True,
            ),
            trailing,
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=12,
    )
    return _card(row, meta["color"], click)


def build_station_row(
    station: Station,
    is_fav: bool,
    on_play: Callable[[Station], object],
    on_toggle_fav: Callable[[Station], None],
    full_name: bool = False,
    playing: bool = False,
) -> ft.Container:
    """Fila de una emisora concreta (pantalla de ciudades o lista de favoritas)."""
    meta = station.meta
    title = station.display_name if full_name else station.city
    subtitle = station.subtitle if full_name else station.frequency

    async def click(e):
        await on_play(station)

    texts = [txt(("" if full_name else "📍 ") + title, 15, weight=ft.FontWeight.W_600)]
    if subtitle:
        texts.append(txt(subtitle, 12, theme.MUTED))

    lead: ft.Control = build_logo(meta, 40) if full_name else ft.Container(width=4)
    row = ft.Row(
        [
            lead,
            ft.Column(texts, spacing=2, expand=True),
            ft.Icon(ft.Icons.GRAPHIC_EQ_ROUNDED, color=theme.ACCENT, size=theme.fs(22), visible=playing),
            heart_button(station, is_fav, on_toggle_fav),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=10,
    )
    return _card(row, theme.ACCENT if playing else meta["color"], click)
