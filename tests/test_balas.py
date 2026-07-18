import pygame

import constantes as c
import balas
from game_state import state


def _make_enemy(x, y, hp=10, tipo="comun"):
    class _FakeEnemy:
        pass
    e = _FakeEnemy()
    e.rect = pygame.Rect(x, y, c.E_A, c.E_B)
    e.hp = hp
    e.tipo = tipo
    e.ctrl = {}
    return e


def _make_bullet(tipo, x=230, y=110):
    return [pygame.Rect(x, y, 12, 28), 0, -8, tipo]


def _nave_rect():
    return pygame.Rect(c.ANCHO // 2, c.ALTO - 80, c.NAVE_A, c.NAVE_B)


def test_misil_no_unboundlocalerror():
    """Regresión del bug 'misil_daño' UnboundLocalError (balas misil/cohete)."""
    state.enemigos = [_make_enemy(200, 100), _make_enemy(260, 100)]
    state.balas = [_make_bullet("misil")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None)
    assert True


def test_rocket_no_unboundlocalerror():
    state.enemigos = [_make_enemy(200, 100), _make_enemy(260, 100)]
    state.balas = [_make_bullet("rocket")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None)
    assert True


def test_mini_misil_no_unboundlocalerror():
    state.enemigos = [_make_enemy(200, 100)]
    state.balas = [_make_bullet("mini_misil")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None)
    assert True


def test_normal_bullet_kills_enemy():
    e = _make_enemy(200, 100, hp=1, tipo="comun")
    state.enemigos = [e]
    state.balas = [_make_bullet("normal")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None)
    assert e not in state.enemigos
