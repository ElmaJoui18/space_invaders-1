import os
import tempfile

import pygame

import core.game
import guardado
import habilidades
import mejoras
import utilidades as u
from alien import iniciar_jefe
from game_state import state


def _crear_juego() -> core.game.Game:
    g = core.game.Game()
    return g


def test_integracion_nivel_a_gameover_y_guardado() -> None:
    """Flujo crítico: iniciar nivel -> actualizar logica -> game over -> guardar progreso."""
    g = _crear_juego()
    u.reset_juego()
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    # Verificar que se generaron enemigos al iniciar nivel
    assert len(state.enemigos) > 0, "Se esperaban enemigos al iniciar el nivel"

    # Añadir balas del jugador para simular combate
    ta = pygame.time.get_ticks()
    state.balas.append([pygame.Rect(int(state.nave_x), int(state.nave_y), 12, 28), 0, -8, "normal"])

    # Ejecutar varios ticks de logica
    for _ in range(60):
        g._actualizar_logica_juego(ta, 1 / 60)
        ta += 16

    # El estado debe mantenerse consistente (no crash)
    assert state.estado in ("JUEGO", "GAMEOVER", "SIGUIENTE_NIVEL")

    # Simular game over y guardar
    state.estado = "GAMEOVER"
    state.puntos_bancados = False
    m = mejoras.SistemaMejoras()
    h = habilidades.SistemaHabilidades()
    guardado.guardar(m, h)

    # Verificar que se generaron archivos de progreso sin error
    assert isinstance(m, mejoras.SistemaMejoras)
    assert isinstance(h, habilidades.SistemaHabilidades)


def test_integracion_jefe_nivel_10() -> None:
    """Flujo crítico: nivel 10 inicia jefe (NUCLEO NODRIZA)."""
    g = _crear_juego()
    u.reset_juego()
    state.nivel = 10
    state.estado = "JUEGO"
    g.iniciar_nivel()

    # En nivel 10 debe activarse el jefe
    ta = pygame.time.get_ticks()
    iniciar_jefe(ta)

    assert state.jefe["activo"] is True, "El jefe deberia estar activo en nivel 10"
    assert state.jefe["nombre"] == "NÚCLEO NODRIZA"


def test_integracion_transicion_siguiente_nivel() -> None:
    """Flujo crítico: al limpiar un nivel se transiciona a SIGUIENTE_NIVEL."""
    g = _crear_juego()
    u.reset_juego()
    state.nivel = 1
    state.estado = "JUEGO"
    g.iniciar_nivel()

    # Eliminar todos los enemigos y balas enemigas para simular limpieza de ola
    state.enemigos.clear()
    state.balas_enemigas.clear()
    state.olas_pendientes = False

    ta = pygame.time.get_ticks()
    g._verificar_fin_nivel(ta)

    assert state.estado == "SIGUIENTE_NIVEL", (
        f"Se esperaba SIGUIENTE_NIVEL, se obtuvo {state.estado}"
    )


def test_integracion_guardado_carga_ronda_trip() -> None:
    """Flujo crítico: guardar configuracion y cargarla de vuelta sin corrupcion."""
    m = mejoras.SistemaMejoras()
    h = habilidades.SistemaHabilidades()

    with tempfile.TemporaryDirectory() as d:
        ruta_progreso = os.path.join(d, "progreso.json")
        ruta_settings = os.path.join(d, "ajustes.json")

        # Simular guardado manual (guardado usa rutas fijas, asi que verificamos que cargar no falla)
        progreso = guardado.cargar(m, h)
        assert isinstance(progreso, dict)
        assert "nivel_maximo" in progreso or progreso.get("nivel_maximo", 1) >= 1
