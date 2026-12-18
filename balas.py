import math
import random
from typing import Any

import pygame

import alien as a
import constantes as c
import utilidades as u
from animacion_destruccion import cortar_strip
from game_state import state
from utilidades import get_asset_path

# ── Sprites de proyectiles del jugador ─────────────────────────────────────
_PROYECTIL_STRIP: dict[str, str] = {
    "normal": get_asset_path(
        "sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Auto cannon bullet.png"
    ),
    "triple_shot": get_asset_path(
        "sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Auto cannon bullet.png"
    ),
}
_proyectil_frames_cache: dict[str, list[pygame.Surface]] = {}
_proyectil_scaled_cache: dict[tuple[str, int, int], list[pygame.Surface]] = {}

# ── Sprites de proyectiles enemigos ────────────────────────────────────────
_PROYECTIL_ENEMIGO: dict[str, list[str]] = {
    "normal": [
        get_asset_path("sprites/enemigos_nivel_1-35/Kla_ed/Projectiles/PNGs/Kla_ed - Bullet.png"),
        get_asset_path(
            "sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Bolt.png"
        ),
        get_asset_path(
            "sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bullet.png"
        ),
    ],
    "bomba": [
        get_asset_path("sprites/enemigos_nivel_1-35/Kla_ed/Projectiles/PNGs/Kla_ed - Torpedo.png"),
        get_asset_path(
            "sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Torpedo.png"
        ),
        get_asset_path(
            "sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bomb.png"
        ),
    ],
    "laser": [
        get_asset_path("sprites/enemigos_nivel_1-35/Kla_ed/Projectiles/PNGs/Kla_ed - Bullet.png"),
        get_asset_path(
            "sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Bolt.png"
        ),
        get_asset_path(
            "sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bullet.png"
        ),
    ],
}
_proyectil_enemigo_cache: dict[str, list[pygame.Surface]] = {}
_proyectil_enemigo_scaled_cache: dict[tuple[str, int, int], list[pygame.Surface]] = {}

# Frame rate para animación de proyectiles (12.5 FPS = 80ms por frame)
PROYECTIL_FRAME_RATE: float = 12.5
_PROYECTIL_FRAME_DUR_MS: float = 1000 / PROYECTIL_FRAME_RATE

_glow_cache: dict[tuple[tuple[int, ...], int], pygame.Surface] = {}


def _glow(color: tuple[int, int, int], radio: int) -> pygame.Surface:
    key = (tuple(color), radio)
    surf = _glow_cache.get(key)
    if surf is not None:
        return surf
    surf = pygame.Surface((radio * 2, radio * 2), pygame.SRCALPHA)
    for r in range(radio, 0, -1):
        a = int(90 * (1 - r / radio))
        pygame.draw.circle(surf, (*color, a), (radio, radio), r)
    _glow_cache[key] = surf
    return surf


def crear_numero_daño(x: float | int, y: float | int, daño: int | float, color: tuple[int, int, int]) -> None:
    """Crea un número de daño flotante."""
    state.damage_numbers.append([x, y, str(daño), 1000, color])  # [x, y, text, timer, color]


def _proyectil_frames(tipo_b: str) -> list[pygame.Surface]:
    ruta = _PROYECTIL_STRIP.get(tipo_b)
    if not ruta:
        return []
    if ruta not in _proyectil_frames_cache:
        _proyectil_frames_cache[ruta] = cortar_strip(ruta)
    return _proyectil_frames_cache[ruta]


def _proyectil_scaled_frames(tipo_b: str, w: int, h: int) -> list[pygame.Surface]:
    key = (tipo_b, w, h)
    if key in _proyectil_scaled_cache:
        return _proyectil_scaled_cache[key]
    base = _proyectil_frames(tipo_b)
    if not base:
        return []
    out = [pygame.transform.smoothscale(f, (w, h)) for f in base]
    _proyectil_scaled_cache[key] = out
    return out


