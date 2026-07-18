import math
import random
import os
import pygame
import constantes as c
import utilidades as u

class Asteroide:
    def __init__(self, x, y, tamaño, vx=0.0, vy=120.0):
        self.x = float(x)
        self.y = float(y)
        self.tamaño = max(1, min(3, int(tamaño)))
        self.angulo = random.uniform(0, 360)
        self.vel_rotacion = random.uniform(-60, 60)
        self.vx = float(vx)
        self.vy = float(vy)
        self._radio_base = 14 + self.tamaño * 6
        self._puntos_relativos = self._generar_puntos()
        self.explotado = False

    @staticmethod
    def crear_desde_borde(min_vel=70.0, max_vel=120.0):
        lado = random.choice(["top", "left", "right"])
        tamaño = random.randint(2, 3)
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

    def _generar_puntos(self):
        puntos = []
        for i in range(8):
            ang = math.radians(i * 45)
            radio = self._radio_base * random.uniform(0.75, 1.15)
            px = math.cos(ang) * radio
            py = math.sin(ang) * radio
            puntos.append((px, py))
        return puntos

    def get_points(self):
        ang = math.radians(self.angulo)
        cos_a = math.cos(ang)
        sin_a = math.sin(ang)
        puntos = []
        for px, py in self._puntos_relativos:
            rx = px * cos_a - py * sin_a
            ry = px * sin_a + py * cos_a
            puntos.append((self.x + rx, self.y + ry))
        return puntos

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angulo = (self.angulo + self.vel_rotacion * dt) % 360.0

    def fuera_de_pantalla(self):
        return (self.x < -240 or self.x > c.ANCHO + 240
                or self.y < -240 or self.y > c.ALTO + 240)

    def dibujar(self, screen):
        puntos = self.get_points()
        pygame.draw.polygon(screen, (136, 136, 136), puntos)
        pygame.draw.polygon(screen, (200, 200, 200), puntos, 2)

    def get_rect(self):
        puntos = self.get_points()
        xs = [p[0] for p in puntos]
        ys = [p[1] for p in puntos]
        min_x = min(xs)
        max_x = max(xs)
        min_y = min(ys)
        max_y = max(ys)
        return pygame.Rect(int(min_x), int(min_y), int(max_x - min_x), int(max_y - min_y))

    def dividir(self):
        if self.tamaño <= 1:
            return []
        hijos = []
        for _ in range(2):
            dx = random.uniform(-20.0, 20.0)
            dy = random.uniform(-10.0, 10.0)
            hijo = Asteroide(self.x + dx, self.y + dy, self.tamaño - 1)
            hijos.append(hijo)
        return hijos

    def explotar(self):
        """Genera efecto de partículas de explosión optimizado."""
        if self.explotado:
            return
        self.explotado = True
        
        # Generar partículas de explosión (cantidad reducida para optimizar rendimiento)
        num_particulas = 8 + self.tamaño * 2  # Reducido de 15+5*tamaño a 8+2*tamaño
        
        # Una sola llamada a spawn_particles con todas las partículas
        for _ in range(num_particulas):
            # Velocidad aleatoria en todas direcciones
            angulo = random.uniform(0, 2 * math.pi)
            velocidad = random.uniform(40, 100)  # Reducido de 50-150 a 40-100
            
            vx = math.cos(angulo) * velocidad
            vy = math.sin(angulo) * velocidad
            
            # Duración aleatoria (reducida)
            duracion = random.randint(300, 800)  # Reducido de 500-1200 a 300-800
            
            # Color naranja/amarillo para la explosión
            color = random.choice([
                c.NEON_NARANJA,
                c.NEON_AMARILLO,
                (255, 150, 50)
            ])
            
            # Tamaño de partícula (reducido)
            tam = random.randint(2, 4 + self.tamaño)  # Reducido de 3-6+2*tamaño a 2-4+tamaño
            
            # Agregar partícula al sistema
            u.spawn_particles(
                self.x, self.y,
                1,  # Solo 1 partícula por llamada
                vx - 10, vx + 10,
                vy - 10, vy + 10,
                duracion, duracion,
                color
            )
        
        # Solo agregar efecto de llama para asteroides grandes (tamaño 3)
        if self.tamaño >= 3:
            try:
                ruta_flama = os.path.join('sprites', 'efectos_y_nivel_esquiva', 'Effects', 'PNGs', 'Asteroid - Flame.png')
                if os.path.exists(ruta_flama):
                    # Solo 2 partículas de llama para asteroides grandes
                    for i in range(2):
                        offset_x = random.uniform(-15, 15)
                        offset_y = random.uniform(-15, 15)
                        u.spawn_particles(
                            self.x + offset_x, self.y + offset_y,
                            2,
                            -15, 15,
                            -25, -5,
                            250, 400,
                            c.NEON_NARANJA
                        )
            except Exception:
                pass
