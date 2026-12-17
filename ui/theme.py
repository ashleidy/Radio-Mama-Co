"""Tema claro "mar": degradado azul -> beige con olas + escala de texto según el ancho."""
import flet as ft

# Degradado de fondo (arriba -> abajo): azul cielo -> azul mar -> arena beige.
GRADIENT_COLORS = ["#BFE4F6", "#8ECDE8", "#F4E8D2"]
GRADIENT_STOPS = [0.0, 0.5, 1.0]
WAVES_IMAGE = "bg_waves.png"   # assets/bg_waves.png (olas translúcidas azules y beige)
BG = GRADIENT_COLORS[0]

SURFACE = "#FFFFFF"
SURFACE_2 = "#E2E8F0"
TEXT = "#0F172A"
MUTED = "#3A526B"
ACCENT = "#0B6BA8"       # azul océano: controles y EN VIVO
WARNING = "#B45309"
DANGER = "#E11D48"
HEART = "#E11D48"

SCALE = 1.0


def alpha(color: str, opacity: float) -> str:
    return ft.Colors.with_opacity(opacity, color)


def background() -> ft.LinearGradient:
    return ft.LinearGradient(
        begin=ft.Alignment.TOP_CENTER,
        end=ft.Alignment.BOTTOM_CENTER,
        colors=GRADIENT_COLORS,
        stops=GRADIENT_STOPS,
    )


def waves() -> ft.DecorationImage:
    """Olas del fondo, ancladas abajo, encima del degradado."""
    return ft.DecorationImage(src=WAVES_IMAGE, fit=ft.BoxFit.COVER, alignment=ft.Alignment.BOTTOM_CENTER)


def card_shadow() -> ft.BoxShadow:
    return ft.BoxShadow(blur_radius=14, color=alpha("#1E293B", 0.10), offset=ft.Offset(0, 4))


def set_scale(width) -> bool:
    """Calcula la escala de texto según el ancho (px). Devuelve True si cambió.

    400 px = tamaño base. En pantallas angostas (320-400) todo se reduce hasta 0.8;
    en tablets/escritorio no pasa de 1.0.
    """
    global SCALE
    try:
        w = float(width or 0)
    except (TypeError, ValueError):
        w = 0
    if w <= 0:
        w = 400
    new = round(min(1.0, max(0.8, w / 400)) * 20) / 20  # pasos de 0.05
    changed = new != SCALE
    SCALE = new
    return changed


def fs(size: float) -> float:
    """Tamaño de letra/ícono/logo escalado."""
    return round(size * SCALE, 1)


def safe_update(control) -> None:
    """control.update() falla si el control aún no está en la página; aquí se ignora."""
    try:
        control.update()
    except RuntimeError:
        pass


def screen(content: ft.Control) -> ft.Container:
    """Pantalla con el degradado de fondo, respetando notch y barras del sistema."""
    return ft.Container(
        expand=True,
        gradient=background(),
        image=waves(),
        content=ft.SafeArea(content=content, expand=True),
    )
