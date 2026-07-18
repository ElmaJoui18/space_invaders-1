"""Smoke test del juego en modo headless (sin display).

Se puede ejecutar con `pytest` o directamente con `python test_sanity.py`.
El entorno SDL se fuerza a dummy ANTES de importar pygame.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import core.game
import main
import alien
import balas
import constantes as c
import utilidades as u
from game_state import state


def kd(unicode="", key=0):
    return pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode)


def test_imports():
    assert core.game is not None
    assert main is not None
    assert callable(main.main)


def test_game_smoke_3_frames():
    g = core.game.Game()
    g.run(max_frames=3)
    assert True


def test_dev_menu_password():
    g = core.game.Game()
    md = g.menu_desarrollador
    md.resetear()
    for ch in "urabe10":
        md.manejar_evento(kd(unicode=ch))
    r = md.manejar_evento(kd(key=pygame.K_RETURN))
    assert r is None, "password debe pasar a SELECT_LEVEL"
    assert md.estado == "SELECT_LEVEL"
    r = md.manejar_evento(kd(key=pygame.K_RETURN))
    assert r is None, "SELECT_LEVEL debe pasar a DEV_MENU"
    assert md.estado == "DEV_MENU"
    for _ in range(4):
        md.manejar_evento(kd(key=pygame.K_DOWN))
    assert md.opciones_dev[md.opcion_seleccionada] == "INICIAR JUEGO"
    res = md.manejar_evento(kd(key=pygame.K_RETURN))
    assert isinstance(res, str) and res.startswith("JUGAR_DEV:"), res
    partes = res.split(":")
    assert len(partes) == 3, res
    nivel = int(partes[1])
    modo = partes[2]
    assert 1 <= nivel <= 100, res
    assert modo in ("normal", "esquiva", "endless"), res


def test_balas_misil_y_cohete_sin_crash():
    """Regresión: misil/cohete no deben lanzar UnboundLocalError."""
    u.reset_juego()
    state.jefe["activo"] = False
    state.nodriza_activa = False

    def _enemy(x, y, hp=10, tipo="comun"):
        class _E:
            pass
        e = _E()
        e.rect = pygame.Rect(x, y, c.E_A, c.E_B)
        e.hp = hp
        e.tipo = tipo
        e.ctrl = {}
        return e

    nave_rect = pygame.Rect(c.ANCHO // 2, c.ALTO - 80, c.NAVE_A, c.NAVE_B)
    for tipo in ("misil", "rocket", "mini_misil"):
        state.enemigos = [_enemy(200, 100), _enemy(260, 100)]
        state.balas = [[pygame.Rect(230, 110, 12, 28), 0, -8, tipo]]
        balas.actualizar_balas(pygame.time.get_ticks(), nave_rect, None)
    assert True


if __name__ == "__main__":
    test_imports()
    test_game_smoke_3_frames()
    test_dev_menu_password()
    test_balas_misil_y_cohete_sin_crash()
    print("SANITY OK")
