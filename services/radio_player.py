"""RadioPlayer: reproducción de streams directos con flet-video (libmpv).

Se usa flet-video (motor mpv, el mismo tipo de motor que VLC) porque maneja AAC+/ICY
y HLS en Windows y Android. El control de video es invisible (1x1 px): solo se usa
su audio.

Garantías:
  * Un solo control activo -> nunca suenan dos emisoras a la vez. Antes de cargar
    otro stream se detiene y se retira el anterior.
  * Cada arranque tiene una "generación"; eventos/temporizadores de arranques
    viejos se ignoran.
  * "EN VIVO" solo se muestra cuando el stream lleva unos segundos estable.
  * Ningún fallo lanza excepciones hacia la UI: se informa por callback.
"""
from __future__ import annotations

import asyncio
import logging
import time
from enum import Enum
from typing import Callable, Optional

import flet as ft
import flet_video as ftv

from config.settings import MPV_PROFILES

log = logging.getLogger("radio_colombia.player")


class PlayerStatus(str, Enum):
    IDLE = "idle"
    CONNECTING = "connecting"
    LIVE = "live"
    PAUSED = "paused"
    ERROR = "error"              # "Error de conexión"
    UNAVAILABLE = "unavailable"  # "Stream no disponible"


StatusCallback = Callable[[PlayerStatus, str], None]


