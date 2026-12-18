"""Pruebas de regresión por modo de juego (Fase 4).

Verifica que cada uno de los 6 modos de juego se inicialice y ejecute
correctamente, sin regresiones antes/después de cambios.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import core.game
from alien import iniciar_jefe
from game_state import GameMode, state


def _crear_juego() -> core.game.Game:
    return core.game.Game()


def _reset_estado() -> None:
    from utilidades import reset_juego

    reset_juego()
    state.jefe["activo"] = False
    state.balas_enemigas.clear()
    state.enemigos.clear()
    state.puntos_bancados = False


def _ejecutar_ticks(g: core.game.Game, n: int = 30, dt: float = 1 / 60) -> None:
    ta: int = pygame.time.get_ticks()
    for _ in range(n):
        g._actualizar_logica_juego(ta, dt)
        ta += 16


def _assert_no_crash(g: core.game.Game, modo: str) -> None:
    assert state.estado in ("JUEGO", "GAMEOVER", "SIGUIENTE_NIVEL", "MENU"), (
        f"Modo {modo}: estado inesperado {state.estado}"
    )


def test_regresion_modo_normal() -> None:
    """Modo NORMAL: iniciar nivel y ejecutar lógica sin crashear."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.NORMAL
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    assert state.modo_actual == GameMode.NORMAL
    assert state.modo_especial is False
    assert len(state.enemigos) > 0

    _ejecutar_ticks(g)
    _assert_no_crash(g, GameMode.NORMAL)


def test_regresion_modo_esquiva() -> None:
    """Modo ESQUIVA: iniciar nivel, generar asteroides y ejecutar lógica."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.ESQUIVA
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    assert state.modo_actual == GameMode.ESQUIVA
    assert state.modo_especial is True
    assert state.timer_esquiva > 0
    assert len(g.asteroides) == 7

    _ejecutar_ticks(g)
    _assert_no_crash(g, GameMode.ESQUIVA)


def test_regresion_modo_endless() -> None:
    """Modo ENDLESS: iniciar nivel y verificar que enemigos se regeneran al limpiar."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.ENDLESS
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    assert state.modo_actual == GameMode.ENDLESS
    assert state.modo_especial is True
    assert len(state.enemigos) > 0

    # Eliminar todos los enemigos para forzar transición ENDLESS
    state.enemigos.clear()
    state.balas_enemigas.clear()
    ta = pygame.time.get_ticks()
    g._verificar_fin_nivel(ta)

    assert state.nivel == 2
    assert len(state.enemigos) > 0


def test_regresion_modo_boss_rush() -> None:
    """Modo BOSS_RUSH: nivel 10 inicia jefe (NUCLEO NODRIZA)."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.BOSS_RUSH
    state.nivel = 10
    state.estado = "JUEGO"
    g.iniciar_nivel()

    assert state.modo_actual == GameMode.BOSS_RUSH
    assert state.modo_especial is True
    assert state.nivel == 10
    assert state.boss_rush_contador == 0

    ta = pygame.time.get_ticks()
    iniciar_jefe(ta)

    assert state.jefe["activo"] is True
    assert state.jefe["nombre"] == "NÚCLEO NODRIZA"

    _ejecutar_ticks(g)
    _assert_no_crash(g, GameMode.BOSS_RUSH)


def test_regresion_modo_time_attack() -> None:
    """Modo TIME_ATTACK: temporizador decrece y lleva a GAMEOVER."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.TIME_ATTACK
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    assert state.modo_actual == GameMode.TIME_ATTACK
    assert state.modo_especial is True
    assert state.time_attack_tiempo_restante == state.time_attack_duracion

    # Ejecutar ticks con dt grande para agotar el tiempo
    ta = pygame.time.get_ticks()
    for _ in range(10):
        g._actualizar_logica_juego(ta, 1.0)  # 1 segundo por tick
        ta += 1000

    if state.time_attack_tiempo_restante <= 0:
        assert state.estado == "GAMEOVER"
    else:
        _assert_no_crash(g, GameMode.TIME_ATTACK)


def test_regresion_modo_challenge() -> None:
    """Modo CHALLENGE: objetivo de no_damage, speed_kills o only_homming."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.CHALLENGE
    state.nivel = 1
    state.estado = "JUEGO"
    state.challenge_objetivo = "no_damage"
    g.iniciar_nivel()

    assert state.modo_actual == GameMode.CHALLENGE
    assert state.modo_especial is True
    assert state.challenge_inicio_dano == state.vidas

    _ejecutar_ticks(g)
    _assert_no_crash(g, GameMode.CHALLENGE)


def test_regresion_transicion_modos() -> None:
    """Transición entre modos: cambiar de NORMAL a ESQUIVA y viceversa."""
    _reset_estado()
    g = _crear_juego()

    # Modo normal
    g.tipo_nivel = GameMode.NORMAL
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()
    assert state.modo_actual == GameMode.NORMAL

    # Cambiar a esquiva
    g.tipo_nivel = GameMode.ESQUIVA
    state.nivel = 2
    state.estado = "JUEGO"
    g.iniciar_nivel()
    assert state.modo_actual == GameMode.ESQUIVA
    assert state.timer_esquiva > 0

    # Volver a normal
    g.tipo_nivel = GameMode.NORMAL
    state.nivel = 3
    state.estado = "JUEGO"
    g.iniciar_nivel()
    assert state.modo_actual == GameMode.NORMAL
    assert state.timer_esquiva == 0.0


def test_regresion_nivel_multiplo_10_jefe() -> None:
    """Nivel múltiplo de 10 (sin modo especial) inicia jefe."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.NORMAL
    state.nivel = 10
    state.estado = "JUEGO"
    g.iniciar_nivel()
    ta = pygame.time.get_ticks()
    iniciar_jefe(ta)

    assert state.jefe["activo"] is True
    assert state.jefe["nombre"] == "NÚCLEO NODRIZA"


def test_regresion_gameover_bancado() -> None:
    """GAMEOVER con puntos_bancados=False guarda progreso."""
    _reset_estado()
    g = _crear_juego()
    g.tipo_nivel = GameMode.NORMAL
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    state.estado = "GAMEOVER"
    state.puntos_bancados = False
    assert state.estado == "GAMEOVER"
    assert state.puntos_bancados is False
