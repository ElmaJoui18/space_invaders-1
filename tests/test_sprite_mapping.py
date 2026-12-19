#!/usr/bin/env python3
"""
Script de validación para el mapeo de sprites del sistema de armas y nave.
Verifica que todos los assets existan, se carguen correctamente y las animaciones funcionen.
"""

import os
import sys

import pygame

# Añadir directorio del proyecto al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import constantes as c
from alien import obtener_sistema_sprites, recargar_sprites_por_nivel
from animacion_destruccion import cortar_strip
from balas import _PROYECTIL_STRIP, _get_placeholder_projectile  # type: ignore[attr-defined]
from game_state import state
from habilidades import SistemaHabilidades
from jugador import AnimatedSprite, Nave
from mejoras import SistemaMejoras
from sprites_powerups import SpritesPowerups


def init_pygame() -> None:
    """Inicializa pygame en modo headless para tests."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((1, 1))


def test_powerup_sprites() -> bool:
    """Verifica que todos los sprites de powerups existan y se carguen."""
    print("\n=== TEST: Powerup Sprites ===")
    sp = SpritesPowerups()
    all_ok = True

    for tipo, nombre in sp.MAPEO_POWERUPS.items():
        # Verificar que el archivo existe en alguna de las carpetas
        base = os.path.join("sprites", "extras")
        found = False
        for carpeta in ["Weapons", "Shield Generators", "Engines"]:
            path = os.path.join(base, carpeta, "PNGs", f"Pickup Icon - {carpeta} - {nombre}.png")
            if os.path.exists(path):
                found = True
                break

        if found:
            print(f"  [OK] {tipo} -> {nombre}")
        else:
            print(f"  [MISSING] {tipo} -> {nombre}")
            all_ok = False

    # Verificar que el sistema de sprites carga correctamente
    loaded_count = len(sp.sprites)
    expected_count = len(sp.MAPEO_POWERUPS)
    if loaded_count == expected_count:
        print(f"  [OK] Todos los {loaded_count} powerups cargados en memoria")
    else:
        print(f"  [WARNING] Cargados {loaded_count}/{expected_count} powerups")
        all_ok = False

    return all_ok


def test_player_sprites() -> bool:
    """Verifica que los sprites del jugador se carguen correctamente."""
    print("\n=== TEST: Player Sprites ===")
    pygame.init()
    screen = pygame.display.set_mode((800, 600))

    mejoras = SistemaMejoras()
    mejoras.vidas_iniciales = 3
    mejoras.vidas_max = 5
    mejoras.velocidad = 1
    mejoras.daño = 1
    mejoras.canones_extra = 0

    habilidades = SistemaHabilidades()
    state.arma_actual = "normal"
    state.escudo_activo = False
    state.tipo_escudo = "escudo"
    state.tipo_motor = "base"
    state.speed_boost_activo = False
    state.arma_actual = "normal"

    nave = Nave(mejoras, habilidades)
    all_ok = True

    # Test damage sprites
    print("  Damage sprites:")
    for key in ["full_health", "slight_damage", "damaged", "very_damaged"]:
        if key in nave.sprites_daño:
            sprite = nave.sprites_daño[key]
            frame = sprite.get_frame(0)
            if frame:
                print(f"  [OK] {key}: {frame.get_width()}x{frame.get_height()}")
            else:
                print(f"  [FAIL] {key}: no frame")
                all_ok = False
        else:
            print(f"  [MISSING] {key}")
            all_ok = False

    # Test engine sprites
    print("  Engine sprites:")
    for key in ["base", "burst", "pulse", "supercharged"]:
        if key in nave.sprites_motor:
            sprite = nave.sprites_motor[key]
            frame = sprite.get_frame(0)
            if frame:
                print(f"  [OK] {key}: {frame.get_width()}x{frame.get_height()}")
            else:
                print(f"  [FAIL] {key}: no frame")
                all_ok = False
        else:
            print(f"  [MISSING] {key}")
            all_ok = False

    # Test shield sprites
    print("  Shield sprites:")
    for key in ["escudo", "escudo_front", "escudo_sides", "escudo_round"]:
        if key in nave.sprites_escudo:
            sprite = nave.sprites_escudo[key]
            frame = sprite.get_frame(0)
            if frame:
                print(f"  [OK] {key}: {frame.get_width()}x{frame.get_height()}")
            else:
                print(f"  [FAIL] {key}: no frame")
                all_ok = False
        else:
            print(f"  [MISSING] {key}")
            all_ok = False

    # Test weapon overlays
    print("  Weapon overlays:")
    for key in [
        "auto_cannon",
        "rockets",
        "zapper",
        "big_space_gun",
        "homing",
        "misil",
        "triple_shot",
        "speed_boost",
    ]:
        if key in nave.sprites_arma_visual:
            surf = nave.sprites_arma_visual[key]
            if surf and surf.get_width() > 0:
                print(f"  [OK] {key}: {surf.get_width()}x{surf.get_height()}")
            else:
                print(f"  [FAIL] {key}: invalid surface")
                all_ok = False
        else:
            print(f"  [MISSING] {key}")
            all_ok = False

    pygame.quit()
    return all_ok


def test_projectile_sprites() -> bool:
    """Verifica que los sprites de proyectiles existan y se carguen."""
    print("\n=== TEST: Projectile Sprites ===")
    all_ok = True

    for tipo, path in _PROYECTIL_STRIP.items():
        if os.path.exists(path):
            # Verificar que se puede cargar
            try:
                surf = pygame.image.load(path).convert_alpha()
                frames = cortar_strip(path)
                print(f"  [OK] {tipo}: {path} ({len(frames)} frames)")
            except Exception as e:
                print(f"  [ERROR] {tipo}: {e}")
                all_ok = False
        else:
            print(f"  [MISSING] {tipo}: {path}")
            all_ok = False

    # Test placeholder generation
    print("  Placeholder generation:")
    for tipo in _PROYECTIL_STRIP.keys():
        placeholder = _get_placeholder_projectile(tipo)
        if placeholder and placeholder.get_width() > 0:
            print(
                f"  [OK] placeholder {tipo}: {placeholder.get_width()}x{placeholder.get_height()}"
            )
        else:
            print(f"  [FAIL] placeholder {tipo}")
            all_ok = False

    return all_ok


def test_enemy_sprites() -> bool:
    """Verifica que los sprites de enemigos se carguen por nivel."""
    print("\n=== TEST: Enemy Sprites (Sample) ===")
    all_ok = True

    for nivel in [1, 36, 66]:
        try:
            recargar_sprites_por_nivel(nivel)
            sistema = obtener_sistema_sprites()

            # Verificar que al menos un tipo de enemigo carga
            if sistema.sprites:
                print(f"  [OK] Nivel {nivel}: {len(sistema.sprites)} tipos de enemigos cargados")
            else:
                print(f"  [FAIL] Nivel {nivel}: no sprites loaded")
                all_ok = False
        except Exception as e:
            print(f"  [ERROR] Nivel {nivel}: {e}")
            all_ok = False

    return all_ok


def test_constants() -> bool:
    """Verifica que las nuevas constantes estén definidas."""
    print("\n=== TEST: Constants ===")
    all_ok = True

    # TRAIL_COLOR
    required_trail = [
        "normal",
        "misil",
        "mini_misil",
        "homing",
        "concentrado",
        "auto_cannon",
        "rocket",
        "triple_shot",
        "zapper",
        "big_space_gun",
    ]
    for key in required_trail:
        if hasattr(c, "TRAIL_COLOR") and key in c.TRAIL_COLOR:
            print(f"  [OK] TRAIL_COLOR[{key}] = {c.TRAIL_COLOR[key]}")
        else:
            print(f"  [MISSING] TRAIL_COLOR[{key}]")
            all_ok = False

    # SHIELD_GLOW_COLOR
    required_shield = ["escudo", "escudo_front", "escudo_sides", "escudo_round"]
    for key in required_shield:
        if hasattr(c, "SHIELD_GLOW_COLOR") and key in c.SHIELD_GLOW_COLOR:
            print(f"  [OK] SHIELD_GLOW_COLOR[{key}] = {c.SHIELD_GLOW_COLOR[key]}")
        else:
            print(f"  [MISSING] SHIELD_GLOW_COLOR[{key}]")
            all_ok = False

    # MOTOR_GLOW_COLOR
    required_motor = ["base", "burst", "pulse", "supercharged"]
    for key in required_motor:
        if hasattr(c, "MOTOR_GLOW_COLOR") and key in c.MOTOR_GLOW_COLOR:
            print(f"  [OK] MOTOR_GLOW_COLOR[{key}] = {c.MOTOR_GLOW_COLOR[key]}")
        else:
            print(f"  [MISSING] MOTOR_GLOW_COLOR[{key}]")
            all_ok = False

    return all_ok


def test_animation_timing() -> bool:
    """Verifica que el timing de animaciones sea suave."""
    print("\n=== TEST: Animation Timing ===")
    all_ok = True

    # Test AnimatedSprite frame timing
    print("  AnimatedSprite frame timing:")
    try:
        # Crear un sprite simple para testear
        surf = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, 64, 64))
        pygame.draw.rect(surf, (0, 255, 0), (32, 0, 32, 64))

        # Guardar temporal
        import tempfile

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            temp_path = f.name
        pygame.image.save(surf, temp_path)

        try:
            sprite = AnimatedSprite(temp_path, frame_rate=12, scale=1.0, loop=True)
            if sprite.loaded and len(sprite.frames) >= 2:
                frame0 = sprite.get_frame(0)
                frame1 = sprite.get_frame(100)  # ~83ms a 12 FPS
                frame2 = sprite.get_frame(200)

                if frame0 != frame1 or frame1 != frame2:
                    print("  [OK] Frame advancement works")
                else:
                    print("  [WARNING] Frames may not be advancing correctly")
            else:
                print(f"  [INFO] Single frame sprite loaded ({len(sprite.frames)} frames)")
        finally:
            os.unlink(temp_path)

    except Exception as e:
        print(f"  [ERROR] Animation timing test failed: {e}")
        all_ok = False

    return all_ok


def main() -> int:
    """Ejecuta todos los tests."""
    print("=" * 60)
    print("SPRITE MAPPING VALIDATION")
    print("=" * 60)

    init_pygame()

    results = []
    results.append(("Constants", test_constants()))
    results.append(("Powerup Sprites", test_powerup_sprites()))
    results.append(("Player Sprites", test_player_sprites()))
    results.append(("Projectile Sprites", test_projectile_sprites()))
    results.append(("Enemy Sprites", test_enemy_sprites()))
    results.append(("Animation Timing", test_animation_timing()))

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    all_passed = True
    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"  {name}: {status}")
        if not result:
            all_ok = False

    if all_ok:
        print("\n✓ ALL TESTS PASSED")
        return 0
    else:
        print("\n✗ SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())
