import os

import pygame

from animacion_destruccion import cortar_strip
from utilidades import get_asset_path


class SpritesPowerups:
    MAPEO_POWERUPS: dict[str, str] = {
        "escudo": "Invincibility Shield",
        "triple_shot": "Auto Cannons",
        "speed_boost": "Supercharged Engine",
    }

    def __init__(self) -> None:
        self.sprites: dict[str, pygame.Surface] = {}
        self.cargar_sprites()

    def cargar_sprites(self) -> None:
        base_path = get_asset_path(os.path.join("sprites", "extras"))
        for tipo, nombre_archivo in self.MAPEO_POWERUPS.items():
            rutas_posibles = [
                os.path.join(
                    base_path,
                    "Weapons",
                    "PNGs",
                    f"Pickup Icon - Weapons - {nombre_archivo}.png",
                ),
                os.path.join(
                    base_path,
                    "Shield Generators",
                    "PNGs",
                    f"Pickup Icon - Shield Generator - {nombre_archivo}.png",
                ),
                os.path.join(
                    base_path,
                    "Engines",
                    "PNGs",
                    f"Pickup Icon - Engines - {nombre_archivo}.png",
                ),
            ]
            for ruta in rutas_posibles:
                if os.path.exists(ruta):
                    try:
                        frames = cortar_strip(ruta)
                        if not frames:
                            raise RuntimeError(f"spritesheet vacio o invalido: {ruta}")
                        surf = frames[0]
                        surf = self._fit_square(surf, 32)
                        self.sprites[tipo] = surf
                        break
                    except Exception:
                        pass

    @staticmethod
    def _fit_square(surf: pygame.Surface, size: int = 22) -> pygame.Surface:
        w, h = surf.get_size()
        if w == 0 or h == 0:
            return surf
        s = min(size / w, size / h)
        nw, nh = int(w * s), int(h * s)
        if (nw, nh) == (w, h):
            return surf
        scaled = pygame.transform.smoothscale(surf, (nw, nh))
        canvas = pygame.Surface((size, size), pygame.SRCALPHA)
        canvas.blit(scaled, ((size - nw) // 2, (size - nh) // 2))
        return canvas

    def obtener_sprite(self, tipo_powerup: str) -> pygame.Surface | None:
        return self.sprites.get(tipo_powerup)

    def dibujar_sprite(
        self, pantalla: pygame.Surface, tipo_powerup: str, rect: pygame.Rect
    ) -> bool:
        sprite = self.obtener_sprite(tipo_powerup)
        if sprite:
            pantalla.blit(sprite, rect)
            return True
        return False


_sistema_powerups: SpritesPowerups | None = None


def obtener_sistema_powerups() -> SpritesPowerups:
    global _sistema_powerups
    if _sistema_powerups is None:
        _sistema_powerups = SpritesPowerups()
    return _sistema_powerups
