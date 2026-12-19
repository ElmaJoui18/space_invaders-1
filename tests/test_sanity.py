"""Smoke test del juego en modo headless (sin display).

Se ejecuta con `pytest` o directamente con `python test_sanity.py`.
El entorno SDL se fuerza a dummy ANTES de importar pygame.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

import balas  # noqa: E402
import constantes as c  # noqa: E402
import core.game  # noqa: E402
import main  # noqa: E402
import utilidades as u  # noqa: E402
from game_state import state  # noqa: E402


def kd(unicode: str = "", key: int = 0) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode)


def test_imports() -> None:
    assert core.game is not None
    assert main is not None
    assert callable(main.main)
    assert callable(balas.actualizar_balas)


def test_game_smoke_3_frames() -> None:
    g = core.game.Game()
    g.run(max_frames=3)


def test_reset_juego_deja_estado_limpio() -> None:
    # Ensuciar estado a proposito.
    state.puntos = 12345
    state.vidas = 0
    state.balas.append([pygame.Rect(0, 0, 4, 4), 0, 0, "normal"])
    state.balas_enemigas.append([pygame.Rect(0, 0, 4, 4), 0, 0, "normal"])
    state.powerups.append([pygame.Rect(0, 0, 4, 4), "escudo"])
    state.damage_numbers.append([0, 0, "1", 1000, c.NEON_ROJO])

    u.reset_juego()

    assert state.puntos == 0
    assert state.vidas == 3
    assert state.balas == []
    assert state.balas_enemigas == []
    assert state.powerups == []
    assert state.damage_numbers == []
    assert state.jefe["activo"] is False


def test_balas_tipos_sin_crash() -> None:
    """Regresion: todos los tipos de bala actualizan sin lanzar excepcion."""
    nave_rect = pygame.Rect(c.ANCHO // 2, c.ALTO - 80, c.NAVE_A, c.NAVE_B)
    for tipo in (
        "normal",
        "misil",
        "rocket",
        "laser",
        "bomba",
        "mini_misil",
        "homing",
        "concentrado",
        "triple_shot",
    ):
        state.enemigos = []
        state.balas = [[pygame.Rect(230, 110, 12, 28), 0, -8, tipo]]
        balas.actualizar_balas(pygame.time.get_ticks(), nave_rect, None, dt=1 / 60)


def test_bala_normal_destruye_enemigo() -> None:
    e = type("E", (), {})()
    e.rect = pygame.Rect(200, 100, c.E_A, c.E_B)
    e.hp = 1
    e.tipo = "comun"
    e.ctrl = {}
    state.enemigos = [e]
    state.balas = [[pygame.Rect(230, 110, 12, 28), 0, -8, "normal"]]
    balas.actualizar_balas(pygame.time.get_ticks(), pygame.Rect(0, 0, 1, 1), None, dt=1 / 60)
    assert e not in state.enemigos


def test_bala_enemiga_nave_sin_escudo_reduce_vida() -> None:
    u.reset_juego()
    state.vidas = 3
    state.invencible = False
    state.escudo_activo = False
    nave_rect = pygame.Rect(c.ANCHO // 2, c.ALTO - 80, c.NAVE_A, c.NAVE_B)
    state.nave_x = nave_rect.x
    state.nave_y = nave_rect.y
    state.balas_enemigas = [
        [pygame.Rect(nave_rect.centerx, nave_rect.centery, 4, 4), 0, 5, "normal"]
    ]
    balas.actualizar_balas(pygame.time.get_ticks(), nave_rect, None, dt=1 / 60)
    assert state.vidas == 2


def test_bala_enemiga_nave_con_escudo_no_reduce_vida() -> None:
    u.reset_juego()
    state.vidas = 3
    state.invencible = False
    state.escudo_activo = True
    nave_rect = pygame.Rect(c.ANCHO // 2, c.ALTO - 80, c.NAVE_A, c.NAVE_B)
    state.nave_x = nave_rect.x
    state.nave_y = nave_rect.y
    state.balas_enemigas = [
        [pygame.Rect(nave_rect.centerx, nave_rect.centery, 4, 4), 0, 5, "normal"]
    ]
    balas.actualizar_balas(pygame.time.get_ticks(), nave_rect, None, dt=1 / 60)
    assert state.vidas == 3


if __name__ == "__main__":
    test_imports()
    test_game_smoke_3_frames()
    test_reset_juego_deja_estado_limpio()
    test_balas_tipos_sin_crash()
    test_bala_normal_destruye_enemigo()
    test_bala_enemiga_nave_sin_escudo_reduce_vida()
    test_bala_enemiga_nave_con_escudo_no_reduce_vida()
    print("SANITY OK")
