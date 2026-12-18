import random
from typing import Any

import pygame

import constantes as c


class ParallaxLayer:
    """Una capa de estrellas con velocidad y tamaño propios para efecto parallax."""

    def __init__(
        self,
        num_stars: int,
        speed_range: tuple[float, float],
        size_range: tuple[int, int],
        colors: list[tuple[int, int, int]],
    ) -> None:
        self.stars: list[list[Any]] = []
        self.speed_range = speed_range
        self.size_range = size_range
        self.colors = colors
        for _ in range(num_stars):
            self.stars.append(self._crear_estrella())

    def _crear_estrella(self, x: int | None = None, y: int | None = None) -> list[Any]:
        size = random.randint(self.size_range[0], self.size_range[1])
        speed = random.uniform(self.speed_range[0], self.speed_range[1])
        color = random.choice(self.colors)
        if x is None:
            x = random.randint(0, c.ANCHO)
        if y is None:
            y = random.randint(0, c.ALTO)
        return [x, y, size, color, speed]

    def actualizar(self, dt: float) -> None:
        for star in self.stars:
            star[1] += star[4] * dt * 60
            if star[1] > c.ALTO:
                star[1] = 0
                star[0] = random.randint(0, c.ANCHO)

    def dibujar(self, surface: pygame.Surface, area: pygame.Rect | None = None) -> None:
        for star in self.stars:
            x, y, size, color, _ = star
            if area is not None:
                if not area.collidepoint(x, y):
                    continue
            if size <= 2:
                pygame.draw.rect(surface, color, (int(x), int(y), size, size))
            else:
                pygame.draw.circle(surface, color, (int(x), int(y)), size // 2)


class ParallaxStarfield:
    """Administra múltiples capas de parallax para el fondo."""

    def __init__(self) -> None:
        self.layers: list[ParallaxLayer] = [
            ParallaxLayer(
                80, (0.05, 0.15), (1, 2), [(60, 70, 90), (80, 90, 110), (50, 60, 80)]
            ),
            ParallaxLayer(
                50,
                (0.15, 0.35),
                (1, 2),
                [(100, 110, 130), (120, 130, 150), (90, 100, 120)],
            ),
            ParallaxLayer(
                30,
                (0.35, 0.7),
                (2, 3),
                [(160, 170, 190), (180, 190, 210), (140, 150, 170)],
            ),
        ]

    def actualizar(self, dt: float) -> None:
        for layer in self.layers:
            layer.actualizar(dt)

    def dibujar(self, surface: pygame.Surface, area: pygame.Rect | None = None) -> None:
        for layer in self.layers:
            layer.dibujar(surface, area)
