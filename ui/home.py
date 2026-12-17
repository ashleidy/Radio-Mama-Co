"""Pantalla principal + controlador de reproducción compartido con las demás pantallas."""
from __future__ import annotations

import flet as ft

from config.radios import Station, find_station, get_groups, stations_of
from services.radio_player import PlayerStatus, RadioPlayer
from services.storage import Storage
from ui import theme
from ui.ad_bar import build_ad_bar
from ui.player import PlayerPanel
from ui.radio_card import build_brand_card, build_station_row, txt

APP_NAME = "RADIO MAMÁ CO"
CREDIT = "Developed By Ashleidy Archbold"


class HomeView:
    def __init__(self, page: ft.Page, player: RadioPlayer, storage: Storage, navigate):
        """`navigate(route)` es una corrutina que cambia de pantalla (main.py)."""
        self.page = page
        self.player = player
        self.storage = storage
        self.navigate = navigate
        self.current: Station | None = None
        self.brand_screen = None          # BrandScreen abierta (si hay una)
        self._from_last = False
        self.notif = None                 # PlaybackNotification (lo asigna main.py)

        player.on_status = self._on_status
        self.root = ft.Container(expand=True, gradient=theme.background(), image=theme.waves())
        self.build()

    # ------------------------------------------------------------ construcción
    def build(self) -> None:
        """(Re)crea toda la pantalla; se vuelve a llamar si cambia la escala del texto."""
        self.panel = PlayerPanel(self._toggle, self._stop, self.player.set_volume, self.player.volume)
        if self.current:
            self.panel.show_station(self.current, from_last=self._from_last)
            self.panel.set_status(self.player.status, self.player.detail)

        self._favs = ft.Column(spacing=8)
        self._favs_box = ft.Column([txt("FAVORITAS", 13, theme.MUTED, ft.FontWeight.BOLD, lines=1), self._favs],
                                   spacing=8, visible=False)
        self._brands = ft.Column(spacing=8)
        self._ad = build_ad_bar(self.page)   # None en la versión sin anuncios / en Windows

        header = ft.Column(
            [
                ft.Image(src="logo.png", width=theme.fs(72), height=theme.fs(72), fit=ft.BoxFit.CONTAIN),
                txt(APP_NAME, 26, theme.TEXT, ft.FontWeight.W_900, text_align=ft.TextAlign.CENTER),
                # Crédito discreto: pequeño y claro, para que no compita con la radio.
                txt(CREDIT, 10, theme.alpha(theme.MUTED, 0.6), text_align=ft.TextAlign.CENTER, lines=1),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=2,
        )
        content = ft.Column(
            [
                header,
                self.panel.view,
                self._favs_box,
                self._brands,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=16,
        )
        # ResponsiveRow: todo el ancho en celular, centrado y angosto en pantallas grandes.
        body = ft.ResponsiveRow(
            [ft.Container(content, padding=ft.Padding.symmetric(horizontal=16, vertical=16),
                          col={"xs": 12, "md": 8, "lg": 5})],
            alignment=ft.MainAxisAlignment.CENTER,
        )
        scroll = ft.Column([body], scroll=ft.ScrollMode.AUTO, expand=True)
        # El banner (si existe) va fijo abajo, fuera del scroll.
        layout = [scroll] + ([ft.Container(self._ad, padding=ft.Padding.only(left=12, right=12, bottom=6))]
                             if self._ad else [])
        self.root.content = ft.SafeArea(content=ft.Column(layout, spacing=0, expand=True), expand=True)
        self._build_lists()

    def set_ads_visible(self, visible: bool) -> None:
        """Solo hay un banner a la vez: el de Inicio se oculta mientras se ve la pantalla de ciudades."""
        if self._ad is not None and self._ad.visible != visible:
            self._ad.visible = visible
            theme.safe_update(self._ad)

    def rebuild(self) -> None:
        self.build()
        theme.safe_update(self.root)

    # --------------------------------------------------------------- inicio
    def start(self) -> None:
        """Muestra la última emisora guardada sin reproducirla."""
        last = self.storage.get_last()
        if last:
            self.current = last
            self._from_last = True
            self.panel.show_station(last, from_last=True)

    # ---------------------------------------------------------------- listas
    def _build_lists(self) -> None:
        favs = [s for k in self.storage.favorite_keys() if (s := find_station(k))]
        self._favs.controls = [
            build_station_row(s, True, self.play_station, self.toggle_fav, full_name=True) for s in favs
        ]
        self._favs_box.visible = bool(favs)
        controls: list[ft.Control] = []
        for title, brands in get_groups():
            controls.append(ft.Container(txt(title.upper(), 13, theme.MUTED, ft.FontWeight.BOLD, lines=1),
                                         padding=ft.Padding.only(top=6)))
            controls += [
                build_brand_card(b, stations_of(b), self.storage.is_favorite, self._open_brand, self.toggle_fav)
                for b in brands
            ]
        self._brands.controls = controls

    def refresh_lists(self) -> None:
        self._build_lists()
        self.page.update()

    def toggle_fav(self, station: Station) -> None:
        self.storage.toggle_favorite(station)
        self.refresh_lists()
        if self.brand_screen:
            self.brand_screen.rebuild_list()

    async def _open_brand(self, brand: str) -> None:
        from ui.brand_screen import brand_route

        stations = stations_of(brand)
        if len(stations) == 1:
            await self.play_station(stations[0])
        else:
            await self.navigate(brand_route(brand))

    async def go_back(self) -> None:
        await self.navigate("/")

    # ------------------------------------------------------------ reproducción
    async def play_station(self, station: Station) -> None:
        self.current = station
        self._from_last = False
        self.storage.set_last(station)
        self.panel.show_station(station)
        if self.brand_screen:
            self.brand_screen.mini.show_station(station)
        await self.player.change_station(station.stream)
        if self.brand_screen:
            self.brand_screen.rebuild_list()

    async def _toggle(self) -> None:
        if self.player.is_active:
            await self.player.pause()
        elif self.player.status == PlayerStatus.PAUSED:
            await self.player.resume()
        elif self.current:
            await self.play_station(self.current)

    toggle_playback = _toggle

    async def _stop(self) -> None:
        await self.player.stop()

    stop_playback = _stop

    def _on_status(self, status: PlayerStatus, detail: str) -> None:
        self.panel.set_status(status, detail)
        if self.brand_screen:
            self.brand_screen.mini.set_status(status, detail)
            if status in (PlayerStatus.IDLE, PlayerStatus.PAUSED, PlayerStatus.LIVE):
                self.brand_screen.rebuild_list()
        self._sync_notification(status, detail)
        if status in (PlayerStatus.ERROR, PlayerStatus.UNAVAILABLE):
            name = self.current.display_name if self.current else "la emisora"
            msg = f"{name}: {detail or 'no se pudo reproducir'}. Prueba con otra emisora."
            self.page.show_dialog(ft.SnackBar(content=ft.Text(msg)))

    def _sync_notification(self, status: PlayerStatus, detail: str) -> None:
        """Mantiene la notificación del celular (y el servicio en primer plano) al día."""
        if not self.notif or not self.notif.available:
            return
        name = self.current.display_name if self.current else APP_NAME
        if status == PlayerStatus.LIVE:
            coro = self.notif.show(name, "● En vivo", True)
        elif status == PlayerStatus.CONNECTING:
            coro = self.notif.show(name, detail or "Conectando...", True)
        elif status == PlayerStatus.PAUSED:
            coro = self.notif.show(name, "En pausa", False)
        else:  # detenido o con error definitivo
            coro = self.notif.hide()

        async def run():
            await coro

        self.page.run_task(run)
