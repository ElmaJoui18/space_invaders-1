import random
from typing import Any

import pygame

import constantes as c
import utilidades as u
from game_state import state


class ClimateSystem:
    """Gestiona el clima/entorno del nivel (niebla, meteoritos, asteroides)."""

    def __init__(self) -> None:
        self.meteoritos: list[dict[str, Any]] = []
        self.asteroides: list[dict[str, Any]] = []
        self.fragmentos: list[dict[str, Any]] = []

    def actualizar(self, ta: int, dt: float, nave_rect: Any) -> None:
        fade_speed = 1.0 / 1.0
        if state.clima_fade_dir > 0:
            state.clima_alpha_actual = min(1.0, state.clima_alpha_actual + fade_speed * dt)
        elif state.clima_fade_dir < 0:
            state.clima_alpha_actual = max(0.0, state.clima_alpha_actual - fade_speed * dt)
            if state.clima_alpha_actual <= 0.0:
                state.clima_activo = None
                state.clima_fade_dir = 0
                self.limpiar()

        if state.nivel >= 5 and state.modo_actual not in (
            "boss_rush",
            "time_attack",
            "challenge",
        ):
            if (
                state.clima_activo is None
                and state.clima_alpha_actual <= 0.0
                and random.random() < 0.003 * dt
            ):
                clima = random.choice(["niebla", "meteoritos", "asteroides"])
                state.clima_activo = clima
                state.clima_duracion = random.randint(15000, 30000)
                state.clima_timer = ta + state.clima_duracion
                state.clima_alpha_actual = 0.0
                state.clima_fade_dir = 1
                if clima == "meteoritos":
                    self.meteoritos = []
                elif clima == "asteroides":
                    self.asteroides = []
                    self.fragmentos = []

        if state.clima_activo and ta > state.clima_timer and state.clima_fade_dir == 0:
            state.clima_fade_dir = -1

        if state.clima_activo == "meteoritos":
            self._actualizar_meteoritos(nave_rect)
        elif state.clima_activo == "asteroides":
            self._actualizar_asteroides(nave_rect)

        self._actualizar_fragmentos(nave_rect)

    def _actualizar_meteoritos(self, nave_rect: Any) -> None:
        if random.random() < 0.08 and len(self.meteoritos) < 6:
            x = random.randint(
                int(c.ANCHO * c.MARGEN_X), int(c.ANCHO * (1 - c.MARGEN_X))
            )
            self.meteoritos.append(
                {"rect": pygame.Rect(x, -10, 8, 8), "vy": random.uniform(3.0, 6.0)}
            )

        for m in self.meteoritos[:]:
            m["rect"].y += m["vy"]

            if nave_rect and m["rect"].colliderect(nave_rect):
                state.vidas -= 1
                u.trigger_screen_shake(8, 200)
                u.trigger_flash((255, 100, 50), 80)
                self.meteoritos.remove(m)
                continue

            hit = False
            for e in state.enemigos[:]:
                if m["rect"].colliderect(e.rect):
                    e.hp -= 5
                    if e.hp <= 0:
                        state.enemigos.remove(e)
                    hit = True
                    break
            if hit:
                self.meteoritos.remove(m)
                continue

            if m["rect"].y > c.ALTO + 20:
                self.meteoritos.remove(m)

    def _actualizar_asteroides(self, nave_rect: Any) -> None:
        if random.random() < 0.04 and len(self.asteroides) < 4:
            x = random.randint(
                int(c.ANCHO * c.MARGEN_X) + 20,
                int(c.ANCHO * (1 - c.MARGEN_X)) - 40,
            )
            radio = random.randint(10, 16)
            self.asteroides.append(
                {
                    "rect": pygame.Rect(x - radio, -radio * 2, radio * 2, radio * 2),
                    "radio": radio,
                    "vy": random.uniform(1.0, 2.5),
                    "vida": radio,
                }
            )

        for a in self.asteroides[:]:
            a["rect"].y += a["vy"]

            if nave_rect and a["rect"].colliderect(nave_rect):
                state.vidas -= 1
                u.trigger_screen_shake(12, 300)
                u.trigger_flash((150, 150, 150), 100)
                self._romper_asteroide(a)
                self.asteroides.remove(a)
                continue

            if a["rect"].y > c.ALTO - 280:
                self._romper_asteroide(a)
                self.asteroides.remove(a)
                continue

            for e in state.enemigos[:]:
                if a["rect"].colliderect(e.rect):
                    e.hp -= 1
                    if e.hp <= 0:
                        state.enemigos.remove(e)
                    break

    def _romper_asteroide(self, asteroide: dict[str, Any]) -> None:
        radio = asteroide["radio"]
        cx = asteroide["rect"].centerx
        cy = asteroide["rect"].centery
        for _ in range(4):
            fr = random.randint(3, 6)
            fx = cx + random.randint(-radio, radio)
            fy = cy + random.randint(-radio // 2, radio // 2)
            self.fragmentos.append(
                {
                    "rect": pygame.Rect(fx, fy, fr * 2, fr * 2),
                    "radio": fr,
                    "vx": random.uniform(-2, 2),
                    "vy": random.uniform(-1, 3),
                    "vida": 30,
                }
            )

    def _actualizar_fragmentos(self, nave_rect: Any) -> None:
        for f in self.fragmentos[:]:
            f["rect"].x += f["vx"]
            f["rect"].y += f["vy"]
            f["vida"] -= 1

            if nave_rect and f["rect"].colliderect(nave_rect):
                state.vidas -= 1
                u.trigger_screen_shake(4, 100)
                f["vida"] = 0

            if (
                f["vida"] <= 0
                or f["rect"].y > c.ALTO + 20
                or f["rect"].x < -20
                or f["rect"].x > c.ANCHO + 20
            ):
                self.fragmentos.remove(f)

    def dibujar(self, superficie: pygame.Surface, ta: int) -> None:
        alpha = int(255 * state.clima_alpha_actual)
        if alpha <= 0:
            return

        if state.clima_activo == "meteoritos":
            for m in self.meteoritos:
                pygame.draw.circle(
                    superficie, (255, 150, 50, alpha), m["rect"].center, m["rect"].width
                )
                pygame.draw.circle(
                    superficie,
                    (255, 80, 20, alpha),
                    m["rect"].center,
                    m["rect"].width // 2,
                )
        elif state.clima_activo == "asteroides":
            for a in self.asteroides:
                pygame.draw.circle(
                    superficie, (120, 120, 120, alpha), a["rect"].center, a["radio"]
                )
                pygame.draw.circle(
                    superficie,
                    (80, 80, 80, alpha),
                    a["rect"].center,
                    max(1, a["radio"] - 2),
                )
            for f in self.fragmentos:
                pygame.draw.circle(
                    superficie, (100, 100, 100, alpha), f["rect"].center, f["radio"]
                )

    def colisiona_proyectil(self, rect_bala: pygame.Rect) -> bool:
        if state.clima_activo == "meteoritos":
            for m in self.meteoritos[:]:
                if rect_bala.colliderect(m["rect"]):
                    self.meteoritos.remove(m)
                    return True
        elif state.clima_activo == "asteroides":
            for a in self.asteroides[:]:
                if rect_bala.colliderect(a["rect"]):
                    a["vida"] -= 1
                    if a["vida"] <= 0:
                        self._romper_asteroide(a)
                        self.asteroides.remove(a)
                    return True
        return False

    def limpiar(self) -> None:
        self.meteoritos.clear()
        self.asteroides.clear()
        self.fragmentos.clear()
