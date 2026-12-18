from typing import Any

import pygame

import balas
import constantes as c
from game_state import state


def _make_enemy(x: float, y: float, hp: int = 10, tipo: str = "comun") -> Any:
    class _FakeEnemy:
        rect: pygame.Rect
        hp: int
        tipo: str
        ctrl: dict[str, Any]

    e = _FakeEnemy()
    e.rect = pygame.Rect(x, y, c.E_A, c.E_B)
    e.hp = hp
    e.tipo = tipo
    e.ctrl = {}
    return e


def _make_bullet(tipo: str, x: float = 230, y: float = 110) -> list[Any]:
    return [pygame.Rect(x, y, 12, 28), 0, -8, tipo]


def _nave_rect() -> pygame.Rect:
    return pygame.Rect(c.ANCHO // 2, c.ALTO - 80, c.NAVE_A, c.NAVE_B)


def test_misil_no_unboundlocalerror() -> None:
    """Regresión del bug 'misil_daño' UnboundLocalError (balas misil/cohete)."""
    state.enemigos = [_make_enemy(200, 100), _make_enemy(260, 100)]
    state.balas = [_make_bullet("misil")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None, dt=1 / 60)
    assert True


def test_rocket_no_unboundlocalerror() -> None:
    state.enemigos = [_make_enemy(200, 100), _make_enemy(260, 100)]
    state.balas = [_make_bullet("rocket")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None, dt=1 / 60)
    assert True


def test_mini_misil_no_unboundlocalerror() -> None:
    state.enemigos = [_make_enemy(200, 100)]
    state.balas = [_make_bullet("mini_misil")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None, dt=1 / 60)
    assert True


def test_normal_bullet_kills_enemy() -> None:
    e = _make_enemy(200, 100, hp=1, tipo="comun")
    state.enemigos = [e]
    state.balas = [_make_bullet("normal")]
    balas.actualizar_balas(pygame.time.get_ticks(), _nave_rect(), None, dt=1 / 60)
    assert e not in state.enemigos
