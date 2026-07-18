import os
import pygame
import constantes as c
import utilidades as u
from animacion_destruccion import cortar_strip
from utilidades import get_asset_path


class SpritesPowerups:
    MAPEO_POWERUPS = {
        'homing': 'Rocket',
        'misil': 'Big Space Gun 2000',
        'escudo': 'Invincibility Shield',
        'escudo_front': 'Front Shield',
        'escudo_sides': 'Front and Side Shield',
        'escudo_round': 'All around shield',
        'triple_shot': 'Auto Cannons',
        'speed_boost': 'Supercharged Engine',
        'motor_base': 'Base Engine',
        'motor_burst': 'Burst Engine',
        'motor_pulse': 'Big Pulse Engine',
        'motor_supercharged': 'Supercharged Engine',
        'auto_cannon': 'Auto Cannons'
    }

    def __init__(self):
        self.sprites = {}
        self.cargar_sprites()

    def cargar_sprites(self):
        base_path = get_asset_path(os.path.join('sprites', 'extras'))
        for tipo, nombre_archivo in self.MAPEO_POWERUPS.items():
            rutas_posibles = [
                os.path.join(base_path, 'Weapons', 'PNGs', f'Pickup Icon - Weapons - {nombre_archivo}.png'),
                os.path.join(base_path, 'Shield Generators', 'PNGs', f'Pickup Icon - Shield Generator - {nombre_archivo}.png'),
                os.path.join(base_path, 'Engines', 'PNGs', f'Pickup Icon - Engines - {nombre_archivo}.png')
            ]
            for ruta in rutas_posibles:
                if os.path.exists(ruta):
                    try:
                        frames = cortar_strip(ruta)
                        if not frames:
                            raise RuntimeError(f'spritesheet vacio o invalido: {ruta}')
                        surf = frames[0]
                        surf = self._fit_square(surf, 32)
                        self.sprites[tipo] = surf
                        break
                    except Exception:
                        pass

    @staticmethod
    def _fit_square(surf, size=22):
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

    def obtener_sprite(self, tipo_powerup):
        return self.sprites.get(tipo_powerup)

    def dibujar_sprite(self, pantalla, tipo_powerup, rect):
        sprite = self.obtener_sprite(tipo_powerup)
        if sprite:
            pantalla.blit(sprite, rect)
            return True
        return False


_sistema_powerups = None

def obtener_sistema_powerups():
    global _sistema_powerups
    if _sistema_powerups is None:
        _sistema_powerups = SpritesPowerups()
    return _sistema_powerups
