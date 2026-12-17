"""Notificación de reproducción (barra del celular) + servicio en primer plano de Android.

Mientras suena la radio se muestra una notificación fija con botones Pausar/Detener.
Al ser un servicio en primer plano (tipo media_playback), Android no mata la app al
salir de ella ni al apagar la pantalla, así el reintento de conexión sigue corriendo.

En Windows/Linux (o si falta el paquete) todo es un "no hacer nada".
"""
from __future__ import annotations

import json
import logging
from typing import Awaitable, Callable, Optional

import flet as ft

log = logging.getLogger("radio_colombia.background")

NOTIFICATION_ID = 1001
CHANNEL_ID = "radio_mama_co_playback"

try:  # solo existe/funciona en el APK
    from flet_android_notifications import FletAndroidNotifications, NotificationAction
except Exception:  # noqa: BLE001
    FletAndroidNotifications = None  # type: ignore[assignment]
    NotificationAction = None  # type: ignore[assignment]


class PlaybackNotification:
    def __init__(self, page: ft.Page, on_pause: Callable[[], Awaitable[None]],
                 on_resume: Callable[[], Awaitable[None]], on_stop: Callable[[], Awaitable[None]]):
        self._on_pause, self._on_resume, self._on_stop = on_pause, on_resume, on_stop
        self._svc = None
        self._running = False
        self._last: Optional[tuple] = None
        if page.platform == ft.PagePlatform.ANDROID and FletAndroidNotifications is not None:
            try:
                self._svc = FletAndroidNotifications(on_notification_tap=self._tap)
            except Exception as exc:  # noqa: BLE001
                log.warning("Notificaciones no disponibles: %s", exc)

    @property
    def available(self) -> bool:
        return self._svc is not None

    async def ask_permission(self) -> None:
        """Android 13+ pide permiso para mostrar notificaciones."""
        if self._svc:
            try:
                await self._svc.request_permissions()
            except Exception as exc:  # noqa: BLE001
                log.warning("No se pudo pedir el permiso de notificaciones: %s", exc)

    async def show(self, station: str, text: str, playing: bool) -> None:
        """Crea o actualiza la notificación (misma llamada para ambos casos)."""
        if not self._svc or (station, text, playing) == self._last:
            return
        self._last = (station, text, playing)
        actions = [
            NotificationAction("pause" if playing else "resume", "Pausar" if playing else "Reanudar"),
            NotificationAction("stop", "Detener"),
        ]
        try:
            await self._svc.start_foreground_service(
                notification_id=NOTIFICATION_ID,
                title=station,
                body=text,
                sub_text="RADIO MAMÁ CO",
                foreground_service_types=["media_playback"],
                channel_id=CHANNEL_ID,
                channel_name="Reproducción de radio",
                channel_description="Control de la radio mientras suena",
                importance="low",          # sin sonido ni vibración
                silent=True,
                only_alert_once=True,
                ongoing=True,
                auto_cancel=False,
                visibility="public",       # visible también en la pantalla bloqueada
                actions=actions,
            )
            self._running = True
        except Exception as exc:  # noqa: BLE001
            log.warning("No se pudo mostrar la notificación: %s", exc)

    async def hide(self) -> None:
        self._last = None
        if self._svc and self._running:
            self._running = False
            try:
                await self._svc.stop_foreground_service()
            except Exception as exc:  # noqa: BLE001
                log.warning("No se pudo quitar la notificación: %s", exc)

    async def _tap(self, e) -> None:
        try:
            action = json.loads(e.data).get("action_id", "")
        except Exception:  # noqa: BLE001
            return
        log.info("Acción de notificación: %s", action or "(toque)")
        if action == "pause":
            await self._on_pause()
        elif action == "resume":
            await self._on_resume()
        elif action == "stop":
            await self._on_stop()
