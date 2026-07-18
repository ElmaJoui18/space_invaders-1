import pygame
import constantes as c
import utilidades as u
from game_state import state


class PowerupSystem:
    """Gestiona la lógica de actualización y activación de powerups."""

    POWERUP_HANDLERS = {
        "homing": lambda pu, h: setattr(state, 'timer_homing_fin', pygame.time.get_ticks() + 5000),
        "misil": lambda pu, h: _manejar_misil(pu, h),
        "escudo": lambda pu, h: _activar_escudo(pu, "escudo", h),
        "escudo_front": lambda pu, h: _activar_escudo(pu, "escudo_front", h),
        "escudo_sides": lambda pu, h: _activar_escudo(pu, "escudo_sides", h),
        "escudo_round": lambda pu, h: _activar_escudo(pu, "escudo_round", h),
        "triple_shot": lambda pu, h: _activar_triple_shot(pu, h),
        "auto_cannon": lambda pu, h: _activar_auto_cannon(pu, h),
        "speed_boost": lambda pu, h: _activar_speed_boost(pu, h),
        "motor_base": lambda pu, h: _activar_motor(pu, "base", h),
        "motor_burst": lambda pu, h: _activar_motor(pu, "burst", h),
        "motor_pulse": lambda pu, h: _activar_motor(pu, "pulse", h),
        "motor_supercharged": lambda pu, h: _activar_motor(pu, "supercharged", h),
    }

    # Fuente única de verdad: constantes.COLOR_POWERUP (T11).
    @classmethod
    def obtener_color(cls, tipo):
        return c.COLOR_POWERUP.get(tipo, c.NEON_MAGENTA)

    @classmethod
    def activar(cls, pu, habilidades):
        tipo = pu[1]
        handler = cls.POWERUP_HANDLERS.get(tipo)
        if handler:
            handler(pu, habilidades)
        pc = cls.obtener_color(tipo)
        u.spawn_particles(pu[0].centerx, pu[0].centery, 12, -4, 4, -4, 4, 15, 25, pc)

    @classmethod
    def actualizar(cls, dt, nave_rect, ta, habilidades):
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


def _manejar_misil(pu, habilidades):
    state.municion_misil += 1
    if state.arma_actual != "big_space_gun" and habilidades.arma_big_space_gun:
        state.arma_actual = "big_space_gun"


def _activar_escudo(pu, tipo, habilidades=None):
    state.escudo_activo = True
    state.tipo_escudo = tipo
    state.escudo_timer_fin = pygame.time.get_ticks() + c.escudo_duracion


def _activar_triple_shot(pu, habilidades=None):
    state.triple_shot_activo = True
    state.triple_shot_timer_fin = pygame.time.get_ticks() + c.triple_shot_duracion
    if state.arma_actual != "normal":
        state.arma_actual = "normal"


def _activar_auto_cannon(pu, habilidades):
    state.municion_auto_cannon += 30
    if habilidades.arma_auto_cannon:
        state.arma_actual = "auto_cannon"


def _activar_speed_boost(pu, habilidades=None):
    state.speed_boost_activo = True
    state.speed_boost_timer_fin = pygame.time.get_ticks() + c.speed_boost_duracion


def _activar_motor(pu, tipo, habilidades=None):
    state.tipo_motor = tipo
    state.motor_timer_fin = pygame.time.get_ticks() + 15000
