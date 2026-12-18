import os
import random
import sys
import time
from typing import Any

import pygame

import alien
import audio
import balas
import constantes as c
import guardado
import jugador
import utilidades as u
from animacion_destruccion import obtener_animaciones
from asteroide import Asteroide
from core.input_handler import InputHandler
from core.level_manager import LevelManager
from core.render_coordinator import RenderCoordinator
from core.renderer import Renderer
from fondo_animado import obtener_fondo
from game_state import GameMode, state
from habilidades import SistemaHabilidades
from high_scores import SistemaHighScores
from hud import HUD
from logros import SistemaLogros
from media_capture import MediaCapture
from mejoras import SistemaMejoras
from menu import MenuDesarrollador, MenuPrincipal, SettingsMenu, SpecialModesMenu
from sistema_notificaciones import obtener_notificaciones
from skill_tree import SkillTree
from sprites_powerups import SpritesPowerups, obtener_sistema_powerups
from systems.climate_system import ClimateSystem
from systems.powerup_system import PowerupSystem
from tienda import TiendaMejoras
from ui.parallax_starfield import ParallaxStarfield


class Game:
    """Clase principal que encapsula el bucle de juego, estado y sistemas."""

    def __init__(self) -> None:
        pygame.init()
        self.pantalla: pygame.Surface = pygame.display.set_mode(
            (0, 0), pygame.FULLSCREEN | pygame.DOUBLEBUF
        )
        pygame.display.set_caption("Space Invaders: Neo Version v3.0.0D")
        self.reloj: pygame.time.Clock = pygame.time.Clock()
        c.ANCHO, c.ALTO = self.pantalla.get_size()

        self.renderer: Renderer = Renderer(c.ANCHO, c.ALTO)
        u.set_render_scale_change_callback(self.renderer.recrear_superficies)
        self.sistema_powerups: PowerupSystem = PowerupSystem()
        self.sistema_clima: ClimateSystem = ClimateSystem()

        state._vinieta_alpha_prev = -1
        state.nave_x = u.calcular_x_nave_centro()
        state.nave_y = int(float(c.ALTO - 80))
        state.jefe["ancho"] = max(240, int(c.ANCHO * (1 - 2 * c.MARGEN_X)) - 40)
        state.estrellas = [
            (
                random.randint(0, c.ANCHO),
                random.uniform(0, c.ALTO),
                random.uniform(0.3, 1.8),
            )
            for _ in range(180)
        ]

        alien.inicializar_enemigos(1)

        self.mejoras: SistemaMejoras = SistemaMejoras()
        self.habilidades: SistemaHabilidades = SistemaHabilidades()
        progreso: dict[str, Any] = guardado.cargar(self.mejoras, self.habilidades)
        self.veces_esquiva: int = progreso.get("veces_esquiva", 0)
        state.nivel_maximo = progreso.get("nivel_maximo", 1)
        state.time_attack_mejor = progreso.get("time_attack_mejor", 0)
        self.nave: jugador.Nave = jugador.Nave(self.mejoras, self.habilidades)
        self.skill_tree: SkillTree = SkillTree(self.mejoras, self.habilidades, self.pantalla)
        self.menu_principal: MenuPrincipal = MenuPrincipal()
        self.modos_especiales_menu: SpecialModesMenu = SpecialModesMenu(state.nivel_maximo)
        self.menu_desarrollador: MenuDesarrollador = MenuDesarrollador()
        self.hud: HUD = HUD()
        self.settings: dict[str, Any] = guardado.cargar_settings()
        from utilidades import apply_settings

        apply_settings(self.settings)

        self.settings_menu: SettingsMenu = SettingsMenu(self.settings)
        audio.audio.set_music_volume(
            self.settings.get("music_volume", audio.audio.musica_volumen)
        )
        audio.audio.set_sfx_volume(self.settings.get("sfx_volume", audio.audio.sfx_volumen))
        self.sistema_logros: SistemaLogros = SistemaLogros()
        self.sistema_high_scores: SistemaHighScores = SistemaHighScores()

        self.fondo_animado: Any = obtener_fondo()
        self.animaciones_destruccion: Any = obtener_animaciones()
        self.notificaciones: Any = obtener_notificaciones()
        self.tienda: TiendaMejoras = TiendaMejoras()
        self.parallax_starfield: ParallaxStarfield = ParallaxStarfield()

        self.menu_galeria: Any = None
        self.galeria_enemigos: Any = None
        self.galeria_faccion: Any = None
        self.galeria_eventos: Any = None
        self.galeria_nave: Any = None
        self.media_capture: MediaCapture = MediaCapture()

        self.input_handler: InputHandler = InputHandler(self)
        self.level_manager: LevelManager = LevelManager(self)
        self.render_coordinator: RenderCoordinator = RenderCoordinator(self)

        self.state: Any = state
        self.tipo_nivel: str = "normal"
        self.asteroides: list[Asteroide] = []
        self.ultimo_rozar: int = 0
        self.timer_ant: int = 11
        self.prev_estado: str | None = None
        self.mini_jefe_activo: bool = False
        self.mini_jefe_derrotado: bool = False
        self.errores_consecutivos: int = 0

        audio.audio.set_intensidad(1.0)
        audio.audio.play_music("menu", -1)

    def velocidad_esquiva(self) -> float:
        return min(240.0, 120.0 + self.veces_esquiva * 8.0)

    def get_track_para_nivel(self, nivel: int) -> str:
        if nivel % 10 == 0:
            return "jefe10"
        bloque: int = (nivel - 1) // 10
        track_num: int = (bloque % 10) + 1
        return f"psychronic{track_num}"

    def dibujar_tutorial(self) -> None:
        self.pantalla.fill(c.FONDO_MENU)
        for ex, ey, _ in state.estrellas:
            pygame.draw.rect(self.pantalla, (20, 20, 40), (int(ex), int(ey), 2, 2))
        y: int = 50
        for linea in u.F_TITULO.wrap("TUTORIAL", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(self.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
            y += u.F_TITULO.alto(linea) + 6

        col_w: int = int(c.ANCHO * 0.42)
        col_izq: int = c.ANCHO // 2 - col_w // 2
        col_der: int = c.ANCHO // 2 + col_w // 2
        max_texto: int = col_w - 40

        y_izq: int = y + 20
        u.F_MENU.blit_c(self.pantalla, "CONTROLES", col_izq, y_izq, c.NEON_CIAN)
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
            u.F_MENU.blit_c(self.pantalla, titulo, col_izq, y_izq, c.NEON_CIAN)
            dly: int = y_izq + u.F_MENU.alto("X") + 4
            for ln in u.F_HUD.wrap(descripcion, max_texto):
                u.F_HUD.blit_c(self.pantalla, ln, col_izq, dly, c.NEON_BLANCO)
                dly += u.F_HUD.alto(ln) + 2
            y_izq = dly + paso - u.F_MENU.alto("X") - 4

        y_der: int = y + 20
        u.F_MENU.blit_c(self.pantalla, "POWERUPS", col_der, y_der, c.NEON_AMARILLO)
        y_der += u.F_MENU.alto("X") + 16
        powerups_info: list[tuple[str, str]] = [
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

        y_der2: int = y_der + 10
        u.F_MENU.blit_c(self.pantalla, "COMBOS", col_der, y_der2, c.NEON_AMARILLO)
        dly = y_der2 + u.F_MENU.alto("X") + 4
        for ln in u.F_HUD.wrap(
            "Elimina enemigos rapidamente para multiplicar tus puntos (+10% por kill)", max_texto
        ):
            u.F_HUD.blit_c(self.pantalla, ln, col_der, dly, c.NEON_BLANCO)
            dly += u.F_HUD.alto(ln) + 2
        y_der3: int = dly + 14
        u.F_MENU.blit_c(self.pantalla, "ULTIMATES", col_der, y_der3, c.NEON_ROJO)
        dly2: int = y_der3 + u.F_MENU.alto("X") + 4
        for ln in u.F_HUD.wrap("Presiona U cuando este al 100%", max_texto):
            u.F_HUD.blit_c(self.pantalla, ln, col_der, dly2, c.NEON_BLANCO)
            dly2 += u.F_HUD.alto(ln) + 2

        u.F_MENU.blit_c(
            self.pantalla,
            "[ ESC ] PARA VOLVER AL MENU",
            c.ANCHO // 2,
            c.ALTO - u.F_MENU.alto("X") - 14,
            c.NEON_VERDE,
        )

    def iniciar_nivel(self, modo: str | None = None) -> None:
        self.level_manager.iniciar_nivel(modo)

    def _manejar_eventos_menu(self, ev: pygame.event.Event) -> bool:
        return self.input_handler.manejar_eventos_menu(ev)

    def _manejar_cambio_estado(self) -> None:
        if state.estado == "MENU" and self.prev_estado != "MENU":
            audio.audio.set_intensidad(1.0)
            audio.audio.play_music("menu", -1)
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

    def _manejar_keydown(self, ev: pygame.event.Event) -> None:
        self.input_handler.manejar_keydown(ev)

    def _disparar(self, ta: int) -> None:
        if state.arma_actual == "auto_cannon":
            lx: float = state.nave_x
            rx: float = state.nave_x + c.NAVE_A - 20
            state.balas.append(
                [pygame.Rect(lx, state.nave_y + 6, 20, 34), 0, -c.BALA_V, "auto_cannon"]
            )
            state.balas.append(
                [pygame.Rect(rx, state.nave_y + 6, 20, 34), 0, -c.BALA_V, "auto_cannon"]
            )
        elif state.arma_actual == "rockets":
            state.balas.append(
                [
                    pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34),
                    0,
                    -c.BALA_V,
                    "rocket",
                ]
            )
        elif state.arma_actual == "zapper":
            lx_z: float = state.nave_x
            rx_z: float = state.nave_x + c.NAVE_A - 12
            state.balas.append([pygame.Rect(lx_z, state.nave_y + 6, 12, 18), 0, -c.BALA_V, "homing"])
            state.balas.append([pygame.Rect(rx_z, state.nave_y + 6, 12, 18), 0, -c.BALA_V, "homing"])
        elif state.arma_actual == "big_space_gun":
            if state.municion_misil > 0:
                state.balas.append(
                    [
                        pygame.Rect(state.nave_x + c.NAVE_A // 2 - 9, state.nave_y - 10, 18, 33),
                        0,
                        -5,
                        "misil",
                    ]
                )
                state.municion_misil -= 1
            else:
                state.balas.append(
                    [
                        pygame.Rect(state.nave_x + c.NAVE_A // 2 - 6, state.nave_y, 12, 28),
                        0,
                        -c.BALA_V,
                        "normal",
                    ]
                )
        else:
            if state.triple_shot_activo:
                state.balas.append(
                    [
                        pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34),
                        0,
                        -c.BALA_V,
                        "normal",
                    ]
                )
                state.balas.append(
                    [
                        pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34),
                        -2,
                        -c.BALA_V,
                        "normal",
                    ]
                )
                state.balas.append(
                    [
                        pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34),
                        2,
                        -c.BALA_V,
                        "normal",
                    ]
                )
            else:
                state.balas.append(
                    [
                        pygame.Rect(state.nave_x + c.NAVE_A // 2 - 10, state.nave_y, 20, 34),
                        0,
                        -c.BALA_V,
                        "normal",
                    ]
                )
        u.spawn_particles(
            state.nave_x + c.NAVE_A // 2,
            state.nave_y,
            4,
            -1.5,
            1.5,
            -3.5,
            -1.0,
            6,
            12,
            c.NEON_AMARILLO,
        )
        audio.audio.play("shoot")

    def _disparar_fuego_concentrado(self, potencia: Any, ta: int) -> None:
        tiros: int = max(1, min(8, int(round(potencia / 6.0))))
        for i in range(tiros):
            desplazamiento: float = (i - (tiros - 1) / 2) * 2
            state.balas.append(
                [
                    pygame.Rect(
                        state.nave_x + c.NAVE_A // 2 - 6 + int(desplazamiento),
                        state.nave_y,
                        12,
                        28,
                    ),
                    desplazamiento,
                    -c.BALA_V,
                    "concentrado",
                    int(round(potencia)),
                ]
            )
        audio.audio.play("shoot")

    def _actualizar_logica_juego(self, ta: int, dt: float) -> None:
        en_hitstop: bool = ta < state.hitstop_hasta
        if not en_hitstop:
            self.nave.vidas = state.vidas
            nave_rect: pygame.Rect | None = None
            if state.cargando_fuego_concentrado and self.habilidades.fuego_concentrado:
                explotó: bool
                listo: Any
                explotó, listo = self.habilidades.cargar_fuego_concentrado(dt * 1000)
                if explotó:
                    state.cargando_fuego_concentrado = False
                    potencia: Any = self.habilidades.disparar_fuego_concentrado()
                    self._disparar_fuego_concentrado(potencia, ta)
            state.difficulty_multiplier = min(
                state.max_difficulty_multiplier,
                state.difficulty_multiplier + c.difficulty_increase_rate * dt,
            )
            intensidad_musica: float = 1.0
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
            prev_ult: str | None = self.habilidades.ultimate_activo
            self.habilidades.update(dt * 1000)
            if prev_ult == "escudo_absoluto" and self.habilidades.ultimate_activo is None:
                state.escudo_absoluto_activo = False
            if self.habilidades.ultimate_activo == "escudo_absoluto":
                state.escudo_activo = True
                state.escudo_absoluto_activo = True
            elif self.habilidades.ultimate_activo == "barrido_cosmico":
                if state.balas_enemigas:
                    for be in state.balas_enemigas[:]:
                        u.spawn_particles(
                            be[0].centerx,
                            be[0].centery,
                            10,
                            -4,
                            4,
                            -4,
                            4,
                            20,
                            30,
                            c.NEON_ROSA,
                        )
                        if be in state.balas_enemigas:
                            state.balas_enemigas.remove(be)
            elif self.habilidades.ultimate_activo == "tormenta_misiles":
                if ta >= state.ultimate_misiles_timer:
                    for i in range(3):
                        x0: float = state.nave_x + c.NAVE_A // 2 + (i - 1) * 20
                        state.balas.append(
                            [pygame.Rect(x0, state.nave_y - 10, 12, 22), 0, -7, "misil"]
                        )
                    state.ultimate_misiles_timer = ta + 250

            if self.tipo_nivel == "esquiva":
                nave_rect = self._actualizar_modo_esquiva(ta, dt)
            elif state.modo_actual == GameMode.TIME_ATTACK:
                nave_rect = self.nave.actualizar_movimiento(ta, dt)
                if state.puntos >= state.puntos_proxima_vida:
                    if self.nave.vidas < self.nave.vidas_max:
                        self.nave.vidas += 1
                        state.vidas = self.nave.vidas
                    state.puntos_proxima_vida += 8000
                if state.time_attack_tiempo_restante > 0:
                    state.time_attack_tiempo_restante = int(
                        max(0, state.time_attack_tiempo_restante - dt)
                    )
            else:
                nave_rect = self.nave.actualizar_movimiento(ta, dt)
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
                alien.actualizar_jefe(ta, nave_rect, dt)
            if state.enemigos:
                alien.actualizar_enemigos(ta, nave_rect, dt)
            balas.actualizar_balas(ta, nave_rect, self.habilidades, self.sistema_clima, dt)
            if not state.modo_especial and state.nivel % 10 != 0:
                alien.actualizar_transicion_olas(ta)
                alien.actualizar_eventos_nivel(ta)

            self._actualizar_mini_jefe(ta)
            self._verificar_fin_nivel(ta)

    def _actualizar_modo_esquiva(self, ta: int, dt: float) -> pygame.Rect:
        teclas: Any = pygame.key.get_pressed()
        nave_rect: pygame.Rect = self.nave.mover_libre(teclas, dt)
        state.timer_esquiva -= dt

        duracion_inicial: float = min(30 + self.veces_esquiva * 10, 150)
        tiempo_transcurrido: float = duracion_inicial - state.timer_esquiva
        progreso: float = max(0.0, min(1.0, tiempo_transcurrido / max(1.0, duracion_inicial)))
        asteroides_objetivo: int = 8 + int(progreso * 6)
        velocidad: float = self.velocidad_esquiva() + progreso * 40.0
        velocidad_min: float = max(70.0, velocidad - 60.0)

        if (
            state.timer_esquiva <= 10
            and state.timer_esquiva > 0
            and int(state.timer_esquiva) != self.timer_ant
        ):
            audio.audio.play("timer_beep")
            self.timer_ant = int(state.timer_esquiva)
        for ast in self.asteroides[:]:
            ast.update(dt)
            ast_rect: pygame.Rect = ast.get_rect()
            if ast_rect.colliderect(nave_rect) and not state.invencible:
                audio.audio.play("hit")
                state.estado = "GAMEOVER"
                break
            near_rect: pygame.Rect = nave_rect.inflate(40, 40)
            if near_rect.colliderect(ast_rect) and not nave_rect.colliderect(ast_rect):
                if ta >= self.ultimo_rozar + 250:
                    audio.audio.play("asteroide_rozar")
                    self.ultimo_rozar = ta
            if ast.fuera_de_pantalla():
                audio.audio.play("asteroide_explosion")
                ast.explotar()
                self.asteroides.remove(ast)
        while len(self.asteroides) < asteroides_objetivo:
            self.asteroides.append(Asteroide.crear_desde_borde(velocidad_min, velocidad))
        if state.estado != "GAMEOVER" and state.timer_esquiva <= 0:
            bonus: int = int(min(30 + self.veces_esquiva * 10, 150) * 100)
            state.puntos += bonus
            self.veces_esquiva += 1
            guardado.guardar_progreso("veces_esquiva", self.veces_esquiva)
            state.estado = "SIGUIENTE_NIVEL"
        return nave_rect

    def _actualizar_efectos_temporales(self, ta: int) -> None:
        if state.invencible and ta > state.tiempo_invencible_fin:
            state.invencible = False
        if state.escudo_activo and ta > state.escudo_timer_fin:
            state.escudo_activo = False
        if state.triple_shot_activo and ta > state.triple_shot_timer_fin:
            state.triple_shot_activo = False
        if state.speed_boost_activo and ta > state.speed_boost_timer_fin:
            state.speed_boost_activo = False
        if state.motor_timer_fin and ta > state.motor_timer_fin:
            state.tipo_motor = "base"
            state.motor_timer_fin = 0

    def _actualizar_nodriza(self, ta: int) -> None:
        if not state.nodriza_activa:
            if random.randint(1, 800) == 7:
                state.nodriza_activa = True
                state.nodriza_x = -c.NOD_A
        else:
            state.nodriza_x += c.NODRIZA_VEL
            if state.nodriza_x > c.ANCHO:
                state.nodriza_activa = False

    def _actualizar_particulas(self) -> None:
        vivas: list[list[Any]] = []
        for p in state.particulas:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1
            if p[4] > 0:
                vivas.append(p)
            elif len(state.particle_pool) < 2000:
                state.particle_pool.append(p)
        state.particulas = vivas

    def _actualizar_numeros_daño(self, dt: float) -> None:
        vivos: list[list[Any]] = []
        for dn in state.damage_numbers:
            dn[1] -= 1
            dn[3] -= dt * 1000
            if dn[3] > 0:
                vivos.append(dn)
        state.damage_numbers = vivos

    def _actualizar_mini_jefe(self, ta: int) -> None:
        if (
            not self.mini_jefe_activo
            and not self.mini_jefe_derrotado
            and state.nivel % 5 == 0
            and state.nivel % 10 != 0
        ):
            if len(state.enemigos) > 0 and random.random() < 0.01:
                self.mini_jefe_activo = True
                self.notificaciones.agregar("⚠ MINI-JEFE APARECIENDO ⚠", c.NEON_ROJO, 3000)
                for e in state.enemigos[:]:
                    if e.tipo == "tanque" or e.tipo == "destroyer":
                        e.hp = int(e.hp * 3)
                        break

    def _verificar_fin_nivel(self, ta: int) -> None:
        self.level_manager._verificar_fin_nivel(ta)

    def _manejar_gameover(self, ta: int) -> None:
        if state.estado == "GAMEOVER" and not state.puntos_bancados:
            u.guardar_puntos_sesion(self.mejoras)
            guardado.guardar(self.mejoras, self.habilidades)
            state.puntos_bancados = True
            posicion: int | None = self.sistema_high_scores.agregar_score(
                state.puntos, state.nivel
            )
            if posicion:
                self.notificaciones.agregar(
                    f"🏆 NUEVO HIGH SCORE! #{posicion}", c.NEON_AMARILLO, 5000
                )
            audio.audio.play_music("menu", -1)

    def _actualizar_estrellas(self) -> None:
        for i, (ex, ey, ev) in enumerate(state.estrellas):
            ey_new: float = ey + ev * 0.3
            if ey_new > c.ALTO:
                ey_new = 0
                ex_new: int = random.randint(0, c.ANCHO)
            state.estrellas[i] = (ex_new, ey_new, ev)

    def _manejar_error(self) -> None:
        import traceback as _tb

        try:
            _msg: str = (
                time.strftime("[%Y-%m-%d %H:%M:%S] ERROR en bucle principal\n")
                + _tb.format_exc()
                + "\n"
                + "=" * 60
                + "\n"
            )
            _path: str = "error_log.txt"
            try:
                if os.path.exists(_path) and os.path.getsize(_path) > 200_000:
                    with open(_path, "r", encoding="utf-8", errors="replace") as _f:
                        _contenido: str = _f.read()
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

    def run(self, max_frames: int | None = None) -> None:
        frames: int = 0
        while True:
            ta: int = pygame.time.get_ticks()
            audio.audio.update(ta)
            frames += 1
            if max_frames is not None and frames > max_frames:
                return
            try:
                for ev in pygame.event.get():
                    if ev.type == pygame.QUIT:
                        guardado.guardar(self.mejoras, self.habilidades)
                        pygame.quit()
                        sys.exit()
                    if ev.type == pygame.KEYDOWN:
                        if ev.key == pygame.K_F5:
                            self.media_capture.screenshot(self.pantalla)
                        elif ev.key == pygame.K_F6:
                            if self.media_capture.is_recording():
                                self.media_capture.stop_recording()
                            else:
                                self.media_capture.start_recording()
                    if not self.input_handler.manejar_eventos_menu(ev):
                        if ev.type == pygame.KEYDOWN:
                            self.input_handler.manejar_keydown(ev)
                        elif ev.type == pygame.KEYUP:
                            if (
                                state.estado == "JUEGO"
                                and ev.key == pygame.K_UP
                                and state.cargando_fuego_concentrado
                            ):
                                state.cargando_fuego_concentrado = False
                                if (
                                    self.habilidades.fuego_concentrado
                                    and self.habilidades.fuego_concentrado_carga > 0
                                ):
                                    potencia: Any = self.habilidades.disparar_fuego_concentrado()
                                    self._disparar_fuego_concentrado(potencia, ta)
                    self._manejar_cambio_estado()

                if self.menu_desarrollador.inmortalidad_activada:
                    state.invencible = True
                    state.vidas = 999

                dt: float = self.reloj.tick(60) / 1000.0
                if state.estado == "JUEGO" and ta >= state.hitstop_hasta:
                    self._actualizar_logica_juego(ta, dt)

                self._manejar_gameover(ta)
                self.render_coordinator.actualizar_estrellas()
                u.update_screen_shake()
                u.update_flash()
                self.notificaciones.actualizar()

                fade_alpha: int = getattr(state, "fade_alpha", 0)
                fade_target: int = getattr(state, "fade_target", 0)
                if fade_alpha != fade_target:
                    step: int = max(8, int(abs(fade_target - fade_alpha) * 0.35))
                    state.fade_alpha = (
                        max(fade_target, fade_alpha - step)
                        if fade_target < fade_alpha
                        else min(fade_target, fade_alpha + step)
                    )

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

    def _render(self, ta: int) -> None:
        self.render_coordinator.render(ta)

    def _render_juego(self, ta: int) -> None:
        offx: int = int(state.screen_shake_offset_x)
        offy: int = int(state.screen_shake_offset_y)
        sj: pygame.Surface = self.renderer.get_superficie_dibujado(self.pantalla, offx, offy)
        sj.fill(c.FONDO_JUEGO)
        self.fondo_animado.dibujar(sj, ta, nivel=state.nivel)

        self.sistema_clima.dibujar(sj, ta)
        if state.clima_activo == "niebla":
            assert self.renderer.superficie_niebla is not None
            niebla_copy: pygame.Surface = self.renderer.superficie_niebla.copy()
            niebla_copy.set_alpha(int(80 * state.clima_alpha_actual))
            sj.blit(niebla_copy, (0, 0))

        for bloque in state.escudos:
            pygame.draw.rect(sj, c.NEON_AZUL, bloque)
        if state.nodriza_activa:
            pygame.draw.ellipse(
                sj,
                c.NEON_ROSA,
                (state.nodriza_x, state.nodriza_y + c.NOD_B // 3, c.NOD_A, c.NOD_B * 2 // 3),
            )
            pygame.draw.ellipse(
                sj,
                c.NEON_BLANCO,
                (
                    state.nodriza_x + c.NOD_A // 4,
                    state.nodriza_y,
                    c.NOD_A // 2,
                    c.NOD_B * 2 // 3,
                ),
            )
            start_x: int = int(state.nodriza_x + 8)
            end_x: int = int(state.nodriza_x + c.NOD_A - 8)
            for lx in range(start_x, end_x, 14):
                lc: tuple[int, int, int] = (
                    c.NEON_AMARILLO if (ta // 200 + lx) % 2 == 0 else c.NEON_CIAN
                )
                pygame.draw.circle(sj, lc, (lx, int(state.nodriza_y + c.NOD_B - 5)), 3)

        sistema_powerups: SpritesPowerups = obtener_sistema_powerups()
        for pu in state.powerups:
            if not sistema_powerups.dibujar_sprite(sj, pu[1], pu[0]):
                pc: tuple[int, int, int] = PowerupSystem.obtener_color(pu[1])
                pygame.draw.rect(sj, pc, pu[0])
                pygame.draw.rect(sj, c.NEON_BLANCO, pu[0], 2)
                label: str = pu[1][:5].upper()
                font_pu: Any = u.F_HUD
                font_pu.blit_c(sj, label, pu[0].centerx, pu[0].centery, c.NEON_BLANCO)

        for p in state.particulas:
            pc_p: tuple[int, int, int] = p[5] if len(p) > 5 else c.NEON_AMARILLO
            vida_max: int = p[6] if len(p) > 6 and p[6] else 1
            t: float = max(0.0, min(1.0, p[4] / vida_max))
            tam: int = 2 + int(5 * t)
            pygame.draw.rect(sj, pc_p, (int(p[0]), int(p[1]), tam, tam))

        for dn in state.damage_numbers:
            alpha: int = int(255 * (dn[3] / 1000))
            text_surf: pygame.Surface = u.F_HUD._surf(dn[2], dn[4])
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

        if getattr(state, "debug_hitboxes", False) and state.estado == "JUEGO":
            u.dibujar_debug_hitboxes(self.pantalla, self.nave, state.enemigos)

        self.hud.dibujar(
            self.pantalla,
            self.nave,
            self.habilidades,
            state.nivel,
            state.puntos,
        )

        if state.estado == "JUEGO" and self.tipo_nivel == "esquiva":
            minutos: int = int(state.timer_esquiva) // 60
            segundos: int = int(state.timer_esquiva) % 60
            texto_timer: str = f"MODO ESQUIVA - {minutos:02d}:{segundos:02d}"
            color_timer: tuple[int, int, int] = c.NEON_BLANCO
            if state.timer_esquiva < 10:
                if (ta // 500) % 2 == 0:
                    color_timer = c.NEON_ROJO if hasattr(c, "NEON_ROJO") else c.NEON_AMARILLO
                else:
                    color_timer = c.NEON_BLANCO
            u.F_TITULO.blit_c(self.pantalla, texto_timer, c.ANCHO // 2, 45, color_timer)

        self.notificaciones.dibujar(self.pantalla)

        if state.estado == "PAUSA":
            self.renderer.dibujar_overlay_pausa(self.pantalla)
            y: int = c.ALTO // 2 - 150
            for linea in u.F_TITULO.wrap("SISTEMA EN PAUSA", int(c.ANCHO * 0.8)):
                u.F_TITULO.blit_c(self.pantalla, linea, c.ANCHO // 2, y, c.NEON_VERDE)
                y += u.F_TITULO.alto(linea) + 6
            y += 20
            paso: int = int(u.F_MENU.alto("X") * 2.4)
            for i, opcion in enumerate(state.pausa_opciones):
                yy: int = y + i * paso
                if i == state.pausa_opcion:
                    indicador: str = ">>"
                    label_w: int = u.F_MENU.ancho(opcion)
                    u.F_MENU.blit(
                        self.pantalla,
                        indicador,
                        c.ANCHO // 2 - label_w // 2 - 50,
                        yy,
                        c.NEON_VERDE,
                    )
                    u.F_MENU.blit_c(self.pantalla, opcion, c.ANCHO // 2, yy, c.NEON_VERDE)
                else:
                    u.F_MENU.blit_c(
                        self.pantalla, opcion, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO
                    )
            txt_pie: str = (
                "ARRIBA / ABAJO : MOVER   |   ENTER : SELECCIONAR   |   ESC / P : REANUDAR"
            )
            y_pie: int = c.ALTO - u.F_HUD.alto(txt_pie) - 12
            u.F_HUD.blit_c(self.pantalla, txt_pie, c.ANCHO // 2, y_pie, c.UI_TEXTO_ATENUADO)
