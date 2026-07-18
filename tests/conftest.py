import os

# Forzar drivers headless ANTES de importar pygame (necesario en CI/sin display).
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

import constantes as c
import utilidades as u
from game_state import state


@pytest.fixture(autouse=True)
def _reset_estado():
    """Deja el estado global limpio antes y después de cada test."""
    u.reset_juego()
    state.jefe["activo"] = False
    state.nodriza_activa = False
    state.balas_enemigas.clear()
    state.enemigos.clear()
    yield
    u.reset_juego()
    state.balas_enemigas.clear()
    state.enemigos.clear()
