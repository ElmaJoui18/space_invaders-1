import math
import pygame
import constantes as c
import utilidades as u
from game_state import state


class Renderer:
    """Encapsula toda la gestión de superficies y overlays de renderizado."""

    def __init__(self, ancho, alto):
        self.ancho = ancho
        self.alto = alto
        self.superficie_juego = None
        self.superficie_niebla = None
        self.superficie_flash = None
        self.superficie_vinieta_roja = None
        self._vinieta_alpha_prev = -1
        self._overlay_pausa = None
        self.recrear_superficies()

    def recrear_superficies(self):
        c.RENDER_W = max(1, int(round(c.ANCHO * c.RENDER_SCALE)))
        c.RENDER_H = max(1, int(round(c.ALTO * c.RENDER_SCALE)))
        self.superficie_juego = pygame.Surface((c.RENDER_W, c.RENDER_H)).convert()
        self.superficie_niebla = pygame.Surface((c.RENDER_W, c.RENDER_H), pygame.SRCALPHA).convert_alpha()
        self.superficie_niebla.fill((50, 50, 70, 80))
        self.superficie_flash = pygame.Surface((c.ANCHO, c.ALTO), pygame.SRCALPHA).convert_alpha()
        self.superficie_vinieta_roja = u.get_vignette(c.ANCHO, c.ALTO, color=(180, 0, 0), fuerza=200).convert_alpha()
        self._vinieta_alpha_prev = -1

    def get_superficie_dibujado(self, pantalla, shake_offset_x, shake_offset_y):
        usar_directo = (c.RENDER_SCALE >= 1.0) and not (shake_offset_x or shake_offset_y)
        return pantalla if usar_directo else self.superficie_juego

    def volcar_a_pantalla(self, pantalla, sj, shake_offset_x, shake_offset_y):
        if sj is not pantalla:
            offx = int(shake_offset_x)
            offy = int(shake_offset_y)
            pantalla.fill((0, 0, 0))
            pantalla.blit(pygame.transform.scale(sj, (c.ANCHO, c.ALTO)), (offx, offy))

    def dibujar_flash(self, pantalla):
        if state.flash_alpha > 0.0 and state.flash_color is not None:
            self.superficie_flash.fill((*state.flash_color, int(state.flash_alpha)))
            pantalla.blit(self.superficie_flash, (0, 0))

    def dibujar_vinieta(self, pantalla):
        if getattr(state, 'efectos_intensidad', 1.0) > 0.0:
            pantalla.blit(u.get_vignette(c.ANCHO, c.ALTO), (0, 0))

    def dibujar_vinieta_roja(self, pantalla, ta):
        if state.estado == "JUEGO" and state.vidas <= 1 and not state.invencible \
                and not getattr(state, 'disable_flashes', False) \
                and getattr(state, 'efectos_intensidad', 1.0) > 0.0:
            pulso = 0.5 + 0.5 * math.sin(ta / 320)
            alpha = int(120 * pulso * state.efectos_intensidad)
            if alpha != self._vinieta_alpha_prev:
                self.superficie_vinieta_roja.set_alpha(alpha)
                self._vinieta_alpha_prev = alpha
            pantalla.blit(self.superficie_vinieta_roja, (0, 0))

    def dibujar_overlay_pausa(self, pantalla):
        if self._overlay_pausa is None:
            self._overlay_pausa = pygame.Surface((c.ANCHO, c.ALTO), pygame.SRCALPHA)
            self._overlay_pausa.fill((0, 0, 0, 150))
        pantalla.blit(self._overlay_pausa, (0, 0))
