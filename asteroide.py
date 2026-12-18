import math
import os
import random

import pygame

import constantes as c
import utilidades as u


class Asteroide:
    def __init__(
        self,
        x: float | int,
        y: float | int,
        tamaño: int,
        vx: float = 0.0,
        vy: float = 120.0,
    ) -> None:
        self.x: float = float(x)
        self.y: float = float(y)
        self.tamaño: int = max(1, min(3, int(tamaño)))
        self.angulo: float = random.uniform(0, 360)
        self.vel_rotacion: float = random.uniform(-60, 60)
        self.vx: float = float(vx)
        self.vy: float = float(vy)
        self._radio_base: int = 14 + self.tamaño * 6
        self._puntos_relativos: list[tuple[float, float]] = self._generar_puntos()
        self.explotado: bool = False

    @staticmethod
    def crear_desde_borde(
        min_vel: float = 70.0, max_vel: float = 120.0
    ) -> "Asteroide":
        lado: str = random.choice(["top", "left", "right"])
        tamaño: int = random.randint(2, 3)
        x: float
        y: float
        vx: float
        vy: float
        if lado == "top":
            x = random.uniform(0, c.ANCHO)
            y = random.uniform(-220.0, -40.0)
            vx = random.uniform(-30.0, 30.0)
            vy = random.uniform(min_vel, max_vel)
        elif lado == "left":
            x = random.uniform(-220.0, -40.0)
            y = random.uniform(0, c.ALTO * 0.65)
            vx = random.uniform(min_vel, max_vel)
            vy = random.uniform(-30.0, 30.0)
        else:
            x = random.uniform(c.ANCHO + 40.0, c.ANCHO + 220.0)
            y = random.uniform(0, c.ALTO * 0.65)
            vx = random.uniform(-max_vel, -min_vel)
            vy = random.uniform(-30.0, 30.0)
        return Asteroide(x, y, tamaño, vx=vx, vy=vy)

    def _generar_puntos(self) -> list[tuple[float, float]]:
        puntos: list[tuple[float, float]] = []
        for i in range(8):
            ang: float = math.radians(i * 45)
            radio: float = self._radio_base * random.uniform(0.75, 1.15)
            px: float = math.cos(ang) * radio
            py: float = math.sin(ang) * radio
            puntos.append((px, py))
        return puntos

    def get_points(self) -> list[tuple[float, float]]:
        ang: float = math.radians(self.angulo)
        cos_a: float = math.cos(ang)
        sin_a: float = math.sin(ang)
        puntos: list[tuple[float, float]] = []
        for px, py in self._puntos_relativos:
            rx: float = px * cos_a - py * sin_a
            ry: float = px * sin_a + py * cos_a
            puntos.append((self.x + rx, self.y + ry))
        return puntos

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angulo = (self.angulo + self.vel_rotacion * dt) % 360.0

    def fuera_de_pantalla(self) -> bool:
        return (
            self.x < -240
            or self.x > c.ANCHO + 240
            or self.y < -240
            or self.y > c.ALTO + 240
        )

    def dibujar(self, screen: pygame.Surface) -> None:
        puntos: list[tuple[float, float]] = self.get_points()
        pygame.draw.polygon(screen, c.ASTEROIDE_CLARO, puntos)
        pygame.draw.polygon(screen, c.ASTEROIDE_OSCURO, puntos, 2)

    def get_rect(self) -> pygame.Rect:
        puntos: list[tuple[float, float]] = self.get_points()
        xs: list[float] = [p[0] for p in puntos]
        ys: list[float] = [p[1] for p in puntos]
        min_x: float = min(xs)
        max_x: float = max(xs)
        min_y: float = min(ys)
        max_y: float = max(ys)
        return pygame.Rect(int(min_x), int(min_y), int(max_x - min_x), int(max_y - min_y))

    def dividir(self) -> list["Asteroide"]:
        if self.tamaño <= 1:
            return []
        hijos: list["Asteroide"] = []
        for _ in range(2):
            dx: float = random.uniform(-20.0, 20.0)
            dy: float = random.uniform(-10.0, 10.0)
            hijo: Asteroide = Asteroide(self.x + dx, self.y + dy, self.tamaño - 1)
            hijos.append(hijo)
        return hijos

    def explotar(self) -> None:
        """Genera efecto de partículas de explosión optimizado."""
        if self.explotado:
            return
        self.explotado = True

        # Generar partículas de explosión (cantidad reducida para optimizar rendimiento)
        num_particulas: int = 8 + self.tamaño * 2  # Reducido de 15+5*tamaño a 8+2*tamaño

        # Una sola llamada a spawn_particles con todas las partículas
        for _ in range(num_particulas):
            # Velocidad aleatoria en todas direcciones
            angulo: float = random.uniform(0, 2 * math.pi)
            velocidad: float = random.uniform(40, 100)  # Reducido de 50-150 a 40-100

            vx: float = math.cos(angulo) * velocidad
            vy: float = math.sin(angulo) * velocidad

            # Duración aleatoria (reducida)
            duracion: int = random.randint(300, 800)  # Reducido de 500-1200 a 300-800

            # Color naranja/amarillo para la explosión
            color: tuple[int, int, int] = random.choice(
                [c.NEON_NARANJA, c.NEON_AMARILLO, (255, 150, 50)]
            )

            # Tamaño de partícula (reducido)
            tam: int = random.randint(2, 4 + self.tamaño)  # Reducido de 3-6+2*tamaño a 2-4+tamaño

            # Agregar partícula al sistema
            u.spawn_particles(
                self.x,
                self.y,
                1,  # Solo 1 partícula por llamada
                vx - 10,
                vx + 10,
                vy - 10,
                vy + 10,
                duracion,
                duracion,
                color,
            )

        # Solo agregar efecto de llama para asteroides grandes (tamaño 3)
        if self.tamaño >= 3:
            try:
                ruta_flama: str = os.path.join(
                    "sprites",
                    "efectos_y_nivel_esquiva",
                    "Effects",
                    "PNGs",
                    "Asteroid - Flame.png",
                )
                if os.path.exists(ruta_flama):
                    # Solo 2 partículas de llama para asteroides grandes
                    for i in range(2):
                        offset_x: float = random.uniform(-15, 15)
                        offset_y: float = random.uniform(-15, 15)
                        u.spawn_particles(
                            self.x + offset_x,
                            self.y + offset_y,
                            2,
                            -15,
                            15,
                            -25,
                            -5,
                            250,
                            400,
                            c.NEON_NARANJA,
                        )
            except Exception:
                pass
