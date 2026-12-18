"""Gestión de nivel: inicio de nivel, fin de nivel y transiciones de ola.

Extraído de ``core.game.Game`` (mantenido verbatim, accediendo al estado a
través de ``self.g``).
"""

from typing import Any

import pygame

import alien
import audio
import constantes as c
import utilidades as u
from asteroide import Asteroide
from game_state import GameMode


class LevelManager:
    """Coordina el inicio de nivel, el fin de nivel y las transiciones de ola."""

    def __init__(self, game: Any) -> None:
        self.g: Any = game

    def iniciar_nivel(self, modo: str | None = None) -> None:
        self.g.state.balas.clear()
        self.g.state.powerups.clear()
        self.g.state.balas_enemigas.clear()
        self.g.state.particulas.clear()
        self.g.state.damage_numbers.clear()
        self.g.state.nodriza_activa = False
        self.g.state.jefe["activo"] = False
        self.g.state.jefe_derrotado_nivel = False
        self.g.state.enemigos.clear()
        self.g.state.escudos.clear()
        self.g.state.zapper_cd_fin = 0
        self.g.state.rockets_cd_fin = 0
        self.g.mini_jefe_activo = False
        self.g.mini_jefe_derrotado = False
        ta: int = pygame.time.get_ticks()
        if modo is not None:
            self.g.tipo_nivel = modo
        self.g.state.modo_actual = getattr(
            GameMode, self.g.tipo_nivel.upper(), GameMode.NORMAL
        )
        self.g.state.modo_especial = self.g.state.modo_actual != GameMode.NORMAL
        if self.g.state.modo_actual == GameMode.ESQUIVA:
            duracion: int = min(30 + self.g.veces_esquiva * 10, 150)
            self.g.state.timer_esquiva = float(duracion)
            velocidad: float = self.g.velocidad_esquiva()
            self.g.asteroides = [
                Asteroide.crear_desde_borde(max(70.0, velocidad - 60.0), velocidad)
                for _ in range(7)
            ]
            track: str = (
                "esquiva_1" if self.g.state.nivel % 2 == 0 else "esquiva_2"
            )
            if track != audio.musica_actual:
                audio.audio.queue_music(track, -1, 1500)
        else:
            if self.g.state.modo_actual == GameMode.TIME_ATTACK:
                self.g.state.time_attack_tiempo_restante = (
                    self.g.state.time_attack_duracion
                )
            elif self.g.state.modo_actual == GameMode.CHALLENGE:
                self.g.state.challenge_inicio_dano = self.g.state.vidas
                self.g.state.challenge_inicio_tiempo = ta
                self.g.state.challenge_kills = 0
                self.g.state.challenge_cumplido = False
            elif self.g.state.modo_actual == GameMode.BOSS_RUSH:
                self.g.state.nivel = 10
                self.g.state.boss_rush_contador = 0
            self.g.sistema_clima.actualizar(ta, 1 / 60, None)
            if self.g.state.nivel in (36, 66):
                self.g._mostrar_frame_carga("CARGANDO RECURSOS...")
            alien.generar_escudos()
            alien.inicializar_enemigos(self.g.state.nivel)
            if (
                self.g.state.modo_actual == GameMode.BOSS_RUSH
                and self.g.state.nivel % 10 == 0
            ):
                self.g.state.enemigos.clear()
                alien.iniciar_jefe(ta)
            if (
                not self.g.state.modo_especial
                and self.g.state.nivel % 10 != 0
            ):
                alien.generar_eventos_nivel(self.g.state.nivel)
            self.g.state.nivel_inicio_timer = ta
            self.g.state.primera_muerte_nivel = False
            self.g.state.enemigos_iniciales_nivel = len(self.g.state.enemigos)
            self.g.state.timer_esquiva = 0.0
            self.g.asteroides = []
            self.g.nave.x = float(u.calcular_x_nave_centro())
            self.g.nave.y = float(c.ALTO - 80)
            self.g.state.nave_x = int(self.g.nave.x)
            self.g.state.nave_y = int(self.g.nave.y)
            track = self.g.get_track_para_nivel(self.g.state.nivel)
            if track != audio.musica_actual:
                audio.audio.queue_music(track, -1, 1500)

    def _verificar_fin_nivel(self, ta: int) -> None:
        if self.g.state.modo_actual == GameMode.ESQUIVA:
            if self.g.state.timer_esquiva <= 0:
                self.g.state.balas.clear()
                self.g.state.powerups.clear()
                self.g.state.balas_enemigas.clear()
                self.g.state.particulas.clear()
                self.g.state.damage_numbers.clear()
                self.g.state.nodriza_activa = False
                self.g.state.estado = "SIGUIENTE_NIVEL"
        elif self.g.state.modo_actual == GameMode.ENDLESS:
            if (
                len(self.g.state.enemigos) == 0
                and len(self.g.state.balas_enemigas) == 0
                and not self.g.state.jefe["activo"]
            ):
                self.g.state.nivel += 1
                if self.g.state.nivel > self.g.state.nivel_maximo:
                    self.g.state.nivel_maximo = self.g.state.nivel
                alien.inicializar_enemigos(self.g.state.nivel)
                self.g.state.puntos += 500 * self.g.state.nivel
        elif self.g.state.modo_actual == GameMode.BOSS_RUSH:
            if self.g.state.jefe_derrotado_nivel and not self.g.state.jefe["activo"]:
                self.g.state.boss_rush_contador += 1
                if self.g.state.boss_rush_contador >= 10:
                    self.g.state.estado = "SIGUIENTE_NIVEL"
                else:
                    self.g.state.nivel += 10
                    if self.g.state.nivel > 100:
                        self.g.state.nivel = 100
                    self.g.iniciar_nivel(modo=GameMode.BOSS_RUSH)
        elif self.g.state.modo_actual == GameMode.TIME_ATTACK:
            if self.g.state.time_attack_tiempo_restante <= 0:
                self.g.state.estado = "GAMEOVER"
            elif (
                len(self.g.state.enemigos) == 0
                and len(self.g.state.balas_enemigas) == 0
                and not self.g.state.jefe["activo"]
            ):
                bonus: int = int(self.g.state.time_attack_tiempo_restante * 100)
                self.g.state.puntos += bonus
                self.g.state.balas.clear()
                self.g.state.powerups.clear()
                self.g.state.balas_enemigas.clear()
                self.g.state.particulas.clear()
                self.g.state.damage_numbers.clear()
                self.g.state.nodriza_activa = False
                self.g.state.estado = "SIGUIENTE_NIVEL"
        elif self.g.state.modo_actual == GameMode.CHALLENGE:
            cumplido: bool = True
            if self.g.state.challenge_objetivo == "no_damage":
                cumplido = self.g.state.vidas >= self.g.state.challenge_inicio_dano
            elif self.g.state.challenge_objetivo == "speed_kills":
                cumplido = (
                    pygame.time.get_ticks() - self.g.state.challenge_inicio_tiempo
                ) < 30000
            elif self.g.state.challenge_objetivo == "only_homming":
                cumplido = self.g.state.challenge_kills >= 10
            self.g.state.challenge_cumplido = cumplido
            if (
                len(self.g.state.enemigos) == 0
                and len(self.g.state.balas_enemigas) == 0
                and not self.g.state.jefe["activo"]
            ):
                if cumplido:
                    self.g.state.puntos += 5000
                self.g.state.balas.clear()
                self.g.state.powerups.clear()
                self.g.state.balas_enemigas.clear()
                self.g.state.particulas.clear()
                self.g.state.damage_numbers.clear()
                self.g.state.nodriza_activa = False
                self.g.state.estado = "SIGUIENTE_NIVEL"
        else:
            if (
                len(self.g.state.enemigos) == 0
                and len(self.g.state.balas_enemigas) == 0
                and not self.g.state.olas_pendientes
            ):
                if self.g.state.nivel % 10 == 0 and not self.g.state.jefe_derrotado_nivel:
                    if not self.g.state.jefe["activo"]:
                        alien.iniciar_jefe(ta)
                elif not self.g.state.jefe["activo"]:
                    self.g.state.balas.clear()
                    self.g.state.powerups.clear()
                    self.g.state.balas_enemigas.clear()
                    self.g.state.particulas.clear()
                    self.g.state.damage_numbers.clear()
                    self.g.state.nodriza_activa = False
                    self.g.state.estado = "SIGUIENTE_NIVEL"
                    logros_nuevos: list[str] = self.g.sistema_logros.verificar_logros()
                    if logros_nuevos:
                        for logro in logros_nuevos:
                            self.g.notificaciones.agregar(
                                f"🏆 LOGRO: {logro}", c.NEON_AMARILLO, 3000
                            )
