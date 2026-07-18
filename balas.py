import pygame
import math
import random
import constantes as c
import alien as a
import utilidades as u
from game_state import state
from audio import audio
import animacion_destruccion as anim
from utilidades import get_asset_path

def crear_numero_daño(x, y, daño, color):
    """Crea un número de daño flotante."""
    state.damage_numbers.append([x, y, str(daño), 1000, color])  # [x, y, text, timer, color]

from animacion_destruccion import cortar_strip

# ── Sprites de proyectiles del jugador ─────────────────────────────────────
_PROYECTIL_STRIP = {
    "normal": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Auto cannon bullet.png"),
    "misil": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Rocket.png"),
    "mini_misil": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Rocket.png"),
    "homing": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Zapper.png"),
    "concentrado": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Big Space Gun.png"),
    "auto_cannon": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Auto cannon bullet.png"),
    "rocket": get_asset_path("sprites/nave/Main ship weapons/PNGs/Main ship weapon - Projectile - Rocket.png"),
}
_proyectil_frames_cache = {}   # ruta -> list[Surface]
_proyectil_scaled_cache = {}   # (tipo, w, h) -> list[Surface]

# ── Sprites de proyectiles enemigos ────────────────────────────────────────
_PROYECTIL_ENEMIGO = {
    "normal": [
        get_asset_path("sprites/enemigos_nivel_1-35/Kla'ed/Projectiles/PNGs/Kla'ed - Bullet.png"),
        get_asset_path("sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Bolt.png"),
        get_asset_path("sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bullet.png"),
    ],
    "bomba": [
        get_asset_path("sprites/enemigos_nivel_1-35/Kla'ed/Projectiles/PNGs/Kla'ed - Torpedo.png"),
        get_asset_path("sprites/enemigos_nivel_36-65/Nairan/Weapon Effects - Projectiles/PNGs/Nairan - Torpedo.png"),
        get_asset_path("sprites/enemigos_nivel_66-100/Nautolan/Weapon Effects - Projectiles/PNGs/Nautolan - Bomb.png"),
    ],
}
_proyectil_enemigo_cache = {}  # ruta -> list[Surface]
_proyectil_enemigo_scaled_cache = {}  # (tipo, w, h) -> list[Surface]


def _proyectil_frames(tipo_b):
    ruta = _PROYECTIL_STRIP.get(tipo_b)
    if not ruta:
        return []
    if ruta not in _proyectil_frames_cache:
        _proyectil_frames_cache[ruta] = cortar_strip(ruta)
    return _proyectil_frames_cache[ruta]


def _proyectil_scaled_frames(tipo_b, w, h):
    key = (tipo_b, w, h)
    if key in _proyectil_scaled_cache:
        return _proyectil_scaled_cache[key]
    base = _proyectil_frames(tipo_b)
    if not base:
        return []
    out = [pygame.transform.smoothscale(f, (w, h)) for f in base]
    _proyectil_scaled_cache[key] = out
    return out


