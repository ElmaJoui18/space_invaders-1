"""Pruebas de rutas de assets (Fase 5).

Verifica que todas las rutas de assets referenciadas en el código existan
en el sistema de archivos y que se utilicen correctamente con get_asset_path().
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pytest

from utilidades import get_asset_path


def _rutas_assets_referenciadas() -> list[str]:
    """Extrae todas las rutas de assets referenciadas en el código fuente."""
    rutas: list[str] = []

    # Rutas de Kla_ed (nivel 1-35) - de galeria.py
    rutas.extend([
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Fighter - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Frigate - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Scout - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Bomber - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Dreadnought - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Battlecruiser - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Torpedo Ship - Base.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Support ship - Base.png",
    ])

    # Rutas de Nairan (nivel 36-65) - de galeria.py
    rutas.extend([
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Fighter - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Frigate - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Scout - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Bomber - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Dreadnought - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Battlecruiser - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Torpedo Ship - Base.png",
        "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Support Ship - Base.png",
    ])

    # Rutas de Nautolan (nivel 66-100) - de galeria.py
    rutas.extend([
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Fighter - Base.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Frigate - Base.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Scout - Base.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Bomber - Base.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Dreadnought - Base.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Battlecruiser - Base.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Torpedo Ship.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Support - Base.png",
    ])

    # Rutas de nave - de galeria.py
    rutas.extend([
        "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png",
        "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Slight damage.png",
        "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Damaged.png",
        "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Very damaged.png",
        "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Base Engine.png",
        "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Burst Engine.png",
        "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Big Pulse Engine.png",
        "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Supercharged Engine.png",
        "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Auto Cannon.png",
        "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Rockets.png",
        "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Zapper.png",
        "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Big Space Gun.png",
        "sprites/nave/Main Ship/Main Ship - Shields/PNGs/Main Ship - Shields - Invincibility Shield.png",
    ])

    # Rutas de balas/proyectiles - de balas.py
    rutas.extend([
        "sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Auto cannon bullet.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Projectiles/PNGs/Kla_ed - Bullet.png",
        "sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Bolt.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bullet.png",
        "sprites/enemigos_nivel_1-35/Kla_ed/Projectiles/PNGs/Kla_ed - Torpedo.png",
        "sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Torpedo.png",
        "sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bomb.png",
    ])

    return rutas


def test_rutas_assets_existen() -> None:
    """Verifica que todas las rutas de assets referenciadas existan en disco."""
    rutas = _rutas_assets_referenciadas()
    faltantes: list[str] = []

    for ruta in rutas:
        ruta_abs = get_asset_path(ruta)
        if not os.path.exists(ruta_abs):
            faltantes.append(ruta)

    assert not faltantes, (
        f"Assets faltantes ({len(faltantes)}):\n  "
        + "\n  ".join(faltantes)
    )


def test_get_asset_path_retorna_str() -> None:
    """Verifica que get_asset_path siempre retorne un string."""
    resultado = get_asset_path(
        "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png"
    )
    assert isinstance(resultado, str), (
        f"get_asset_path retorne {type(resultado)}, se esperaba str"
    )


def test_directorios_assets_existen() -> None:
    """Verifica que los directorios base de assets existan."""
    directorios = [
        "sprites",
        "sprites/enemigos_nivel_1-35",
        "sprites/enemigos_nivel_36-65",
        "sprites/enemigos_nivel_66-100",
        "sprites/nave",
        "sprites/extras",
    ]
    for d in directorios:
        ruta_abs = get_asset_path(d)
        assert os.path.isdir(ruta_abs), (
            f"Directorio faltante: {d} -> {ruta_abs}"
        )
