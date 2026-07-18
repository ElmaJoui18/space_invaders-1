import pygame

import core.game
import utilidades as u
import balas
from game_state import state


def test_gameplay_update_path_no_crash():
    """Ejercita el bucle de actualizacion real (no solo el menu)."""
    g = core.game.Game()
    g.tipo_nivel = "normal"
    u.reset_juego()
    state.nivel = 1
    g.iniciar_nivel()
    state.estado = "JUEGO"
    # Balas que antes rompian (cohete/misil) + una normal.
    state.balas.append([pygame.Rect(int(state.nave_x), int(state.nave_y), 12, 28), 0, -8, "rocket"])
    state.balas.append([pygame.Rect(int(state.nave_x), int(state.nave_y), 12, 28), 0, -8, "misil"])
    for _ in range(30):
        ta = pygame.time.get_ticks()
        g._actualizar_logica_juego(ta, 1 / 60)
    assert True
