import math
import os
import random
from typing import Any

import pygame

import constantes as c


class FondoAnimado:
    def __init__(self) -> None:
        self.estrellas: list[dict[str, Any]] = []
        self.nebulosas: list[dict[str, Any]] = []
        self.planetas: list[dict[str, Any]] = []
        self.fondo_textura: pygame.Surface | None = None
        self.rango_actual: int = 0
        self.inicializar_fondo()
        self.cargar_fondo_por_rango(1)

    def inicializar_fondo(self) -> None:
        for _ in range(300):
            self.estrellas.append(
                {
                    "x": random.randint(0, c.ANCHO),
                    "y": random.randint(0, c.ALTO),
                    "tam": random.choice([1, 1, 1, 2, 2, 3]),
                    "brillo": random.uniform(0.3, 1.0),
                    "velocidad": random.uniform(0.1, 0.5),
                }
            )
        for _ in range(5):
            self.nebulosas.append(
                {
                    "x": random.randint(0, c.ANCHO),
                    "y": random.randint(0, c.ALTO),
                    "radio": random.randint(100, 300),
                    "color": random.choice([(20, 0, 40), (0, 20, 40), (40, 0, 20), (0, 40, 40)]),
                    "alpha": random.randint(20, 40),
                    "superficie": None,
                }
            )
        self.planetas = []
        for _ in range(3):
            self.planetas.append(
                {
                    "x": random.randint(0, c.ANCHO),
                    "y": random.randint(-200, c.ALTO + 200),
                    "vel_y": random.uniform(0.05, 0.15),
                    "tam": random.randint(30, 80),
                    "alpha": random.randint(30, 80),
                    "color": random.choice(
                        [
                            (100, 150, 255),
                            (255, 150, 100),
                            (150, 100, 255),
                            (100, 255, 150),
                            (255, 200, 100),
                        ]
                    ),
                    "fase": random.uniform(0, math.pi * 2),
                    "superficie": None,
                    "ultimo_tam": -1,
                }
            )
        self._glow_cache_r1 = {}
        self._glow_cache_r3 = {}
        for a in range(5, 105, 5):
            s1 = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(s1, (100, 150, 255, a), (4, 4), 4)
            self._glow_cache_r1[a] = s1
            s3 = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(s3, (255, 200, 150, a), (4, 4), 4)
            self._glow_cache_r3[a] = s3

    def cargar_fondo_por_rango(self, nivel: int) -> None:
        rango = 1 if nivel <= 35 else (2 if nivel <= 65 else 3)
        if rango == self.rango_actual:
            return
        self.rango_actual = rango

        ruta_fondo = os.path.join(
            "sprites",
            "efectos_y_nivel_esquiva",
            "Backgrounds",
            "PNGs",
            "Condesed",
            "Starry background  - Layer 01 - Void.png",
        )
        if os.path.exists(ruta_fondo):
            try:
                surf = pygame.image.load(ruta_fondo).convert_alpha()
                self.fondo_textura = pygame.transform.scale(surf, (c.ANCHO, c.ALTO))
            except Exception:
                self.fondo_textura = None
        else:
            self.fondo_textura = None

        if rango == 1:
            colores_neb = [(40, 0, 20), (20, 0, 40), (40, 0, 40), (30, 0, 20)]
        elif rango == 2:
            colores_neb = [(0, 20, 40), (0, 40, 20), (0, 30, 40), (10, 20, 40)]
        else:
            colores_neb = [(40, 20, 0), (40, 30, 0), (30, 20, 10), (40, 15, 0)]

        for neb in self.nebulosas:
            neb["color"] = random.choice(colores_neb)
            neb["alpha"] = random.randint(25, 50)
            neb["superficie"] = pygame.Surface(
                (neb["radio"] * 2, neb["radio"] * 2), pygame.SRCALPHA
            )
            pygame.draw.circle(
                neb["superficie"],
                (*neb["color"], neb["alpha"]),
                (neb["radio"], neb["radio"]),
                neb["radio"],
            )

    def dibujar(self, pantalla: pygame.Surface, ta: int, nivel: int = 1) -> None:
        rango = 1 if nivel <= 35 else (2 if nivel <= 65 else 3)
        if rango != self.rango_actual:
            self.cargar_fondo_por_rango(nivel)

        if self.fondo_textura:
            pantalla.blit(self.fondo_textura, (0, 0))

        for planeta in self.planetas:
            planeta["y"] += planeta["vel_y"]
            if planeta["y"] > c.ALTO + 200:
                planeta["y"] = -200
                planeta["x"] = random.randint(0, c.ANCHO)

            pulso = 1.0 + 0.05 * math.sin(ta / 2000 + planeta["fase"])
            tam_actual = int(planeta["tam"] * pulso)
            alpha_actual = int(
                planeta["alpha"] * (0.8 + 0.2 * math.sin(ta / 3000 + planeta["fase"]))
            )

            key = (tam_actual, alpha_actual)
            s = planeta.get("superficie_cache", {}).get(key)
            if s is None:
                s = pygame.Surface((tam_actual * 2, tam_actual * 2), pygame.SRCALPHA)
                pygame.draw.circle(
                    s, (*planeta["color"], alpha_actual), (tam_actual, tam_actual), tam_actual
                )
                pygame.draw.circle(
                    s, (255, 255, 255, alpha_actual // 3), (tam_actual, tam_actual), tam_actual, 2
                )
                if "superficie_cache" not in planeta:
                    planeta["superficie_cache"] = {}
                planeta["superficie_cache"][key] = s
            pantalla.blit(s, (int(planeta["x"] - tam_actual), int(planeta["y"] - tam_actual)))

        for neb in self.nebulosas:
            if neb.get("superficie") is None:
                s = pygame.Surface((neb["radio"] * 2, neb["radio"] * 2), pygame.SRCALPHA)
                pygame.draw.circle(
                    s, (*neb["color"], neb["alpha"]), (neb["radio"], neb["radio"]), neb["radio"]
                )
                neb["superficie"] = s
            pantalla.blit(neb["superficie"], (neb["x"] - neb["radio"], neb["y"] - neb["radio"]))

        for estrella in self.estrellas:
            estrella["y"] += estrella["velocidad"]
            if estrella["y"] > c.ALTO:
                estrella["y"] = 0
                estrella["x"] = random.randint(0, c.ANCHO)
            brillo = estrella["brillo"] * (0.7 + 0.3 * math.sin(ta / 1000 + estrella["x"]))

            if rango == 1:
                color = (int(200 * brillo), int(180 * brillo), int(255 * brillo))
            elif rango == 2:
                color = (int(180 * brillo), int(220 * brillo), int(255 * brillo))
            else:
                color = (int(255 * brillo), int(220 * brillo), int(180 * brillo))

            pygame.draw.rect(
                pantalla,
                color,
                (int(estrella["x"]), int(estrella["y"]), estrella["tam"], estrella["tam"]),
            )
            if estrella["tam"] >= 2:
                glow_alpha = int(50 * brillo)
                glow_alpha = max(5, min(100, (glow_alpha // 5) * 5))
                cache = self._glow_cache_r3 if rango == 3 else self._glow_cache_r1
                glow = cache.get(glow_alpha)
                if glow is not None:
                    pantalla.blit(glow, (int(estrella["x"]) - 2, int(estrella["y"]) - 2))


_fondo_animado = None


def obtener_fondo() -> FondoAnimado:
    global _fondo_animado
    if _fondo_animado is None:
        _fondo_animado = FondoAnimado()
    return _fondo_animado
