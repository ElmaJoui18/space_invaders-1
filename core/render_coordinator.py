"""Coordinador de renderizado.

Extraído de ``core.game.Game`` (mantenido verbatim, accediendo al estado a
través de ``self.g``).
"""

import random
from typing import Any

import pygame

import alien
import balas
import constantes as c
import utilidades as u
from sprites_powerups import SpritesPowerups, obtener_sistema_powerups
from systems.powerup_system import PowerupSystem


class RenderCoordinator:
    """Dibuja cada estado del juego sobre la superficie de render."""

    def __init__(self, game: Any) -> None:
        self.g: Any = game

    # ------------------------------------------------------------------ #
    #  Helpers de dibujo
    # ------------------------------------------------------------------ #
    def dibujar_parallax_lados(self) -> None:
        ancho_lado: int = int(c.ANCHO * 0.15)
        area_izq: pygame.Rect = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        area_der: pygame.Rect = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        self.g.parallax_starfield.dibujar(self.g.pantalla, area_izq)
        self.g.parallax_starfield.dibujar(self.g.pantalla, area_der)

    def actualizar_estrellas(self) -> None:
        for i, (ex, ey, ev) in enumerate(self.g.state.estrellas):
            ey = ey + ev * 0.3
            if ey > c.ALTO:
                ey = 0
                ex = random.randint(0, c.ANCHO)
            self.g.state.estrellas[i] = (ex, ey, ev)

    # ------------------------------------------------------------------ #
    #  Render por estado
    # ------------------------------------------------------------------ #
    def render(self, ta: int) -> None:
        if self.g.state.estado == "MENU":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            self.g.menu_principal.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "MODOS_ESPECIALES":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            self.g.modos_especiales_menu.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "AJUSTES":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            self.g.settings_menu.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "TUTORIAL":
            self.dibujar_tutorial()
        elif self.g.state.estado == "MENU_HABILIDADES":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            self.g.skill_tree.dibujar()
        elif self.g.state.estado == "MENU_DEV":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            self.g.menu_desarrollador.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "GALERIA":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            if self.g.menu_galeria:
                self.g.menu_galeria.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "GALERIA_ENEMIGOS":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            if self.g.galeria_enemigos:
                self.g.galeria_enemigos.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "GALERIA_FACCION":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            if self.g.galeria_faccion:
                self.g.galeria_faccion.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "GALERIA_EVENTOS":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            if self.g.galeria_eventos:
                self.g.galeria_eventos.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "GALERIA_NAVE":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            if self.g.galeria_nave:
                self.g.galeria_nave.dibujar(self.g.pantalla)
            self.dibujar_parallax_lados()
        elif self.g.state.estado == "TIENDA":
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            self.g.tienda.dibujar(self.g.pantalla)
        elif self.g.state.estado == "GAMEOVER":
            self.g.pantalla.fill(c.FONDO_GAMEOVER)
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            y: int = 200
            for linea in u.F_TITULO.wrap("CONEXION PERDIDA", int(c.ANCHO * 0.8)):
                u.F_TITULO.blit_c(self.g.pantalla, linea, c.ANCHO // 2, y, c.NEON_ROSA)
                y += u.F_TITULO.alto(linea) + 6
            y += 40
            u.F_MENU.blit_c(
                self.g.pantalla,
                f"REGISTRO: {self.g.mejoras.puntos} PTS",
                c.ANCHO // 2,
                y,
                c.NEON_AMARILLO,
            )
            y += u.F_MENU.alto("X") + 50
            u.F_MENU.blit_c(
                self.g.pantalla, "[ ESPACIO ] PARA REINICIAR", c.ANCHO // 2, y, c.NEON_CIAN
            )
        elif self.g.state.estado == "SIGUIENTE_NIVEL":
            self.g.pantalla.fill(c.FONDO_SIGUIENTE)
            self.g.parallax_starfield.dibujar(self.g.pantalla)
            y = 210
            for linea in u.F_TITULO.wrap(
                f"SECTOR {self.g.state.nivel} LIMPIO", int(c.ANCHO * 0.8)
            ):
                u.F_TITULO.blit_c(self.g.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
                y += u.F_TITULO.alto(linea) + 6
            y += 40
            u.F_MENU.blit_c(
                self.g.pantalla,
                f"SALTANDO AL SECTOR {self.g.state.nivel + 1}",
                c.ANCHO // 2,
                y,
                c.NEON_BLANCO,
            )
            y += u.F_MENU.alto("X") + 50
            u.F_MENU.blit_c(
                self.g.pantalla, "[ ENTER ] PARA CONTINUAR", c.ANCHO // 2, y, c.NEON_AMARILLO
            )
        elif self.g.state.estado in ("JUEGO", "PAUSA"):
            self._render_juego(ta)

        u.dibujar_transicion(self.g.pantalla, self.g.state)

    # ------------------------------------------------------------------ #
    #  Render de partida
    # ------------------------------------------------------------------ #
    def _render_juego(self, ta: int) -> None:
        offx: int = int(self.g.state.screen_shake_offset_x)
        offy: int = int(self.g.state.screen_shake_offset_y)
        sj: pygame.Surface = self.g.renderer.get_superficie_dibujado(
            self.g.pantalla, offx, offy
        )
        sj.fill(c.FONDO_JUEGO)
        self.g.fondo_animado.dibujar(sj, ta, nivel=self.g.state.nivel)

        hud_izq: pygame.Rect = pygame.Rect(0, 0, int(c.ANCHO * 0.15), c.ALTO)
        hud_der: pygame.Rect = pygame.Rect(int(c.ANCHO * 0.85), 0, int(c.ANCHO * 0.15), c.ALTO)
        self.g.parallax_starfield.dibujar(sj, hud_izq)
        self.g.parallax_starfield.dibujar(sj, hud_der)

        self.g.sistema_clima.dibujar(sj, ta)
        if self.g.state.clima_activo == "niebla":
            self.g.renderer.superficie_niebla.set_alpha(
                int(80 * self.g.state.clima_alpha_actual)
            )
            sj.blit(self.g.renderer.superficie_niebla, (0, 0))

        for bloque in self.g.state.escudos:
            pygame.draw.rect(sj, c.NEON_AZUL, bloque)
        if self.g.state.nodriza_activa:
            pygame.draw.ellipse(
                sj,
                c.NEON_ROSA,
                (
                    self.g.state.nodriza_x,
                    self.g.state.nodriza_y + c.NOD_B // 3,
                    c.NOD_A,
                    c.NOD_B * 2 // 3,
                ),
            )
            pygame.draw.ellipse(
                sj,
                c.NEON_BLANCO,
                (
                    self.g.state.nodriza_x + c.NOD_A // 4,
                    self.g.state.nodriza_y,
                    c.NOD_A // 2,
                    c.NOD_B * 2 // 3,
                ),
            )
            start_x: int = int(self.g.state.nodriza_x + 8)
            end_x: int = int(self.g.state.nodriza_x + c.NOD_A - 8)
            for lx in range(start_x, end_x, 14):
                lc: tuple[int, int, int] = (
                    c.NEON_AMARILLO if (ta // 200 + lx) % 2 == 0 else c.NEON_CIAN
                )
                pygame.draw.circle(
                    sj, lc, (lx, int(self.g.state.nodriza_y + c.NOD_B - 5)), 3
                )

        sistema_powerups: SpritesPowerups = obtener_sistema_powerups()
        for pu in self.g.state.powerups:
            if not sistema_powerups.dibujar_sprite(sj, pu[1], pu[0]):
                pc: tuple[int, int, int] = PowerupSystem.obtener_color(pu[1])
                pygame.draw.rect(sj, pc, pu[0])
                pygame.draw.rect(sj, c.NEON_BLANCO, pu[0], 2)
                label: str = pu[1][:5].upper()
                font_pu: Any = u.F_HUD
                font_pu.blit_c(sj, label, pu[0].centerx, pu[0].centery, c.NEON_BLANCO)

        for p in self.g.state.particulas:
            pc_p: tuple[int, int, int] = p[5] if len(p) > 5 else c.NEON_AMARILLO
            vida_max: int = p[6] if len(p) > 6 and p[6] else 1
            t: float = max(0.0, min(1.0, p[4] / vida_max))
            tam: int = 2 + int(5 * t)
            pygame.draw.rect(sj, pc_p, (int(p[0]), int(p[1]), tam, tam))

        for dn in self.g.state.damage_numbers:
            alpha: int = int(255 * (dn[3] / 1000))
            text_surf: pygame.Surface = u.F_HUD._surf(dn[2], dn[4])
            text_surf.set_alpha(alpha)
            sj.blit(
                text_surf,
                (dn[0] - text_surf.get_width() // 2, dn[1]),
            )

        if self.g.state.estado == "JUEGO" and self.g.tipo_nivel == "esquiva":
            for ast in self.g.asteroides:
                ast.dibujar(sj)

        if self.g.state.jefe["activo"]:
            alien.dibujar_jefe(sj, ta)
        alien.dibujar_enemigos(sj, ta)
        balas.dibujar_balas(sj, ta)
        self.g.nave.dibujar(sj, ta)

        self.g.animaciones_destruccion.actualizar()
        self.g.animaciones_destruccion.dibujar(sj)

        self.g.renderer.volcar_a_pantalla(self.g.pantalla, sj, offx, offy)
        self.g.renderer.dibujar_flash(self.g.pantalla)
        if not (
            self.g.state.estado == "JUEGO"
            and self.g.state.vidas <= 1
            and not self.g.state.invencible
        ):
            self.g.renderer.dibujar_vinieta(self.g.pantalla)
        self.g.renderer.dibujar_vinieta_roja(self.g.pantalla, ta)

        if getattr(self.g.state, "debug_hitboxes", False) and self.g.state.estado == "JUEGO":
            u.dibujar_debug_hitboxes(self.g.pantalla, self.g.nave, self.g.state.enemigos)

        self.g.hud.dibujar(
            self.g.pantalla,
            self.g.nave,
            self.g.habilidades,
            self.g.state.nivel,
            self.g.state.puntos,
        )

        if self.g.state.estado == "JUEGO" and self.g.tipo_nivel == "esquiva":
            minutos: int = int(self.g.state.timer_esquiva) // 60
            segundos: int = int(self.g.state.timer_esquiva) % 60
            texto_timer: str = f"MODO ESQUIVA - {minutos:02d}:{segundos:02d}"
            color_timer: tuple[int, int, int] = c.NEON_BLANCO
            if self.g.state.timer_esquiva < 10:
                if (ta // 500) % 2 == 0:
                    color_timer = (
                        c.NEON_ROJO if hasattr(c, "NEON_ROJO") else c.NEON_AMARILLO
                    )
                else:
                    color_timer = c.NEON_BLANCO
            u.F_TITULO.blit_c(self.g.pantalla, texto_timer, c.ANCHO // 2, 45, color_timer)

        self.g.notificaciones.dibujar(self.g.pantalla)

        if self.g.state.estado == "PAUSA":
            self.g.renderer.dibujar_overlay_pausa(self.g.pantalla)
            y: int = c.ALTO // 2 - 150
            for linea in u.F_TITULO.wrap("SISTEMA EN PAUSA", int(c.ANCHO * 0.8)):
                u.F_TITULO.blit_c(self.g.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
                y += u.F_TITULO.alto(linea) + 6
            y += 20
            paso: int = int(u.F_MENU.alto("X") * 2.4)
            for i, opcion in enumerate(self.g.state.pausa_opciones):
                yy: int = y + i * paso
                if i == self.g.state.pausa_opcion:
                    indicador: str = ">>"
                    label_w: int = u.F_MENU.ancho(opcion)
                    u.F_MENU.blit(
                        self.g.pantalla,
                        indicador,
                        c.ANCHO // 2 - label_w // 2 - 50,
                        yy,
                        c.NEON_VERDE,
                    )
                    u.F_MENU.blit_c(self.g.pantalla, opcion, c.ANCHO // 2, yy, c.NEON_VERDE)
                else:
                    u.F_MENU.blit_c(
                        self.g.pantalla, opcion, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO
                    )
            txt_pie: str = (
                "ARRIBA / ABAJO : MOVER   |   ENTER : SELECCIONAR   |   ESC / P : REANUDAR"
            )
            y_pie: int = c.ALTO - u.F_HUD.alto(txt_pie) - 12
            u.F_HUD.blit_c(
                self.g.pantalla, txt_pie, c.ANCHO // 2, y_pie, c.UI_TEXTO_ATENUADO
            )

    # ------------------------------------------------------------------ #
    #  Tutorial
    # ------------------------------------------------------------------ #
    def dibujar_tutorial(self) -> None:
        self.g.pantalla.fill(c.FONDO_MENU)
        for ex, ey, _ in self.g.state.estrellas:
            pygame.draw.rect(self.g.pantalla, (20, 20, 40), (int(ex), int(ey), 2, 2))
        y: int = 50
        for linea in u.F_TITULO.wrap("TUTORIAL", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(self.g.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
            y += u.F_TITULO.alto(linea) + 6

        col_w: int = int(c.ANCHO * 0.42)
        col_izq: int = c.ANCHO // 2 - col_w // 2
        col_der: int = c.ANCHO // 2 + col_w // 2
        max_texto: int = col_w - 40

        y_izq: int = y + 20
        u.F_MENU.blit_c(self.g.pantalla, "CONTROLES", col_izq, y_izq, c.NEON_CIAN)
        y_izq += u.F_MENU.alto("X") + 16
        controles: list[tuple[str, str]] = [
            ("MOVIMIENTO", "Flechas izquierda/derecha"),
            ("DISPARAR", "Espacio"),
            ("DASH", "Z + flecha izquierda/derecha"),
            ("FUEGO CONCENTRADO", "Mantener arriba y soltar"),
            ("BATALLON", "Tecla B (si desbloqueado)"),
            ("GUARDAR POWERUP", "Tecla G"),
            ("USAR RANURA 1", "Tecla 1"),
            ("USAR RANURA 2", "Tecla 2"),
            ("ULTIMATE", "Tecla U cuando barra llena"),
            ("PAUSA", "P / ESC"),
        ]
        paso: int = int(u.F_MENU.alto("X") * 3.0)
        for titulo, descripcion in controles:
            u.F_MENU.blit_c(self.g.pantalla, titulo, col_izq, y_izq, c.NEON_CIAN)
            dly: int = y_izq + u.F_MENU.alto("X") + 4
            for ln in u.F_HUD.wrap(descripcion, max_texto):
                u.F_HUD.blit_c(self.g.pantalla, ln, col_izq, dly, c.NEON_BLANCO)
                dly += u.F_HUD.alto(ln) + 2
            y_izq = dly + paso - u.F_MENU.alto("X") - 4

        y_der: int = y + 20
        u.F_MENU.blit_c(self.g.pantalla, "POWERUPS", col_der, y_der, c.NEON_AMARILLO)
        y_der += u.F_MENU.alto("X") + 16
        powerups_info: list[tuple[str, str]] = [
            ("HOMING (CIAN)", "Balas que persiguen enemigos"),
            ("MISIL (ROSA)", "Dan-o en area"),
            ("ESCUDO (VERDE)", "Proteccion temporal"),
            ("TRIPLE (AMARILLO)", "Disparo triple por 8s"),
            ("SPEED (NARANJA)", "Velocidad +50% por 6s"),
        ]
        for nombre, descripcion in powerups_info:
            u.F_HUD.blit_c(self.g.pantalla, nombre, col_der, y_der, c.NEON_BLANCO)
            dly = y_der + u.F_HUD.alto(nombre) + 4
            for ln in u.F_HUD.wrap(descripcion, max_texto):
                u.F_HUD.blit_c(self.g.pantalla, ln, col_der, dly, (150, 150, 150))
                dly += u.F_HUD.alto(ln) + 2
            y_der = dly + 10

        y_der2: int = y_der + 10
        u.F_MENU.blit_c(self.g.pantalla, "COMBOS", col_der, y_der2, c.NEON_AMARILLO)
        dly_combos: int = y_der2 + u.F_MENU.alto("X") + 4
        for ln in u.F_HUD.wrap(
            "Elimina enemigos rapidamente para multiplicar tus puntos (+10% por kill)", max_texto
        ):
            u.F_HUD.blit_c(self.g.pantalla, ln, col_der, dly_combos, c.NEON_BLANCO)
            dly_combos += u.F_HUD.alto(ln) + 2
        y_der3: int = dly_combos + 14
        u.F_MENU.blit_c(self.g.pantalla, "ULTIMATES", col_der, y_der3, c.NEON_ROJO)
        dly2: int = y_der3 + u.F_MENU.alto("X") + 4
        for ln in u.F_HUD.wrap("Presiona U cuando este al 100%", max_texto):
            u.F_HUD.blit_c(self.g.pantalla, ln, col_der, dly2, c.NEON_BLANCO)
            dly2 += u.F_HUD.alto(ln) + 2

        u.F_MENU.blit_c(
            self.g.pantalla,
            "[ ESC ] PARA VOLVER AL MENU",
            c.ANCHO // 2,
            c.ALTO - u.F_MENU.alto("X") - 14,
            c.NEON_VERDE,
        )
