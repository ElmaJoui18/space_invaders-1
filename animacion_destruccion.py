from typing import Any

import pygame


class AnimacionDestruccion:
    def __init__(self) -> None:
        self.animaciones: list[list[Any]] = []

    def agregar(self, frames: list[pygame.Surface], rect: pygame.Rect) -> None:
        if frames and len(frames) > 0:
            self.animaciones.append([frames, 0, pygame.Rect(rect), pygame.time.get_ticks()])

    def actualizar(self) -> None:
        ta = pygame.time.get_ticks()
        for anim in self.animaciones[:]:
            frames, idx, rect, inicio = anim
            frame_ms = 300 // len(frames)
            nuevo_idx = (ta - inicio) // frame_ms
            if nuevo_idx >= len(frames):
                self.animaciones.remove(anim)
            else:
                anim[1] = nuevo_idx

    def dibujar(self, pantalla: pygame.Surface) -> None:
        for anim in self.animaciones:
            frames, idx, rect, _ = anim
            if idx < len(frames):
                surf = frames[idx]
                pantalla.blit(surf, rect)


_animaciones_destruccion: AnimacionDestruccion | None = None


def obtener_animaciones() -> AnimacionDestruccion:
    global _animaciones_destruccion
    if _animaciones_destruccion is None:
        _animaciones_destruccion = AnimacionDestruccion()
    return _animaciones_destruccion


# ── Sprite sheets de explosión (tiras de fotogramas cuadrados) ───────────────
_strip_cache: dict[str, list[pygame.Surface]] = {}
_scaled_cache: dict[tuple[str, int], list[pygame.Surface]] = {}


def cortar_strip(ruta: str) -> list[pygame.Surface]:
    """Divide una tira horizontal de fotogramas cuadrados en surfaces.
    n = ancho // alto. Cacheado por ruta. Devuelve [] si no se puede cargar."""
    if ruta in _strip_cache:
        return _strip_cache[ruta]
    frames: list[pygame.Surface] = []
    try:
        sheet = pygame.image.load(ruta).convert_alpha()
    except Exception:
        _strip_cache[ruta] = frames
        return frames
    w, h = sheet.get_width(), sheet.get_height()
    n = max(1, w // h)
    fw = w // n
    for i in range(n):
        try:
            frames.append(sheet.subsurface(pygame.Rect(i * fw, 0, fw, h)).copy())
        except Exception:
            break
    _strip_cache[ruta] = frames
    return frames


def frames_explosion(ruta: str, tam: int) -> list[pygame.Surface]:
    """Frames de la explosión escalados a (tam × tam). Cacheado por (ruta, tam)."""
    tam = max(1, int(tam))
    key = (ruta, tam)
    if key in _scaled_cache:
        return _scaled_cache[key]
    base = cortar_strip(ruta)
    escalados = [pygame.transform.smoothscale(f, (tam, tam)) for f in base]
    _scaled_cache[key] = escalados
    return escalados
