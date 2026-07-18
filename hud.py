import pygame
import constantes as c
import utilidades as u
from game_state import state


class HUD:
    def __init__(self):
        self.ancho_panel = int(c.ANCHO * c.MARGEN_X)

    def dibujar(self, pantalla, jugador, habilidades, nivel, puntos):
        self._dibujar_panel_izquierdo(pantalla, jugador, habilidades)
        self._dibujar_panel_derecho(pantalla, nivel, puntos, habilidades)

    def _blit(self, pantalla, texto, x, y, color, font=None):
        (font or u.F_HUD).blit_c(pantalla, texto, x, y, color)

    def _blit_l(self, pantalla, texto, x, y, color, font=None):
        (font or u.F_HUD).blit(pantalla, texto, x, y, color)

    def _icono(self, pantalla, x, y, color, radio=4):
        pygame.draw.circle(pantalla, color, (x, y), radio)

    def _separador(self, pantalla, base_x, y, ancho, color=(40, 45, 55)):
        pygame.draw.line(pantalla, color, (base_x + 10, y), (base_x + ancho - 10, y), 1)

    def _dibujar_panel_izquierdo(self, pantalla, jugador, habilidades):
        base_x = 0
        rect = pygame.Rect(base_x, 0, self.ancho_panel, c.ALTO)
        u.draw_panel(pantalla, rect, alpha=255, border_color=c.NEON_VERDE)

        margen = 12
        fh = u.F_UI.alto("X")
        paso_val = fh + 8
        y = 16
        self._icono(pantalla, margen + 6, y + 6, c.NEON_VERDE)
        self._blit_l(pantalla, "VIDAS", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        self._blit_l(pantalla, f"{jugador.vidas}/{jugador.vidas_max}", margen + 18, y + fh, c.NEON_BLANCO, u.F_MENU)
        y += fh * 2 + 22
        self._separador(pantalla, base_x, y, self.ancho_panel)

        y += 10
        self._icono(pantalla, margen + 6, y + 6, c.NEON_CIAN)
        self._blit_l(pantalla, "POWERUPS", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 8
        activos = []
        if state.timer_homing_fin > pygame.time.get_ticks():
            activos.append(("HOMING", c.NEON_CIAN))
        if state.municion_misil > 0:
            activos.append((f"MISIL {state.municion_misil}", c.NEON_ROSA))
        if state.municion_auto_cannon > 0:
            activos.append((f"AUTO {state.municion_auto_cannon}", c.NEON_BLANCO))
        if state.escudo_activo:
            t = max(0, state.escudo_timer_fin - pygame.time.get_ticks()) / 1000.0
            activos.append((f"ESC {t:.0f}s", c.NEON_VERDE))
        if state.triple_shot_activo:
            t = max(0, state.triple_shot_timer_fin - pygame.time.get_ticks()) / 1000.0
            activos.append((f"TRI {t:.0f}s", c.NEON_AMARILLO))
        if state.speed_boost_activo:
            t = max(0, state.speed_boost_timer_fin - pygame.time.get_ticks()) / 1000.0
            activos.append((f"SPD {t:.0f}s", c.NEON_NARANJA))

        for nombre, color in activos:
            self._blit_l(pantalla, nombre, margen + 18, y, color, u.F_UI)
            y += paso_val

        y += 4
        self._separador(pantalla, base_x, y, self.ancho_panel)

        y += 10
        self._icono(pantalla, margen + 6, y + 6, c.NEON_AMARILLO)
        self._blit_l(pantalla, "ARMA", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 8
        nombre_arma = state.arma_actual.upper().replace("_", " ")[:12]
        self._blit_l(pantalla, nombre_arma, margen + 18, y, c.NEON_BLANCO, u.F_MENU)
        y += fh + 18
        self._separador(pantalla, base_x, y, self.ancho_panel)

        y += 10
        self._icono(pantalla, margen + 6, y + 6, c.NEON_ROJO)
        self._blit_l(pantalla, "DASH", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 4
        if habilidades.dash:
            color = c.NEON_VERDE if habilidades.dash_timer <= 0 else c.NEON_ROJO
            texto = "LISTO" if habilidades.dash_timer <= 0 else f"{habilidades.dash_timer / 1000.0:.1f}s"
            self._blit_l(pantalla, texto, margen + 18, y, color, u.F_UI)
        else:
            self._blit_l(pantalla, "BLOQ", margen + 18, y, c.UI_TEXTO_ATENUADO, u.F_UI)
        y += paso_val

        self._icono(pantalla, margen + 6, y + 6, c.NEON_AMARILLO)
        self._blit_l(pantalla, "FOGO", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 4
        if habilidades.fuego_concentrado:
            if habilidades.fuego_concentrado_cooldown > 0:
                color = c.NEON_ROJO
                texto = f"CD {habilidades.fuego_concentrado_cooldown / 1000.0:.1f}s"
            elif state.cargando_fuego_concentrado or habilidades.fuego_concentrado_carga > 0:
                color = c.NEON_AMARILLO
                carga_seg = min(habilidades.fuego_concentrado_carga, habilidades.max_carga) / 1000.0
                texto = f"CG {carga_seg:.1f}s"
            else:
                color = c.NEON_VERDE
                texto = "ARRIBA"
            self._blit_l(pantalla, texto, margen + 18, y, color, u.F_UI)
        else:
            self._blit_l(pantalla, "BLOQ", margen + 18, y, c.UI_TEXTO_ATENUADO, u.F_UI)
        y += paso_val

        self._icono(pantalla, margen + 6, y + 6, c.NEON_CIAN)
        self._blit_l(pantalla, "BATA", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 4
        if habilidades.batallon:
            if habilidades.batallon_cooldown > 0:
                color = c.NEON_ROJO
                texto = f"{habilidades.batallon_cooldown / 1000.0:.1f}s"
            else:
                color = c.NEON_CIAN
                texto = "LISTO"
            self._blit_l(pantalla, texto, margen + 18, y, color, u.F_UI)
        else:
            self._blit_l(pantalla, "BLOQ", margen + 18, y, c.UI_TEXTO_ATENUADO, u.F_UI)
        y += paso_val + 4
        self._separador(pantalla, base_x, y, self.ancho_panel)

        y += 10
        self._blit_l(pantalla, "RANURAS [G]", margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 12
        self._dibujar_ranuras(pantalla, rect.centerx, y)

    def _dibujar_ranuras(self, pantalla, x_centro, y):
        colores = {
            "homing": c.NEON_CIAN,
            "misil": c.NEON_ROSA,
            "escudo": c.NEON_VERDE,
            "triple_shot": c.NEON_AMARILLO,
            "speed_boost": c.NEON_NARANJA,
        }
        for i, powerup_tipo in enumerate(state.ranuras_powerups):
            ranura_x = x_centro - 36 + i * 42
            ranura_y = y
            color = colores.get(powerup_tipo, c.NEON_BLANCO)
            pygame.draw.rect(pantalla, color, (ranura_x, ranura_y, 30, 30))
            pygame.draw.rect(pantalla, c.UI_PANEL_BORDE, (ranura_x, ranura_y, 30, 30), 1)
            self._blit(pantalla, str(i + 1), ranura_x + 15, ranura_y + 34, c.UI_TEXTO_SECUNDARIO, u.F_HUD)

        for i in range(len(state.ranuras_powerups), c.max_ranuras):
            ranura_x = x_centro - 36 + i * 42
            ranura_y = y
            pygame.draw.rect(pantalla, (30, 30, 38), (ranura_x, ranura_y, 30, 30))
            pygame.draw.rect(pantalla, (60, 65, 75), (ranura_x, ranura_y, 30, 30), 1)
            self._blit(pantalla, str(i + 1), ranura_x + 15, ranura_y + 34, c.UI_TEXTO_ATENUADO, u.F_HUD)

    def _dibujar_panel_derecho(self, pantalla, nivel, puntos, habilidades):
        base_x = c.ANCHO - self.ancho_panel
        rect = pygame.Rect(base_x, 0, self.ancho_panel, c.ALTO)
        u.draw_panel(pantalla, rect, alpha=255, border_color=c.NEON_VERDE)

        margen = 12
        fh = u.F_UI.alto("X")
        paso_val = fh + 8
        y = 16
        self._icono(pantalla, base_x + margen + 6, y + 6, c.NEON_VERDE)
        self._blit_l(pantalla, "NIVEL", base_x + margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        self._blit_l(pantalla, str(nivel), base_x + margen + 18, y + fh, c.NEON_BLANCO, u.F_MENU)
        y += fh * 2 + 18
        self._separador(pantalla, base_x, y, self.ancho_panel)

        y += 10
        self._icono(pantalla, base_x + margen + 6, y + 6, c.NEON_AMARILLO)
        self._blit_l(pantalla, "PUNTOS", base_x + margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        puntos_str = f"{puntos}"
        if u.F_UI.ancho(puntos_str) > self.ancho_panel - (margen + 18) * 2:
            puntos_str = puntos_str[-10:]
        self._blit_l(pantalla, puntos_str, base_x + margen + 18, y + fh, c.NEON_BLANCO, u.F_MENU)
        y += fh * 2 + 18
        self._separador(pantalla, base_x, y, self.ancho_panel)

        if state.combo_count > 1:
            multiplicador = 1 + (state.combo_count - 1) * 0.1
            color_combo = c.NEON_AMARILLO if state.combo_count >= 5 else c.NEON_CIAN
            y += 10
            self._icono(pantalla, base_x + margen + 6, y + 6, color_combo)
            self._blit_l(pantalla, "COMBO", base_x + margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
            self._blit_l(pantalla, f"x{state.combo_count}", base_x + margen + 18, y + fh, c.NEON_BLANCO, u.F_MENU)
            y += fh * 2 + 12
            self._separador(pantalla, base_x, y, self.ancho_panel)

        y += 10
        self._icono(pantalla, base_x + margen + 6, y + 6, c.NEON_AMARILLO)
        self._blit_l(pantalla, "ULTIMATE", base_x + margen + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
        y += fh + 6
        self._dibujar_barra_ultimate(pantalla, rect, y, habilidades)
        y += 44

        if y + 80 < c.ALTO:
            self._separador(pantalla, base_x, y, self.ancho_panel)
            y += 10
            self._dibujar_info_modo(pantalla, base_x + margen, y)

        if y + 80 < c.ALTO:
            ayudas = [
                "ESPACIO DISPARA",
                "1/2 RANURA",
                "G GUARDAR",
                "B BATALLON",
                "U ULTIMATE",
            ]
            for linea in ayudas:
                self._blit_l(pantalla, linea, base_x + margen, y, c.UI_TEXTO_ATENUADO, u.F_UI)
                y += fh + 6

    def _dibujar_info_modo(self, pantalla, x, y):
        import game_state as gs
        fh = u.F_UI.alto("X")
        if gs.state.modo_actual == gs.GameMode.BOSS_RUSH:
            self._icono(pantalla, x + 6, y + 6, c.NEON_ROJO)
            self._blit_l(pantalla, "BOSS RUSH", x + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
            self._blit_l(pantalla, f"JEFES {gs.state.boss_rush_contador}/10", x + 18, y + fh, c.NEON_BLANCO, u.F_MENU)
        elif gs.state.modo_actual == gs.GameMode.TIME_ATTACK:
            self._icono(pantalla, x + 6, y + 6, c.NEON_AMARILLO)
            self._blit_l(pantalla, "TIME ATTACK", x + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
            minutos = int(gs.state.time_attack_tiempo_restante) // 60
            segundos = int(gs.state.time_attack_tiempo_restante) % 60
            color = c.NEON_ROJO if gs.state.time_attack_tiempo_restante < 30 else c.NEON_BLANCO
            self._blit_l(pantalla, f"{minutos:02d}:{segundos:02d}", x + 18, y + fh, color, u.F_MENU)
        elif gs.state.modo_actual == gs.GameMode.CHALLENGE:
            self._icono(pantalla, x + 6, y + 6, c.NEON_PURPURA)
            self._blit_l(pantalla, "CHALLENGE", x + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
            objetivo = (gs.state.challenge_objetivo or "---")[:12]
            self._blit_l(pantalla, objetivo.upper(), x + 18, y + fh, c.NEON_BLANCO, u.F_MENU)
            estado = "OK" if gs.state.challenge_cumplido else "PENDIENTE"
            color = c.NEON_VERDE if gs.state.challenge_cumplido else c.NEON_AMARILLO
            self._blit_l(pantalla, estado, x + 18, y + fh * 2 + 4, color, u.F_UI)
        elif gs.state.modo_actual == gs.GameMode.ESQUIVA:
            self._icono(pantalla, x + 6, y + 6, c.NEON_CIAN)
            self._blit_l(pantalla, "ESQUIVA", x + 18, y, c.UI_TEXTO_SECUNDARIO, u.F_UI)
            minutos = int(gs.state.timer_esquiva) // 60
            segundos = int(gs.state.timer_esquiva) % 60
            self._blit_l(pantalla, f"{minutos:02d}:{segundos:02d}", x + 18, y + fh, c.NEON_BLANCO, u.F_MENU)

    def _dibujar_barra_ultimate(self, pantalla, rect, y, habilidades):
        barra_ultimate_x = rect.x + 14
        barra_ultimate_y = y
        barra_ultimate_ancho = rect.width - 28
        barra_ultimate_alto = 16

        fondo = pygame.Rect(barra_ultimate_x, barra_ultimate_y, barra_ultimate_ancho, barra_ultimate_alto)
        pygame.draw.rect(pantalla, (26, 26, 34), fondo)
        pygame.draw.rect(pantalla, c.UI_PANEL_BORDE, fondo, 1)

        if habilidades.ultimate_barra > 0:
            lleno = int(barra_ultimate_ancho * max(0.0, min(1.0, habilidades.ultimate_barra / 100.0)))
            color_ultimate = c.NEON_VERDE if habilidades.ultimate_barra >= 100 else c.NEON_AMARILLO
            if lleno > 0:
                relleno = pygame.Rect(barra_ultimate_x + 1, barra_ultimate_y + 1, lleno, barra_ultimate_alto - 2)
                pygame.draw.rect(pantalla, color_ultimate, relleno)
                brillo = pygame.Surface((lleno, 2), pygame.SRCALPHA)
                brillo.fill((*c.NEON_BLANCO, 70))
                pantalla.blit(brillo, (barra_ultimate_x + 1, barra_ultimate_y + 1))

        y += 24
        if habilidades.ultimate_cooldown > 0:
            self._blit(pantalla, f"CD: {habilidades.ultimate_cooldown / 1000.0:.1f}s", rect.centerx, y, c.NEON_ROJO, u.F_HUD)
        elif habilidades.ultimate_barra >= 100:
            self._blit(pantalla, "LISTO: U", rect.centerx, y, c.NEON_VERDE, u.F_HUD)
        else:
            self._blit(pantalla, "CARGA: U", rect.centerx, y, c.NEON_AMARILLO, u.F_HUD)
