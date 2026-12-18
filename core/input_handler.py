"""Manejo de eventos de pygame y transiciones de menú/UI.

Extraído de ``core.game.Game`` (mantenido verbatim, solo se accede al estado a
través de ``self.g``). ``Game`` sigue siendo el dueño de la instancia y
delega aquí el despacho de eventos.
"""

import random
import sys
from typing import Any

import pygame

import audio
import constantes as c
import guardado
import jugador
import utilidades as u
from galeria import GaleriaEnemigos, GaleriaEventos, GaleriaFaccion, GaleriaNave, MenuGaleria


class InputHandler:
    """Despacha eventos de pygame según el estado actual del juego."""

    def __init__(self, game: Any) -> None:
        self.g: Any = game

    # ------------------------------------------------------------------ #
    #  Menú / UI
    # ------------------------------------------------------------------ #
    def manejar_eventos_menu(self, ev: pygame.event.Event) -> bool:
        if self.g.state.estado == "MENU_HABILIDADES":
            if self.g.skill_tree.handle_input(ev):
                self.g.state.estado = "MENU"
            return True
        if self.g.state.estado == "AJUSTES":
            res: str | None = self.g.settings_menu.manejar_evento(ev)
            if res == "BACK":
                new_set: dict[str, Any] = self.g.settings_menu.get_settings()
                guardado.guardar_settings(new_set)
                from utilidades import apply_settings

                apply_settings(new_set)
                audio.audio.set_music_volume(
                    new_set.get("music_volume", audio.audio.musica_volumen)
                )
                audio.audio.set_sfx_volume(new_set.get("sfx_volume", audio.audio.sfx_volumen))
                self.g.settings = new_set
                self.g.state.estado = "MENU"
            return True
        if self.g.state.estado == "MODOS_ESPECIALES":
            self.g.modos_especiales_menu.nivel_maximo = self.g.state.nivel_maximo
            res = self.g.modos_especiales_menu.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "MENU"
            elif res in ["ENDLESS", "ESQUIVA", "BOSS_RUSH", "TIME_ATTACK", "CHALLENGE"]:
                u.reset_juego()
                self.g.nave = jugador.Nave(self.g.mejoras, self.g.habilidades)
                self.g.state.nivel = 1
                self.g.state.puntos = 0
                if res == "BOSS_RUSH":
                    self.g.state.nivel = 10
                    self.g.state.boss_rush_contador = 0
                elif res == "TIME_ATTACK":
                    self.g.state.time_attack_inicio = pygame.time.get_ticks()
                elif res == "CHALLENGE":
                    self.g.state.challenge_objetivo = random.choice(
                        ["no_damage", "speed_kills", "only_homming"]
                    )
                elif res == "ESQUIVA":
                    self.g.state.time_attack_inicio = pygame.time.get_ticks()
                self.g.iniciar_nivel(modo=res.lower())
                self.g.state.estado = "JUEGO"
            return True
        if self.g.state.estado == "MENU_DEV":
            self.g.menu_desarrollador.actualizar()
            res = self.g.menu_desarrollador.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "MENU"
            elif res == "GALERIA":
                self.g.menu_galeria = MenuGaleria()
                self.g.state.estado = "GALERIA"
            elif isinstance(res, str) and res.startswith("JUGAR_DEV:"):
                partes: list[str] = res.split(":")
                nivel: int = int(partes[1])
                modo: str = partes[2] if len(partes) > 2 else "normal"
                u.reset_juego()
                self.g.nave = jugador.Nave(self.g.mejoras, self.g.habilidades)
                self.g.state.nivel = nivel
                self.g.state.puntos = 0
                if getattr(self.g.menu_desarrollador, "inmortalidad_activada", False):
                    self.g.state.invencible = True
                    self.g.state.vidas = 999
                if getattr(self.g.menu_desarrollador, "habilidades_max", False):
                    self.g.state.habilidades_desbloqueadas = True
                puntos_extra: int = getattr(self.g.menu_desarrollador, "puntos_extra", 0)
                if puntos_extra:
                    self.g.state.puntos += puntos_extra
                self.g.iniciar_nivel(modo)
                self.g.state.estado = "JUEGO"
            return True
        if self.g.state.estado == "GALERIA":
            if self.g.menu_galeria is None:
                self.g.menu_galeria = MenuGaleria()
            res = self.g.menu_galeria.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "MENU_DEV"
                self.g.menu_galeria = None
            elif res == "GALERIA_ENEMIGOS":
                self.g.galeria_enemigos = GaleriaEnemigos()
                self.g.state.estado = "GALERIA_ENEMIGOS"
            elif res == "GALERIA_EVENTOS":
                self.g.galeria_eventos = GaleriaEventos()
                self.g.state.estado = "GALERIA_EVENTOS"
            elif res == "GALERIA_NAVE":
                self.g.galeria_nave = GaleriaNave()
                self.g.state.estado = "GALERIA_NAVE"
            return True
        if self.g.state.estado == "GALERIA_ENEMIGOS":
            if self.g.galeria_enemigos is None:
                self.g.galeria_enemigos = GaleriaEnemigos()
            res = self.g.galeria_enemigos.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "GALERIA"
                self.g.galeria_enemigos = None
            elif isinstance(res, str) and res.startswith("FACCION:"):
                faccion: str = res.split(":", 1)[1]
                self.g.galeria_faccion = GaleriaFaccion(faccion)
                self.g.state.estado = "GALERIA_FACCION"
            return True
        if self.g.state.estado == "GALERIA_FACCION":
            if self.g.galeria_faccion is None:
                self.g.galeria_faccion = GaleriaFaccion("KLAED")
            res = self.g.galeria_faccion.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "GALERIA_ENEMIGOS"
                self.g.galeria_faccion = None
            return True
        if self.g.state.estado == "GALERIA_EVENTOS":
            if self.g.galeria_eventos is None:
                self.g.galeria_eventos = GaleriaEventos()
            res = self.g.galeria_eventos.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "GALERIA"
                self.g.galeria_eventos = None
            return True
        if self.g.state.estado == "GALERIA_NAVE":
            if self.g.galeria_nave is None:
                self.g.galeria_nave = GaleriaNave()
            res = self.g.galeria_nave.manejar_evento(ev)
            if res == "BACK":
                self.g.state.estado = "GALERIA"
                self.g.galeria_nave = None
            return True
        if self.g.state.estado == "TIENDA":
            res = self.g.tienda.manejar_evento(ev)
            if res == "siguiente":
                self.g.tienda.aplicar_mejoras()
                self.g.state.nivel += 1
                if self.g.state.nivel > self.g.state.nivel_maximo:
                    self.g.state.nivel_maximo = self.g.state.nivel
                self.g.iniciar_nivel()
                self.g.state.estado = "JUEGO"
            return True
        return False

    # ------------------------------------------------------------------ #
    #  Teclado
    # ------------------------------------------------------------------ #
    def manejar_keydown(self, ev: pygame.event.Event) -> bool | None:
        ta: int = pygame.time.get_ticks()
        if self.g.state.estado == "MENU":
            accion: str | None = self.g.menu_principal.manejar_evento(ev)
            if accion == "JUGAR":
                self.g.tipo_nivel = "normal"
                u.reset_juego()
                self.g.nave = jugador.Nave(self.g.mejoras, self.g.habilidades)
                self.g.iniciar_nivel()
                self.g.state.estado = "JUEGO"
            elif accion == "MODOS_ESPECIALES":
                self.g.state.estado = "MODOS_ESPECIALES"
            elif accion == "TUTORIAL":
                self.g.state.estado = "TUTORIAL"
            elif accion == "MENU_HABILIDADES":
                self.g.state.estado = "MENU_HABILIDADES"
            elif accion == "AJUSTES":
                self.g.state.estado = "AJUSTES"
            elif accion == "MENU_DEV":
                self.g.menu_desarrollador.resetear()
                self.g.state.estado = "MENU_DEV"
            elif accion == "SALIR":
                guardado.guardar(self.g.mejoras, self.g.habilidades)
                pygame.quit()
                sys.exit()
        elif self.g.state.estado == "TUTORIAL":
            if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.g.state.estado = "MENU"
        elif self.g.state.estado == "GAMEOVER":
            if ev.key == pygame.K_SPACE:
                u.reset_juego()
                from alien import generar_escudos, inicializar_enemigos

                generar_escudos()
                inicializar_enemigos(self.g.state.nivel)
                self.g.state.estado = "MENU"
        elif self.g.state.estado == "SIGUIENTE_NIVEL":
            if ev.key == pygame.K_RETURN:
                if self.g.tipo_nivel in ["normal", "esquiva"] and self.g.state.nivel < 100:
                    self.g.tienda.abrir()
                    self.g.state.estado = "TIENDA"
                else:
                    self.g.state.nivel += 1
                    if self.g.state.nivel > self.g.state.nivel_maximo:
                        self.g.state.nivel_maximo = self.g.state.nivel
                    self.g.iniciar_nivel()
                    self.g.state.estado = "JUEGO"
        elif self.g.state.estado == "JUEGO":
            if ev.key in (pygame.K_p, pygame.K_ESCAPE):
                self.g.state.estado = "PAUSA"
            elif ev.key == pygame.K_1:
                if len(self.g.state.ranuras_powerups) > 0:
                    powerup_tipo: Any = self.g.state.ranuras_powerups.pop(0)
                    if isinstance(powerup_tipo, dict) and powerup_tipo.get("bloqueado"):
                        self.g.state.ranuras_powerups.insert(0, powerup_tipo)
                    else:
                        self.g.state.powerups.append(
                            [
                                pygame.Rect(
                                    self.g.state.nave_x + c.NAVE_A // 2 - 16,
                                    self.g.state.nave_y + 10,
                                    32,
                                    32,
                                ),
                                powerup_tipo,
                            ]
                        )
            elif ev.key == pygame.K_2:
                if len(self.g.state.ranuras_powerups) > 1:
                    powerup_tipo = self.g.state.ranuras_powerups.pop(1)
                    if isinstance(powerup_tipo, dict) and powerup_tipo.get("bloqueado"):
                        self.g.state.ranuras_powerups.insert(1, powerup_tipo)
                    else:
                        self.g.state.powerups.append(
                            [
                                pygame.Rect(
                                    self.g.state.nave_x + c.NAVE_A // 2 - 16,
                                    self.g.state.nave_y + 10,
                                    32,
                                    32,
                                ),
                                powerup_tipo,
                            ]
                        )
            elif ev.key == pygame.K_g:
                if (
                    len(self.g.state.powerups) > 0
                    and len(self.g.state.ranuras_powerups) < c.max_ranuras
                ):
                    pu_rect, pu_tipo = self.g.state.powerups[0]
                    self.g.state.ranuras_powerups.append(pu_tipo)
                    self.g.state.powerups.pop(0)
            elif ev.key == pygame.K_0:
                self.g.state.arma_actual = "normal"
            elif ev.key == pygame.K_b and self.g.habilidades.batallon:
                if self.g.habilidades.usar_batallon(self.g.state.puntos):
                    self.g.state.puntos -= self.g.habilidades.costo_activacion
                    for dx in (-24, -16, -8, 0, 8, 16, 24):
                        self.g.state.balas.append(
                            [
                                pygame.Rect(
                                    self.g.state.nave_x + c.NAVE_A // 2 - 4 + dx,
                                    self.g.state.nave_y,
                                    12,
                                    28,
                                ),
                                dx,
                                -c.BALA_V,
                                "normal",
                            ]
                        )
                    audio.audio.play("shoot")
            elif (
                ev.key == pygame.K_UP
                and self.g.habilidades.fuego_concentrado
                and self.g.habilidades.fuego_concentrado_cooldown <= 0
            ):
                self.g.state.cargando_fuego_concentrado = True
            elif (
                ev.key == pygame.K_u
                and self.g.habilidades.ultimate_barra >= 100.0
                and self.g.habilidades.ultimate_cooldown <= 0
            ):
                ultimates_disponibles: list[str] = []
                if self.g.habilidades.barrido_cosmico:
                    ultimates_disponibles.append("barrido_cosmico")
                if self.g.habilidades.escudo_absoluto:
                    ultimates_disponibles.append("escudo_absoluto")
                if self.g.habilidades.tormenta_misiles:
                    ultimates_disponibles.append("tormenta_misiles")
                if ultimates_disponibles:
                    self.g.habilidades.usar_ultimate(ultimates_disponibles[0])
                    audio.audio.play("levelup")
            elif ev.key == pygame.K_SPACE and self.g.tipo_nivel != "esquiva":
                self.g._disparar(ta)
        elif self.g.state.estado == "PAUSA":
            if ev.key == pygame.K_UP:
                self.g.state.pausa_opcion = (self.g.state.pausa_opcion - 1) % len(
                    self.g.state.pausa_opciones
                )
            elif ev.key == pygame.K_DOWN:
                self.g.state.pausa_opcion = (self.g.state.pausa_opcion + 1) % len(
                    self.g.state.pausa_opciones
                )
            elif ev.key == pygame.K_RETURN:
                opcion: str = self.g.state.pausa_opciones[self.g.state.pausa_opcion]
                if opcion == "REANUDAR":
                    self.g.state.estado = "JUEGO"
                elif opcion == "MENU PRINCIPAL":
                    self.g.state.balas.clear()
                    self.g.state.powerups.clear()
                    self.g.state.balas_enemigas.clear()
                    self.g.state.particulas.clear()
                    self.g.state.damage_numbers.clear()
                    self.g.state.enemigos.clear()
                    self.g.state.escudos.clear()
                    self.g.state.nodriza_activa = False
                    self.g.state.jefe["activo"] = False
                    self.g.state.estado = "MENU"
                elif opcion == "SALIR":
                    guardado.guardar(self.g.mejoras, self.g.habilidades)
                    pygame.quit()
                    sys.exit()
            elif ev.key in (pygame.K_p, pygame.K_ESCAPE):
                self.g.state.estado = "JUEGO"
            elif ev.key == pygame.K_F3:
                self.g.state.debug_hitboxes = not self.g.state.debug_hitboxes

        return False