def _proyectil_enemigo_frames(tipo_be):
    rutas = _PROYECTIL_ENEMIGO.get(tipo_be, [])
    if not rutas:
        return []
    idx = max(0, min(len(rutas) - 1, (getattr(state, 'nivel', 1) - 1) // 35))
    ruta = rutas[idx]
    if ruta not in _proyectil_enemigo_cache:
        _proyectil_enemigo_cache[ruta] = cortar_strip(ruta)
    return _proyectil_enemigo_cache[ruta]


def _proyectil_enemigo_scaled_frames(tipo_be, w, h):
    key = (tipo_be, w, h)
    if key in _proyectil_enemigo_scaled_cache:
        return _proyectil_enemigo_scaled_cache[key]
    base = _proyectil_enemigo_frames(tipo_be)
    if not base:
        return []
    out = [pygame.transform.smoothscale(f, (w, h)) for f in base]
    _proyectil_enemigo_scaled_cache[key] = out
    return out



def _explosion_enemigo(datos, sonido=True):
    """Lanza la animación de explosión (sprite sheet del enemigo) en su posición
    y reproduce el SFX de explosión una sola vez."""
    rect = datos.rect
    tam = int(max(rect.width, rect.height) * 1.3)
    ruta = a.ruta_destruccion(datos.tipo, state.nivel)
    if ruta:
        frames = anim.frames_explosion(ruta, tam)
        if frames:
            dest = pygame.Rect(0, 0, tam, tam)
            dest.center = rect.center
            anim.obtener_animaciones().agregar(frames, dest)
    if sonido:
        audio.play('explosion')

def _daño_jefe(tipo_b, val_misil):
    """Daño contra el jefe según el tipo de bala."""
    if tipo_b == "misil":
        return val_misil
    if tipo_b == "mini_misil":
        return c.MINI_MISIL_DAÑO_JEFE
    return 1

def _color_daño(tipo_b):
    return c.NEON_ROSA if tipo_b in ("misil", "mini_misil") else c.NEON_AMARILLO

def _bloqueado_por_escudo(rect_b, nave_rect, tipo_escudo):
    if tipo_escudo in ('escudo', 'escudo_round'):
        return True
    if tipo_escudo == 'escudo_front':
        return rect_b.centery < nave_rect.centery
    if tipo_escudo == 'escudo_sides':
        return rect_b.centery < nave_rect.centery or abs(rect_b.centerx - nave_rect.centerx) > nave_rect.width * 0.4
    return True

def actualizar_balas(ta, nave_rect, habilidades=None, sistema_clima=None):
    new_balas = []
    for b in state.balas:
        rect_b, tipo_b = b[0], b[3]
        potencia = b[4] if len(b) > 4 else 0
        if tipo_b == "homing":
            if state.jefe["activo"] and state.jefe["fase"] in [1, 2, 4]: cands = [p[0] for p in state.jefe["partes"]]
            elif state.jefe["activo"] and state.jefe["fase"] == 3: cands = [pygame.Rect(state.jefe["x"], state.jefe["y"], state.jefe["ancho"], state.jefe["alto"])]
            else: cands = [e.rect for e in state.enemigos]
            if cands:
                tgt = min(cands, key=lambda t: (t.centerx - rect_b.centerx)**2 + (t.centery - rect_b.centery)**2)
                dx = tgt.centerx - rect_b.centerx; dy = tgt.centery - rect_b.centery
                d = math.sqrt(dx**2 + dy**2) or 1
                b[1] = (dx / d) * c.BALA_V; b[2] = (dy / d) * c.BALA_V

        rect_b.x += int(b[1]); rect_b.y += int(b[2])
        impacto = False

        # Daño/radio de área precalculados para evitar UnboundLocalError y
        # centralizar la lógica de cohetes/misiles.
        misil_daño = 0
        radio = 0
        if tipo_b == "rocket":
            misil_daño = max(1, int(round(c.ROCKET_SPLASH_DAÑO * state.nave_daño)))
            radio = c.ROCKET_SPLASH_RADIO
        elif tipo_b == "mini_misil":
            misil_daño = max(1, int(round(c.MINI_MISIL_DAÑO_MULT * state.nave_daño)))
            radio = c.MINI_MISIL_RADIO
        elif tipo_b == "misil":
            misil_daño = max(1, int(round(10 * state.nave_daño)))
            radio = 130

        if state.nodriza_activa:
            nr = pygame.Rect(state.nodriza_x, state.nodriza_y, c.NOD_A, c.NOD_B)
            if rect_b.colliderect(nr):
                impacto = True; state.nodriza_activa = False; state.puntos += 300
                u.spawn_particles(nr.centerx, nr.centery, 25, -5, 5, -5, 5, 30, 30, c.NEON_ROSA)

        if not impacto and state.jefe["activo"]:
            jb = pygame.Rect(state.jefe["x"], state.jefe["y"], state.jefe["ancho"], state.jefe["alto"])
            if state.jefe["fase"] in [1, 2, 4]:
                for parte in state.jefe["partes"]:
                    if rect_b.colliderect(parte[0]):
                        fase4_activa = (state.jefe["fase"] == 4 and parte[2].get("activo", False))
                        if state.jefe["fase"] != 4 or fase4_activa:
                            impacto = True
                            if state.jefe["fase"] == 2:
                                if state.jefe["escudo_abierto"]:
                                    daño = _daño_jefe(tipo_b, 15)
                                    parte[1] -= daño
                                else:
                                    daño = _daño_jefe(tipo_b, 6)
                                    parte[1] -= daño
                                crear_numero_daño(parte[0].centerx, parte[0].centery, daño, _color_daño(tipo_b))
                            elif state.jefe["fase"] == 4:
                                daño = _daño_jefe(tipo_b, 18)
                                parte[1] -= daño
                                crear_numero_daño(parte[0].centerx, parte[0].centery, daño, _color_daño(tipo_b))
                            else:
                                daño = _daño_jefe(tipo_b, 10)
                                parte[1] -= daño
                                crear_numero_daño(parte[0].centerx, parte[0].centery, daño, _color_daño(tipo_b))

                            u.spawn_particles(rect_b.x, rect_b.y, 8, -4, 4, -4, 4, 20, 20, c.NEON_AMARILLO)
                            
                            if parte[1] <= 0:
                                u.trigger_screen_shake(9, 220)
                                state.hitstop_hasta = ta + 70
                                if state.jefe["fase"] == 1:
                                    state.jefe["partes"].remove(parte); state.puntos += 200
                                    if len(state.jefe["partes"]) == 0: a.avanzar_fase_jefe(ta)
                                elif state.jefe["fase"] == 2:
                                    state.puntos += 900; state.jefe["partes"] = []; a.avanzar_fase_jefe(ta)
                                elif state.jefe["fase"] == 4:
                                    if parte in state.jefe["partes"]: state.jefe["partes"].remove(parte)
                                    state.puntos += 450
                                    if len(state.jefe["partes"]) == 0:
                                        state.jefe["activo"] = False; state.jefe_derrotado_nivel = True; state.puntos += 2500
                                        u.trigger_screen_shake(22, 700)
                                        u.trigger_flash((255, 200, 100), 120)
                                        state.hitstop_hasta = ta + 140
                                        u.spawn_particles(random.randint(0, c.ANCHO), random.randint(state.jefe["y"], state.jefe["y"] + state.jefe["alto"]), 120, -8, 8, -8, 8, 35, 70, [c.NEON_ROSA, c.NEON_PURPURA, c.NEON_CIAN])
                        break
            else:
                if rect_b.colliderect(jb):
                    daño = _daño_jefe(tipo_b, 15)
                    impacto = True; state.jefe["vida_fase3"] -= daño
                    crear_numero_daño(jb.centerx, jb.centery, daño, _color_daño(tipo_b))
                    u.spawn_particles(rect_b.x, rect_b.y, 10, -5, 5, -5, 5, 25, 25, c.NEON_ROSA)
                    if state.jefe["vida_fase3"] <= 0: a.avanzar_fase_jefe(ta)

        if not impacto:
            for datos in state.enemigos:
                if datos.tipo == "fantasma" and datos.ctrl.get("invulnerable", False):
                    continue
                if rect_b.colliderect(datos.rect):
                    impacto = True
                    if tipo_b in ("misil", "rocket"):
                        splash_radio = c.ROCKET_SPLASH_RADIO if tipo_b == "rocket" else c.MINI_MISIL_RADIO
                        splash_dmg = c.ROCKET_SPLASH_DAÑO if tipo_b == "rocket" else None
                        for ec in list(state.enemigos):
                            if ec is datos:
                                continue
                            ed = math.hypot(ec.rect.centerx - rect_b.centerx, ec.rect.centery - rect_b.centery)
                            if ed <= splash_radio:
                                if splash_dmg is not None:
                                    ec.hp -= splash_dmg
                                    num_dmg = splash_dmg
                                else:
                                    daño_sec = max(1, int(round(misil_daño * 0.5)))
                                    ec.hp -= daño_sec
                                    num_dmg = daño_sec
                                crear_numero_daño(ec.rect.centerx, ec.rect.centery, num_dmg, c.NEON_ROSA)
                                datos.ctrl["hurt_timer"] = ta + 160
                                if ec.hp <= 0:
                                    _explosion_enemigo(ec, sonido=False)
                                    if ec in state.enemigos: state.enemigos.remove(ec)
                                    state.primera_muerte_nivel = True
                                    if getattr(state, 'challenge_objetivo', None) == "only_homming":
                                        state.challenge_kills += 1
                                    puntos_base = a.puntos_tipo(ec.tipo)
                                    state.combo_count += 1
                                    state.puntos += puntos_base * max(1, state.combo_count // 5)
                                    if state.nivel >= 1 and random.randint(1, 100) <= 25:
                                        state.powerups.append([pygame.Rect(ec.rect.x, ec.rect.y, 32, 32), random.choice(["homing", "misil", "escudo", "motor_base", "motor_burst", "motor_pulse", "motor_supercharged", "triple_shot", "speed_boost"])])
                    if tipo_b in ("misil",):
                        if tipo_b == "mini_misil":
                            u.spawn_particles(rect_b.centerx, rect_b.centery, 25, -7, 7, -7, 7, 30, 55, c.NEON_ROSA)
                        else:
                            u.spawn_particles(rect_b.centerx, rect_b.centery, 60, -10, 10, -10, 10, 40, 70, c.NEON_ROSA)
                        cx = rect_b.centerx; cy = rect_b.centery
                        killed = []
                        for ec in state.enemigos:
                            if ec.tipo == "fantasma" and ec.ctrl.get("invulnerable", False):
                                continue
                            dx = ec.rect.centerx - cx; dy = ec.rect.centery - cy
                            if dx * dx + dy * dy <= radio * radio:
                                dmg = int(misil_daño * 0.6) if ec.ctrl.get("protegido") else misil_daño
                                ec.hp -= dmg
                                crear_numero_daño(ec.rect.centerx, ec.rect.centery, misil_daño, c.NEON_ROSA)
                                if ec.hp <= 0:
                                    if state.nivel >= 1 and random.randint(1, 100) <= 25:
                                        state.powerups.append([pygame.Rect(ec.rect.x, ec.rect.y, 32, 32), random.choice(["homing", "misil", "escudo", "escudo_front", "escudo_sides", "escudo_round", "triple_shot", "speed_boost", "motor_base", "motor_burst", "motor_pulse", "motor_supercharged"])])
                                    killed.append(ec)
                                    puntos_base = a.puntos_tipo(ec.tipo)
                                    state.combo_count += 1
                                    state.combo_timer = ta
                                    multiplicador = 1 + (state.combo_count - 1) * 0.1
                                    state.puntos += int(puntos_base * multiplicador)
                                    if habilidades is not None:
                                        habilidades.agregar_ultimate_barra(5.0)
                                    ec.ctrl["hurt_timer"] = ta + 220
                                else:
                                    ec.ctrl["hurt_timer"] = ta + 180
                        for ec in killed:
                            state.primera_muerte_nivel = True
                            _explosion_enemigo(ec, sonido=False)
                            if ec in state.enemigos: state.enemigos.remove(ec)
                            if getattr(state, 'challenge_objetivo', None) == "only_homming":
                                state.challenge_kills += 1
                        if killed:
                            audio.play('explosion')
                    else:
                        daño = int(round((potencia if tipo_b == "concentrado" else 1) * state.nave_daño))
                        if tipo_b == "homing":
                            daño = 1
                        daño = max(1, daño)
                        if datos.ctrl.get("protegido"):
                            daño = max(1, int(daño * 0.6))
                        datos.hp -= daño
                        crear_numero_daño(rect_b.centerx, rect_b.centery, daño, c.NEON_AMARILLO)
                        u.spawn_particles(rect_b.x, rect_b.y, 6, -4, 4, -4, 4, 20, 20, c.NEON_AMARILLO)
                        datos.ctrl["hurt_timer"] = ta + 160
                        if datos.hp <= 0:
                            u.spawn_particles(datos.rect.centerx, datos.rect.centery, 18, -5, 5, -5, 5, 20, 40, [c.NEON_AMARILLO, c.NEON_NARANJA])
                            # Sin screen shake ni hit-stop al matar enemigos: evita el
                            # "salto/lag" de cámara. El dramatismo se reserva para el jefe.
                            _explosion_enemigo(datos)
                            if state.nivel >= 1 and random.randint(1, 100) <= 25:
                                state.powerups.append([pygame.Rect(datos.rect.x, datos.rect.y, 32, 32), random.choice(["homing", "misil", "escudo", "escudo_front", "escudo_sides", "escudo_round", "triple_shot", "speed_boost", "motor_base", "motor_burst", "motor_pulse", "motor_supercharged"])])
                            if datos in state.enemigos: state.enemigos.remove(datos)
                            state.primera_muerte_nivel = True
                            puntos_base = a.puntos_tipo(datos.tipo)
                            state.combo_count += 1
                            state.combo_timer = ta
                            multiplicador = 1 + (state.combo_count - 1) * 0.1
                            state.puntos += int(puntos_base * multiplicador)
                            if habilidades is not None:
                                habilidades.agregar_ultimate_barra(5.0)
                    break

        if impacto:
            continue
        if sistema_clima is not None and sistema_clima.colisiona_proyectil(rect_b):
            continue
        if -20 <= rect_b.y <= c.ALTO + 20 and -20 <= rect_b.x <= c.ANCHO + 20:
            new_balas.append(b)

    state.balas = new_balas

    new_balas_enemigas = []
    for be in state.balas_enemigas:
        rect_b = be[0]; tipo_be = be[3]
        rect_b.x += int(be[1]); rect_b.y += int(be[2])

        if rect_b.colliderect(nave_rect) and not state.invencible:
            if state.escudo_activo and _bloqueado_por_escudo(rect_b, nave_rect, getattr(state, 'tipo_escudo', 'escudo')):
                u.spawn_particles(rect_b.centerx, rect_b.centery, 10, -3, 3, -3, 3, 10, 20, c.NEON_VERDE)
                continue
            else:
                daño = 2 if tipo_be == "laser" else 1
                state.vidas -= daño
                # Feedback fuerte al recibir daño: sonido, temblor, destello y partículas.
                audio.play('hit')
                u.trigger_screen_shake(14 if daño == 1 else 20, 380)
                u.trigger_flash((200, 0, 0), 150)
                u.spawn_particles(nave_rect.centerx, nave_rect.centery, 28 if daño == 1 else 40, -6, 6, -6, 6, 20, 45, [c.NEON_ROJO, c.NEON_NARANJA])
                state.hitstop_hasta = ta + 80
                if tipo_be == "bomba":
                    u.spawn_particles(rect_b.centerx, rect_b.centery, 40, -7, 7, -7, 7, 25, 50, c.NEON_NARANJA)
                if state.vidas <= 0: state.estado = "GAMEOVER"
                else:
                    state.invencible = True; state.tiempo_invencible_fin = ta + 3000
                    state.nave_x = c.ANCHO // 2 - c.NAVE_A // 2
                state.balas.clear(); state.balas_enemigas.clear()
                break

        if sistema_clima is not None and sistema_clima.colisiona_proyectil(rect_b):
            continue

        if tipo_be == "bomba" and rect_b.y > c.ALTO - 60:
            u.spawn_particles(rect_b.centerx, rect_b.centery, 30, -6, 6, -6, 6, 20, 45, c.NEON_NARANJA)
            continue

        if rect_b.y > c.ALTO + 20 or rect_b.y < -20:
            continue

        new_balas_enemigas.append(be)

    state.balas_enemigas = new_balas_enemigas

    shield_set = {id(bloque): bloque for bloque in state.escudos}
    new_balas_v2 = []
    for b in state.balas:
        hit = False
        for bid, bloque in list(shield_set.items()):
            if b[0].colliderect(bloque):
                del shield_set[bid]
                hit = True
                break
        if not hit:
            new_balas_v2.append(b)
    state.balas = new_balas_v2
    state.escudos = list(shield_set.values())

    new_balas_enemigas = []
    for be in state.balas_enemigas:
        hit = False
        for bid, bloque in list(shield_set.items()):
            if be[0].colliderect(bloque):
                del shield_set[bid]
                hit = True
                break
        if not hit:
            new_balas_enemigas.append(be)
    state.balas_enemigas = new_balas_enemigas
    state.escudos = list(shield_set.values())

_glow_cache = {}

def _glow(color, radio):
    """Superficie circular con degradado (cacheada) para dar brillo a proyectiles."""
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


def dibujar_balas(pantalla, ta):
    for b in state.balas:
        rb, tb = b[0], b[3]
        vx, vy = b[1], b[2]
        frames = _proyectil_scaled_frames(tb, rb.width, rb.height)
        if frames:
            idx = (ta // 80) % len(frames)
            frame = frames[idx]
            if tb in ("mini_misil", "auto_cannon"):
                draw_w = max(16, rb.width * 2)
                draw_h = max(22, rb.height * 2)
                draw_rect = pygame.Rect(0, 0, draw_w, draw_h)
                draw_rect.center = rb.center
                pantalla.blit(frame, draw_rect.topleft)
            else:
                pantalla.blit(frame, rb.topleft)
        else:
            if tb == "misil":
                g = _glow(c.NEON_ROSA, 16)
                pantalla.blit(g, (rb.centerx - 16, rb.centery - 16))
                pygame.draw.rect(pantalla, c.NEON_ROSA, rb)
                pygame.draw.rect(pantalla, c.NEON_BLANCO, (rb.x + 3, rb.y, rb.width - 6, 7))
            elif tb == "mini_misil":
                g = _glow(c.NEON_ROSA, 14)
                pantalla.blit(g, (rb.centerx - 14, rb.centery - 14))
                pygame.draw.rect(pantalla, c.NEON_ROSA, rb.inflate(4, 4))
                pygame.draw.rect(pantalla, c.NEON_BLANCO, (rb.x + 2, rb.y + 2, max(1, rb.width - 4), 5))
            elif tb == "homing":
                g = _glow(c.NEON_CIAN, 12)
                pantalla.blit(g, (rb.centerx - 12, rb.centery - 12))
                pygame.draw.circle(pantalla, c.NEON_CIAN, rb.center, 5)
                pygame.draw.circle(pantalla, c.NEON_BLANCO, rb.center, 3)
            else:
                radio = 12 if tb == "auto_cannon" else 9
                color = c.NEON_CIAN if tb == "auto_cannon" else c.NEON_AMARILLO
                g = _glow(color, radio)
                pantalla.blit(g, (rb.centerx - radio, rb.centery - radio))
                estela = pygame.Rect(rb.x, rb.y + rb.height, rb.width, 8)
                s = pygame.Surface((estela.width, estela.height), pygame.SRCALPHA)
                s.fill((*c.NEON_NARANJA, 90))
                pantalla.blit(s, estela.topleft)
                pygame.draw.rect(pantalla, color, rb)
                pygame.draw.rect(pantalla, c.NEON_BLANCO, (rb.x + 1, rb.y, max(1, rb.width - 2), 4))

        # Estela de movimiento (motion blur) para proyectiles visibles.
        if tb in ("misil", "rocket", "mini_misil", "auto_cannon", "homing") and (vx or vy):
            tail_len = max(12, int((abs(vx) + abs(vy)) * 1.2))
            tx = rb.centerx - int(vx * tail_len / max(1, abs(vx) + abs(vy)))
            ty = rb.centery - int(vy * tail_len / max(1, abs(vx) + abs(vy)))
            tail_color = (c.NEON_CIAN if tb == "auto_cannon" else
                          c.NEON_AMARILLO if tb == "homing" else
                          c.NEON_NARANJA if tb == "mini_misil" else
                          c.NEON_ROSA)
            pygame.draw.line(pantalla, (*tail_color, 80), (tx, ty), rb.center, max(2, min(rb.width // 2, 4)))

    for be in state.balas_enemigas:
        rb = be[0]; tbe = be[3]
        if tbe == "bomba":
            frames = _proyectil_enemigo_scaled_frames(tbe, rb.width, rb.height)
            if frames:
                idx = (ta // 100) % len(frames)
                pantalla.blit(frames[idx], rb.topleft)
            else:
                radio = 8 + (ta // 200) % 3
                pantalla.blit(_glow(c.NEON_NARANJA, 18), (rb.centerx - 18, rb.centery - 18))
                pygame.draw.circle(pantalla, c.NEON_NARANJA, rb.center, radio)
                pygame.draw.circle(pantalla, c.NEON_AMARILLO, rb.center, max(1, radio - 3))
        elif tbe == "laser":
            pantalla.blit(_glow(c.NEON_ROJO, 12), (rb.centerx - 12, rb.centery - 12))
            pygame.draw.rect(pantalla, c.NEON_ROJO, rb)
            pygame.draw.rect(pantalla, c.NEON_AMARILLO, (rb.x + 2, rb.y + 2, max(1, rb.width - 4), max(1, rb.height - 4)))
        else:
            frames = _proyectil_enemigo_scaled_frames(tbe, rb.width, rb.height)
            if frames:
                idx = (ta // 80) % len(frames)
                pantalla.blit(frames[idx], rb.topleft)
            else:
                # Balas enemigas amenazantes: núcleo rojo con leve halo.
                pantalla.blit(_glow(c.NEON_ROJO, 8), (rb.centerx - 8, rb.centery - 8))
                pygame.draw.rect(pantalla, c.NEON_ROJO, rb)
                pygame.draw.rect(pantalla, c.NEON_BLANCO, (rb.x, rb.y, rb.width, max(1, rb.height // 3)))
