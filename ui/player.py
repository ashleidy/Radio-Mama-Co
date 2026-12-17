"""Panel del reproductor: logo, nombre, estado, controles y volumen."""
from __future__ import annotations

from typing import Awaitable, Callable

import flet as ft

from config.radios import NATIONAL_LABEL, Station
from services.radio_player import PlayerStatus
from ui import theme
from ui.radio_card import build_logo, txt


def status_style(status: PlayerStatus, detail: str, has_station: bool, from_last: bool) -> tuple[str, str]:
    """Texto y color del estado (compartido con el mini reproductor)."""
    if status == PlayerStatus.IDLE:
        if not has_station:
            return "Selecciona una emisora", theme.MUTED
        return ("Última emisora" if from_last else "Detenido"), theme.MUTED
    return {
        PlayerStatus.CONNECTING: (detail or "Conectando...", theme.WARNING),
        PlayerStatus.LIVE: ("● EN VIVO", theme.ACCENT),
        PlayerStatus.PAUSED: ("En pausa", theme.MUTED),
        PlayerStatus.ERROR: (detail or "Error de conexión", theme.DANGER),
        PlayerStatus.UNAVAILABLE: ("Stream no disponible", theme.DANGER),
    }[status]


class PlayerPanel:
    def __init__(self, on_toggle: Callable[[], Awaitable[None]], on_stop: Callable[[], Awaitable[None]],
                 on_volume: Callable[[float], None], volume: float = 1.0):
        self._has_station = False
        self._from_last = False

        async def toggle(e):
            await on_toggle()

        async def stop(e):
            await on_stop()

        fs = theme.fs
        self._logo_slot = ft.Container(alignment=ft.Alignment.CENTER)
        self._title = txt("Elige una emisora", 22, theme.TEXT, ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)
        self._freq = txt("", 14, theme.MUTED, text_align=ft.TextAlign.CENTER)
        self._status = txt("", 14, theme.MUTED, ft.FontWeight.W_600, text_align=ft.TextAlign.CENTER)
        self._progress = ft.ProgressBar(value=None, color=theme.ACCENT, bgcolor=theme.alpha(theme.ACCENT, 0.15),
                                        bar_height=4, visible=False)
        self._play_icon = ft.IconButton(icon=ft.Icons.PLAY_ARROW_ROUNDED, icon_size=fs(44),
                                        icon_color="#FFFFFF", on_click=toggle)
        self._stop_btn = ft.IconButton(icon=ft.Icons.STOP_ROUNDED, icon_size=fs(32), icon_color=theme.TEXT,
                                       tooltip="Detener", on_click=stop)
        self._volume = ft.Slider(min=0, max=1, value=volume, divisions=20, active_color=theme.ACCENT,
                                 inactive_color=theme.alpha(theme.ACCENT, 0.2), expand=True,
                                 on_change=lambda e: on_volume(e.control.value))
        circle = fs(80)
        self._play_circle = ft.Container(content=self._play_icon, bgcolor=theme.ACCENT,
                                         border_radius=ft.BorderRadius.all(circle / 2), width=circle, height=circle,
                                         alignment=ft.Alignment.CENTER, shadow=theme.card_shadow())

        self.view = ft.Container(
            content=ft.Column(
                [
                    self._logo_slot, self._title, self._freq, self._status, self._progress,
                    ft.Row([self._stop_btn, self._play_circle, ft.Container(width=fs(48))],
                           alignment=ft.MainAxisAlignment.CENTER,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=fs(20)),
                    ft.Row([ft.Icon(ft.Icons.VOLUME_UP, color=theme.MUTED, size=fs(24)), self._volume],
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
            ),
            bgcolor=theme.alpha(theme.SURFACE, 0.8),
            border=ft.Border.all(1, theme.alpha("#FFFFFF", 0.9)),
            border_radius=ft.BorderRadius.all(28),
            shadow=theme.card_shadow(),
            padding=ft.Padding.symmetric(horizontal=fs(20), vertical=fs(22)),
        )
        self.set_status(PlayerStatus.IDLE)

    def show_station(self, station: Station, from_last: bool = False) -> None:
        self._has_station = True
        self._from_last = from_last
        self._logo_slot.content = build_logo(station.meta, 130)
        self._title.value = station.display_name
        # Ciudad + frecuencia (la ciudad se omite si ya va en el nombre).
        city = "" if station.meta.get("entry_is_name") or station.city == NATIONAL_LABEL else station.city
        self._freq.value = " · ".join(p for p in (city, station.frequency) if p)
        self.set_status(PlayerStatus.IDLE)

    def set_status(self, status: PlayerStatus, detail: str = "") -> None:
        if status != PlayerStatus.IDLE:
            self._from_last = False
        text, color = status_style(status, detail, self._has_station, self._from_last)
        self._status.value = text
        self._status.color = color
        self._progress.visible = status == PlayerStatus.CONNECTING
        playing = status in (PlayerStatus.CONNECTING, PlayerStatus.LIVE)
        self._play_icon.icon = ft.Icons.PAUSE_ROUNDED if playing else ft.Icons.PLAY_ARROW_ROUNDED
        failed = status in (PlayerStatus.ERROR, PlayerStatus.UNAVAILABLE)
        self._play_circle.bgcolor = theme.DANGER if failed else theme.ACCENT
        theme.safe_update(self.view)
