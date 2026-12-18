from typing import Any

import pygame

import constantes as c
import utilidades as u
from ui.menu_animations import MenuAnimations


class MenuBase:
    MENU_INDICADOR: str = ">>"
    MENU_INDICADOR_OFFSET: int = 50
    MENU_PANEL_ALPHA: int = 200

    def __init__(self) -> None:
        self.tiempo_animacion: float = 0.0
        self._scanline_cache: dict[tuple[int, int, tuple[int, int, int]], pygame.Surface] = {}
        self.opciones: list[Any] = []
        self.seleccion: int = 0

    def actualizar_animacion(self, dt: float) -> None:
        self.tiempo_animacion += dt

    def mover_abajo(self) -> None:
        self.seleccion = (self.seleccion + 1) % len(self.opciones)

    def mover_arriba(self) -> None:
        self.seleccion = (self.seleccion - 1) % len(self.opciones)

    def manejar_escape(self) -> str:
        return "BACK"

    def dibujar_fondo_menu(self, pantalla: pygame.Surface) -> None:
        """Fondo semitransparente del menú para dejar ver el parallax de estrellas detrás."""
        overlay: pygame.Surface = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        overlay.fill((*c.FONDO_MENU, 120))
        pantalla.blit(overlay, (0, 0))

    def _get_scanline_strip(
        self, ancho: int, alto: int, color: tuple[int, int, int]
    ) -> pygame.Surface:
        key: tuple[int, int, tuple[int, int, int]] = (ancho, alto, color)
        if key not in self._scanline_cache:
            strip: pygame.Surface = pygame.Surface((ancho, alto), pygame.SRCALPHA)
            for y in range(0, alto, 3):
                line_alpha: int = int(18 + 8 * ((y % 60) / 60))
                pygame.draw.line(
                    strip, (*color, line_alpha), (0, y), (ancho - 1, y), 1
                )
            self._scanline_cache[key] = strip
        return self._scanline_cache[key]

    def confirmar(self) -> Any:
        return self.opciones[self.seleccion][1]

    def manejar_evento_lista(self, evento: pygame.event.Event) -> Any:
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            self.mover_abajo()
        elif evento.key == pygame.K_UP:
            self.mover_arriba()
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.confirmar()
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return self.manejar_escape()
        return None

    def dibujar_lados(self, pantalla: pygame.Surface, color: tuple[int, int, int]) -> None:
        ancho_lado: int = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha: int = max(15, 100 - x // 2)
            overlay: pygame.Surface = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*color, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))

        borde_izq: pygame.Rect = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der: pygame.Rect = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, color, borde_izq, 2)
        pygame.draw.rect(pantalla, color, borde_der, 2)

        strip: pygame.Surface = self._get_scanline_strip(ancho_lado, c.ALTO, color)
        pantalla.blit(strip, (0, 0))
        pantalla.blit(strip, (c.ANCHO - ancho_lado, 0))

    def dibujar_centro(self, pantalla: pygame.Surface, border_color: tuple[int, int, int]) -> None:
        area_centro: pygame.Rect = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(
            pantalla, area_centro, alpha=self.MENU_PANEL_ALPHA, border_color=border_color
        )

    def dibujar_titulo(
        self,
        pantalla: pygame.Surface,
        texto: str,
        color: tuple[int, int, int],
        y: int | None = None,
        animar: bool = True,
    ) -> int:
        y_val: int = y if y is not None else 70
        offset_y: int = 0
        if animar:
            offset_y = MenuAnimations.calcular_offset_flotacion(
                self.tiempo_animacion, amplitud=3, velocidad=2.0
            )
        for linea in u.F_TITULO.wrap(texto, int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y_val + offset_y, color)
            y_val += u.F_TITULO.alto(linea) + 6
        return y_val

    def dibujar_indicador(
        self,
        pantalla: pygame.Surface,
        texto: str,
        y: int,
        color: tuple[int, int, int],
        texto_ancho: int | None = None,
    ) -> None:
        if texto_ancho is None:
            texto_ancho_resuelto: int = u.F_MENU.ancho(texto)
        else:
            texto_ancho_resuelto = texto_ancho
        x: int = c.ANCHO // 2 - texto_ancho_resuelto // 2 - self.MENU_INDICADOR_OFFSET

        scale: float = MenuAnimations.calcular_escala_pulso(
            self.tiempo_animacion, velocidad=5.0, min_scale=1.0, max_scale=1.1
        )
        alpha: int = MenuAnimations.calcular_alpha_parpadeo(
            self.tiempo_animacion, velocidad=5.0, min_alpha=200, max_alpha=255
        )

        indicator_surf: pygame.Surface = u.F_MENU._surf(self.MENU_INDICADOR, color).copy()
        nw: int = max(1, int(indicator_surf.get_width() * scale))
        nh: int = max(1, int(indicator_surf.get_height() * scale))
        indicator_surf = pygame.transform.scale(indicator_surf, (nw, nh))
        indicator_surf.set_alpha(alpha)
        pantalla.blit(indicator_surf, (x, y))

        glow_alpha: int = MenuAnimations.calcular_alpha_parpadeo(
            self.tiempo_animacion, velocidad=5.0, min_alpha=40, max_alpha=70
        )
        glow_scale: float = MenuAnimations.calcular_escala_pulso(
            self.tiempo_animacion, velocidad=5.0, min_scale=1.0, max_scale=1.15
        )
        glow_r: int = max(5, int(max(nw, nh) * 0.55 * glow_scale))
        glow_surf: pygame.Surface = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*color, glow_alpha), (glow_r, glow_r), glow_r)
        pantalla.blit(
            glow_surf,
            (x + nw // 2 - glow_r, y + nh // 2 - glow_r),
        )

    def dibujar_pie(
        self,
        pantalla: pygame.Surface,
        texto: str,
        y: int | None = None,
        animar: bool = True,
    ) -> None:
        if y is None:
            y = c.ALTO - u.F_HUD.alto(texto) - 12
        offset_y: int = 0
        if animar:
            offset_y = MenuAnimations.calcular_offset_flotacion_fase(
                self.tiempo_animacion, amplitud=2, velocidad=1.5, fase=1.0
            )
        u.F_HUD.blit_c(
            pantalla, texto, c.ANCHO // 2, y + offset_y, c.UI_TEXTO_ATENUADO
        )

    def dibujar_opciones_simple(
        self,
        pantalla: pygame.Surface,
        opciones: list[tuple[str, Any]],
        seleccion: int,
        y_inicio: int,
        color_sel: tuple[int, int, int] | None = None,
        color_no_sel: tuple[int, int, int] | None = None,
        animar: bool = True,
    ) -> None:
        color_sel_val: tuple[int, int, int] = color_sel or c.NEON_VERDE
        color_no_sel_val: tuple[int, int, int] = color_no_sel or c.UI_TEXTO_SECUNDARIO
        alto_opcion: int = int(u.F_MENU.alto("X") * 2.2)
        for indice, (texto, _) in enumerate(opciones):
            yy: int = y_inicio + indice * alto_opcion
            offset_y: int = 0
            if animar:
                offset_y = MenuAnimations.calcular_offset_flotacion_fase(
                    self.tiempo_animacion, amplitud=2, velocidad=2.0, fase=indice * 0.5
                )
            if indice == seleccion:
                escala: float = MenuAnimations.calcular_escala_pulso(
                    self.tiempo_animacion, velocidad=3.0, min_scale=1.0, max_scale=1.02
                )
                alpha_val: int = MenuAnimations.calcular_alpha_parpadeo(
                    self.tiempo_animacion, velocidad=4.0
                )
                texto_surf: pygame.Surface = u.F_MENU._surf(texto, color_sel_val).copy()
                nw: int = max(1, int(texto_surf.get_width() * escala))
                nh: int = max(1, int(texto_surf.get_height() * escala))
                texto_surf = pygame.transform.scale(texto_surf, (nw, nh))
                texto_surf.set_alpha(alpha_val)
                self.dibujar_indicador(
                    pantalla, texto, yy + offset_y, color_sel_val, texto_ancho=nw
                )
                pantalla.blit(
                    texto_surf, (c.ANCHO // 2 - nw // 2, yy + offset_y)
                )
            else:
                u.F_MENU.blit_c(
                    pantalla, texto, c.ANCHO // 2, yy + offset_y, color_no_sel_val
                )

    def _area_alto(self) -> int:
        titulo_alto: int = u.F_TITULO.alto("X") * 4 + 90
        pie_alto: int = u.F_HUD.alto("X") + 24
        return c.ALTO - titulo_alto - pie_alto