class RadioPlayer:
    CONNECT_TIMEOUT = 20.0   # segundos esperando a que el stream abra
    CONFIRM_AFTER = 2.0      # segundos estable antes de mostrar EN VIVO
    POLL_EVERY = 1.0         # cada cuánto se pregunta si ya está sonando
    LOST_RETRIES = 5         # cortes seguidos tolerados si el stream dura poco
    START_RETRIES = 1        # reintentos si nunca llegó a abrir
    RETRY_DELAY = 2.0        # espera base entre reintentos de arranque (x n)
    RECONNECT_DELAY = 0.5    # espera al reconectar (se multiplica por el nº de intento)
    STABLE_SECONDS = 5.0     # si sonó al menos esto, el corte cuenta como "nuevo" (no bucle)
    MONITOR_EVERY = 5.0      # vigilancia del audio ya en vivo
    STALL_SECONDS = 15.0     # sin avanzar tanto tiempo = señal congelada
    RECOVER_MAX_WAIT = 30.0  # espera máxima entre reintentos cuando se pierde la señal
    QUICK_CLOSE = 3.0        # menos de esto = el servidor lo cierra "de inmediato"

    def __init__(self, on_status: Optional[StatusCallback] = None):
        self.on_status = on_status
        self.status = PlayerStatus.IDLE
        self.detail = ""
        self.url: Optional[str] = None
        self.volume = 1.0

        self._gen = 0
        self._want_playing = False
        self._signal_at: Optional[float] = None  # primer aviso de carga de este intento
        self._retries = 0
        self._was_live = False   # ya sonó en esta sesión: si se corta, nunca se rinde
        self._recover_n = 0
        self._pos_ok = False     # la posición del stream avanza (permite detectar congelados)
        self._video: Optional[ftv.Video] = None
        self._lock = asyncio.Lock()
        self._tasks: set[asyncio.Task] = set()

        # Contenedor invisible (1x1 px) donde vive el control de audio/video.
        self.host = ft.Container(width=1, height=1)

    # ------------------------------------------------------------ montaje
    def attach(self, page) -> None:
        page.overlay.append(self.host)
        page.update()

    @property
    def is_active(self) -> bool:
        return self.status in (PlayerStatus.CONNECTING, PlayerStatus.LIVE)

    # --------------------------------------------------------- API pública
    async def play(self, url: str) -> None:
        """Reproduce `url`. Si ya había otro stream, se detiene primero."""
        async with self._lock:
            self._was_live = False
            self._recover_n = 0
            await self._start(url, reset_retries=True)

    async def change_station(self, url: str) -> None:
        await self.play(url)

    async def resume(self) -> None:
        """Tras una pausa se reconecta: en vivo no hay nada que 'continuar'."""
        if self.url:
            await self.play(self.url)

    async def pause(self) -> None:
        async with self._lock:
            if not self.is_active:
                return
            self._invalidate()
            await self._drop_video()
            self._set_status(PlayerStatus.PAUSED)

    async def stop(self) -> None:
        async with self._lock:
            self._invalidate()
            await self._drop_video()
            self._set_status(PlayerStatus.IDLE)

    def set_volume(self, value: float) -> None:
        self.volume = max(0.0, min(1.0, float(value)))
        if self._video is not None:
            self._video.volume = self.volume * 100
            try:
                self._video.update()
            except Exception as exc:  # noqa: BLE001
                log.warning("No se pudo aplicar el volumen: %s", exc)

    # ---------------------------------------------------------- internos
    def _invalidate(self) -> None:
        self._gen += 1
        self._want_playing = False
        self._cancel_tasks()

    async def _start(self, url: str, reset_retries: bool) -> None:
        self._gen += 1
        gen = self._gen
        self._cancel_tasks()
        self.url = url
        self._want_playing = True
        self._signal_at = None
        if reset_retries:
            self._retries = 0
        profile_idx = min(self._retries, len(MPV_PROFILES) - 1)
        self._set_status(PlayerStatus.CONNECTING, "Conectando...")
        log.info("Abriendo stream (perfil %d): %s", profile_idx, url)
        try:
            await self._drop_video()  # corta el stream anterior
            video = ftv.Video(
                playlist=[ftv.VideoMedia(url)],
                autoplay=True,
                volume=self.volume * 100,
                wakelock=False,
                pause_upon_entering_background_mode=False,
                configuration=ftv.VideoConfiguration(mpv_properties=dict(MPV_PROFILES[profile_idx])),
                on_load=lambda e, g=gen: self._on_signal(g),
                on_position_change=lambda e, g=gen: self._on_signal(g),
                on_error=lambda e, g=gen: self._on_error(g, e),
                on_complete=lambda e, g=gen: self._on_complete(g, e),
            )
            self._video = video
            self.host.content = video
            self._refresh_host()
        except Exception as exc:  # noqa: BLE001
            log.warning("No se pudo crear el reproductor: %s", exc)
            self._spawn(self._retry_or_fail(gen, f"Error de conexión: {exc}", PlayerStatus.ERROR, self.START_RETRIES))
            return
        self._spawn(self._watch(gen, video))

    async def _drop_video(self) -> None:
        video, self._video = self._video, None
        if video is not None:
            try:
                await video.stop()
            except Exception as exc:  # noqa: BLE001
                log.debug("stop() falló: %s", exc)
        self.host.content = None
        self._refresh_host()

    def _refresh_host(self) -> None:
        try:
            self.host.update()
        except Exception as exc:  # noqa: BLE001
            log.debug("host.update() falló: %s", exc)

    async def _watch(self, gen: int, video: ftv.Video) -> None:
        """Vence el tiempo de espera y, de paso, pregunta si ya está sonando."""
        waited, playing_hits = 0.0, 0
        while waited < self.CONNECT_TIMEOUT:
            await asyncio.sleep(self.POLL_EVERY)
            waited += self.POLL_EVERY
            if gen != self._gen or self.status != PlayerStatus.CONNECTING:
                return
            try:
                playing_hits = playing_hits + 1 if await video.is_playing() else 0
            except Exception:  # noqa: BLE001  (aún no montado)
                playing_hits = 0
            if playing_hits >= 2 and self._signal_at is not None:
                self._mark_live(gen)
                return
        if gen == self._gen and self.status == PlayerStatus.CONNECTING:
            await self._retry_or_fail(gen, "Stream no disponible", PlayerStatus.UNAVAILABLE, self.START_RETRIES)

    async def _confirm_live(self, gen: int) -> None:
        await asyncio.sleep(self.CONFIRM_AFTER)
        self._mark_live(gen)

    def _mark_live(self, gen: int) -> None:
        if gen == self._gen and self._want_playing and self.status == PlayerStatus.CONNECTING:
            log.info("Stream en vivo")
            self._was_live = True
            self._recover_n = 0
            self._set_status(PlayerStatus.LIVE)
            if self._video is not None:
                self._spawn(self._monitor_live(gen, self._video))

    async def _retry_or_fail(self, gen: int, message: str, fail_status: PlayerStatus,
                             max_retries: int, delay: Optional[float] = None) -> None:
        if gen != self._gen or not self._want_playing:
            return
        if self._retries < max_retries:
            self._retries += 1
            # Nuevo número de generación: los eventos del intento fallido se ignoran.
            self._gen += 1
            gen = self._gen
            self._cancel_tasks()
            self._set_status(PlayerStatus.CONNECTING, f"Reconectando ({self._retries})...")
            await asyncio.sleep(self.RETRY_DELAY * self._retries if delay is None else delay)
            if gen != self._gen or not self._want_playing:
                return
            async with self._lock:
                if gen == self._gen and self._want_playing and self.url:
                    await self._start(self.url, reset_retries=False)
            return
        if self._was_live and self.url:
            # Ya había sonado: la conexión es intermitente. No se rinde; sigue intentando
            # (también con la pantalla apagada) hasta que el usuario pulse Detener.
            self._recover_n += 1
            self._gen += 1
            gen = self._gen
            self._cancel_tasks()
            wait = min(5.0 * self._recover_n, self.RECOVER_MAX_WAIT)
            log.info("Sin señal; nuevo intento en %.0f s (ronda %d)", wait, self._recover_n)
            self._set_status(PlayerStatus.CONNECTING, "Sin señal, reintentando...")
            await asyncio.sleep(wait)
            if gen != self._gen or not self._want_playing:
                return
            async with self._lock:
                if gen == self._gen and self._want_playing and self.url:
                    await self._start(self.url, reset_retries=True)
            return
        self._invalidate()
        await self._drop_video()
        self._set_status(fail_status, message)

    async def _position(self) -> float | None:
        try:
            pos = await self._video.get_current_position() if self._video else None
            if pos is None:
                return None
            ms = pos.in_milliseconds
            return (ms() if callable(ms) else ms) / 1000.0
        except Exception:  # noqa: BLE001
            return None

    async def _monitor_live(self, gen: int, video: ftv.Video) -> None:
        """Con el stream en vivo: detecta audio congelado sin que mpv avise de error.

        Solo actúa si se comprobó que la posición avanza (si no, se desactiva sola para
        no cortar streams sanos). También detecta que el celular "durmió" a la app.
        """
        self._pos_ok = False
        last_pos = await self._position()
        last_move = last_tick = time.monotonic()
        while gen == self._gen and self._want_playing and self.status == PlayerStatus.LIVE:
            await asyncio.sleep(self.MONITOR_EVERY)
            now = time.monotonic()
            if gen != self._gen or self.status != PlayerStatus.LIVE:
                return
            if now - last_tick > self.MONITOR_EVERY * 3:
                log.info("La app estuvo dormida %.0f s; se verifica el audio", now - last_tick)
                last_move = now
            last_tick = now
            pos = await self._position()
            if pos is not None and last_pos is not None and pos > last_pos + 0.5:
                self._pos_ok = True
                last_move = now
            last_pos = pos
            if self._pos_ok and now - last_move >= self.STALL_SECONDS:
                self._lost(gen, "Audio congelado")
                return

    async def ensure_alive(self) -> None:
        """Al volver a la app (o al volver la red): si debería sonar y no suena, reconecta."""
        if not (self._want_playing and self.url):
            return
        if self.status == PlayerStatus.LIVE:
            if not self._pos_ok:
                return
            before = await self._position()
            await asyncio.sleep(3.0)
            after = await self._position()
            if before is not None and after is not None and after > before + 0.5:
                return
        log.info("Reconexión forzada (estado: %s)", self.status.value)
        async with self._lock:
            if self._want_playing and self.url:
                await self._start(self.url, reset_retries=True)

    # ----------------------------------------------------------- eventos
    def _on_signal(self, gen: int) -> None:
        """El motor avisó que abrió el stream (carga o avance de posición)."""
        if gen != self._gen or not self._want_playing or self._signal_at is not None:
            return
        self._signal_at = time.monotonic()

    def _lost(self, gen: int, reason: str) -> None:
        """El stream abierto se cortó (on_complete) o falló (on_error)."""
        if gen != self._gen or not self._want_playing:
            return
        if self._signal_at is None:
            # Nunca llegó a abrir.
            log.info("%s antes de abrir el stream", reason)
            self._spawn(self._retry_or_fail(gen, "Stream no disponible", PlayerStatus.UNAVAILABLE,
                                            self.START_RETRIES))
            return
        lived = time.monotonic() - self._signal_at
        self._signal_at = None
        if lived >= self.STABLE_SECONDS:
            self._retries = 0  # sonó bastante: es un corte nuevo, no un bucle
        log.info("%s tras %.1f s; reconectando", reason, lived)
        message = ("Error de conexión: el servidor cierra el stream de inmediato"
                   if lived < self.QUICK_CLOSE else "Error de conexión: se perdió la señal")
        self._spawn(self._retry_or_fail(gen, message, PlayerStatus.ERROR, self.LOST_RETRIES,
                                        delay=self.RECONNECT_DELAY * (self._retries + 1)))

    @staticmethod
    def _truthy(value) -> bool:
        if isinstance(value, str):
            return value.strip().lower() in ("true", "1", "yes")
        return bool(value)

    def _on_complete(self, gen: int, e=None) -> None:
        # flet-video dispara "complete" con CADA cambio de `completed`: mpv emite
        # False al abrir un stream nuevo. Solo True significa que terminó/se cortó.
        data = getattr(e, "data", True)
        if not self._truthy(data):
            log.debug("complete=%r ignorado (carga en curso)", data)
            return
        # Un directo no "termina": si llega aquí, el servidor cerró la conexión.
        self._lost(gen, "El servidor cerró el stream")

    def _on_error(self, gen: int, e) -> None:
        if gen == self._gen and self._want_playing:
            log.warning("on_error: %s", getattr(e, "data", e))
        self._lost(gen, "Error del reproductor")

    # ---------------------------------------------------------- utilidades
    def _set_status(self, status: PlayerStatus, detail: str = "") -> None:
        self.status = status
        self.detail = detail
        if self.on_status:
            try:
                self.on_status(status, detail)
            except Exception as exc:  # noqa: BLE001
                log.exception("on_status falló: %s", exc)

    def _spawn(self, coro) -> None:
        task = asyncio.get_running_loop().create_task(coro)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    def _cancel_tasks(self) -> None:
        current = asyncio.current_task()
        for task in list(self._tasks):
            if task is not current:
                task.cancel()
