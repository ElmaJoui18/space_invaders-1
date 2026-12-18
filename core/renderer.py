import math

import pygame

import constantes as c
import utilidades as u
from game_state import state


class Renderer:
    """Encapsula toda la gestión de superficies y overlays de renderizado."""

    def __init__(self, ancho: int, alto: int) -> None:
        self.ancho: int = ancho
        self.alto: int = alto
        self.superficie_juego: pygame.Surface | None = None
        self.superficie_niebla: pygame.Surface | None = None
        self.superficie_flash: pygame.Surface | None = None
        self._overlay_pausa: pygame.Surface | None = None
        self._vinieta_roja_dirty: bool = True
        self._last_render_scale: float = c.RENDER_SCALE
        self.recrear_superficies()

    def recrear_superficies(self) -> None:
        c.RENDER_W = max(1, int(round(c.ANCHO * c.RENDER_SCALE)))
        c.RENDER_H = max(1, int(round(c.ALTO * c.RENDER_SCALE)))
        self.superficie_juego = pygame.Surface((c.RENDER_W, c.RENDER_H)).convert()
        self.superficie_niebla = pygame.Surface(
            (c.RENDER_W, c.RENDER_H), pygame.SRCALPHA
        ).convert_alpha()
        self.superficie_niebla.fill((50, 50, 70, 80))
        self.superficie_flash = pygame.Surface((c.ANCHO, c.ALTO), pygame.SRCALPHA).convert_alpha()
        if self._vinieta_roja_dirty or self._last_render_scale != c.RENDER_SCALE:
            base = u.get_vignette(c.ANCHO, c.ALTO, color=(180, 0, 0), fuerza=200).convert_alpha()
            self._vinieta_roja_var: list[pygame.Surface] = []
            for i in range(16):
                s = base.copy()
                s.set_alpha(int(120 * i / 15))
                self._vinieta_roja_var.append(s)
            self._vinieta_roja_dirty = False
            self._last_render_scale = c.RENDER_SCALE

    def marcar_sucio(self) -> None:
        self._vinieta_roja_dirty = True

    def get_superficie_dibujado(
        self, pantalla: pygame.Surface, shake_offset_x: int, shake_offset_y: int
    ) -> pygame.Surface:
        usar_directo = (c.RENDER_SCALE >= 1.0) and not (shake_offset_x or shake_offset_y)
        if usar_directo:
            return pantalla
        assert self.superficie_juego is not None
        return self.superficie_juego

    def volcar_a_pantalla(
        self, pantalla: pygame.Surface, sj: pygame.Surface, shake_offset_x: int, shake_offset_y: int
    ) -> None:
        if sj is pantalla:
            return
        offx = int(shake_offset_x)
        offy = int(shake_offset_y)
        pantalla.fill((0, 0, 0))
        if c.RENDER_SCALE >= 1.0:
            pantalla.blit(sj, (offx, offy))
        else:
            pantalla.blit(pygame.transform.scale(sj, (c.ANCHO, c.ALTO)), (offx, offy))

    def dibujar_flash(self, pantalla: pygame.Surface) -> None:
        if state.flash_alpha > 0.0 and state.flash_color is not None:
            assert self.superficie_flash is not None
            self.superficie_flash.fill((*state.flash_color, int(state.flash_alpha)))
            pantalla.blit(self.superficie_flash, (0, 0))

    def dibujar_vinieta(self, pantalla: pygame.Surface) -> None:
        if getattr(state, "efectos_intensidad", 1.0) > 0.0:
            pantalla.blit(u.get_vignette(c.ANCHO, c.ALTO), (0, 0))

    def dibujar_vinieta_roja(self, pantalla: pygame.Surface, ta: int) -> None:
        if (
            state.estado == "JUEGO"
            and state.vidas <= 1
            and not state.invencible
            and not getattr(state, "disable_flashes", False)
            and getattr(state, "efectos_intensidad", 1.0) > 0.0
        ):
            pulso = 0.5 + 0.5 * math.sin(ta / 320)
            alpha = int(120 * pulso * state.efectos_intensidad)
            idx = min(15, max(0, alpha * 15 // 120))
            pantalla.blit(self._vinieta_roja_var[idx], (0, 0))

    def dibujar_overlay_pausa(self, pantalla: pygame.Surface) -> None:
        if self._overlay_pausa is None:
            self._overlay_pausa = pygame.Surface((c.ANCHO, c.ALTO), pygame.SRCALPHA)
            self._overlay_pausa.fill((0, 0, 0, 150))
        pantalla.blit(self._overlay_pausa, (0, 0))
