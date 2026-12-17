"""RADIO MAMÁ CO — reproductor de streams directos de emisoras colombianas (Flet)."""
import logging
from urllib.parse import unquote

import flet as ft

from config.radios import get_brands
from services.background import PlaybackNotification
from services.radio_player import RadioPlayer
from services.storage import Storage
from ui import theme
from ui.brand_screen import ROUTE_PREFIX, BrandScreen
from ui.home import APP_NAME, HomeView

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("radio_colombia.app")


def main(page: ft.Page):
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=theme.ACCENT)
    page.bgcolor = theme.BG
    page.padding = 0
    page.window.width = 440
    page.window.height = 880
    page.window.min_width = 320
    try:
        page.window.icon = "icon.ico"   # ícono de la ventana en Windows (assets/icon.ico)
    except Exception as exc:  # noqa: BLE001
        log.debug("No se pudo poner el ícono de ventana: %s", exc)

    theme.set_scale(page.width)

    async def navigate(route: str) -> None:
        await page.push_route(route)

    player = RadioPlayer()
    player.attach(page)
    home = HomeView(page, player, Storage(), navigate)
    home.notif = PlaybackNotification(page, player.pause, player.resume, player.stop)
    if home.notif.available:
        page.run_task(home.notif.ask_permission)   # Android 13+: permiso de notificaciones
    page.views[0].route = "/"
    page.views[0].padding = 0
    page.add(home.root)
    home.start()

    # ------------------------------------------------------------ navegación
    def route_change(e=None):
        """Pila de pantallas: Inicio ("/") y, encima, la pantalla de ciudades de una emisora."""
        del page.views[1:]
        home.brand_screen = None
        route = page.route or "/"
        if route.startswith(ROUTE_PREFIX):
            brand = unquote(route[len(ROUTE_PREFIX):])
            if brand in get_brands():
                home.brand_screen = BrandScreen(home, brand)
                page.views.append(home.brand_screen.view)
        home.set_ads_visible(home.brand_screen is None)
        page.update()

    async def view_pop(e):
        """Botón/gesto Atrás del celular: cierra la pantalla de ciudades y vuelve al inicio."""
        if len(page.views) > 1:
            page.views.pop()
            home.brand_screen = None
            home.set_ads_visible(True)
            await page.push_route(page.views[-1].route or "/")

    def on_resize(e):
        """Reajusta tamaños de letra/íconos si cambia el ancho (rotar celular, cambiar ventana)."""
        if not theme.set_scale(page.width):
            return
        home.rebuild()
        if home.brand_screen:
            route_change()

    async def lifecycle(e):
        """Al volver a la app (pantalla encendida/desbloqueada) se verifica que siga sonando."""
        state = str(getattr(e, "state", "")).lower()
        if "resume" in state or "show" in state:
            await player.ensure_alive()

    page.on_app_lifecycle_state_change = lifecycle
    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.on_resize = on_resize
    route_change()
    page.update()


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