def _proyectil_enemigo_frames(tipo_be: str) -> list[pygame.Surface]:
    rutas = _PROYECTIL_ENEMIGO.get(tipo_be, [])
    if not rutas:
        return []
    idx = max(0, min(len(rutas) - 1, (getattr(state, "nivel", 1) - 1) // 35))
    ruta = rutas[idx]
    if ruta not in _proyectil_enemigo_cache:
        _proyectil_enemigo_cache[ruta] = cortar_strip(ruta)
    return _proyectil_enemigo_cache[ruta]


def _proyectil_enemigo_scaled_frames(tipo_be: str, w: int, h: int) -> list[pygame.Surface]:
    key = (tipo_be, w, h)
    if key in _proyectil_enemigo_scaled_cache:
        return _proyectil_enemigo_scaled_cache[key]
    base = _proyectil_enemigo_frames(tipo_be)
    if not base:
        return []
    out = [pygame.transform.smoothscale(f, (w, h)) for f in base]
    _proyectil_enemigo_scaled_cache[key] = out
    return out


# ════════════════════════════════════════════════════════════════════════
#   ACTUALIZACIÓN DE BALAS (movimiento, colisiones, daño y limpieza)
# ════════════════════════════════════════════════════════════════════════
# Formato de bala: [Rect, vx, vy, tipo, (opcional) daño_extra]
_BALA_DAÑO: dict[str, int] = {
    "normal": 1,
    "triple_shot": 1,
    "misil": 2,
    "rocket": c.ROCKET_SPLASH_DAÑO,
    "homing": 1,
    "laser": 1,
    "concentrado": 0,  # se resuelve desde b[4]
    "mini_misil": 0,  # se resuelve desde nave_daño
}

_BALAS_ENEMIGAS_MAX: int = 60
_BALAS_JUGADOR_MAX: int = 400
_SPLASH_RADIO: dict[str, int] = {
    "misil": 70,
    "rocket": c.ROCKET_SPLASH_RADIO,
    "mini_misil": c.MINI_MISIL_RADIO,
}

_TIPOS_POWERUP_DROP: list[str] = [
    t for t in ("escudo", "triple_shot", "speed_boost") if t in c.COLOR_POWERUP
]


def _daño_bala(b: list[Any], nave_daño: float) -> int:
    tipo = b[3]
    if tipo == "concentrado" and len(b) > 4:
        return max(1, int(b[4]))
    if tipo == "mini_misil":
        return max(1, round(c.MINI_MISIL_DAÑO_MULT * nave_daño))
    return _BALA_DAÑO.get(tipo, 1)


def _soltar_powerup(enemigo: Any) -> None:
    if random.randint(1, 100) > c.POWERUP_DROP_CHANCE:
        return
    if not _TIPOS_POWERUP_DROP:
        return
    tipo = random.choice(_TIPOS_POWERUP_DROP)
    r = pygame.Rect(enemigo.rect.centerx - 16, enemigo.rect.centery - 16, 32, 32)
    state.powerups.append([r, tipo])


def _aplicar_daño_enemigo(e: Any, daño: int, ta: int) -> bool:
    e.hp -= daño
    crear_numero_daño(e.rect.centerx, e.rect.top, daño, c.NEON_ROJO)
    u.spawn_particles(
        e.rect.centerx, e.rect.centery, 6, -2, 2, -2, 2, 15, 25, c.NEON_AMARILLO
    )
    if e.hp <= 0:
        if e in state.enemigos:
            state.enemigos.remove(e)
        state.puntos += a.puntos_tipo(e.tipo)
        state.combo_count = int(getattr(state, "combo_count", 0)) + 1
        state.combo_timer = ta
        _soltar_powerup(e)
        return True
    return False


def _nave_recibe_daño_enemigo(ta: int, nave_rect: pygame.Rect) -> bool:
    if state.invencible:
        return False
    if state.escudo_activo or state.escudo_absoluto_activo:
        cx = nave_rect.centerx if nave_rect else state.nave_x + c.NAVE_A // 2
        cy = nave_rect.centery if nave_rect else state.nave_y + c.NAVE_B // 2
        u.spawn_particles(cx, cy, 8, -2, 2, -2, 2, 15, 25, c.NEON_CIAN)
        u.trigger_screen_shake(3, 80)
        return False  # escudo bloquea, la bala se consume
    state.vidas -= 1
    cx = nave_rect.centerx if nave_rect else state.nave_x + c.NAVE_A // 2
    cy = nave_rect.centery if nave_rect else state.nave_y + c.NAVE_B // 2
    u.spawn_particles(cx, cy, 14, -4, 4, -4, 4, 20, 40, c.NEON_ROJO)
    u.trigger_flash(c.NEON_ROJO, 140)
    u.trigger_screen_shake(14, 350)
    state.invencible = True
    state.tiempo_invencible_fin = ta + 1500
    if state.vidas <= 0:
        state.estado = "GAMEOVER"
    return True


def _mover_balas_jugador(
    ta: int, nave_rect: pygame.Rect, habilidades: Any, clima: Any, dt: float
) -> None:
    escala = dt * 60.0
    nave_daño = getattr(state, "nave_daño", 1.0)
    vivos: list[list[Any]] = []
    for b in state.balas:
        rb = b[0]
        rb.x += b[1] * escala
        rb.y += b[2] * escala
        if rb.bottom < -50 or rb.top > c.ALTO + 50 or rb.right < -50 or rb.left > c.ANCHO + 50:
            continue
        if clima is not None and clima.colisiona_proyectil(rb):
            continue
        tipo = b[3]
        dañado = False
        if tipo in _SPLASH_RADIO:
            daño = _daño_bala(b, nave_daño)
            radio = _SPLASH_RADIO[tipo]
            cx, cy = rb.center
            r2 = radio * radio
            for e in state.enemigos[:]:
                if e.tipo == "fantasma" and not e.ctrl.get("visible", True):
                    continue
                if getattr(e, "ctrl", {}).get("invulnerable"):
                    continue
                dx = e.rect.centerx - cx
                dy = e.rect.centery - cy
                if dx * dx + dy * dy <= r2:
                    _aplicar_daño_enemigo(e, daño, ta)
                    dañado = True
        else:
            for e in state.enemigos[:]:
                if not rb.colliderect(e.rect):
                    continue
                if e.tipo == "fantasma" and not e.ctrl.get("visible", True):
                    continue
                if getattr(e, "ctrl", {}).get("invulnerable"):
                    continue
                daño = _daño_bala(b, nave_daño)
                _aplicar_daño_enemigo(e, daño, ta)
                dañado = True
                break
        # Homing: direccionarse hacia el enemigo más cercano cada frame.
        if tipo == "homing" and state.enemigos and not dañado:
            objetivo = min(
                state.enemigos,
                key=lambda e: (
                    (e.rect.centerx - rb.centerx) ** 2 + (e.rect.centery - rb.centery) ** 2
                ),
            )
            dx = objetivo.rect.centerx - rb.centerx
            dy = objetivo.rect.centery - rb.centery
            d = math.hypot(dx, dy) or 1.0
            b[1] += (dx / d) * 0.25 * escala
            b[2] += (dy / d) * 0.25 * escala
            velocidad = math.hypot(b[1], b[2])
            if velocidad > c.BALA_V * 1.6:
                factor = (c.BALA_V * 1.6) / velocidad
                b[1] *= factor
                b[2] *= factor
        if not dañado:
            vivos.append(b)
    if len(vivos) > _BALAS_JUGADOR_MAX:
        vivos = vivos[-_BALAS_JUGADOR_MAX:]
    state.balas[:] = vivos


def _mover_balas_enemigas(ta: int, nave_rect: pygame.Rect, clima: Any, dt: float) -> None:
    escala = dt * 60.0
    vivos: list[list[Any]] = []
    for be in state.balas_enemigas:
        rb = be[0]
        rb.x += be[1] * escala
        rb.y += be[2] * escala
        if rb.bottom < -50 or rb.top > c.ALTO + 50 or rb.right < -50 or rb.left > c.ANCHO + 50:
            continue
        if clima is not None and clima.colisiona_proyectil(rb):
            continue
        # Escudos protectores: la bala destruye el bloque y se consume.
        eliminado = False
        for bloque in state.escudos[:]:
            if rb.colliderect(bloque):
                if bloque in state.escudos:
                    state.escudos.remove(bloque)
                eliminado = True
                break
        if eliminado:
            continue
        # Colisión con la nave (respeta escudo / invencibilidad).
        if nave_rect is not None and rb.colliderect(nave_rect):
            if not _nave_recibe_daño_enemigo(ta, nave_rect):
                continue
            continue
        vivos.append(be)
    # Límite global de balas enemigas para no saturar la pantalla.
    if len(vivos) > _BALAS_ENEMIGAS_MAX:
        vivos = vivos[:_BALAS_ENEMIGAS_MAX]
    state.balas_enemigas[:] = vivos


def actualizar_balas(
    ta: int,
    nave_rect: pygame.Rect,
    habilidades: Any = None,
    clima: Any = None,
    dt: float = 0,
) -> None:
    """Actualiza balas del jugador y enemigas: movimiento, colisiones, daño y limpieza."""
    _mover_balas_jugador(ta, nave_rect, habilidades, clima, dt)
    _mover_balas_enemigas(ta, nave_rect, clima, dt)


def dibujar_balas(pantalla: pygame.Surface, ta: int) -> None:
    for b in state.balas:
        rb, tb = b[0], b[3]
        vx, vy = b[1], b[2]
        frames = _proyectil_scaled_frames(tb, rb.width, rb.height)
        if frames:
            idx = int(ta / _PROYECTIL_FRAME_DUR_MS) % len(frames)
            frame = frames[idx]
            pantalla.blit(frame, rb.topleft)
        else:
            # Fallback: rectángulo simple
            pygame.draw.rect(pantalla, c.NEON_AMARILLO, rb)
            pygame.draw.rect(
                pantalla,
                c.NEON_BLANCO,
                (rb.x + 1, rb.y, max(1, rb.width - 2), 4),
            )

        # Estela de movimiento (motion blur) para proyectiles visibles.
        if tb in ("normal", "triple_shot") and (vx or vy):
            tail_len = max(12, int((abs(vx) + abs(vy)) * 1.2))
            tx = rb.centerx - int(vx * tail_len / max(1, abs(vx) + abs(vy)))
            ty = rb.centery - int(vy * tail_len / max(1, abs(vx) + abs(vy)))
            tail_color = c.TRAIL_COLOR.get(tb, c.NEON_AMARILLO)
            pygame.draw.line(
                pantalla,
                (*tail_color, 80),
                (tx, ty),
                rb.center,
                max(2, min(rb.width // 2, 4)),
            )

    for be in state.balas_enemigas:
        rb = be[0]
        tbe = be[3]
        if tbe == "bomba":
            frames = _proyectil_enemigo_scaled_frames(tbe, rb.width, rb.height)
            if frames:
                idx = int(ta / 100) % len(frames)
                pantalla.blit(frames[idx], rb.topleft)
            else:
                radio = 8 + (ta // 200) % 3
                pantalla.blit(_glow(c.NEON_NARANJA, 18), (rb.centerx - 18, rb.centery - 18))
                pygame.draw.circle(pantalla, c.NEON_NARANJA, rb.center, radio)
                pygame.draw.circle(pantalla, c.NEON_AMARILLO, rb.center, max(1, radio - 3))
        elif tbe == "laser":
            pantalla.blit(_glow(c.NEON_ROJO, 12), (rb.centerx - 12, rb.centery - 12))
            pygame.draw.rect(pantalla, c.NEON_ROJO, rb)
            pygame.draw.rect(
                pantalla,
                c.NEON_AMARILLO,
                (rb.x + 2, rb.y + 2, max(1, rb.width - 4), max(1, rb.height - 4)),
            )
        else:
            frames = _proyectil_enemigo_scaled_frames(tbe, rb.width, rb.height)
            if frames:
                idx = int(ta / 80) % len(frames)
                pantalla.blit(frames[idx], rb.topleft)
            else:
                # Balas enemigas amenazantes: núcleo rojo con leve halo.
                pantalla.blit(_glow(c.NEON_ROJO, 8), (rb.centerx - 8, rb.centery - 8))
                pygame.draw.rect(pantalla, c.NEON_ROJO, rb)
                pygame.draw.rect(
                    pantalla,
                    c.NEON_BLANCO,
                    (rb.x, rb.y, rb.width, max(1, rb.height // 3)),
                )
