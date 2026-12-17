"""Pantalla de ciudades de una emisora (Olímpica, RCN...) con botón Volver."""
from __future__ import annotations

from urllib.parse import quote

import flet as ft

from config.radios import brand_meta, stations_of
from ui import theme
from ui.ad_bar import build_ad_bar
from ui.mini_player import MiniPlayer
from ui.radio_card import build_logo, build_station_row, txt

ROUTE_PREFIX = "/emisora/"


def brand_route(brand: str) -> str:
    return ROUTE_PREFIX + quote(brand, safe="")


class BrandScreen:
    """Es una `ft.View` completa: el botón Atrás de Android la cierra (on_view_pop)."""

    def __init__(self, home, brand: str):
        self.home = home
        self.brand = brand
        meta = brand_meta(brand)

        async def back(e=None):
            await home.go_back()

        self.mini = MiniPlayer(home.toggle_playback, home.stop_playback, home.go_back)
        self._list = ft.Column(spacing=8)

        header = ft.Row(
            [
                ft.IconButton(icon=ft.Icons.ARROW_BACK_ROUNDED, icon_size=theme.fs(28), icon_color=theme.TEXT,
                              tooltip="Volver", on_click=back),
                build_logo(meta, 44),
                ft.Column(
                    [txt(brand, 20, theme.TEXT, ft.FontWeight.W_800),
                     txt("Elige una emisora o ciudad", 12, theme.MUTED)],
                    spacing=1, expand=True,
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        )
        back_btn = ft.TextButton("Volver al inicio", icon=ft.Icons.HOME_ROUNDED, on_click=back)

        ad = build_ad_bar(home.page)   # None sin anuncios; va debajo del mini reproductor
        body = ft.Column(
            [
                header,
                ft.Container(
                    ft.Column([self._list, ft.Row([back_btn], alignment=ft.MainAxisAlignment.CENTER)],
                              spacing=8, scroll=ft.ScrollMode.AUTO),
                    expand=True,
                ),
                self.mini.view,
            ] + ([ad] if ad else []),
            expand=True,
            spacing=10,
        )
        self.root = theme.screen(
            ft.ResponsiveRow(
                [ft.Container(body, padding=ft.Padding.symmetric(horizontal=12, vertical=10),
                              col={"xs": 12, "md": 8, "lg": 5}, expand=True)],
                alignment=ft.MainAxisAlignment.CENTER,
                expand=True,
            )
        )
        self.view = ft.View(route=brand_route(brand), controls=[self.root], padding=0)
        self.rebuild_list()
        if home.current:
            self.mini.show_station(home.current)
            self.mini.set_status(home.player.status, home.player.detail)

    def rebuild_list(self) -> None:
        playing = self.home.current.key if (self.home.current and self.home.player.is_active) else None
        self._list.controls = [
            build_station_row(s, self.home.storage.is_favorite(s), self.home.play_station,
                              self._toggle_fav, playing=(s.key == playing))
            for s in stations_of(self.brand)
        ]
        theme.safe_update(self._list)

    def _toggle_fav(self, station) -> None:
        self.home.toggle_fav(station)
        self.rebuild_list()
