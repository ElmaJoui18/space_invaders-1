import math
import os
import random
from dataclasses import dataclass
from typing import Any, cast

import pygame

import constantes as c
import utilidades as u
from audio import audio as snd
from game_state import state
from sistema_notificaciones import obtener_notificaciones
from utilidades import get_asset_path


def _snd(nombre: str) -> None:
    snd.play(nombre)


# Cache global para sprites de enemigos
_cache_sprites_enemigos: dict[Any, Any] = {}

# Caches de superficies con alpha pre-renderizado para optimización
_engine_alpha_cache: dict[Any, Any] = {}
_shield_alpha_cache: dict[Any, Any] = {}


def _get_cached_alpha_surface(frame: pygame.Surface, alpha: int, cache: dict[Any, Any]) -> pygame.Surface:
    """Obtiene una superficie con alpha pre-renderizado, cuantizado a 8 niveles."""
    alpha_level = ((alpha + 16) // 32) * 32  # Quantize to 0,32,64,...,224,255
    alpha_level = max(0, min(255, alpha_level))
    key = (id(frame), alpha_level)
    if key not in cache:
        surf = frame.copy()
        surf.set_alpha(alpha_level)
        cache[key] = surf
    return cast(pygame.Surface, cache[key])


# Configuración de rangos de sprites por nivel
RANGOS_SPRITES = [
    (1, 35, "enemigos_nivel_1-35", "Kla_ed", "Kla_ed"),
    (36, 65, "enemigos_nivel_36-65", "Nairan", "Nairan"),
    (66, 100, "enemigos_nivel_66-100", "Nautolan", "Nautolan Ship"),
]

SPRITE_ANIM_CONFIG = {
    "comun": {"bob": 2, "tilt": 0.15, "engine_offset": 4},
    "torreta": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "zigzag": {"bob": 3, "tilt": 0.2, "engine_offset": 4},
    "bomber": {"bob": 1.5, "tilt": 0.1, "engine_offset": 6},
    "fantasma": {"bob": 1, "tilt": 0.05, "engine_offset": 0},
    "kamikaze": {"bob": 2.5, "tilt": 0.25, "engine_offset": 4},
    "tanque": {"bob": 1, "tilt": 0.05, "engine_offset": 8},
    "sniper": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "shielder": {"bob": 1, "tilt": 0.08, "engine_offset": 4},
    "assassin": {"bob": 2, "tilt": 0.2, "engine_offset": 4},
    "swarm": {"bob": 3, "tilt": 0.3, "engine_offset": 2},
    "destroyer": {"bob": 0.5, "tilt": 0.03, "engine_offset": 10},
    "laser": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "comandante": {"bob": 1, "tilt": 0.08, "engine_offset": 6},
    "francotirador_apoyo": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "protector": {"bob": 1, "tilt": 0.06, "engine_offset": 6},
}


def obtener_rango_actual(nivel: int) -> tuple[int, int, str, str, str]:
    """Devuelve la configuración de sprites para el nivel dado."""
    for rango in RANGOS_SPRITES:
        if rango[0] <= nivel <= rango[1]:
            return rango
    return RANGOS_SPRITES[-1]  # Último rango como fallback


# Sistema de sprites para enemigos
class SpriteEnemigo:
    """Maneja los sprites de los enemigos con soporte multi-rango y animaciones."""

    # Mapeo de tipos de enemigos a nombres de sprites
    MAPEO_SPRITES = {
        "comun": "Fighter",
        "torreta": "Frigate",
        "zigzag": "Scout",
        "bomber": "Bomber",
        "fantasma": "Support ship",
        "kamikaze": "Fighter",
        "tanque": "Dreadnought",
        "sniper": "Frigate",
        "shielder": "Battlecruiser",
        "assassin": "Scout",
        "swarm": "Fighter",
        "destroyer": "Dreadnought",
        "laser": "Frigate",
        "comandante": "Frigate",
        "francotirador_apoyo": "Support ship",
        "protector": "Battlecruiser",
    }

    # Mapeo de tipos a nombres para Nairan (niveles 36-65)
    MAPEO_NAIRAN = {
        "comun": "Fighter",
        "torreta": "Frigate",
        "zigzag": "Scout",
        "bomber": "Bomber",
        "fantasma": "Support Ship",
        "kamikaze": "Fighter",
        "tanque": "Dreadnought",
        "sniper": "Frigate",
        "shielder": "Battlecruiser",
        "assassin": "Scout",
        "swarm": "Fighter",
        "destroyer": "Dreadnought",
        "comandante": "Frigate",
        "francotirador_apoyo": "Support Ship",
        "protector": "Battlecruiser",
    }

    # Mapeo de tipos a nombres para Nautolan (niveles 66-100)
    MAPEO_NAUTOLAN = {
        "comun": "Fighter",
        "torreta": "Frigate",
        "zigzag": "Scout",
        "bomber": "Bomber",
        "fantasma": "Support",
        "kamikaze": "Fighter",
        "tanque": "Dreadnought",
        "sniper": "Frigate",
        "shielder": "Battlecruiser",
        "assassin": "Scout",
        "swarm": "Fighter",
        "destroyer": "Dreadnought",
        "comandante": "Frigate",
        "francotirador_apoyo": "Support",
        "protector": "Battlecruiser",
    }

    def __init__(self) -> None:
        self.sprites: dict[str, Any] = {}
        self.sprites_destruccion: dict[str, Any] = {}
        self.sprites_motor: dict[str, Any] = {}
        self.sprites_escudo: dict[str, Any] = {}
        self.sprites_arma: dict[str, Any] = {}
        self.rango_actual: tuple[int, int, str, str, str] | None = None
        self.cargar_sprites()

    def _get_mapeo_para_rango(self, rango: tuple[int, int, str, str, str]) -> dict[str, str]:
        """Devuelve el mapeo de nombres según el rango."""
        if rango[3] == "Nairan":
            return self.MAPEO_NAIRAN
        elif rango[3] == "Nautolan":
            return self.MAPEO_NAUTOLAN
        return self.MAPEO_SPRITES

    def _get_nombre_archivo(self, prefijo: str, nombre_sprite: str, sufijo: str) -> str:
        """Genera el nombre de archivo según el rango."""
        return f"{prefijo} - {nombre_sprite} - {sufijo}.png"

    def cargar_sprites(self, nivel_forzado: int | None = None) -> None:
        """Carga todos los sprites de enemigos según el nivel actual."""
        global _cache_sprites_enemigos

        nivel = nivel_forzado if nivel_forzado is not None else getattr(state, "nivel", 1)
        rango = obtener_rango_actual(nivel)

        if self.rango_actual == rango and self.sprites:
            return

        self.rango_actual = rango
        self.sprites.clear()
        self.sprites_destruccion.clear()
        self.sprites_motor.clear()
        self.sprites_escudo.clear()
        self.sprites_arma.clear()

        carpeta, prefijo = rango[2], rango[4]
        base_path = get_asset_path(os.path.join("sprites", carpeta, rango[3]))

        if not os.path.exists(base_path):
            return

        mapeo = self._get_mapeo_para_rango(rango)

        def _resolver_ruta(carpeta_sprites: str, prefijo: str, nombre_sprite: str, sufijo: str) -> str | None:
            candidatos = [
                os.path.join(carpeta_sprites, f"{prefijo} - {nombre_sprite} - {sufijo}.png"),
                os.path.join(carpeta_sprites, f"{prefijo} - {nombre_sprite} -  {sufijo}.png"),
                os.path.join(carpeta_sprites, f"{prefijo} - {nombre_sprite}{sufijo}.png"),
                os.path.join(carpeta_sprites, f"{prefijo} - {nombre_sprite}.png"),
            ]
            for ruta in candidatos:
                if os.path.exists(ruta):
                    return ruta
            return None

        def _cargar_sprite_sheet(ruta: str, ancho_dest: int, alto_dest: int) -> list[pygame.Surface] | None:
            if not ruta or not os.path.exists(ruta):
                return None
            try:
                surf = pygame.image.load(ruta).convert_alpha()
                w, h = surf.get_width(), surf.get_height()
                if w > h * 1.5:
                    num_frames = max(2, w // h)
                    ancho_frame = w // num_frames
                    frames = []
                    for i in range(num_frames):
                        rect = pygame.Rect(i * ancho_frame, 0, ancho_frame, h)
                        frame = surf.subsurface(rect).copy()
                        sw = max(1, int(ancho_dest))
                        sh = max(1, int(alto_dest))
                        frames.append(pygame.transform.smoothscale(frame, (sw, sh)))
                else:
                    sw = max(1, int(ancho_dest))
                    sh = max(1, int(alto_dest))
                    frames = [pygame.transform.smoothscale(surf, (sw, sh))]
                return frames
            except Exception:
                return None

        # Cargar sprites base (individuales)
        base_pngs = (
            os.path.join(base_path, "Base", "PNGs")
            if rango[3] == "Kla_ed"
            else os.path.join(base_path, "Designs - Base", "PNGs")
        )
        if not os.path.exists(base_pngs):
            base_pngs = os.path.join(base_path, "Base", "PNGs")

        if os.path.exists(base_pngs):
            for tipo, nombre_archivo in mapeo.items():
                cache_key = f"base_{rango[3]}_{tipo}"
                if cache_key in _cache_sprites_enemigos:
                    self.sprites[tipo] = _cache_sprites_enemigos[cache_key]
                    continue

                ruta = _resolver_ruta(base_pngs, prefijo, nombre_archivo, "Base")
                if ruta:
                    try:
                        surf = pygame.image.load(ruta).convert_alpha()
                        surf = u.escalar_sprite(surf, c.E_A, c.E_B)
                        surf = pygame.transform.flip(surf, False, True)
                        self.sprites[tipo] = surf
                        _cache_sprites_enemigos[cache_key] = surf
                    except Exception:
                        pass

        # Cargar sprites de destrucción (sprite sheets)
        destruccion_pngs = os.path.join(base_path, "Destruction", "PNGs")
        if os.path.exists(destruccion_pngs):
            for tipo, nombre_archivo in mapeo.items():
                cache_key = f"destruccion_{rango[3]}_{tipo}"
                if cache_key in _cache_sprites_enemigos:
                    self.sprites_destruccion[tipo] = _cache_sprites_enemigos[cache_key]
                    continue

                ruta = _resolver_ruta(destruccion_pngs, prefijo, nombre_archivo, "Destruction")
                if ruta:
                    frames = _cargar_sprite_sheet(ruta, c.E_A, c.E_B)
                    if frames:
                        self.sprites_destruccion[tipo] = frames
                        _cache_sprites_enemigos[cache_key] = frames

        # Cargar sprites de motor (sprite sheets)
        engine_pngs = (
            os.path.join(base_path, "Engine", "PNGs")
            if rango[3] == "Kla_ed"
            else os.path.join(base_path, "Engine Effects", "PNGs")
        )
        engine_suffix = "Engine Effect" if rango[3] == "Nautolan" else "Engine"
        if os.path.exists(engine_pngs):
            for tipo, nombre_archivo in mapeo.items():
                cache_key = f"motor_{rango[3]}_{tipo}"
                if cache_key in _cache_sprites_enemigos:
                    self.sprites_motor[tipo] = _cache_sprites_enemigos[cache_key]
                    continue

                ruta = _resolver_ruta(engine_pngs, prefijo, nombre_archivo, engine_suffix)
                if ruta:
                    frames = _cargar_sprite_sheet(ruta, c.E_A, c.E_B)
                    if frames:
                        frames = [pygame.transform.flip(f, False, True) for f in frames]
                        self.sprites_motor[tipo] = frames
                        _cache_sprites_enemigos[cache_key] = frames

        # Cargar sprites de escudo (sprite sheets)
        shield_pngs = (
            os.path.join(base_path, "Shield", "PNGs")
            if rango[3] == "Kla_ed"
            else os.path.join(base_path, "Shields", "PNGs")
        )
        if os.path.exists(shield_pngs):
            for tipo, nombre_archivo in mapeo.items():
                cache_key = f"escudo_{rango[3]}_{tipo}"
                if cache_key in _cache_sprites_enemigos:
                    self.sprites_escudo[tipo] = _cache_sprites_enemigos[cache_key]
                    continue

                ruta = _resolver_ruta(shield_pngs, prefijo, nombre_archivo, "Shield")
                if ruta:
                    frames = _cargar_sprite_sheet(ruta, c.E_A, c.E_B)
                    if frames:
                        frames = [pygame.transform.flip(f, False, True) for f in frames]
                        self.sprites_escudo[tipo] = frames
                        _cache_sprites_enemigos[cache_key] = frames

        # Cargar sprites de armas (sprite sheets)
        weapons_pngs = (
            os.path.join(base_path, "Weapons", "PNGs")
            if rango[3] == "Kla_ed"
            else os.path.join(base_path, "Weapons", "PNGs")
        )
        if not os.path.exists(weapons_pngs):
            weapons_pngs = os.path.join(base_path, "Weapon Effects - Projectiles", "PNGs")
        if os.path.exists(weapons_pngs):
            for tipo, nombre_archivo in mapeo.items():
                cache_key = f"arma_{rango[3]}_{tipo}"
                if cache_key in _cache_sprites_enemigos:
                    self.sprites_arma[tipo] = _cache_sprites_enemigos[cache_key]
                    continue

                ruta = _resolver_ruta(weapons_pngs, prefijo, nombre_archivo, "Weapons")
                if ruta:
                    frames = _cargar_sprite_sheet(ruta, c.E_A, c.E_B)
                    if frames:
                        frames = [pygame.transform.flip(f, False, True) for f in frames]
                        self.sprites_arma[tipo] = frames
                        _cache_sprites_enemigos[cache_key] = frames

    def _dividir_spritesheet(self, surf: pygame.Surface, num_frames: int) -> list[pygame.Surface] | None:
        """Divide un spritesheet en frames individuales."""
        frames = []
        ancho_frame = surf.get_width() // num_frames
        alto = surf.get_height()

        for i in range(num_frames):
            rect = pygame.Rect(i * ancho_frame, 0, ancho_frame, alto)
            frame = surf.subsurface(rect).copy()
            frame = u.escalar_sprite(frame, 90, 72)
            frames.append(frame)

        return frames if frames else None

    def obtener_sprite(self, tipo_enemigo: str) -> pygame.Surface | None:
        """Obtiene el sprite para un tipo de enemigo."""
        return self.sprites.get(tipo_enemigo)

    def dibujar_sprite(self, pantalla: pygame.Surface, tipo_enemigo: str, rect: pygame.Rect, color_alpha: int = 255) -> bool:
        """Dibuja el sprite del enemigo con opacidad."""
        sprite = self.obtener_sprite(tipo_enemigo)
        if sprite:
            if color_alpha < 255:
                sprite_alpha = sprite.copy()
                sprite_alpha.set_alpha(color_alpha)
                pantalla.blit(sprite_alpha, rect)
            else:
                pantalla.blit(sprite, rect)
            return True
        return False


# Instancia global del sistema de sprites
_sistema_sprites = None


def obtener_sistema_sprites() -> SpriteEnemigo:
    """Obtiene la instancia del sistema de sprites (singleton)."""
    global _sistema_sprites
    if _sistema_sprites is None:
        _sistema_sprites = SpriteEnemigo()
    return _sistema_sprites


def recargar_sprites_por_nivel(nivel: int) -> None:
    """Recarga los sprites según el nivel actual."""
    sistema = obtener_sistema_sprites()
    sistema.cargar_sprites(nivel)


def ruta_destruccion(tipo: str, nivel: int) -> str | None:
    """Ruta del sprite sheet de destrucción (explosión) para un tipo de enemigo
    en el rango del nivel dado, o None si no existe. Los frames son cuadrados
    (n = ancho // alto). Tolera nombres con espacios/sufijos variables por facción."""
    rango = obtener_rango_actual(nivel)
    carpeta, faccion = rango[2], rango[3]
    base_path = get_asset_path(os.path.join("sprites", carpeta, faccion, "Destruction", "PNGs"))
    if not os.path.isdir(base_path):
        return None
    sistema = obtener_sistema_sprites()
    mapeo = sistema._get_mapeo_para_rango(rango)
    shipname = mapeo.get(tipo, "Fighter")
    pngs = [f for f in os.listdir(base_path) if f.lower().endswith(".png")]
    candidatos = [f for f in pngs if shipname.lower() in f.lower()]
    if not candidatos:
        candidatos = [f for f in pngs if "fighter" in f.lower()] or pngs
    if not candidatos:
        return None
    return os.path.join(base_path, sorted(candidatos)[0])


@dataclass
class Enemy:
    rect: pygame.Rect
    vx: float
    tipo: str
    hp: int
    ctrl: dict[str, Any]
    _escudo_surf: pygame.Surface | None = None
    _laser_surf: pygame.Surface | None = None
    _laser_glow: pygame.Surface | None = None
    _laser_damage_cd: int = 0

    def __init__(
        self,
        rect_or_x: float | pygame.Rect,
        vx: float,
        tipo: str,
        hp: int,
        ctrl: dict[str, Any],
    ) -> None:
        if isinstance(rect_or_x, pygame.Rect):
            self.rect = rect_or_x
        else:
            self.rect = pygame.Rect(int(rect_or_x), 0, c.E_A, c.E_B)
        self.vx = vx
        self.tipo = tipo
        self.hp = hp
        self.ctrl = ctrl


def iniciar_jefe(ta: int) -> None:
    x_min = int(c.ANCHO * c.MARGEN_X) + 20
    x_max = int(c.ANCHO * (1 - c.MARGEN_X)) - 20
    ancho_jefe = max(240, x_max - x_min - 40)
    state.jefe.update(
        {
            "activo": True,
            "fase": 1,
            "x": x_min + 20,
            "y": 60,
            "ancho": ancho_jefe,
            "alto": 180,
            "vel_x": 2.6,
            "vel_y": 0,
            "partes": [],
            "vida_fase2": 180,
            "vida_fase3": 220,
            "timer_fase2": 0,
            "timer_fase3": 0,
            "timer_fase4": 0,
            "timer_ataque": ta + 900,
            "timer_escudo": ta + 900,
            "escudo_abierto": False,
            "fase4_objetivo": 0,
            "fase4_vidas": [55, 55, 55],
            "fase4_relevo": ta + 1200,
        }
    )
    base_y = state.jefe["y"] + state.jefe["alto"]
    for x, vida in zip([120, 360, 600, 840], [70, 70, 70, 70]):
        state.jefe["partes"].append([pygame.Rect(x - 40, base_y, 80, 44), vida, {"tipo": "modulo"}])


def avanzar_fase_jefe(ta: int) -> None:
    if state.jefe["fase"] == 1:
        state.jefe["fase"] = 2
        state.jefe["partes"] = [
            [
                pygame.Rect(
                    state.jefe["x"] + state.jefe["ancho"] // 2 - 70,
                    state.jefe["y"] + state.jefe["alto"],
                    140,
                    50,
                ),
                state.jefe["vida_fase2"],
                {"tipo": "core"},
            ]
        ]
        state.jefe["escudo_abierto"] = False
        state.jefe["timer_escudo"] = ta + 800
        state.jefe["timer_ataque"] = ta + 1000
    elif state.jefe["fase"] == 2:
        state.jefe["fase"] = 3
        state.jefe["partes"] = []
        state.jefe["timer_fase3"] = ta + 700
        state.jefe["timer_ataque"] = ta + 900
    elif state.jefe["fase"] == 3:
        state.jefe["fase"] = 4
        base_y = state.jefe["y"] + state.jefe["alto"] + 8
        xs = [
            state.jefe["x"] + 140,
            state.jefe["x"] + state.jefe["ancho"] // 2 - 40,
            state.jefe["x"] + state.jefe["ancho"] - 220,
        ]
        state.jefe["partes"] = []
        for x, vida in zip(xs, state.jefe["fase4_vidas"]):
            state.jefe["partes"].append(
                [pygame.Rect(int(x), int(base_y), 80, 36), vida, {"activo": False}]
            )
        state.jefe["fase4_objetivo"] = 0
        state.jefe["partes"][0][2]["activo"] = True
        state.jefe["timer_fase4"] = ta + 1400
        state.jefe["timer_ataque"] = ta + 800


def actualizar_jefe(ta: int, nave_rect: pygame.Rect, dt: float) -> None:
    if not state.jefe["activo"]:
        return
    _f = dt * 60
    state.jefe["x"] += round(state.jefe["vel_x"] * _f)
    x_min = int(c.ANCHO * c.MARGEN_X) + 20
    x_max = int(c.ANCHO * (1 - c.MARGEN_X)) - 20
    if state.jefe["x"] < x_min or state.jefe["x"] + state.jefe["ancho"] > x_max:
        state.jefe["vel_x"] *= -1
        state.jefe["x"] = max(x_min, min(x_max - state.jefe["ancho"], state.jefe["x"]))
    if state.jefe["fase"] == 3:
        state.jefe["y"] = 52 + int(14 * math.sin(ta / 520))
    base_y = state.jefe["y"] + state.jefe["alto"]

    if state.jefe["fase"] == 1:
        xs = [120, 360, 600, 840]
        for idx, parte in enumerate(state.jefe["partes"]):
            parte[0].x = int(state.jefe["x"] + xs[idx] - 120)
            parte[0].y = base_y
        if ta > state.jefe["timer_ataque"]:
            state.jefe["timer_ataque"] = ta + 1200
            for parte in state.jefe["partes"]:
                state.balas_enemigas.append(
                    [
                        pygame.Rect(parte[0].centerx, parte[0].bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                        0,
                        c.BALA_ENE_V,
                        "normal",
                    ]
                )
                state.balas_enemigas.append(
                    [
                        pygame.Rect(
                            parte[0].centerx - 8, parte[0].bottom, c.BALA_ENE_W, c.BALA_ENE_H
                        ),
                        -1.4,
                        c.BALA_ENE_V,
                        "normal",
                    ]
                )
                state.balas_enemigas.append(
                    [
                        pygame.Rect(
                            parte[0].centerx + 8, parte[0].bottom, c.BALA_ENE_W, c.BALA_ENE_H
                        ),
                        1.4,
                        c.BALA_ENE_V,
                        "normal",
                    ]
                )
    elif state.jefe["fase"] == 2:
        core = state.jefe["partes"][0]
        core[0].x = int(state.jefe["x"] + state.jefe["ancho"] // 2 - core[0].width // 2)
        core[0].y = base_y
        if ta > state.jefe["timer_escudo"]:
            state.jefe["escudo_abierto"] = not state.jefe["escudo_abierto"]
            state.jefe["timer_escudo"] = ta + (900 if state.jefe["escudo_abierto"] else 1200)
        if ta > state.jefe["timer_ataque"]:
            state.jefe["timer_ataque"] = ta + 1050
            dx = nave_rect.centerx - core[0].centerx
            dy = nave_rect.top - core[0].bottom
            d = math.sqrt(dx**2 + dy**2) or 1
            state.balas_enemigas.append(
                [
                    pygame.Rect(core[0].centerx, core[0].bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                    (dx / d) * 5.6,
                    (dy / d) * 5.6,
                    "normal",
                ]
            )
            state.balas_enemigas.append(
                [
                    pygame.Rect(core[0].centerx, core[0].bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                    -2.0,
                    c.BALA_ENE_V + 0.5,
                    "normal",
                ]
            )
            state.balas_enemigas.append(
                [
                    pygame.Rect(core[0].centerx, core[0].bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                    2.0,
                    c.BALA_ENE_V + 0.5,
                    "normal",
                ]
            )
    elif state.jefe["fase"] == 3:
        if ta > state.jefe["timer_ataque"]:
            state.jefe["timer_ataque"] = ta + 800
            dx = nave_rect.centerx - (state.jefe["x"] + state.jefe["ancho"] // 2)
            dy = nave_rect.top - (state.jefe["y"] + state.jefe["alto"])
            d = math.sqrt(dx**2 + dy**2) or 1
            state.balas_enemigas.append(
                [
                    pygame.Rect(
                        state.jefe["x"] + state.jefe["ancho"] // 2,
                        state.jefe["y"] + state.jefe["alto"],
                        c.BALA_ENE_W,
                        c.BALA_ENE_H,
                    ),
                    (dx / d) * 7.5,
                    (dy / d) * 7.5,
                    "normal",
                ]
            )
        if ta > state.jefe["timer_fase3"]:
            state.jefe["timer_fase3"] = ta + 2600
            for _ in range(random.randint(2, 4)):
                sx = random.randint(80, c.ANCHO - 120)
                sy = state.jefe["y"] + state.jefe["alto"] + 15
                tipo_e = random.choice(["comun", "torreta", "zigzag"])
                nr = pygame.Rect(sx, sy, c.E_A, c.E_B)
                if tipo_e == "torreta":
                    e = Enemy(
                        nr,
                        0,
                        "torreta",
                        5,
                        {"rafaga_restante": 4, "recarga_fin": 0, "ultimo_tiro": 0},
                    )
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                elif tipo_e == "zigzag":
                    e = Enemy(
                        nr,
                        random.choice([-2.7, 2.7]),
                        "zigzag",
                        4,
                        {"timer_inv": 0, "timer_disparo": 0},
                    )
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                else:
                    e = Enemy(nr, random.choice([-2.5, 2.5]), "comun", 3, {})
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
    elif state.jefe["fase"] == 4:
        if ta > state.jefe["timer_fase4"]:
            state.jefe["timer_fase4"] = ta + 1200
            state.jefe["partes"][state.jefe["fase4_objetivo"]][2]["activo"] = False
            state.jefe["fase4_objetivo"] = (state.jefe["fase4_objetivo"] + 1) % len(
                state.jefe["partes"]
            )
            while state.jefe["partes"][state.jefe["fase4_objetivo"]][1] <= 0:
                state.jefe["fase4_objetivo"] = (state.jefe["fase4_objetivo"] + 1) % len(
                    state.jefe["partes"]
                )
            state.jefe["partes"][state.jefe["fase4_objetivo"]][2]["activo"] = True
        if ta > state.jefe["timer_ataque"]:
            state.jefe["timer_ataque"] = ta + 650
            centro_x = state.jefe["x"] + state.jefe["ancho"] // 2
            centro_y = state.jefe["y"] + state.jefe["alto"]
            for ang in (-0.35, 0.0, 0.35):
                dx = math.cos(ang) * 5.6
                dy = math.sin(ang) * 5.6 + 4.5
                state.balas_enemigas.append(
                    [pygame.Rect(centro_x, centro_y, c.BALA_ENE_W, c.BALA_ENE_H), dx, dy, "normal"]
                )


def dibujar_barra_vida_jefe(surf: pygame.Surface) -> None:
    """Dibuja la barra de vida del jefe en la parte superior de la pantalla (T9/T14)."""
    if not state.jefe["activo"]:
        return

    barra_ancho = 400
    barra_alto = 20
    barra_x = c.ANCHO // 2 - barra_ancho // 2
    barra_y = 30

    # Calcular vida total y vida actual según la fase
    vida_total = 0
    vida_actual = 0
    segmentos = 1

    if state.jefe["fase"] == 1:
        vida_total = 280  # 4 partes x 70
        vida_actual = sum(parte[1] for parte in state.jefe["partes"])
        segmentos = 4
    elif state.jefe["fase"] == 2:
        vida_total = 180
        vida_actual = state.jefe["partes"][0][1]
        segmentos = 1
    elif state.jefe["fase"] == 3:
        vida_total = 220
        vida_actual = state.jefe["vida_fase3"]
        segmentos = 1
    elif state.jefe["fase"] == 4:
        vida_total = 165  # 3 partes x 55
        vida_actual = sum(parte[1] for parte in state.jefe["partes"])
        segmentos = 3

    # Nombre del jefe (jerarquía: título de sección).
    u.F_TITULO.blit_c(surf, state.jefe["nombre"], c.ANCHO // 2, barra_y - 34, c.NEON_ROJO)

    # Fondo de la barra
    pygame.draw.rect(surf, (30, 30, 40), (barra_x, barra_y, barra_ancho, barra_alto))
    pygame.draw.rect(surf, c.NEON_BLANCO, (barra_x, barra_y, barra_ancho, barra_alto), 2)

    # Barra de vida (VERDE→AMARILLO→ROJO por ratio, T15)
    if vida_total > 0:
        vida_ratio = max(0, vida_actual / vida_total)
        color_vida = (
            c.NEON_VERDE
            if vida_ratio > 0.5
            else (c.NEON_AMARILLO if vida_ratio > 0.25 else c.NEON_ROJO)
        )
        pygame.draw.rect(
            surf, color_vida, (barra_x, barra_y, int(barra_ancho * vida_ratio), barra_alto)
        )
        # Línea fina neón coherente con la paleta (T9).
        pygame.draw.line(
            surf,
            color_vida,
            (barra_x, barra_y),
            (barra_x + int(barra_ancho * vida_ratio), barra_y),
            1,
        )

        # Marcas de fase (ticks por segmento) — redundancia de forma (T14).
        if segmentos > 1:
            for s in range(1, segmentos):
                tx = barra_x + int(barra_ancho * s / segmentos)
                pygame.draw.line(
                    surf, c.UI_BARRA_TICK, (tx, barra_y - 2), (tx, barra_y + barra_alto + 2), 1
                )

    # Texto de fase con icono redundante (◆) para daltonismo (T14).
    texto_fase = f"◆ FASE {state.jefe['fase']}"
    u.F_HUD.blit_c(surf, texto_fase, c.ANCHO // 2, barra_y + barra_alto + 5, c.NEON_CIAN)


def dibujar_jefe(surf: pygame.Surface, ta: int) -> None:
    """Dibuja el jefe en pantalla."""
    if not state.jefe["activo"]:
        return

    j = state.jefe
    color_base = c.NEON_ROJO
    color_secundario = c.NEON_AMARILLO

    # Cambiar color según fase
    if j["fase"] == 2:
        color_base = c.NEON_PURPURA
        color_secundario = c.NEON_ROSA
    elif j["fase"] == 3:
        color_base = c.NEON_CIAN
        color_secundario = c.NEON_AZUL
    elif j["fase"] == 4:
        color_base = c.NEON_NARANJA
        color_secundario = c.NEON_ROJO

    # Cuerpo principal del jefe
    cuerpo_rect = pygame.Rect(j["x"], j["y"], j["ancho"], j["alto"])
    pygame.draw.rect(surf, (20, 0, 0), cuerpo_rect)
    pygame.draw.rect(surf, color_base, cuerpo_rect, 3)

    # Detalles internos
    for i in range(4):
        cx = j["x"] + (i + 1) * j["ancho"] // 5
        cy = j["y"] + j["alto"] // 2
        pygame.draw.circle(surf, color_secundario, (cx, cy), 15, 2)
        pygame.draw.circle(surf, color_base, (cx, cy), 8)

    # Cañones laterales y paneles para dar volumen (todo por código).
    grosor = max(4, j["ancho"] // 60)
    # Cañones en los bordes inferior del cuerpo.
    pygame.draw.rect(surf, color_secundario, (j["x"] + 8, j["y"] + j["alto"] - 14, 22, 14))
    pygame.draw.rect(
        surf, color_secundario, (j["x"] + j["ancho"] - 30, j["y"] + j["alto"] - 14, 22, 14)
    )
    # Paneles / líneas horizontales.
    for k in range(1, 4):
        yy = j["y"] + j["alto"] * k // 4
        pygame.draw.line(
            surf, color_secundario, (j["x"] + 10, yy), (j["x"] + j["ancho"] - 10, yy), 1
        )
    # Ventanas superiores.
    for i in range(6):
        wx = j["x"] + 20 + i * (j["ancho"] - 40) // 5
        pygame.draw.circle(surf, color_secundario, (wx, j["y"] + 14), 3)

    # Dibujar partes según fase
    for parte in j["partes"]:
        rect, vida, ctrl = parte
        if j["fase"] == 4 and not ctrl.get("activo", True):
            pygame.draw.rect(surf, (40, 40, 40), rect)
            pygame.draw.rect(surf, (60, 60, 60), rect, 2)
        else:
            pygame.draw.rect(surf, (30, 0, 0), rect)
            pygame.draw.rect(surf, color_base, rect, 2)
            # Indicador de vida de la parte
            vida_ratio = vida / 70.0
            barra_vida = pygame.Rect(rect.x, rect.y - 6, int(rect.width * vida_ratio), 4)
            pygame.draw.rect(surf, c.NEON_VERDE, barra_vida)

    # Escudo en fase 2
    if j["fase"] == 2 and not j["escudo_abierto"]:
        escudo_rect = pygame.Rect(j["x"] - 5, j["y"] - 5, j["ancho"] + 10, j["alto"] + 10)
        alpha = int(80 + 40 * math.sin(ta / 200))
        escudo_surf = pygame.Surface((escudo_rect.width, escudo_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(escudo_surf, (*c.NEON_CIAN, alpha), escudo_surf.get_rect(), 3)
        surf.blit(escudo_surf, escudo_rect)

    dibujar_barra_vida_jefe(surf)


def _formaciones_para_nivel(nivel: int) -> list[str]:
    """Devuelve las formaciones disponibles para un nivel según el rango alcanzado."""
    formaciones = [c.FORMACION_GRID]
    for nivel_min, lista in c.FORMACIONES_POR_NIVEL.items():
        if nivel >= nivel_min:
            formaciones = lista
    return formaciones


def _posiciones_formacion(formacion: str, nivel: int, num: int) -> list[tuple[int, int]]:
    """Genera una lista de (x, y) centradas en el área de juego para la formación."""
    x_min = int(c.ANCHO * c.MARGEN_X)
    x_max = int(c.ANCHO * (1 - c.MARGEN_X))
    ancho = max(10, x_max - x_min)
    pos = []
    col_w = 100
    if formacion == c.FORMACION_LINEA:
        n = max(1, num)
        for i in range(n):
            x = x_min + (ancho * (i + 0.5) / n)
            pos.append((int(x), 90))
    elif formacion == c.FORMACION_V_SHAPE:
        capa = 0
        while len(pos) < num:
            y = 90 + capa * 60
            count = 2**capa if capa > 0 else 1
            for j in range(count):
                if len(pos) >= num:
                    break
                x = c.ANCHO / 2 + (j - (count - 1) / 2) * 90
                pos.append((int(x), int(y)))
            capa += 1
    elif formacion == c.FORMACION_ESCALONADA:
        cols = max(4, min(8, ancho // col_w))
        i = 0
        fila = 0
        while len(pos) < num:
            col = i % cols
            offset = (col_w / 2) if (fila % 2 == 1) else 0
            x = x_min + col * col_w + 10 + offset
            y = 90 + fila * 56
            pos.append((int(x), int(y)))
            i += 1
            if i % cols == 0:
                fila += 1
    elif formacion == c.FORMACION_CRUCERO:
        cols = max(4, min(8, ancho // col_w))
        fila = 0
        i = 0
        while len(pos) < num:
            col = i % cols
            x = x_min + col * col_w + 10
            y = 90 + fila * 56
            pos.append((int(x), int(y)))
            i += 1
            if i % cols == 0:
                fila += 1
    else:  # FORMACION_GRID
        cols = max(4, min(8, ancho // col_w))
        fila = 0
        i = 0
        while len(pos) < num:
            col = i % cols
            x = x_min + col * col_w + 10
            y = 90 + fila * 56
            pos.append((int(x), int(y)))
            i += 1
            if i % cols == 0:
                fila += 1
    return pos


def _roll_tipo(nivel: int, conteos: dict[str, int]) -> tuple[str, int, dict[str, Any]]:
    """Elige (tipo, hp, ctrl) para un slot respetando límites por nivel y cooperación."""
    hp_base = 1.35
    # Tipos de cooperación nuevos
    if nivel >= 8 and conteos.get("comandante", 0) < 1 and random.random() < 0.10:
        conteos["comandante"] = conteos.get("comandante", 0) + 1
        return ("comandante", int((15 + nivel * 2.5) * hp_base), {"next_ataque": 0})
    if nivel >= 12 and conteos.get("protector", 0) < 2 and random.random() < 0.08:
        conteos["protector"] = conteos.get("protector", 0) + 1
        return ("protector", int((20 + nivel * 4) * hp_base), {"protector_lento": True})
    if nivel >= 10 and conteos.get("francotirador_apoyo", 0) < 1 and random.random() < 0.06:
        conteos["francotirador_apoyo"] = conteos.get("francotirador_apoyo", 0) + 1
        return (
            "francotirador_apoyo",
            int((7 + nivel // 2) * hp_base),
            {"marca_timer": 0, "next_shot": 0},
        )

    # Tipos clásicos de nivel alto
    if nivel >= 14:
        r = random.random()
        if r < 0.07 and conteos.get("destroyer", 0) < 2:
            conteos["destroyer"] = conteos.get("destroyer", 0) + 1
            return ("destroyer", int((70 + nivel * 4) * hp_base), {"next_burst": 0})
        elif r < 0.12 and conteos.get("sniper", 0) < 3:
            conteos["sniper"] = conteos.get("sniper", 0) + 1
            return ("sniper", int((9 + nivel // 3) * hp_base), {"next_shot": 0})
        elif r < 0.18 and conteos.get("shielder", 0) < 3:
            conteos["shielder"] = conteos.get("shielder", 0) + 1
            return (
                "shielder",
                int((11 + nivel // 2) * hp_base),
                {"shield_timer": 0, "shield_active": True},
            )
        elif r < 0.24 and conteos.get("assassin", 0) < 3:
            conteos["assassin"] = conteos.get("assassin", 0) + 1
            return ("assassin", int((7 + nivel // 4) * hp_base), {"tele_cool": 0})
        elif r < 0.30 and conteos.get("laser", 0) < 2:
            conteos["laser"] = conteos.get("laser", 0) + 1
            return (
                "laser",
                int((10 + nivel // 3) * hp_base),
                {"laser_activo": True, "next_shot": 0, "recarga_fin": 0},
            )
        elif r < 0.45:
            conteos["swarm"] = conteos.get("swarm", 0) + 1
            return ("swarm", int(4 * hp_base), {"timer_inv": 0})
    # Tipos básicos por nivel
    if nivel >= 5 and random.random() < 0.14 and conteos.get("fantasma", 0) < 3:
        conteos["fantasma"] = conteos.get("fantasma", 0) + 1
        return (
            "fantasma",
            int(8 * hp_base),
            {"visible": True, "timer_cambio": 0, "invulnerable": False},
        )
    if nivel >= 4 and random.random() < 0.10 and conteos.get("bomber", 0) < 2:
        conteos["bomber"] = conteos.get("bomber", 0) + 1
        return ("bomber", int(7 * hp_base), {"timer_bomba": 0})
    if nivel >= 3 and random.random() < 0.12 and conteos.get("torreta", 0) < 3:
        conteos["torreta"] = conteos.get("torreta", 0) + 1
        return (
            "torreta",
            int(7 * hp_base),
            {"rafaga_restante": 5, "recarga_fin": 0, "ultimo_tiro": 0},
        )
    if nivel >= 2 and random.random() < 0.12 and conteos.get("zigzag", 0) < 3:
        conteos["zigzag"] = conteos.get("zigzag", 0) + 1
        return ("zigzag", int(5 * hp_base), {"timer_inv": 0, "timer_disparo": 0})
    return ("comun", int(4 * hp_base), {})


def _generar_grupo(nivel: int, formacion: str, num: int, hp_mult: float = 1.0, vel_mult: float = 1.0, crucero_centro: bool = False) -> list[Any]:
    """Genera una lista de Enemy para un grupo de ola con la formación indicada."""
    posiciones = _posiciones_formacion(formacion, nivel, num)
    conteos: dict[str, int] = {}
    diff = getattr(c, "difficulty_multiplier", 1.0)
    x_min = int(c.ANCHO * c.MARGEN_X)
    x_max = int(c.ANCHO * (1 - c.MARGEN_X))
    ancho = x_max - x_min
    banda_centro = ancho * 0.15
    centro_x = c.ANCHO / 2
    enemigos = []
    for x, y in posiciones:
        tipo, hp, ctrl = _roll_tipo(nivel, conteos)
        hp_final = int(hp * hp_mult)
        vx = random.choice([-2.5, 2.5]) * vel_mult * diff
        if tipo in ("torreta", "sniper", "comandante", "protector", "francotirador_apoyo"):
            vx = 0
        if crucero_centro and abs(x - centro_x) < banda_centro:
            hp_final = int(hp_final * 1.6) + 4
        nr = pygame.Rect(int(x), int(y), c.E_A, c.E_B)
        ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
        enemigos.append(Enemy(nr, vx, tipo, hp_final, ctrl))
    return enemigos


def _inicializar_enemigos_clasicos(nivel_actual: int) -> None:
    """Lógica original de generación (jefes y modos especiales)."""
    patron = nivel_actual % 6
    x_min = int(c.ANCHO * c.MARGEN_X)
    x_max = int(c.ANCHO * (1 - c.MARGEN_X))
    ancho_juego = x_max - x_min
    columnas = min(8, max(4, ancho_juego // 100))
    filas = min(4, max(2, nivel_actual // 3 + 1))

    kamikaze_threshold = max(10, 50 - nivel_actual * 2)

    torretas = 0
    zigzags = 0
    bombers = 0
    fantasmas = 0
    snipers = 0
    shielders = 0
    assassins = 0
    swarms = 0
    destroyers = 0
    lasers = 0

    for fila in range(filas):
        for col in range(columnas):
            if random.random() < 0.07:
                continue
            x = x_min + col * (ancho_juego // columnas) + 10
            y = 100 + fila * 56
            nr = pygame.Rect(x, y, c.E_A, c.E_B)
            vx = random.choice([-2.5, 2.5])
            if nivel_actual >= 5 and fila == 0 and col % 2 == 0 and fantasmas < 2:
                e = Enemy(
                    nr,
                    vx,
                    "fantasma",
                    6,
                    {"visible": True, "timer_cambio": 0, "invulnerable": False},
                )
                e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                state.enemigos.append(e)
                fantasmas += 1
            elif nivel_actual >= 4 and fila <= 1 and col % 3 == 1 and bombers < 2:
                e = Enemy(nr, vx, "bomber", 5, {"timer_bomba": 0})
                e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                state.enemigos.append(e)
                bombers += 1
            elif nivel_actual >= 3 and fila == 1 and col % 2 == 0 and torretas < 3:
                e = Enemy(
                    nr, 0, "torreta", 5, {"rafaga_restante": 5, "recarga_fin": 0, "ultimo_tiro": 0}
                )
                e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                state.enemigos.append(e)
                torretas += 1
            elif nivel_actual >= 2 and (col == 0 or col == columnas - 1) and zigzags < 3:
                e = Enemy(
                    nr,
                    vx * 1.15 * getattr(c, "difficulty_multiplier", 1.0),
                    "zigzag",
                    4,
                    {"timer_inv": 0, "timer_disparo": 0},
                )
                e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                state.enemigos.append(e)
                zigzags += 1
            elif nivel_actual >= 14:
                r = random.random()
                if r < 0.06 and destroyers < 2:
                    e = Enemy(nr, vx * 0.6, "destroyer", 50 + nivel_actual * 3, {"next_burst": 0})
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                    destroyers += 1
                elif r < 0.10 and snipers < 3:
                    e = Enemy(nr, 0, "sniper", 6 + nivel_actual // 4, {"next_shot": 0})
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                    snipers += 1
                elif r < 0.16 and shielders < 3:
                    e = Enemy(
                        nr,
                        vx * 0.6,
                        "shielder",
                        8 + nivel_actual // 3,
                        {"shield_timer": 0, "shield_active": True},
                    )
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                    shielders += 1
                elif r < 0.22 and assassins < 3:
                    e = Enemy(nr, vx, "assassin", 5 + nivel_actual // 6, {"tele_cool": 0})
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                    assassins += 1
                elif r < 0.28 and lasers < 2:
                    e = Enemy(
                        nr,
                        0,
                        "laser",
                        7 + nivel_actual // 5,
                        {"laser_activo": True, "next_shot": 0, "recarga_fin": 0},
                    )
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                    lasers += 1
                elif r < 0.40:
                    e = Enemy(nr, vx * 1.2, "swarm", 3, {"timer_inv": 0})
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
                    swarms += 1
                else:
                    e = Enemy(nr, vx, "comun", 3, {})
                    e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                    state.enemigos.append(e)
            else:
                e = Enemy(nr, vx, "comun", 3, {})
                e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                state.enemigos.append(e)

    if nivel_actual >= 6:
        vt = 50 + nivel_actual * 5
        rt = pygame.Rect(
            x_min + ancho_juego // 2 - c.ET_A // 2, 100 + (filas + 1) * 56, c.ET_A, c.ET_B
        )
        e = Enemy(rt, 2.0 * getattr(c, "difficulty_multiplier", 1.0), "tanque", vt, {})
        e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
        state.enemigos.append(e)

    if nivel_actual >= 7:
        fx = random.randint(x_min, x_max - c.E_A)
        fy = random.randint(80, 200)
        rf = pygame.Rect(fx, fy, c.E_A, c.E_B)
        e = Enemy(
            rf,
            (2.5 if fx < x_min + ancho_juego // 2 else -2.5)
            * getattr(c, "difficulty_multiplier", 1.0),
            "fantasma",
            4,
            {"visible": True, "timer_cambio": 0, "invulnerable": False},
        )
        e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
        state.enemigos.append(e)


def inicializar_enemigos(nivel_actual: int) -> None:
    """Inicializa los enemigos: modos especiales/jefes mantienen lógica clásica;
    niveles normales usan sistema de olas y formaciones."""
    state.enemigos.clear()
    state.jefe_derrotado_nivel = False
    state.jefe["activo"] = False
    state.grupos_ola = []
    state.eventos_nivel = []
    state.nivel_eventos_activos = []
    state.olas_pendientes = False
    state.ola_actual = 0
    state.timer_transicion_ola = 0
    state.primera_muerte_nivel = False
    state.enemigos_iniciales_nivel = 0
    state.barrage_timer = 0

    recargar_sprites_por_nivel(nivel_actual)

    es_jefe = nivel_actual % 10 == 0
    if es_jefe or state.modo_especial:
        _inicializar_enemigos_clasicos(nivel_actual)
        return

    # Niveles normales: sistema de olas
    num_grupos = min(4, 1 + nivel_actual // 5)
    formaciones_posibles = _formaciones_para_nivel(nivel_actual)
    enemigos_base = 6 + nivel_actual // 2

    # Primera ola siempre en formación grid
    state.formacion_actual = c.FORMACION_GRID
    primera = _generar_grupo(nivel_actual, c.FORMACION_GRID, enemigos_base, hp_mult=1.0)
    state.enemigos.extend(primera)

    # Grupos adicionales (con escalación interna)
    for g in range(1, num_grupos):
        formacion = random.choice(formaciones_posibles)
        hp_mult = 1.0 + 0.2 * g
        vel_mult = 1.0 + 0.15 * g
        es_ultima = g == num_grupos - 1
        grupo: dict[str, Any] = {
            "enemigos": _generar_grupo(
                nivel_actual,
                formacion,
                enemigos_base,
                hp_mult=hp_mult,
                vel_mult=vel_mult,
                crucero_centro=(formacion == c.FORMACION_CRUCERO),
            ),
            "formacion": formacion,
            "entrada_completa": False,
            "hp_mult": hp_mult,
            "vel_mult": vel_mult,
            "ultima_ola": es_ultima and num_grupos >= 3,
            "desde_borde": es_ultima,
        }
        # Ola 3 garantiza un comandante o protector si el nivel aplica
        if es_ultima and nivel_actual >= 8 and random.random() < 0.6:
            tipo_garantizado = "comandante" if nivel_actual >= 8 else None
            if nivel_actual >= 12 and random.random() < 0.5:
                tipo_garantizado = "protector"
            if tipo_garantizado:
                gx = c.ANCHO / 2
                gy = 90
                hp_g = (
                    8 + nivel_actual * 2
                    if tipo_garantizado == "comandante"
                    else 12 + nivel_actual * 3
                )
                ng = pygame.Rect(int(gx), int(gy), c.E_A, c.E_B)
                ctrl_g = {} if tipo_garantizado == "comandante" else {"protector_lento": True}
                e = Enemy(ng, 0, tipo_garantizado, int(hp_g * hp_mult), ctrl_g)
                e.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                grupo["enemigos"].append(e)
        state.grupos_ola.append(grupo)

    state.olas_pendientes = len(state.grupos_ola) > 0
    state.enemigos_iniciales_nivel = len(state.enemigos)


def _posicionar_desde_bordes(enemigos: list[Any]) -> None:
    """Coloca los enemigos entrando desde los bordes laterales."""
    x_min = int(c.ANCHO * c.MARGEN_X)
    x_max = int(c.ANCHO * (1 - c.MARGEN_X))
    for i, e in enumerate(enemigos):
        if i % 2 == 0:
            e.rect.x = x_min + 5
            e.vx = abs(e.vx) if e.vx != 0 else 2.5
        else:
            e.rect.x = x_max - c.E_A - 5
            e.vx = -abs(e.vx) if e.vx != 0 else -2.5
        e.rect.y = 90 + (i // 2) * 56
        if e.tipo in ("torreta", "sniper", "comandante", "protector", "francotirador_apoyo"):
            e.vx = 0


def actualizar_transicion_olas(ta: int) -> None:
    """Maneja la pausa y spawn de grupos de ola subsecuentes."""
    if not state.olas_pendientes:
        return
    if len(state.enemigos) > 0 or len(state.balas_enemigas) > 0:
        state.timer_transicion_ola = 0
        return

    if state.timer_transicion_ola == 0:
        state.timer_transicion_ola = ta + c.DURACION_TRANSICION_OLA
        obtener_notificaciones().agregar("PREPARANDO SIGUIENTE OLA", c.NEON_CIAN, 2200)
    elif ta >= state.timer_transicion_ola:
        if state.ola_actual < len(state.grupos_ola):
            grupo = state.grupos_ola[state.ola_actual]
            enemigos = grupo["enemigos"]
            if grupo.get("desde_borde"):
                _posicionar_desde_bordes(enemigos)
            vel_mult = grupo.get("vel_mult", 1.0)
            for e in enemigos:
                if e.vx != 0:
                    e.vx *= vel_mult
                if grupo.get("ultima_ola"):
                    e.vx *= 1.15
            state.enemigos.extend(enemigos)
            state.ola_actual += 1
            state.timer_transicion_ola = 0
            state.formacion_actual = grupo["formacion"]
            _snd("levelup")
            if grupo.get("ultima_ola"):
                obtener_notificaciones().agregar("ÚLTIMA OLA - ¡ÚLTIMO EMPEÑO!", c.NEON_ROJO, 2000)
            else:
                obtener_notificaciones().agregar("¡NUEVA OLA!", c.NEON_VERDE, 1600)
        if state.ola_actual >= len(state.grupos_ola):
            state.olas_pendientes = False


def generar_eventos_nivel(nivel: int) -> None:
    """Genera 2-3 eventos dinamicos aleatorios a partir del nivel 4."""
    state.eventos_nivel = []
    state.nivel_eventos_activos = []
    if nivel < 4:
        return
    tipos = [c.EVENTO_REFUERZO, c.EVENTO_ALARMA, c.EVENTO_CLIMA, c.EVENTO_ULTIMO_EMPEÑO]
    random.shuffle(tipos)
    num = random.randint(2, 3)
    triggers = {
        c.EVENTO_REFUERZO: "50%_muertos",
        c.EVENTO_ALARMA: "primer_muerte",
        c.EVENTO_CLIMA: "timer_30s",
        c.EVENTO_ULTIMO_EMPEÑO: "20%_restantes",
    }
    for t in tipos[:num]:
        state.eventos_nivel.append(
            {
                "tipo": t,
                "trigger": triggers[t],
                "activado": False,
                "datos": {},
            }
        )


def _activar_evento(ev: dict[str, Any], ta: int) -> None:
    """Ejecuta el efecto de un evento y marca notificacion."""
    ev["activado"] = True
    t = ev["tipo"]
    nivel = state.nivel
    if t == c.EVENTO_REFUERZO:
        n = random.randint(5, 8)
        refuerzos = _generar_grupo(nivel, c.FORMACION_LINEA, n, hp_mult=1.3)
        state.enemigos.extend(refuerzos)
        state.enemigos_iniciales_nivel += n
        obtener_notificaciones().agregar("¡REFUERZOS ENEMIGOS!", c.NEON_ROJO, 2500)
        _snd("explosion")
    elif t == c.EVENTO_ALARMA:
        for e in state.enemigos:
            if e.vx != 0:
                e.vx *= 1.4
        obtener_notificaciones().agregar("¡ALARMA! Velocidad enemiga +40%", c.NEON_AMARILLO, 2500)
        _snd("boss")
    elif t == c.EVENTO_CLIMA:
        if state.clima_activo is None:
            clima = random.choice(["niebla", "meteoritos", "asteroides"])
            state.clima_activo = clima
            state.clima_duracion = random.randint(20000, 40000)
            state.clima_timer = ta + state.clima_duracion
            obtener_notificaciones().agregar(
                f"CLIMA CAMBIADO: {clima.upper()}", c.NEON_BLANCO, 2500
            )
    elif t == c.EVENTO_ULTIMO_EMPEÑO:
        ev["datos"] = {
            "wave": 0,
            "max_waves": 3,
            "next_wave": ta + 500,
            "per_wave": 7,
            "interval": 4000,
        }
        obtener_notificaciones().agregar("ULTIMO EMPENO: KAMIKAZES ACERCANDOSE!", c.NEON_ROJO, 3000)
        _snd("explosion")
    state.nivel_eventos_activos.append(ev)


def actualizar_eventos_nivel(ta: int) -> None:
    """Evalúa y activa eventos de nivel según sus triggers."""
    if state.enemigos_iniciales_nivel > 0:
        for ev in state.eventos_nivel:
            if ev["activado"]:
                continue
            trig = ev["trigger"]
            disparar = False
            if trig == "50%_muertos":
                muertos = state.enemigos_iniciales_nivel - len(state.enemigos)
                if muertos >= state.enemigos_iniciales_nivel * 0.5:
                    disparar = True
            elif trig == "primer_muerte":
                if state.primera_muerte_nivel:
                    disparar = True
            elif trig == "timer_30s":
                if ta - state.nivel_inicio_timer >= 30000:
                    disparar = True
            elif trig == "20%_restantes":
                if len(state.enemigos) <= max(1, int(state.enemigos_iniciales_nivel * 0.2)):
                    disparar = True
            if disparar:
                _activar_evento(ev, ta)

    for ev in state.nivel_eventos_activos:
        if ev["tipo"] != c.EVENTO_ULTIMO_EMPEÑO:
            continue
        datos = ev.get("datos")
        if not datos:
            continue
        wave = datos.get("wave", 0)
        max_waves = datos.get("max_waves", 3)
        next_wave = datos.get("next_wave", 0)
        per_wave = datos.get("per_wave", 7)
        interval = datos.get("interval", 4000)
        if wave < max_waves and ta >= next_wave:
            datos["wave"] = wave + 1
            datos["next_wave"] = ta + interval
            x_min = int(c.ANCHO * c.MARGEN_X)
            x_max = int(c.ANCHO * (1 - c.MARGEN_X)) - c.E_A
            playable_width = max(1, x_max - x_min)
            for i in range(per_wave):
                seg = per_wave - 1 if per_wave > 1 else 1
                x = x_min + int((i / seg) * playable_width) + random.randint(-15, 15)
                x = max(x_min, min(x, x_max - c.E_A))
                nr = pygame.Rect(x, 90, c.E_A, c.E_B)
                h_drift = random.uniform(-1.5, 1.5)
                ctrl = {
                    "vel_k_x": h_drift,
                    "vel_k_y": 6.0,
                    "origen_x": x,
                    "origen_y": 90,
                    "regresando": False,
                }
                ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
                state.enemigos.append(Enemy(nr, 0, "kamikaze", max(2, 1 + state.nivel // 5), ctrl))


def aplicar_buffs_comandante() -> None:
    """Aplica buffs de comandantes a enemigos en su rango de influencia."""
    comandantes = [e for e in state.enemigos if e.tipo == "comandante"]
    for e in state.enemigos:
        if e.tipo == "comandante":
            e.ctrl["buff_comandante"] = False
            e.ctrl["vel_buff"] = 1.0
            e.ctrl["disparo_buff"] = 1.0
            continue
        buffed = False
        for cmd in comandantes:
            dx = e.rect.centerx - cmd.rect.centerx
            dy = e.rect.centery - cmd.rect.centery
            if dx * dx + dy * dy <= c.RADIO_INFLUENCIA_COMANDANTE**2:
                buffed = True
                break
        e.ctrl["buff_comandante"] = buffed
        if buffed:
            e.ctrl["vel_buff"] = 1.25
            e.ctrl["disparo_buff"] = 0.85
        else:
            e.ctrl["vel_buff"] = 1.0
            e.ctrl["disparo_buff"] = 1.0


def _calcular_protegidos() -> None:
    """Marca enemigos detrás de un protector (misma columna) como protegidos."""
    protectores = [e for e in state.enemigos if e.tipo == "protector"]
    for e in state.enemigos:
        e.ctrl["protegido"] = False
    for p in protectores:
        for e in state.enemigos:
            if e is p or e.tipo == "protector":
                continue
            if abs(e.rect.centerx - p.rect.centerx) <= c.E_A and e.rect.y > p.rect.y:
                e.ctrl["protegido"] = True


def verificar_ataque_coordinado(ta: int) -> None:
    """Barrage sincronizado cuando hay >=3 enemigos y >=1 sniper/torreta."""
    if state.barrage_timer == 0:
        state.barrage_timer = ta + random.randint(8000, 12000)
        return
    if ta < state.barrage_timer:
        return
    state.barrage_timer = ta + random.randint(8000, 12000)
    vivos = [e for e in state.enemigos if e.tipo not in ("kamikaze",)]
    if len(vivos) < 3:
        return
    tiene_artilleria = any(e.tipo in ("sniper", "torreta") for e in vivos)
    if not tiene_artilleria:
        return
    for e in vivos[:8]:
        state.balas_enemigas.append(
            [
                pygame.Rect(e.rect.centerx, e.rect.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                0,
                c.BALA_ENE_V,
                "normal",
            ]
        )


def generar_escudos() -> None:
    """Genera los escudos protectores."""
    state.escudos.clear()
    bw = bh = 8
    x_min = int(c.ANCHO * c.MARGEN_X) + 20
    x_max = int(c.ANCHO * (1 - c.MARGEN_X)) - 20 - 12 * bw
    if x_max < x_min:
        x_max = x_min
    step = max(1, (x_max - x_min) // 3)
    for xb in [x_min, x_min + step, x_min + 2 * step, x_min + 3 * step]:
        for f in range(6):
            for col in range(12):
                if f >= 4 and 3 <= col <= 8:
                    continue
                state.escudos.append(pygame.Rect(xb + col * bw, c.ALTO - 280 + f * bh, bw, bh))


def puntos_tipo(tipo: str) -> int:
    return {
        "tanque": 500,
        "torreta": 150,
        "zigzag": 120,
        "bomber": 180,
        "fantasma": 200,
        "sniper": 320,
        "shielder": 400,
        "assassin": 240,
        "swarm": 90,
        "destroyer": 1200,
        "laser": 350,
    }.get(tipo, 100)


def actualizar_enemigos(ta: int, nave_rect: pygame.Rect, dt: float) -> None:
    """Actualiza todos los enemigos en pantalla."""
    _f = dt * 60
    # Kamikaze: convertir enemigos comunes en kamikazes
    if (
        state.nivel >= 6
        and random.randint(1, kamikaze_threshold := max(10, 50 - state.nivel * 2)) == 42
    ):
        cand = [e for e in state.enemigos if e.tipo == "comun"]
        if cand:
            e = random.choice(cand)
            dx = nave_rect.centerx - e.rect.centerx
            dy = nave_rect.top - e.rect.top
            d = math.sqrt(dx**2 + dy**2) or 1
            e.tipo = "kamikaze"
            e.ctrl = {
                "vel_k_x": (dx / d) * 5.5,
                "vel_k_y": (dy / d) * 5.5,
                "origen_x": e.rect.x,
                "origen_y": e.rect.y,
                "regresando": False,
            }

    # Cooperación: buffs de comandante y barrage coordinado
    aplicar_buffs_comandante()
    verificar_ataque_coordinado(ta)
    _calcular_protegidos()

    # Movimiento y disparos
    x_min = int(c.ANCHO * c.MARGEN_X)
    x_max = int(c.ANCHO * (1 - c.MARGEN_X)) - c.E_A
    shot_chance = max(
        5, int(max(60, 140 - state.nivel * 4) / max(0.5, getattr(c, "difficulty_multiplier", 1.0)))
    )
    if state.clima_activo == "niebla":
        shot_chance = int(shot_chance * 2.0)

    for datos_enemigo in state.enemigos:
        datos = cast(Enemy, datos_enemigo)
        rect_e = datos.rect
        if datos.tipo == "kamikaze":
            if not datos.ctrl.get("regresando", False):
                rect_e.x += round(datos.ctrl["vel_k_x"] * _f)
                rect_e.y += round(datos.ctrl["vel_k_y"] * _f)
                if rect_e.y > c.ALTO:
                    datos.ctrl["regresando"] = True
            else:
                dx = datos.ctrl["origen_x"] - rect_e.x
                dy = datos.ctrl["origen_y"] - rect_e.y
                d = math.sqrt(dx**2 + dy**2) or 1
                rect_e.x += round((dx / d) * 3.0 * _f)
                rect_e.y += round((dy / d) * 3.0 * _f)
                if d < 10:
                    datos.tipo = "comun"
                    datos.vx = random.choice([-2.5, 2.5])
                    datos.ctrl = {"next_shot": ta + random.randint(300, 1200)}
        elif datos.tipo == "tanque":
            cx = rect_e.centerx
            tx = nave_rect.centerx
            if cx < tx - 10:
                rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
            elif cx > tx + 10:
                rect_e.x -= round(datos.vx * _f)
        elif datos.tipo == "torreta":
            ctrl = datos.ctrl
            if ta >= ctrl.get("recarga_fin", 0) and ctrl.get("rafaga_restante", 0) == 0:
                ctrl["rafaga_restante"] = 5
            if ta < ctrl.get("recarga_fin", 0):
                pass
            elif ctrl.get("rafaga_restante", 0) > 0 and ta - ctrl.get("ultimo_tiro", 0) > 150:
                ctrl["ultimo_tiro"] = ta
                dx = nave_rect.centerx - datos.rect.centerx
                dy = nave_rect.top - datos.rect.centery
                d = math.sqrt(dx * dx + dy * dy) or 1
                state.balas_enemigas.append(
                    [
                        pygame.Rect(
                            datos.rect.centerx, datos.rect.bottom, c.BALA_ENE_W, c.BALA_ENE_H
                        ),
                        (dx / d) * 6,
                        (dy / d) * 6,
                        "normal",
                    ]
                )
                ctrl["rafaga_restante"] -= 1
                if ctrl["rafaga_restante"] == 0:
                    ctrl["recarga_fin"] = ta + int(2500 * datos.ctrl.get("disparo_buff", 1.0))
                ctrl["shoot_flash_timer"] = ta + 120
        elif datos.tipo == "zigzag":
            ctrl = datos.ctrl
            if ctrl.get("timer_inv", 0) == 0:
                ctrl["timer_inv"] = ta + 800
            elif ta > ctrl["timer_inv"]:
                datos.vx = -datos.vx
                ctrl["timer_inv"] = ta + 700
                rect_e.y += round(12 * _f)
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
        elif datos.tipo == "bomber":
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
            if rect_e.x < x_min or rect_e.x > x_max:
                datos.vx *= -1
            if ta > datos.ctrl.get("timer_bomba", 0):
                datos.ctrl["timer_bomba"] = ta + int(2000 * datos.ctrl.get("disparo_buff", 1.0))
                state.balas_enemigas.append(
                    [
                        pygame.Rect(
                            rect_e.centerx, rect_e.bottom, c.BALA_ENE_BOMBA_W, c.BALA_ENE_BOMBA_H
                        ),
                        0,
                        3.5,
                        "bomba",
                    ]
                )
                datos.ctrl["shoot_flash_timer"] = ta + 120
        elif datos.tipo == "fantasma":
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
            if rect_e.x < x_min or rect_e.x > x_max:
                datos.vx *= -1
            if ta > datos.ctrl.get("timer_cambio", 0):
                datos.ctrl["timer_cambio"] = ta + random.randint(1500, 3000)
                datos.ctrl["visible"] = not datos.ctrl["visible"]
                datos.ctrl["invulnerable"] = not datos.ctrl["visible"]
        elif datos.tipo == "sniper":
            ctrl = datos.ctrl
            if ta > ctrl.get("next_shot", 0):
                ctrl["next_shot"] = ta + int(2500 * datos.ctrl.get("disparo_buff", 1.0))
                dx = nave_rect.centerx - rect_e.centerx
                dy = nave_rect.top - rect_e.bottom
                d = math.sqrt(dx * dx + dy * dy) or 1
                state.balas_enemigas.append(
                    [
                        pygame.Rect(rect_e.centerx, rect_e.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                        (dx / d) * 7.0,
                        (dy / d) * 7.0,
                        "normal",
                    ]
                )
                ctrl["shoot_flash_timer"] = ta + 120
        elif datos.tipo == "shielder":
            ctrl = datos.ctrl
            prev_shield = ctrl.get("shield_active", False)
            if ctrl.get("shield_timer", 0) == 0:
                ctrl["shield_timer"] = ta + 2000
                ctrl["shield_active"] = True
                ctrl["invulnerable"] = True
            elif ta > ctrl["shield_timer"]:
                ctrl["shield_active"] = not ctrl.get("shield_active", False)
                ctrl["invulnerable"] = ctrl["shield_active"]
                ctrl["shield_timer"] = ta + (1800 if ctrl["shield_active"] else 2600)
            if not ctrl.get("shield_active", False) and prev_shield:
                u.spawn_particles(
                    rect_e.centerx, rect_e.centery, 8, -3, 3, -3, 3, 15, 25, c.NEON_CIAN
                )
            if not ctrl.get("shield_active", False) and ta > ctrl.get("next_shot", 0):
                ctrl["next_shot"] = ta + int(1800 * datos.ctrl.get("disparo_buff", 1.0))
                dx = nave_rect.centerx - rect_e.centerx
                dy = nave_rect.top - rect_e.bottom
                d = math.sqrt(dx * dx + dy * dy) or 1
                state.balas_enemigas.append(
                    [
                        pygame.Rect(rect_e.centerx, rect_e.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                        (dx / d) * 5.4,
                        (dy / d) * 5.4,
                        "normal",
                    ]
                )
                ctrl["shoot_flash_timer"] = ta + 120
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
        elif datos.tipo == "assassin":
            ctrl = datos.ctrl
            tele = ctrl.get("tele_cool", 0)
            if tele == 0:
                ctrl["tele_cool"] = ta + random.randint(1000, 2000)
            elif ta > tele:
                nx = max(
                    x_min,
                    min(int(nave_rect.centerx + random.randint(-120, 120)), x_max - rect_e.width),
                )
                ny = max(60, random.randint(60, 220))
                rect_e.x = nx
                rect_e.y = ny
                ctrl["tele_cool"] = ta + int(
                    2000 / max(0.5, getattr(c, "difficulty_multiplier", 1.0))
                )
            else:
                rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
                if rect_e.x < x_min or rect_e.x > x_max:
                    datos.vx *= -1
        elif datos.tipo == "swarm":
            ctrl = datos.ctrl
            if ctrl.get("timer_inv", 0) == 0:
                ctrl["timer_inv"] = ta + random.randint(300, 700)
            elif ta > ctrl["timer_inv"]:
                datos.vx = -datos.vx
                ctrl["timer_inv"] = ta + random.randint(300, 700)
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
            if "mov_y_acum" not in ctrl:
                ctrl["mov_y_acum"] = 0.0
            ctrl["mov_y_acum"] += random.choice((0, 1)) * _f
            mov_y = int(ctrl["mov_y_acum"])
            ctrl["mov_y_acum"] -= mov_y
            rect_e.y += mov_y
        elif datos.tipo == "destroyer":
            ctrl = datos.ctrl
            if ta > ctrl.get("next_burst", 0):
                ctrl["next_burst"] = ta + random.randint(1800, 2800)
                for dx in (-1.8, 0.0, 1.8):
                    state.balas_enemigas.append(
                        [
                            pygame.Rect(
                                rect_e.centerx + int(dx * 2),
                                rect_e.bottom,
                                c.BALA_ENE_W,
                                c.BALA_ENE_H,
                            ),
                            dx,
                            5.5,
                            "normal",
                        ]
                    )
                ctrl["shoot_flash_timer"] = ta + 120
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
        elif datos.tipo == "laser":
            ctrl = datos.ctrl
            if ctrl.get("laser_activo", False):
                if ta < ctrl.get("recarga_fin", 0):
                    # Recargando: no dispara (el rayo de dibujo se oculta).
                    pass
                elif ta >= ctrl.get("next_shot", 0):
                    # Disparo dirigido (igual criterio que torretas/snipers).
                    dx = nave_rect.centerx - rect_e.centerx
                    dy = nave_rect.top - rect_e.bottom
                    d = math.sqrt(dx * dx + dy * dy) or 1
                    state.balas_enemigas.append(
                        [
                            pygame.Rect(rect_e.centerx, rect_e.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                            (dx / d) * 8.5,
                            (dy / d) * 8.5,
                            "laser",
                        ]
                    )
                    ctrl["rafaga_laser"] = ctrl.get("rafaga_laser", 3) - 1
                    if ctrl["rafaga_laser"] <= 0:
                        # Recarga tras la ráfaga.
                        ctrl["recarga_fin"] = ta + int(1200 * datos.ctrl.get("disparo_buff", 1.0))
                        ctrl["rafaga_laser"] = 3
                        ctrl["next_shot"] = ta + int(1500 * datos.ctrl.get("disparo_buff", 1.0))
                    else:
                        ctrl["next_shot"] = ta + int(450 * datos.ctrl.get("disparo_buff", 1.0))
                    ctrl["shoot_flash_timer"] = ta + 120
        elif datos.tipo == "comandante":
            if not datos.ctrl.get("anunciado", False):
                datos.ctrl["anunciado"] = True
                obtener_notificaciones().agregar("COMANDANTE DETECTADO", c.NEON_PURPURA, 2500)
                _snd("boss")
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
            ctrl = datos.ctrl
            if ta >= ctrl.get("next_ataque", 0):
                datos.ctrl["next_ataque"] = ta + int(max(6000, 12000 - state.nivel * 80))
                for ang in (-0.4, -0.2, 0.0, 0.2, 0.4):
                    dx = math.cos(ang) * 5.5
                    dy = math.sin(ang) * 5.5 + 4.0
                    state.balas_enemigas.append(
                        [
                            pygame.Rect(rect_e.centerx, rect_e.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                            dx,
                            dy,
                            "normal",
                        ]
                    )
                ctrl["shoot_flash_timer"] = ta + 120
        elif datos.tipo == "protector":
            rect_e.x += round(datos.vx * 0.5 * datos.ctrl.get("vel_buff", 1.0) * _f)
        elif datos.tipo == "francotirador_apoyo":
            ctrl = datos.ctrl
            if ta > ctrl.get("next_shot", 0):
                ctrl["next_shot"] = ta + int(3000 * datos.ctrl.get("disparo_buff", 1.0))
                dx = nave_rect.centerx - rect_e.centerx
                dy = nave_rect.top - rect_e.bottom
                d = math.sqrt(dx * dx + dy * dy) or 1
                state.balas_enemigas.append(
                    [
                        pygame.Rect(rect_e.centerx, rect_e.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                        (dx / d) * 9.0,
                        (dy / d) * 9.0,
                        "normal",
                    ]
                )
                # Marca la posición del jugador para torretas/snipers cercanas
                state.jugador_marcado = True
                state.jugador_marcado_fin = ta + c.DURACION_MARCA_FRANCO
                for o in state.enemigos:
                    if o is datos or o.tipo not in ("sniper", "torreta"):
                        continue
                    ox = o.rect.centerx - rect_e.centerx
                    oy = o.rect.centery - rect_e.centery
                    if ox * ox + oy * oy <= 300**2:
                        o.ctrl["marcado"] = True
                        if "next_shot" in o.ctrl:
                            o.ctrl["next_shot"] = max(ta, o.ctrl["next_shot"] - 2000)
                        if "recarga_fin" in o.ctrl:
                            o.ctrl["recarga_fin"] = max(ta, o.ctrl["recarga_fin"] - 2000)
                ctrl["shoot_flash_timer"] = ta + 120
        elif datos.tipo in ("comun", "bomber"):
            rect_e.x += round(datos.vx * datos.ctrl.get("vel_buff", 1.0) * _f)
            # Los enemigos comunes ahora disparan, con cooldown por enemigo y tope
            # global de balas para mantener la presión sin volverse injusto.
            if (
                datos.tipo == "comun"
                and ta >= datos.ctrl.get("next_shot", 0)
                and len(state.balas_enemigas) < 45
                and random.randint(1, max(1, shot_chance)) == 1
            ):
                state.balas_enemigas.append(
                    [
                        pygame.Rect(rect_e.centerx, rect_e.bottom, c.BALA_ENE_W, c.BALA_ENE_H),
                        0,
                        c.BALA_ENE_V,
                        "normal",
                    ]
                )
                datos.ctrl["next_shot"] = ta + int(500 * datos.ctrl.get("disparo_buff", 1.0))
                datos.ctrl["shoot_flash_timer"] = ta + 120

        # Límites de pantalla (rebote en bordes)
        if rect_e.x > x_max:
            rect_e.x = x_max
            if datos.tipo in ("comun", "bomber", "fantasma"):
                datos.vx = -abs(datos.vx)
                rect_e.y += round(15 * _f)
            elif datos.tipo == "zigzag":
                datos.vx = -abs(datos.vx)
                rect_e.y += round(12 * _f)
        elif rect_e.x < x_min:
            rect_e.x = x_min
            if datos.tipo in ("comun", "bomber", "fantasma"):
                datos.vx = abs(datos.vx)
                rect_e.y += round(15 * _f)
            elif datos.tipo == "zigzag":
                datos.vx = abs(datos.vx)
                rect_e.y += round(12 * _f)

        # Colisiones con la nave
        if datos.tipo == "kamikaze" and datos.rect.colliderect(nave_rect) and not state.invencible:
            state.vidas -= 1
            u.spawn_particles(
                datos.rect.centerx, datos.rect.centery, 20, -5, 5, -5, 5, 20, 40, c.NEON_ROJO
            )
            if datos in state.enemigos:
                state.enemigos.remove(datos)
            if getattr(state, "challenge_objetivo", None) == "only_homming":
                state.challenge_kills += 1
            if state.vidas <= 0:
                state.estado = "GAMEOVER"
                return

        if datos.tipo not in {"kamikaze", "tanque", "torreta"} and datos.rect.y >= c.ALTO - 240:
            state.estado = "GAMEOVER"
            return


def dibujar_enemigos(pantalla: pygame.Surface, ta: int) -> None:
    """Dibuja todos los enemigos en pantalla con animaciones optimizadas."""
    sistema_sprites = obtener_sistema_sprites()
    config = SPRITE_ANIM_CONFIG

    for datos_enemigo in state.enemigos:
        datos = cast(Enemy, datos_enemigo)
        rect_e = datos.rect
        cfg: dict[str, Any] = cast(dict[str, Any], config.get(datos.tipo, {}))
        ctrl = datos.ctrl
        anim_t = ctrl.get("anim_timer", 0)

        if datos.tipo == "fantasma" and not datos.ctrl.get("visible", True):
            sistema_sprites.dibujar_sprite(pantalla, datos.tipo, rect_e, color_alpha=60)
            continue

        if datos.tipo in ("comandante", "protector", "francotirador_apoyo"):
            if datos.ctrl.get("buff_comandante"):
                pygame.draw.circle(pantalla, c.NEON_CIAN, (rect_e.centerx, rect_e.centery), 6, 2)
            if datos.ctrl.get("protegido"):
                pygame.draw.circle(pantalla, c.NEON_VERDE, (rect_e.centerx, rect_e.top - 4), 3)

        flash = ctrl.get("hurt_timer", 0) > ta
        bob_y = math.sin(ta / 400 + anim_t) * cfg.get("bob", 1.5)
        draw_rect = rect_e.move(0, int(bob_y))

        motor_frames = sistema_sprites.sprites_motor.get(datos.tipo)
        if motor_frames and len(motor_frames) > 0:
            # Usar frame rate consistente (10 FPS = 100ms por frame) en lugar de hardcoded 100ms
            frame_rate = 10
            frame_dur_ms = 1000 // frame_rate
            frame_idx = int(ta / frame_dur_ms) % len(motor_frames)
            motor_surf = motor_frames[frame_idx]
            alpha_m = int(180 + 75 * math.sin(ta / 180 + anim_t))
            engine_offset = cfg.get("engine_offset", 4)
            ex = int(rect_e.centerx - motor_surf.get_width() / 2)
            ey = int(rect_e.top + 2 + engine_offset + bob_y)
            motor_surf = _get_cached_alpha_surface(motor_surf, alpha_m, _engine_alpha_cache)
            pantalla.blit(motor_surf, (ex, ey))

        if flash:
            sistema_sprites.dibujar_sprite(pantalla, datos.tipo, draw_rect, color_alpha=200)
        else:
            sprite = sistema_sprites.obtener_sprite(datos.tipo)
            if sprite:
                sistema_sprites.dibujar_sprite(pantalla, datos.tipo, draw_rect)
            else:
                u.draw_sprite(pantalla, c.SP_COMUN, draw_rect.x, draw_rect.y, c.NEON_BLANCO, tam=6)

        shoot_timer = ctrl.get("shoot_flash_timer", 0)
        if ta < shoot_timer:
            arma_frames = sistema_sprites.sprites_arma.get(datos.tipo)
            if arma_frames and len(arma_frames) > 0:
                frame_idx = int((ta // 60) % len(arma_frames))
                arma_surf = arma_frames[frame_idx]
                aw, ah = arma_surf.get_width(), arma_surf.get_height()
                ax = int(rect_e.centerx - aw / 2)
                ay = int(rect_e.bottom - ah + 2 + bob_y)
                pantalla.blit(arma_surf, (ax, ay))

        if datos.tipo == "shielder" and ctrl.get("shield_active", False):
            escudo_frames = sistema_sprites.sprites_escudo.get(datos.tipo)
            alpha_s = int(100 + 50 * math.sin(ta / 200 + anim_t))
            if escudo_frames and len(escudo_frames) > 0:
                frame_idx = int((ta // 120) % len(escudo_frames))
                escudo_surf = escudo_frames[frame_idx]
                sw, sh = escudo_surf.get_width(), escudo_surf.get_height()
                sx = int(rect_e.centerx - sw / 2)
                sy = int(rect_e.centery - sh / 2 + bob_y)
                escudo_surf = _get_cached_alpha_surface(escudo_surf, alpha_s, _shield_alpha_cache)
                pantalla.blit(escudo_surf, (sx, sy))
            else:
                escudo_rect = rect_e.inflate(10, 10)
                escudo_rect.y += int(bob_y)
                alpha = int(80 + 40 * math.sin(ta / 200 + anim_t))
                if (
                    not hasattr(datos, "_escudo_surf")
                    or datos._escudo_surf is None
                    or datos._escudo_surf.get_size() != escudo_rect.size
                ):
                    datos._escudo_surf = pygame.Surface(escudo_rect.size, pygame.SRCALPHA)
                    pygame.draw.ellipse(
                        datos._escudo_surf, (*c.NEON_CIAN, 255), datos._escudo_surf.get_rect(), 3
                    )
                datos._escudo_surf.set_alpha(alpha)
                pantalla.blit(datos._escudo_surf, escudo_rect)

        if (
            datos.tipo == "laser"
            and datos.ctrl.get("laser_activo", False)
            and ta >= datos.ctrl.get("recarga_fin", 0)
        ):
            laser_w = 10
            laser_rect = pygame.Rect(
                rect_e.centerx - laser_w // 2, rect_e.bottom, laser_w, c.ALTO - rect_e.bottom
            )
            laser_rect.y += int(bob_y)
            alpha = int(140 + 60 * math.sin(ta / 80))
            glow_w = laser_w + 12
            glow_rect = pygame.Rect(
                laser_rect.centerx - glow_w // 2, laser_rect.y, glow_w, laser_rect.height
            )
            if (
                not hasattr(datos, "_laser_surf")
                or datos._laser_surf is None
                or datos._laser_surf.get_size() != laser_rect.size
            ):
                datos._laser_surf = pygame.Surface(laser_rect.size, pygame.SRCALPHA)
                datos._laser_glow = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
                pygame.draw.rect(
                    datos._laser_glow, (*c.NEON_ROJO, 60), datos._laser_glow.get_rect()
                )
                pygame.draw.rect(
                    datos._laser_surf, (*c.NEON_ROJO, 255), datos._laser_surf.get_rect()
                )
                pygame.draw.rect(
                    datos._laser_surf, (*c.NEON_AMARILLO, 255), datos._laser_surf.get_rect(), 2
                )
            assert datos._laser_glow is not None
            assert datos._laser_surf is not None
            datos._laser_glow.set_alpha(alpha)
            datos._laser_surf.set_alpha(alpha)
            pantalla.blit(datos._laser_glow, (glow_rect.x, laser_rect.y))
            pantalla.blit(datos._laser_surf, laser_rect.topleft)

            nave_rect = pygame.Rect(state.nave_x, state.nave_y, c.NAVE_A, c.NAVE_B)
            if not hasattr(datos, "_laser_damage_cd"):
                datos._laser_damage_cd = 0
            if ta >= datos._laser_damage_cd:
                if laser_rect.colliderect(nave_rect) and not state.invencible:
                    bloqueado = False
                    if state.escudo_activo:
                        tipo_escudo = getattr(state, "tipo_escudo", "escudo")
                        bloqueado = tipo_escudo == "escudo"
                    if not bloqueado:
                        state.vidas -= 1
                        datos._laser_damage_cd = ta + 500
                        u.spawn_particles(
                            nave_rect.centerx,
                            nave_rect.centery,
                            8,
                            -3,
                            3,
                            -3,
                            3,
                            10,
                            20,
                            c.NEON_ROJO,
                        )
