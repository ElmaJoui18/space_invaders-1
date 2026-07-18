import pygame
import sys
import math
import random
import time
import os
import constantes as c
import utilidades as u
import jugador
import alien
import balas
from mejoras import SistemaMejoras
from habilidades import SistemaHabilidades
from skill_tree import SkillTree
from menu import MenuPrincipal, MenuDesarrollador, SpecialModesMenu, SettingsMenu
from galeria import MenuGaleria, GaleriaEnemigos, GaleriaFaccion, GaleriaEventos, GaleriaNave
from hud import HUD
from asteroide import Asteroide
import audio
import guardado
from logros import SistemaLogros
from high_scores import SistemaHighScores
from game_state import state, GameMode
from tienda import TiendaMejoras
from sprites_powerups import obtener_sistema_powerups
from fondo_animado import obtener_fondo
from animacion_destruccion import obtener_animaciones
from sistema_notificaciones import obtener_notificaciones
from core.renderer import Renderer
from systems.powerup_system import PowerupSystem
from systems.climate_system import ClimateSystem
from media_capture import MediaCapture


class Game:
    """Clase principal que encapsula el bucle de juego, estado y sistemas."""

    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.DOUBLEBUF)
        pygame.display.set_caption("Space Invaders: Neo Version v3.0.0D")
        self.reloj = pygame.time.Clock()
        c.ANCHO, c.ALTO = self.pantalla.get_size()

        self.renderer = Renderer(c.ANCHO, c.ALTO)
        u.set_render_scale_change_callback(self.renderer.recrear_superficies)
        self.sistema_powerups = PowerupSystem()
        self.sistema_clima = ClimateSystem()

        state._vinieta_alpha_prev = -1
        state.nave_x = u.calcular_x_nave_centro()
        state.nave_y = c.ALTO - 80
        state.jefe["ancho"] = max(240, int(c.ANCHO * (1 - 2 * c.MARGEN_X)) - 40)
        state.estrellas = [(random.randint(0, c.ANCHO), random.uniform(0, c.ALTO), random.uniform(0.3, 1.8)) for _ in range(180)]

        alien.inicializar_enemigos(1)

        self.mejoras = SistemaMejoras()
        self.habilidades = SistemaHabilidades()
        progreso = guardado.cargar(self.mejoras, self.habilidades)
        self.veces_esquiva = progreso.get("veces_esquiva", 0)
        state.nivel_maximo = progreso.get("nivel_maximo", 1)
        state.time_attack_mejor = progreso.get("time_attack_mejor", 0)
        self.nave = jugador.Nave(self.mejoras, self.habilidades)
        self.skill_tree = SkillTree(self.mejoras, self.habilidades, self.pantalla)
        self.menu_principal = MenuPrincipal()
        self.modos_especiales_menu = SpecialModesMenu(state.nivel_maximo)
        self.menu_desarrollador = MenuDesarrollador()
        self.hud = HUD()
        self.settings = guardado.cargar_settings()
        from utilidades import apply_settings
        apply_settings(self.settings)
        self.settings_menu = SettingsMenu(self.settings)
        audio.audio.set_music_volume(self.settings.get("music_volume", audio.audio.musica_volumen))
        audio.audio.set_sfx_volume(self.settings.get("sfx_volume", audio.audio.sfx_volumen))
        self.sistema_logros = SistemaLogros()
        self.sistema_high_scores = SistemaHighScores()

        self.fondo_animado = obtener_fondo()
        self.animaciones_destruccion = obtener_animaciones()
        self.notificaciones = obtener_notificaciones()
        self.tienda = TiendaMejoras()

        self.menu_galeria = None
        self.galeria_enemigos = None
        self.galeria_faccion = None
        self.galeria_eventos = None
        self.galeria_nave = None
        self.media_capture = MediaCapture()

        self.tipo_nivel = "normal"
        self.asteroides = []
        self.ultimo_rozar = 0
        self.timer_ant = 11
        self.prev_estado = None
        self.mini_jefe_activo = False
        self.mini_jefe_derrotado = False
        self.errores_consecutivos = 0

        audio.audio.set_intensidad(1.0)
        audio.audio.play_music('menu', -1)

    def velocidad_esquiva(self):
        return min(240.0, 120.0 + self.veces_esquiva * 8.0)

    def get_track_para_nivel(self, nivel):
        if nivel % 10 == 0:
            return 'jefe10'
        bloque = (nivel - 1) // 10
        track_num = (bloque % 10) + 1
        return f'psychronic{track_num}'

    def dibujar_tutorial(self):
        self.pantalla.fill(c.FONDO_MENU)
        for ex, ey, _ in state.estrellas:
            pygame.draw.rect(self.pantalla, (20, 20, 40), (int(ex), int(ey), 2, 2))
        y = 50
        for linea in u.F_TITULO.wrap("TUTORIAL", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(self.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
            y += u.F_TITULO.alto(linea) + 6

        col_w = int(c.ANCHO * 0.42)
        col_izq = c.ANCHO // 2 - col_w // 2
        col_der = c.ANCHO // 2 + col_w // 2
        max_texto = col_w - 40

        y_izq = y + 20
        u.F_MENU.blit_c(self.pantalla, "CONTROLES", col_izq, y_izq, c.NEON_CIAN)
        y_izq += u.F_MENU.alto("X") + 16
        controles = [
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
        paso = int(u.F_MENU.alto("X") * 3.0)
        for titulo, descripcion in controles:
            u.F_MENU.blit_c(self.pantalla, titulo, col_izq, y_izq, c.NEON_CIAN)
            dly = y_izq + u.F_MENU.alto("X") + 4
            for ln in u.F_HUD.wrap(descripcion, max_texto):
                u.F_HUD.blit_c(self.pantalla, ln, col_izq, dly, c.NEON_BLANCO)
                dly += u.F_HUD.alto(ln) + 2
            y_izq = dly + paso - u.F_MENU.alto("X") - 4

        y_der = y + 20
        u.F_MENU.blit_c(self.pantalla, "POWERUPS", col_der, y_der, c.NEON_AMARILLO)
        y_der += u.F_MENU.alto("X") + 16
        powerups_info = [
            ("HOMING (CIAN)", "Balas que persiguen enemigos"),
            ("MISIL (ROSA)", "Dan-o en area"),
            ("ESCUDO (VERDE)", "Proteccion temporal"),
            ("TRIPLE (AMARILLO)", "Disparo triple por 8s"),
            ("SPEED (NARANJA)", "Velocidad +50% por 6s"),
        ]
        for nombre, descripcion in powerups_info:
            u.F_HUD.blit_c(self.pantalla, nombre, col_der, y_der, c.NEON_BLANCO)
            dly = y_der + u.F_HUD.alto(nombre) + 4
            for ln in u.F_HUD.wrap(descripcion, max_texto):
                u.F_HUD.blit_c(self.pantalla, ln, col_der, dly, (150, 150, 150))
                dly += u.F_HUD.alto(ln) + 2
            y_der = dly + 10

        y_der2 = y_der + 10
        u.F_MENU.blit_c(self.pantalla, "COMBOS", col_der, y_der2, c.NEON_AMARILLO)
        dly = y_der2 + u.F_MENU.alto("X") + 4
        for ln in u.F_HUD.wrap("Elimina enemigos rapidamente para multiplicar tus puntos (+10% por kill)", max_texto):
            u.F_HUD.blit_c(self.pantalla, ln, col_der, dly, c.NEON_BLANCO)
            dly += u.F_HUD.alto(ln) + 2
        y_der3 = dly + 14
        u.F_MENU.blit_c(self.pantalla, "ULTIMATES", col_der, y_der3, c.NEON_ROJO)
        dly2 = y_der3 + u.F_MENU.alto("X") + 4
        for ln in u.F_HUD.wrap("Presiona U cuando este al 100%", max_texto):
            u.F_HUD.blit_c(self.pantalla, ln, col_der, dly2, c.NEON_BLANCO)
            dly2 += u.F_HUD.alto(ln) + 2

        u.F_MENU.blit_c(self.pantalla, "[ ESC ] PARA VOLVER AL MENU", c.ANCHO // 2, c.ALTO - u.F_MENU.alto("X") - 14, c.NEON_VERDE)

    def iniciar_nivel(self, modo=None):
        state.balas.clear(); state.powerups.clear(); state.balas_enemigas.clear(); state.particulas.clear(); state.damage_numbers.clear()
        state.nodriza_activa = False
        state.jefe["activo"] = False
        state.jefe_derrotado_nivel = False
        state.enemigos.clear()
        state.escudos.clear()
        state.zapper_cd_fin = 0
        state.rockets_cd_fin = 0
        self.mini_jefe_activo = False
        self.mini_jefe_derrotado = False
        ta = pygame.time.get_ticks()
        if modo is not None:
            self.tipo_nivel = modo
        state.modo_actual = getattr(GameMode, self.tipo_nivel.upper(), GameMode.NORMAL)
        state.modo_especial = state.modo_actual != GameMode.NORMAL
        if state.modo_actual == GameMode.ESQUIVA:
            duracion = min(30 + self.veces_esquiva * 10, 150)
            state.timer_esquiva = float(duracion)
            velocidad = self.velocidad_esquiva()
            self.asteroides = [Asteroide.crear_desde_borde(max(70.0, velocidad - 60.0), velocidad) for _ in range(7)]
            track = 'esquiva_1' if state.nivel % 2 == 0 else 'esquiva_2'
            if track != audio.musica_actual:
                audio.audio.queue_music(track, -1, 1500)
        else:
            if state.modo_actual == GameMode.TIME_ATTACK:
                state.time_attack_tiempo_restante = state.time_attack_duracion
            elif state.modo_actual == GameMode.CHALLENGE:
                state.challenge_inicio_dano = state.vidas
                state.challenge_inicio_tiempo = ta
                state.challenge_kills = 0
                state.challenge_cumplido = False
            elif state.modo_actual == GameMode.BOSS_RUSH:
                state.nivel = 10
                state.boss_rush_contador = 0
            self.sistema_clima.actualizar(ta, 1 / 60, None)
            alien.generar_escudos()
            alien.inicializar_enemigos(state.nivel)
            if state.modo_actual == GameMode.BOSS_RUSH and state.nivel % 10 == 0:
                state.enemigos.clear()
                alien.iniciar_jefe(ta)
            if not state.modo_especial and state.nivel % 10 != 0:
                alien.generar_eventos_nivel(state.nivel)
            state.nivel_inicio_timer = ta
            state.primera_muerte_nivel = False
            state.enemigos_iniciales_nivel = len(state.enemigos)
            state.timer_esquiva = 0.0
            self.asteroides = []
            self.nave.x = float(u.calcular_x_nave_centro())
            self.nave.y = c.ALTO - 80
            state.nave_x = int(self.nave.x)
            state.nave_y = int(self.nave.y)
            track = self.get_track_para_nivel(state.nivel)
            if track != audio.musica_actual:
                audio.audio.queue_music(track, -1, 1500)

    def _manejar_eventos_menu(self, ev):
        if state.estado == "MENU_HABILIDADES":
            if self.skill_tree.handle_input(ev):
                state.estado = "MENU"
            return True
        if state.estado == "AJUSTES":
            res = self.settings_menu.manejar_evento(ev)
            if res == "BACK":
                new_set = self.settings_menu.get_settings()
                guardado.guardar_settings(new_set)
                from utilidades import apply_settings
                apply_settings(new_set)
                audio.audio.set_music_volume(new_set.get("music_volume", audio.audio.musica_volumen))
                audio.audio.set_sfx_volume(new_set.get("sfx_volume", audio.audio.sfx_volumen))
                self.settings = new_set
                state.estado = "MENU"
            return True
        if state.estado == "MODOS_ESPECIALES":
            self.modos_especiales_menu.nivel_maximo = state.nivel_maximo
            res = self.modos_especiales_menu.manejar_evento(ev)
            if res == "BACK":
                state.estado = "MENU"
            elif res in ["ENDLESS", "ESQUIVA", "BOSS_RUSH", "TIME_ATTACK", "CHALLENGE"]:
                u.reset_juego()
                self.nave = jugador.Nave(self.mejoras, self.habilidades)
                state.nivel = 1
                state.puntos = 0
                if res == "BOSS_RUSH":
                    state.nivel = 10
                    state.boss_rush_contador = 0
                elif res == "TIME_ATTACK":
                    state.time_attack_inicio = pygame.time.get_ticks()
                elif res == "CHALLENGE":
                    state.challenge_objetivo = random.choice(["no_damage", "speed_kills", "only_homming"])
                elif res == "ESQUIVA":
                    state.time_attack_inicio = pygame.time.get_ticks()
                self.iniciar_nivel(modo=res.lower())
                state.estado = "JUEGO"
            return True
        if state.estado == "MENU_DEV":
            self.menu_desarrollador.actualizar()
            res = self.menu_desarrollador.manejar_evento(ev)
            if res == "BACK":
                state.estado = "MENU"
            elif res == "GALERIA":
                self.menu_galeria = MenuGaleria()
                state.estado = "GALERIA"
            elif isinstance(res, str) and res.startswith("JUGAR_DEV:"):
                partes = res.split(":")
                nivel = int(partes[1])
                modo = partes[2] if len(partes) > 2 else "normal"
                u.reset_juego()
                self.nave = jugador.Nave(self.mejoras, self.habilidades)
                state.nivel = nivel
                state.puntos = 0
                if getattr(self.menu_desarrollador, "inmortalidad_activada", False):
                    state.invencible = True
                    state.vidas = 999
                if getattr(self.menu_desarrollador, "habilidades_max", False):
                    state.habilidades_desbloqueadas = True
                puntos_extra = getattr(self.menu_desarrollador, "puntos_extra", 0)
                if puntos_extra:
                    state.puntos += puntos_extra
                self.iniciar_nivel(modo)
                state.estado = "JUEGO"
            return True
        if state.estado == "GALERIA":
            if self.menu_galeria is None:
                self.menu_galeria = MenuGaleria()
            res = self.menu_galeria.manejar_evento(ev)
            if res == "BACK":
                state.estado = "MENU_DEV"
                self.menu_galeria = None
            elif res == "GALERIA_ENEMIGOS":
                self.galeria_enemigos = GaleriaEnemigos()
                state.estado = "GALERIA_ENEMIGOS"
            elif res == "GALERIA_EVENTOS":
                self.galeria_eventos = GaleriaEventos()
                state.estado = "GALERIA_EVENTOS"
            elif res == "GALERIA_NAVE":
                self.galeria_nave = GaleriaNave()
                state.estado = "GALERIA_NAVE"
            return True
        if state.estado == "GALERIA_ENEMIGOS":
            if self.galeria_enemigos is None:
                self.galeria_enemigos = GaleriaEnemigos()
            res = self.galeria_enemigos.manejar_evento(ev)
            if res == "BACK":
                state.estado = "GALERIA"
                self.galeria_enemigos = None
            elif isinstance(res, str) and res.startswith("FACCION:"):
                faccion = res.split(":", 1)[1]
                self.galeria_faccion = GaleriaFaccion(faccion)
                state.estado = "GALERIA_FACCION"
            return True
        if state.estado == "GALERIA_FACCION":
            if self.galeria_faccion is None:
                self.galeria_faccion = GaleriaFaccion("KLAED")
            res = self.galeria_faccion.manejar_evento(ev)
            if res == "BACK":
                state.estado = "GALERIA_ENEMIGOS"
                self.galeria_faccion = None
            return True
        if state.estado == "GALERIA_EVENTOS":
            if self.galeria_eventos is None:
                self.galeria_eventos = GaleriaEventos()
            res = self.galeria_eventos.manejar_evento(ev)
            if res == "BACK":
                state.estado = "GALERIA"
                self.galeria_eventos = None
            return True
        if state.estado == "GALERIA_NAVE":
            if self.galeria_nave is None:
                self.galeria_nave = GaleriaNave()
            res = self.galeria_nave.manejar_evento(ev)
            if res == "BACK":
                state.estado = "GALERIA"
                self.galeria_nave = None
            return True
        if state.estado == "TIENDA":
            res = self.tienda.manejar_evento(ev)
            if res == "siguiente":
                self.tienda.aplicar_mejoras()
                state.nivel += 1
                if state.nivel > state.nivel_maximo:
                    state.nivel_maximo = state.nivel
                self.iniciar_nivel()
                state.estado = "JUEGO"
            return True
        return False

    def _manejar_cambio_estado(self):
        if state.estado == "MENU" and self.prev_estado != "MENU":
            audio.audio.set_intensidad(1.0)
            audio.audio.play_music('menu', -1)
            state.fade_color = c.FONDO_MENU
            state.modo_actual = GameMode.NORMAL
        elif state.estado == "JUEGO" and self.prev_estado != "JUEGO":
            state.fade_color = c.FONDO_JUEGO
        elif state.estado == "PAUSA" and self.prev_estado != "PAUSA":
            state.fade_color = (0, 0, 0)
        elif state.estado == "GAMEOVER":
            state.fade_color = c.FONDO_GAMEOVER
        elif state.estado == "SIGUIENTE_NIVEL":
            state.fade_color = c.FONDO_SIGUIENTE
        self.prev_estado = state.estado

    def _manejar_keydown(self, ev):
        ta = pygame.time.get_ticks()
        if state.estado == "MENU":
            accion = self.menu_principal.manejar_evento(ev)
            if accion == "JUGAR":
                self.tipo_nivel = "normal"
                u.reset_juego()
                self.nave = jugador.Nave(self.mejoras, self.habilidades)
                self.iniciar_nivel()
                state.estado = "JUEGO"
            elif accion == "MODOS_ESPECIALES":
                state.estado = "MODOS_ESPECIALES"
            elif accion == "TUTORIAL":
                state.estado = "TUTORIAL"
            elif accion == "MENU_HABILIDADES":
                state.estado = "MENU_HABILIDADES"
            elif accion == "AJUSTES":
                state.estado = "AJUSTES"
            elif accion == "MENU_DEV":
                self.menu_desarrollador.resetear()
                state.estado = "MENU_DEV"
            elif accion == "SALIR":
                guardado.guardar(self.mejoras, self.habilidades)
                pygame.quit(); sys.exit()
        elif state.estado == "TUTORIAL":
            if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                state.estado = "MENU"
        elif state.estado == "GAMEOVER":
            if ev.key == pygame.K_SPACE:
                u.reset_juego()
                alien.generar_escudos()
                alien.inicializar_enemigos(state.nivel)
                state.estado = "MENU"
        elif state.estado == "SIGUIENTE_NIVEL":
            if ev.key == pygame.K_RETURN:
                if self.tipo_nivel in ["normal", "esquiva"] and state.nivel < 100:
                    self.tienda.abrir()
                    state.estado = "TIENDA"
                else:
                    state.nivel += 1
                    if state.nivel > state.nivel_maximo:
                        state.nivel_maximo = state.nivel
                    self.iniciar_nivel()
                    state.estado = "JUEGO"
        elif state.estado == "GALERIA":
            if self.menu_galeria:
                self.menu_galeria.manejar_evento(ev)
        elif state.estado == "GALERIA_ENEMIGOS":
            if self.galeria_enemigos:
                self.galeria_enemigos.manejar_evento(ev)
        elif state.estado == "GALERIA_FACCION":
            if self.galeria_faccion:
                self.galeria_faccion.manejar_evento(ev)
        elif state.estado == "GALERIA_EVENTOS":
            if self.galeria_eventos:
                self.galeria_eventos.manejar_evento(ev)
        elif state.estado == "GALERIA_NAVE":
            if self.galeria_nave:
                self.galeria_nave.manejar_evento(ev)
        elif state.estado == "JUEGO":
            if ev.key in (pygame.K_p, pygame.K_ESCAPE):
                state.estado = "PAUSA"
            elif ev.key == pygame.K_1:
                if len(state.ranuras_powerups) > 0:
                    powerup_tipo = state.ranuras_powerups.pop(0)
                    state.powerups.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 16, state.nave_y + 10, 32, 32), powerup_tipo])
            elif ev.key == pygame.K_2:
                if len(state.ranuras_powerups) > 1:
                    powerup_tipo = state.ranuras_powerups.pop(1)
                    state.powerups.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 16, state.nave_y + 10, 32, 32), powerup_tipo])
            elif ev.key == pygame.K_g:
                if len(state.powerups) > 0 and len(state.ranuras_powerups) < c.max_ranuras:
                    pu_rect, pu_tipo = state.powerups[0]
                    state.ranuras_powerups.append(pu_tipo)
                    state.powerups.pop(0)
            elif ev.key == pygame.K_3 and self.habilidades.arma_auto_cannon:
                state.arma_actual = "auto_cannon"
            elif ev.key == pygame.K_4 and self.habilidades.arma_rockets:
                if state.rockets_cd_fin == 0 or state.nivel >= state.rockets_cd_fin:
                    state.arma_actual = "rockets"
                    state.rockets_uso_fin = ta + c.ARMA_ESPECIAL_USO_MS
            elif ev.key == pygame.K_5 and self.habilidades.arma_zapper:
                if state.zapper_cd_fin == 0 or state.nivel >= state.zapper_cd_fin:
                    state.arma_actual = "zapper"
                    state.zapper_uso_fin = ta + c.ARMA_ESPECIAL_USO_MS
            elif ev.key == pygame.K_6 and self.habilidades.arma_big_space_gun:
                state.arma_actual = "big_space_gun"
            elif ev.key == pygame.K_0:
                state.arma_actual = "normal"
            elif ev.key == pygame.K_b and self.habilidades.batallon:
                if self.habilidades.usar_batallon(state.puntos):
                    state.puntos -= self.habilidades.costo_activacion
                    for dx in (-24, -16, -8, 0, 8, 16, 24):
                        state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 4 + dx, state.nave_y, 12, 28), dx, -c.BALA_V, "normal"])
                    audio.audio.play('shoot')
            elif ev.key == pygame.K_UP and self.habilidades.fuego_concentrado and self.habilidades.fuego_concentrado_cooldown <= 0:
                state.cargando_fuego_concentrado = True
            elif ev.key == pygame.K_u and self.habilidades.ultimate_barra >= 100.0 and self.habilidades.ultimate_cooldown <= 0:
                ultimates_disponibles = []
                if self.habilidades.barrido_cosmico: ultimates_disponibles.append("barrido_cosmico")
                if self.habilidades.escudo_absoluto: ultimates_disponibles.append("escudo_absoluto")
                if self.habilidades.tormenta_misiles: ultimates_disponibles.append("tormenta_misiles")
                if ultimates_disponibles:
                    self.habilidades.usar_ultimate(ultimates_disponibles[0])
                    audio.audio.play('levelup')
            elif ev.key == pygame.K_SPACE and self.tipo_nivel != "esquiva":
                self._disparar(ta)
        elif state.estado == "PAUSA":
            if ev.key == pygame.K_UP:
                state.pausa_opcion = (state.pausa_opcion - 1) % len(state.pausa_opciones)
            elif ev.key == pygame.K_DOWN:
                state.pausa_opcion = (state.pausa_opcion + 1) % len(state.pausa_opciones)
            elif ev.key == pygame.K_RETURN:
                opcion = state.pausa_opciones[state.pausa_opcion]
                if opcion == "REANUDAR":
                    state.estado = "JUEGO"
                elif opcion == "MENU PRINCIPAL":
                    state.balas.clear(); state.powerups.clear(); state.balas_enemigas.clear()
                    state.particulas.clear(); state.damage_numbers.clear(); state.enemigos.clear(); state.escudos.clear()
                    state.nodriza_activa = False; state.jefe["activo"] = False
                    state.estado = "MENU"
                elif opcion == "SALIR":
                    guardado.guardar(self.mejoras, self.habilidades)
                    pygame.quit(); sys.exit()
            elif ev.key in (pygame.K_p, pygame.K_ESCAPE):
                state.estado = "JUEGO"
            elif ev.key == pygame.K_F3:
                state.debug_hitboxes = not state.debug_hitboxes

    def _disparar(self, ta):
        if state.arma_actual == "auto_cannon":
            lx = state.nave_x
            rx = state.nave_x + c.NAVE_A - 20
            state.balas.append([pygame.Rect(lx, state.nave_y + 6, 20, 34), 0, -c.BALA_V, "auto_cannon"])
            state.balas.append([pygame.Rect(rx, state.nave_y + 6, 20, 34), 0, -c.BALA_V, "auto_cannon"])
        elif state.arma_actual == "rockets":
            state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34), 0, -c.BALA_V, "rocket"])
        elif state.arma_actual == "zapper":
            lx = state.nave_x
            rx = state.nave_x + c.NAVE_A - 12
            state.balas.append([pygame.Rect(lx, state.nave_y + 6, 12, 18), 0, -c.BALA_V, "homing"])
            state.balas.append([pygame.Rect(rx, state.nave_y + 6, 12, 18), 0, -c.BALA_V, "homing"])
        elif state.arma_actual == "big_space_gun":
            if state.municion_misil > 0:
                state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 9, state.nave_y - 10, 18, 33), 0, -5, "misil"])
                state.municion_misil -= 1
            else:
                state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 6, state.nave_y, 12, 28), 0, -c.BALA_V, "normal"])
        else:
            if state.triple_shot_activo:
                state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34), 0, -c.BALA_V, "normal"])
                state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34), -2, -c.BALA_V, "normal"])
                state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34), 2, -c.BALA_V, "normal"])
            else:
                state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34), 0, -c.BALA_V, "normal"])
        u.spawn_particles(state.nave_x + c.NAVE_A // 2, state.nave_y, 4, -1.5, 1.5, -3.5, -1.0, 6, 12, c.NEON_AMARILLO)
        audio.audio.play('shoot')

    def _disparar_fuego_concentrado(self, potencia, ta):
        tiros = max(1, min(8, int(round(potencia / 6.0))))
        for i in range(tiros):
            desplazamiento = (i - (tiros - 1) / 2) * 2
            state.balas.append([pygame.Rect(state.nave_x + c.NAVE_A // 2 - 6 + int(desplazamiento), state.nave_y, 12, 28), desplazamiento, -c.BALA_V, "concentrado", int(round(potencia))])
        audio.audio.play('shoot')

    def _actualizar_logica_juego(self, ta, dt):
        en_hitstop = ta < state.hitstop_hasta
        if not en_hitstop:
            self.nave.vidas = state.vidas
            nave_rect = None
            if state.cargando_fuego_concentrado and self.habilidades.fuego_concentrado:
                explotó, listo = self.habilidades.cargar_fuego_concentrado(dt * 1000)
                if explotó:
                    state.cargando_fuego_concentrado = False
                    potencia = self.habilidades.disparar_fuego_concentrado()
                    self._disparar_fuego_concentrado(potencia, ta)
            state.difficulty_multiplier = min(state.max_difficulty_multiplier, state.difficulty_multiplier + c.difficulty_increase_rate * dt)
            intensidad_musica = 1.0
            if state.jefe["activo"]:
                intensidad_musica = 1.4
            elif state.vidas <= 1:
                intensidad_musica = 1.25
            audio.audio.set_intensidad(intensidad_musica)
            if state.combo_count > 0:
                self.sistema_logros.actualizar_combo(state.combo_count)
                if ta - state.combo_timer > state.combo_max_time:
                    state.combo_count = 0
            if state.arma_actual == "zapper" and ta >= state.zapper_uso_fin:
                state.arma_actual = "normal"
                state.zapper_cd_fin = state.nivel + c.ARMA_ESPECIAL_CD_NIVELES
            if state.arma_actual == "rockets" and ta >= state.rockets_uso_fin:
                state.arma_actual = "normal"
                state.rockets_cd_fin = state.nivel + c.ARMA_ESPECIAL_CD_NIVELES
            prev_ult = self.habilidades.ultimate_activo
            self.habilidades.update(dt * 1000)
            if prev_ult == "escudo_absoluto" and self.habilidades.ultimate_activo is None:
                state.escudo_absoluto_activo = False
            if self.habilidades.ultimate_activo == "escudo_absoluto":
                state.escudo_activo = True
                state.escudo_absoluto_activo = True
            elif self.habilidades.ultimate_activo == "barrido_cosmico":
                if state.balas_enemigas:
                    for be in state.balas_enemigas[:]:
                        u.spawn_particles(be[0].centerx, be[0].centery, 10, -4, 4, -4, 4, 20, 30, c.NEON_ROSA)
                        if be in state.balas_enemigas:
                            state.balas_enemigas.remove(be)
            elif self.habilidades.ultimate_activo == "tormenta_misiles":
                if ta >= state.ultimate_misiles_timer:
                    for i in range(3):
                        x0 = state.nave_x + c.NAVE_A // 2 + (i - 1) * 20
                        state.balas.append([pygame.Rect(x0, state.nave_y - 10, 12, 22), 0, -7, "misil"])
                    state.ultimate_misiles_timer = ta + 250

            if self.tipo_nivel == "esquiva":
                nave_rect = self._actualizar_modo_esquiva(ta, dt)
            elif state.modo_actual == GameMode.TIME_ATTACK:
                nave_rect = self.nave.actualizar_movimiento(ta)
                if state.puntos >= state.puntos_proxima_vida:
                    if self.nave.vidas < self.nave.vidas_max:
                        self.nave.vidas += 1
                        state.vidas = self.nave.vidas
                    state.puntos_proxima_vida += 8000
                if state.time_attack_tiempo_restante > 0:
                    state.time_attack_tiempo_restante = max(0, state.time_attack_tiempo_restante - dt)
            else:
                nave_rect = self.nave.actualizar_movimiento(ta)
                if state.puntos >= state.puntos_proxima_vida:
                    if self.nave.vidas < self.nave.vidas_max:
                        self.nave.vidas += 1
                        state.vidas = self.nave.vidas
                    state.puntos_proxima_vida += 8000

            self._actualizar_efectos_temporales(ta)
            self._actualizar_nodriza(ta)
            self._actualizar_particulas()
            self._actualizar_numeros_daño(dt)
            self.sistema_powerups.actualizar(dt, nave_rect, ta, self.habilidades)
            self.sistema_clima.actualizar(ta, dt, nave_rect)
            if state.jefe["activo"]:
                alien.actualizar_jefe(ta, nave_rect)
            if state.enemigos:
                alien.actualizar_enemigos(ta, nave_rect)
            balas.actualizar_balas(ta, nave_rect, self.habilidades, self.sistema_clima)
            if not state.modo_especial and state.nivel % 10 != 0:
                alien.actualizar_transicion_olas(ta)
                alien.actualizar_eventos_nivel(ta)

            self._actualizar_mini_jefe(ta)
            self._verificar_fin_nivel(ta)

    def _actualizar_modo_esquiva(self, ta, dt):
        teclas = pygame.key.get_pressed()
        nave_rect = self.nave.mover_libre(teclas, dt)
        state.timer_esquiva -= dt

        duracion_inicial = min(30 + self.veces_esquiva * 10, 150)
        tiempo_transcurrido = duracion_inicial - state.timer_esquiva
        progreso = max(0.0, min(1.0, tiempo_transcurrido / max(1.0, duracion_inicial)))
        asteroides_objetivo = 8 + int(progreso * 6)
        velocidad = self.velocidad_esquiva() + progreso * 40.0
        velocidad_min = max(70.0, velocidad - 60.0)

        if state.timer_esquiva <= 10 and state.timer_esquiva > 0 and int(state.timer_esquiva) != self.timer_ant:
            audio.audio.play('timer_beep')
            self.timer_ant = int(state.timer_esquiva)
        for ast in self.asteroides[:]:
            ast.update(dt)
            ast_rect = ast.get_rect()
            if ast_rect.colliderect(nave_rect) and not state.invencible:
                audio.audio.play('hit')
                state.estado = "GAMEOVER"
                break
            near_rect = nave_rect.inflate(40, 40)
            if near_rect.colliderect(ast_rect) and not nave_rect.colliderect(ast_rect):
                if ta >= self.ultimo_rozar + 250:
                    audio.audio.play('asteroide_rozar')
                    self.ultimo_rozar = ta
            if ast.fuera_de_pantalla():
                audio.audio.play('asteroide_explosion')
                ast.explotar()
                self.asteroides.remove(ast)
        while len(self.asteroides) < asteroides_objetivo:
            self.asteroides.append(Asteroide.crear_desde_borde(velocidad_min, velocidad))
        if state.estado != "GAMEOVER" and state.timer_esquiva <= 0:
            bonus = int(min(30 + self.veces_esquiva * 10, 150) * 100)
            state.puntos += bonus
            self.veces_esquiva += 1
            guardado.guardar_progreso("veces_esquiva", self.veces_esquiva)
            state.estado = "SIGUIENTE_NIVEL"
        return nave_rect

    def _actualizar_efectos_temporales(self, ta):
        if state.invencible and ta > state.tiempo_invencible_fin:
            state.invencible = False
        if state.escudo_activo and ta > state.escudo_timer_fin:
            state.escudo_activo = False
        if state.triple_shot_activo and ta > state.triple_shot_timer_fin:
            state.triple_shot_activo = False
        if state.speed_boost_activo and ta > state.speed_boost_timer_fin:
            state.speed_boost_activo = False
        if state.motor_timer_fin and ta > state.motor_timer_fin:
            state.tipo_motor = 'base'; state.motor_timer_fin = 0

    def _actualizar_nodriza(self, ta):
        if not state.nodriza_activa:
            if random.randint(1, 800) == 7:
                state.nodriza_activa = True; state.nodriza_x = -c.NOD_A
        else:
            state.nodriza_x += c.NODRIZA_VEL
            if state.nodriza_x > c.ANCHO:
                state.nodriza_activa = False

    def _actualizar_particulas(self):
        vivas = []
        for p in state.particulas:
            p[0] += p[2]; p[1] += p[3]; p[4] -= 1
            if p[4] > 0:
                vivas.append(p)
            elif len(state.particle_pool) < 2000:
                state.particle_pool.append(p)
        state.particulas = vivas

    def _actualizar_numeros_daño(self, dt):
        vivos = []
        for dn in state.damage_numbers:
            dn[1] -= 1
            dn[3] -= dt * 1000
            if dn[3] > 0:
                vivos.append(dn)
        state.damage_numbers = vivos

    def _actualizar_mini_jefe(self, ta):
        if not self.mini_jefe_activo and not self.mini_jefe_derrotado and state.nivel % 5 == 0 and state.nivel % 10 != 0:
            if len(state.enemigos) > 0 and random.random() < 0.01:
                self.mini_jefe_activo = True
                self.notificaciones.agregar("⚠ MINI-JEFE APARECIENDO ⚠", c.NEON_ROJO, 3000)
                for e in state.enemigos[:]:
                    if e.tipo == "tanque" or e.tipo == "destroyer":
                        e.hp = int(e.hp * 3)
                        break

    def _verificar_fin_nivel(self, ta):
        if state.modo_actual == GameMode.ESQUIVA:
            if state.timer_esquiva <= 0:
                state.balas.clear(); state.powerups.clear(); state.balas_enemigas.clear(); state.particulas.clear(); state.damage_numbers.clear()
                state.nodriza_activa = False; state.estado = "SIGUIENTE_NIVEL"
        elif state.modo_actual == GameMode.ENDLESS:
            if len(state.enemigos) == 0 and len(state.balas_enemigas) == 0 and not state.jefe["activo"]:
                state.nivel += 1
                if state.nivel > state.nivel_maximo:
                    state.nivel_maximo = state.nivel
                alien.inicializar_enemigos(state.nivel)
                state.puntos += 500 * state.nivel
        elif state.modo_actual == GameMode.BOSS_RUSH:
            if state.jefe_derrotado_nivel and not state.jefe["activo"]:
                state.boss_rush_contador += 1
                if state.boss_rush_contador >= 10:
                    state.estado = "SIGUIENTE_NIVEL"
                else:
                    state.nivel += 10
                    if state.nivel > 100:
                        state.nivel = 100
                    self.iniciar_nivel(modo=GameMode.BOSS_RUSH)
        elif state.modo_actual == GameMode.TIME_ATTACK:
            if state.time_attack_tiempo_restante <= 0:
                state.estado = "GAMEOVER"
            elif len(state.enemigos) == 0 and len(state.balas_enemigas) == 0 and not state.jefe["activo"]:
                bonus = int(state.time_attack_tiempo_restante * 100)
                state.puntos += bonus
                state.balas.clear(); state.powerups.clear(); state.balas_enemigas.clear(); state.particulas.clear(); state.damage_numbers.clear()
                state.nodriza_activa = False; state.estado = "SIGUIENTE_NIVEL"
        elif state.modo_actual == GameMode.CHALLENGE:
            cumplido = True
            if state.challenge_objetivo == "no_damage":
                cumplido = state.vidas >= state.challenge_inicio_dano
            elif state.challenge_objetivo == "speed_kills":
                cumplido = (pygame.time.get_ticks() - state.challenge_inicio_tiempo) < 30000
            elif state.challenge_objetivo == "only_homming":
                cumplido = state.challenge_kills >= 10
            state.challenge_cumplido = cumplido
            if len(state.enemigos) == 0 and len(state.balas_enemigas) == 0 and not state.jefe["activo"]:
                if cumplido:
                    state.puntos += 5000
                state.balas.clear(); state.powerups.clear(); state.balas_enemigas.clear(); state.particulas.clear(); state.damage_numbers.clear()
                state.nodriza_activa = False; state.estado = "SIGUIENTE_NIVEL"
        else:
            if len(state.enemigos) == 0 and len(state.balas_enemigas) == 0 and not state.olas_pendientes:
                if state.nivel % 10 == 0 and not state.jefe_derrotado_nivel:
                    if not state.jefe["activo"]:
                        alien.iniciar_jefe(ta)
                elif not state.jefe["activo"]:
                    state.balas.clear(); state.powerups.clear(); state.balas_enemigas.clear(); state.particulas.clear(); state.damage_numbers.clear()
                    state.nodriza_activa = False; state.estado = "SIGUIENTE_NIVEL"
                    logros_nuevos = self.sistema_logros.verificar_logros()
                    if logros_nuevos:
                        for logro in logros_nuevos:
                            self.notificaciones.agregar(f"🏆 LOGRO: {logro}", c.NEON_AMARILLO, 3000)

    def _manejar_gameover(self, ta):
        if state.estado == "GAMEOVER" and not state.puntos_bancados:
            u.guardar_puntos_sesion(self.mejoras)
            guardado.guardar(self.mejoras, self.habilidades)
            state.puntos_bancados = True
            posicion = self.sistema_high_scores.agregar_score(state.puntos, state.nivel)
            if posicion:
                self.notificaciones.agregar(f"🏆 NUEVO HIGH SCORE! #{posicion}", c.NEON_AMARILLO, 5000)
            audio.audio.play_music('menu', -1)

    def _actualizar_estrellas(self):
        for i, (ex, ey, ev) in enumerate(state.estrellas):
            ey += ev * 0.3
            if ey > c.ALTO:
                ey = 0; ex = random.randint(0, c.ANCHO)
            state.estrellas[i] = (ex, ey, ev)

    def _manejar_error(self):
        import traceback as _tb
        try:
            _msg = (time.strftime("[%Y-%m-%d %H:%M:%S] ERROR en bucle principal\n")
                    + _tb.format_exc() + "\n" + "=" * 60 + "\n")
            _path = "error_log.txt"
            # Rotación simple: limitar el tamaño del log para evitar crecimiento
            # indefinido (antes crecía sin límite entre sesiones).
            try:
                if os.path.exists(_path) and os.path.getsize(_path) > 200_000:
                    with open(_path, "r", encoding="utf-8", errors="replace") as _f:
                        _contenido = _f.read()
                    with open(_path, "w", encoding="utf-8") as _f:
                        _f.write(_contenido[-100_000:])
            except Exception:
                pass
            with open(_path, "a", encoding="utf-8") as _f:
                _f.write(_msg)
        except Exception:
            pass
        self.errores_consecutivos += 1
        if self.errores_consecutivos >= 5:
            sys.exit(1)
        if state.estado != "MENU":
            state.estado = "MENU"

    def run(self, max_frames=None):
        frames = 0
        while True:
            ta = pygame.time.get_ticks()
            audio.audio.update(ta)
            frames += 1
            if max_frames is not None and frames > max_frames:
                return
            try:
                for ev in pygame.event.get():
                    if ev.type == pygame.QUIT:
                        guardado.guardar(self.mejoras, self.habilidades)
                        pygame.quit(); sys.exit()
                    if ev.type == pygame.KEYDOWN:
                        if ev.key == pygame.K_F5:
                            self.media_capture.screenshot(self.pantalla)
                        elif ev.key == pygame.K_F6:
                            if self.media_capture.is_recording():
                                self.media_capture.stop_recording()
                            else:
                                self.media_capture.start_recording()
                    if not self._manejar_eventos_menu(ev):
                        if ev.type == pygame.KEYDOWN:
                            self._manejar_keydown(ev)
                        elif ev.type == pygame.KEYUP:
                            if state.estado == "JUEGO" and ev.key == pygame.K_UP and state.cargando_fuego_concentrado:
                                state.cargando_fuego_concentrado = False
                                if self.habilidades.fuego_concentrado and self.habilidades.fuego_concentrado_carga > 0:
                                    potencia = self.habilidades.disparar_fuego_concentrado()
                                    self._disparar_fuego_concentrado(potencia, ta)
                    self._manejar_cambio_estado()

                if self.menu_desarrollador.inmortalidad_activada:
                    state.invencible = True
                    state.vidas = 999

                dt = self.reloj.tick(60) / 1000.0
                if state.estado == "JUEGO" and ta >= state.hitstop_hasta:
                    self._actualizar_logica_juego(ta, dt)

                self._manejar_gameover(ta)
                self._actualizar_estrellas()
                u.update_screen_shake()
                u.update_flash()
                self.notificaciones.actualizar()

                fade_alpha = getattr(state, 'fade_alpha', 0)
                fade_target = getattr(state, 'fade_target', 0)
                if fade_alpha != fade_target:
                    step = max(8, int(abs(fade_target - fade_alpha) * 0.35))
                    state.fade_alpha = max(fade_target, fade_alpha - step) if fade_target < fade_alpha else min(fade_target, fade_alpha + step)

                self._render(ta)
                if self.media_capture.is_recording():
                    self.media_capture.capture_frame(self.pantalla)
                pygame.display.flip()
                self.errores_consecutivos = 0
            except (SystemExit, KeyboardInterrupt):
                raise
            except Exception:
                self._manejar_error()
                continue

    def _render(self, ta):
        if state.estado == "MENU":
            self.menu_principal.dibujar(self.pantalla)
        elif state.estado == "MODOS_ESPECIALES":
            self.modos_especiales_menu.dibujar(self.pantalla)
        elif state.estado == "AJUSTES":
            self.settings_menu.dibujar(self.pantalla)
        elif state.estado == "TUTORIAL":
            self.dibujar_tutorial()
        elif state.estado == "MENU_HABILIDADES":
            self.skill_tree.dibujar()
        elif state.estado == "MENU_DEV":
            self.menu_desarrollador.dibujar(self.pantalla)
        elif state.estado == "GALERIA":
            if self.menu_galeria:
                self.menu_galeria.dibujar(self.pantalla)
        elif state.estado == "GALERIA_ENEMIGOS":
            if self.galeria_enemigos:
                self.galeria_enemigos.dibujar(self.pantalla)
        elif state.estado == "GALERIA_FACCION":
            if self.galeria_faccion:
                self.galeria_faccion.dibujar(self.pantalla)
        elif state.estado == "GALERIA_EVENTOS":
            if self.galeria_eventos:
                self.galeria_eventos.dibujar(self.pantalla)
        elif state.estado == "GALERIA_NAVE":
            if self.galeria_nave:
                self.galeria_nave.dibujar(self.pantalla)
        elif state.estado == "TIENDA":
            self.tienda.dibujar(self.pantalla)
        elif state.estado == "GAMEOVER":
            self.pantalla.fill(c.FONDO_GAMEOVER)
            for ex, ey, _ in state.estrellas:
                pygame.draw.rect(self.pantalla, (80, 0, 30), (int(ex), int(ey), 2, 2))
            y = 200
            for linea in u.F_TITULO.wrap("CONEXION PERDIDA", int(c.ANCHO * 0.8)):
                u.F_TITULO.blit_c(self.pantalla, linea, c.ANCHO // 2, y, c.NEON_ROSA)
                y += u.F_TITULO.alto(linea) + 6
            y += 40
            u.F_MENU.blit_c(self.pantalla, f"REGISTRO: {self.mejoras.puntos} PTS", c.ANCHO // 2, y, c.NEON_AMARILLO)
            y += u.F_MENU.alto("X") + 50
            u.F_MENU.blit_c(self.pantalla, "[ ESPACIO ] PARA REINICIAR", c.ANCHO // 2, y, c.NEON_CIAN)
        elif state.estado == "SIGUIENTE_NIVEL":
            self.pantalla.fill(c.FONDO_SIGUIENTE)
            for ex, ey, _ in state.estrellas:
                pygame.draw.rect(self.pantalla, c.NEON_AZUL, (int(ex), int(ey), 2, 2))
            y = 210
            for linea in u.F_TITULO.wrap(f"SECTOR {state.nivel} LIMPIO", int(c.ANCHO * 0.8)):
                u.F_TITULO.blit_c(self.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
                y += u.F_TITULO.alto(linea) + 6
            y += 40
            u.F_MENU.blit_c(self.pantalla, f"SALTANDO AL SECTOR {state.nivel + 1}", c.ANCHO // 2, y, c.NEON_BLANCO)
            y += u.F_MENU.alto("X") + 50
            u.F_MENU.blit_c(self.pantalla, "[ ENTER ] PARA CONTINUAR", c.ANCHO // 2, y, c.NEON_AMARILLO)
        elif state.estado in ("JUEGO", "PAUSA"):
            self._render_juego(ta)

        u.dibujar_transicion(self.pantalla, state)

    def _render_juego(self, ta):
        offx = int(state.screen_shake_offset_x)
        offy = int(state.screen_shake_offset_y)
        sj = self.renderer.get_superficie_dibujado(self.pantalla, offx, offy)
        sj.fill(c.FONDO_JUEGO)
        self.fondo_animado.dibujar(sj, ta, nivel=state.nivel)

        self.sistema_clima.dibujar(sj, ta)
        if state.clima_activo == "niebla":
            niebla_copy = self.renderer.superficie_niebla.copy()
            niebla_copy.set_alpha(int(80 * state.clima_alpha_actual))
            sj.blit(niebla_copy, (0, 0))

        for bloque in state.escudos:
            pygame.draw.rect(sj, c.NEON_AZUL, bloque)
        if state.nodriza_activa:
            pygame.draw.ellipse(sj, c.NEON_ROSA, (state.nodriza_x, state.nodriza_y + c.NOD_B // 3, c.NOD_A, c.NOD_B * 2 // 3))
            pygame.draw.ellipse(sj, c.NEON_BLANCO, (state.nodriza_x + c.NOD_A // 4, state.nodriza_y, c.NOD_A // 2, c.NOD_B * 2 // 3))
            start_x = int(state.nodriza_x + 8)
            end_x = int(state.nodriza_x + c.NOD_A - 8)
            for lx in range(start_x, end_x, 14):
                lc = c.NEON_AMARILLO if (ta // 200 + lx) % 2 == 0 else c.NEON_CIAN
                pygame.draw.circle(sj, lc, (lx, int(state.nodriza_y + c.NOD_B - 5)), 3)

        sistema_powerups = obtener_sistema_powerups()
        for pu in state.powerups:
            if not sistema_powerups.dibujar_sprite(sj, pu[1], pu[0]):
                pc = PowerupSystem.obtener_color(pu[1])
                pygame.draw.rect(sj, pc, pu[0])
                pygame.draw.rect(sj, c.NEON_BLANCO, pu[0], 2)
                label = pu[1][:5].upper()
                font_pu = u.F_HUD
                font_pu.blit_c(sj, label, pu[0].centerx, pu[0].centery, c.NEON_BLANCO)

        for p in state.particulas:
            pc = p[5] if len(p) > 5 else c.NEON_AMARILLO
            vida_max = p[6] if len(p) > 6 and p[6] else 1
            t = max(0.0, min(1.0, p[4] / vida_max))
            tam = 2 + int(5 * t)
            pygame.draw.rect(sj, pc, (int(p[0]), int(p[1]), tam, tam))

        for dn in state.damage_numbers:
            alpha = int(255 * (dn[3] / 1000))
            text_surf = u.F_HUD._surf(dn[2], dn[4])
            text_surf.set_alpha(alpha)
            sj.blit(text_surf, (dn[0] - text_surf.get_width() // 2, dn[1]))

        if state.estado == "JUEGO" and self.tipo_nivel == "esquiva":
            for ast in self.asteroides:
                ast.dibujar(sj)

        if state.jefe["activo"]:
            alien.dibujar_jefe(sj, ta)
        alien.dibujar_enemigos(sj, ta)
        balas.dibujar_balas(sj, ta)
        self.nave.dibujar(sj, ta)

        self.animaciones_destruccion.actualizar()
        self.animaciones_destruccion.dibujar(sj)

        self.renderer.volcar_a_pantalla(self.pantalla, sj, offx, offy)
        self.renderer.dibujar_flash(self.pantalla)
        self.renderer.dibujar_vinieta(self.pantalla)
        self.renderer.dibujar_vinieta_roja(self.pantalla, ta)

        if getattr(state, 'debug_hitboxes', False) and state.estado == "JUEGO":
            u.dibujar_debug_hitboxes(self.pantalla, self.nave, state.enemigos)

        self.hud.dibujar(self.pantalla, self.nave, self.habilidades, state.nivel, state.puntos)

        if state.estado == "JUEGO" and self.tipo_nivel == "esquiva":
            minutos = int(state.timer_esquiva) // 60
            segundos = int(state.timer_esquiva) % 60
            texto_timer = f"MODO ESQUIVA - {minutos:02d}:{segundos:02d}"
            color_timer = c.NEON_BLANCO
            if state.timer_esquiva < 10:
                if (ta // 500) % 2 == 0:
                    color_timer = c.NEON_ROJO if hasattr(c, 'NEON_ROJO') else c.NEON_AMARILLO
                else:
                    color_timer = c.NEON_BLANCO
            u.F_TITULO.blit_c(self.pantalla, texto_timer, c.ANCHO // 2, 45, color_timer)

        self.notificaciones.dibujar(self.pantalla)

        if state.estado == "PAUSA":
            self.renderer.dibujar_overlay_pausa(self.pantalla)
            y = c.ALTO // 2 - 150
            for linea in u.F_TITULO.wrap("SISTEMA EN PAUSA", int(c.ANCHO * 0.8)):
                u.F_TITULO.blit_c(self.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
                y += u.F_TITULO.alto(linea) + 6
            y += 20
            paso = int(u.F_MENU.alto("X") * 2.4)
            for i, opcion in enumerate(state.pausa_opciones):
                yy = y + i * paso
                if i == state.pausa_opcion:
                    indicador = ">>"
                    label_w = u.F_MENU.ancho(opcion)
                    u.F_MENU.blit(self.pantalla, indicador, c.ANCHO // 2 - label_w // 2 - 50, yy, c.NEON_VERDE)
                    u.F_MENU.blit_c(self.pantalla, opcion, c.ANCHO // 2, yy, c.NEON_VERDE)
                else:
                    u.F_MENU.blit_c(self.pantalla, opcion, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO)
            txt_pie = "ARRIBA / ABAJO : MOVER   |   ENTER : SELECCIONAR   |   ESC / P : REANUDAR"
            y_pie = c.ALTO - u.F_HUD.alto(txt_pie) - 12
            u.F_HUD.blit_c(self.pantalla, txt_pie, c.ANCHO // 2, y_pie, c.UI_TEXTO_ATENUADO)
