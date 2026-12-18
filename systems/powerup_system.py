from typing import Any

import pygame

import constantes as c
import utilidades as u
from game_state import state


class PowerupSystem:
    """Gestiona la lógica de actualización y activación de powerups."""

    POWERUP_HANDLERS: dict[str, Any] = {
        "escudo": lambda pu, h: _activar_escudo(pu, "escudo", h),
        "triple_shot": lambda pu, h: _activar_triple_shot(pu, h),
        "speed_boost": lambda pu, h: _activar_speed_boost(pu, h),
    }

    # Fuente única de verdad: constantes.COLOR_POWERUP (T11).
    @classmethod
    def obtener_color(cls, tipo: str) -> tuple[int, int, int]:
        return c.COLOR_POWERUP.get(tipo, c.NEON_MAGENTA)

    @classmethod
    def activar(cls, pu: list[Any], habilidades: Any) -> None:
        tipo = pu[1]
        handler = cls.POWERUP_HANDLERS.get(tipo)
        if handler:
            handler(pu, habilidades)
        pc = cls.obtener_color(tipo)
        u.spawn_particles(
            pu[0].centerx, pu[0].centery, 12, -4, 4, -4, 4, 15, 25, pc
        )

    @classmethod
    def actualizar(
        cls, dt: float, nave_rect: Any, ta: int, habilidades: Any
    ) -> None:
        if not nave_rect:
            return
        for pu in state.powerups[:]:
            pu[0].y += 3
            dx = nave_rect.centerx - pu[0].centerx
            if abs(dx) > 2:
                pu[0].x += int(dx * 0.035)
            if pu[0].colliderect(nave_rect):
                cls.activar(pu, habilidades)
                state.powerups.remove(pu)
            elif pu[0].y > c.ALTO:
                state.powerups.remove(pu)


def _activar_escudo(pu: Any, tipo: str, habilidades: Any = None) -> None:
    state.escudo_activo = True
    state.tipo_escudo = tipo
    state.escudo_timer_fin = pygame.time.get_ticks() + c.escudo_duracion


def _activar_triple_shot(pu: Any, habilidades: Any = None) -> None:
    state.triple_shot_activo = True
    state.triple_shot_timer_fin = pygame.time.get_ticks() + c.triple_shot_duracion
    if state.arma_actual != "normal":
        state.arma_actual = "normal"


def _activar_speed_boost(pu: Any, habilidades: Any = None) -> None:
    state.speed_boost_activo = True
    state.speed_boost_timer_fin = pygame.time.get_ticks() + c.speed_boost_duracion


def activar_pendientes(habilidades: Any) -> None:
    """Función vacía - no hay powerups pendientes en el sistema simplificado."""
    pass
