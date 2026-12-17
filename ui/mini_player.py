"""Mini reproductor fijo al pie de la pantalla de ciudades."""
from __future__ import annotations

from typing import Awaitable, Callable

import flet as ft

from config.radios import Station
from services.radio_player import PlayerStatus
from ui import theme
from ui.player import status_style
from ui.radio_card import build_logo, txt


class MiniPlayer:
    def __init__(self, on_toggle: Callable[[], Awaitable[None]], on_stop: Callable[[], Awaitable[None]],
                 on_open: Callable[[], Awaitable[None]]):
        async def toggle(e):
            await on_toggle()

        async def stop(e):
            await on_stop()

        async def open_(e):
            await on_open()

        self._station: Station | None = None
        self._logo = ft.Container()
        self._name = txt("", 14, theme.TEXT, ft.FontWeight.W_700, lines=1)
        self._status = txt("", 12, theme.MUTED, lines=1)
        self._play = ft.IconButton(icon=ft.Icons.PLAY_ARROW_ROUNDED, icon_size=theme.fs(30),
                                   icon_color=theme.ACCENT, on_click=toggle)
        self._stop = ft.IconButton(icon=ft.Icons.STOP_ROUNDED, icon_size=theme.fs(26),
                                   icon_color=theme.TEXT, tooltip="Detener", on_click=stop)
        info = ft.Container(
            content=ft.Row([self._logo, ft.Column([self._name, self._status], spacing=1, expand=True)],
                           spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            expand=True, ink=True, on_click=open_, tooltip="Ver reproductor",
        )
        self.view = ft.Container(
            content=ft.Row([info, self._play, self._stop], spacing=0,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=theme.alpha(theme.SURFACE, 0.92),
            border=ft.Border.all(1, theme.alpha(theme.ACCENT, 0.25)),
            border_radius=ft.BorderRadius.all(20),
            shadow=theme.card_shadow(),
            padding=ft.Padding.only(left=10, right=2, top=6, bottom=6),
            visible=False,
        )

    def show_station(self, station: Station) -> None:
        self._station = station
        self._logo.content = build_logo(station.meta, 38)
        self._name.value = station.display_name
        self.view.visible = True
        theme.safe_update(self.view)

    def set_status(self, status: PlayerStatus, detail: str = "") -> None:
        text, color = status_style(status, detail, self._station is not None, False)
        self._status.value = text
        self._status.color = color
        playing = status in (PlayerStatus.CONNECTING, PlayerStatus.LIVE)
        self._play.icon = ft.Icons.PAUSE_ROUNDED if playing else ft.Icons.PLAY_ARROW_ROUNDED
        theme.safe_update(self.view)
