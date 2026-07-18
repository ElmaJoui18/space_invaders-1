import math
import os
import pygame
import constantes as c
import utilidades as u
from mejoras import SistemaMejoras
from habilidades import SistemaHabilidades
from game_state import state
from animacion_destruccion import cortar_strip
from balas import _glow
from utilidades import get_asset_path

NAVE_VEL_BASE = 5

# Simple AnimatedSprite with folder search and PIL fallback
class AnimatedSprite:
    def __init__(self, name_or_path, frame_rate=12, scale=1.0, loop=True, spritesheet_cols=None):
        self.frames = []
        self.frame_rate = max(1, int(frame_rate))
        self.frame_dur_ms = int(1000 / self.frame_rate)
        self.loop = loop
        self.scale = float(scale) if scale else 1.0
        self.spritesheet_cols = spritesheet_cols  # Número de columnas en spritesheet
        paths = self._resolve_paths(name_or_path)
        for p in paths:
            self._load_spritesheet(p)
        self.loaded = len(self.frames) > 0
    
    def _load_spritesheet(self, path):
        """Carga un spritesheet o imagen individual y lo divide en frames."""
        surf = self._load_image(path)
        if not surf:
            return
        
        # Si es un spritesheet (imagen ancha), dividirla en frames
        if self.spritesheet_cols and surf.get_width() > surf.get_height():
            frame_width = surf.get_width() // self.spritesheet_cols
            frame_height = surf.get_height()
            
            for i in range(self.spritesheet_cols):
                frame_rect = pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                frame_surf = surf.subsurface(frame_rect).copy()
                
                if abs(self.scale - 1.0) > 0.001:
                    w = max(1, int(frame_surf.get_width() * self.scale))
                    h = max(1, int(frame_surf.get_height() * self.scale))
                    frame_surf = pygame.transform.smoothscale(frame_surf, (w, h))
                
                self.frames.append(frame_surf)
        elif surf.get_width() > surf.get_height() * 1.5:
            # Detección automática: si es mucho más ancho que alto, probablemente es un spritesheet
            # Intentar dividirlo en frames de igual tamaño
            possible_cols = [6, 5, 4, 3, 2]
            for cols in possible_cols:
                frame_width = surf.get_width() // cols
                frame_height = surf.get_height()
                
                # Verificar que todos los frames tengan el mismo tamaño
                if frame_width * cols == surf.get_width():
                    for i in range(cols):
                        frame_rect = pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                        frame_surf = surf.subsurface(frame_rect).copy()
                        
                        if abs(self.scale - 1.0) > 0.001:
                            w = max(1, int(frame_surf.get_width() * self.scale))
                            h = max(1, int(frame_surf.get_height() * self.scale))
                            frame_surf = pygame.transform.smoothscale(frame_surf, (w, h))
                        
                        self.frames.append(frame_surf)
                    break
            else:
                # Si no se pudo dividir, cargar como imagen individual
                if abs(self.scale - 1.0) > 0.001:
                    w = max(1, int(surf.get_width() * self.scale))
                    h = max(1, int(surf.get_height() * self.scale))
                    surf = pygame.transform.smoothscale(surf, (w, h))
                self.frames.append(surf)
        else:
            # Imagen individual
            if abs(self.scale - 1.0) > 0.001:
                w = max(1, int(surf.get_width() * self.scale))
                h = max(1, int(surf.get_height() * self.scale))
                surf = pygame.transform.smoothscale(surf, (w, h))
            self.frames.append(surf)

    def _resolve_paths(self, name):
        # If exact file
        if os.path.isfile(name):
            return [name]
        # If directory given
        if os.path.isdir(name):
            return sorted([os.path.join(name, f) for f in os.listdir(name)
                           if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))])
        # Search common asset folders for matching folder or files
        base_dirs = ['sprites', 'assets', os.path.join('assets', 'sprites'), os.path.join('sprites', 'nave')]
        lname = str(name).lower()
        # First try: look for directories containing the name
        for bd in base_dirs:
            bd_abs = get_asset_path(bd)
            if not os.path.isdir(bd_abs):
                continue
            for root, dirs, files in os.walk(bd_abs):
                if lname in os.path.basename(root).lower() or lname in root.lower():
                    imgs = [os.path.join(root, f) for f in files
                            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif'))]
                    if imgs:
                        return sorted(imgs)
        # Second try: find files that include the name
        for bd in base_dirs:
            bd_abs = get_asset_path(bd)
            if not os.path.isdir(bd_abs):
                continue
            imgs = []
            for root, dirs, files in os.walk(bd_abs):
                for f in files:
                    if lname in f.lower() and f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                        imgs.append(os.path.join(root, f))
            if imgs:
                return sorted(imgs)
        return []

    def _load_image(self, path):
        try:
            surf = pygame.image.load(path)
            try:
                surf = surf.convert_alpha()
            except Exception:
                # convert_alpha may fail if no video mode; return raw surface
                pass
            return surf
        except Exception:
            try:
                from PIL import Image
                img = Image.open(path).convert("RGBA")
                data = img.tobytes()
                size = img.size
                mode = img.mode
                try:
                    surf = pygame.image.fromstring(data, size, mode)
                    try:
                        surf = surf.convert_alpha()
                    except Exception:
                        pass
                    return surf
                except Exception:
                    return None
            except Exception:
                return None

    def get_frame(self, ta_ms):
        if not self.loaded:
            return None
        idx = int(ta_ms // self.frame_dur_ms)
        if not self.loop and idx >= len(self.frames):
            idx = len(self.frames) - 1
        else:
            idx = idx % len(self.frames)
        return self.frames[idx]

    def draw(self, surface, x, y, ta_ms, center=False):
        frame = self.get_frame(ta_ms)
        if frame is None:
            return False
        if center:
            surface.blit(frame, (int(x - frame.get_width() // 2), int(y - frame.get_height() // 2)))
        else:
            surface.blit(frame, (int(x), int(y)))
        return True


# ── Dash ────────────────────────────────────────────────────────────────────
DASH_VEL          = 25    # píxeles por frame durante el dash (más rápido)
DASH_DURACION_MS  = 200   # ms que dura el desplazamiento (un poco más largo)
DASH_ENFRIAMIENTO = 3000  # ms de cooldown entre dashes (3 segundos, sincronizado con habilidades.py)


class Nave:
    def __init__(self, mejoras, habilidades):
        self.mejoras    = mejoras
        self.habilidades = habilidades

        self.vidas     = mejoras.get_valor("vidas_iniciales")
        self.vidas_max = mejoras.get_valor("vidas_max")
        self.vel       = NAVE_VEL_BASE * mejoras.get_valor("velocidad")
        self.daño      = mejoras.get_valor("daño")
        state.nave_daño = self.daño

        area_left = int(c.ANCHO * c.MARGEN_X)
        area_right = int(c.ANCHO * (1 - c.MARGEN_X))
        self.x = float(area_left + (area_right - area_left - c.NAVE_A) / 2)
        self.y = c.ALTO - 80
        self.vel_x = 0.0
        self.vel_y = 0.0

        # Sprite base: se asigna tras cargar los estados de daño (full_health).
        # (Antes se cargaba un directorio completo como animación en loop, lo que
        # mezclaba cíclicamente los 4 estados de daño; eso era un bug.)
        self.sprite = None
        
        # Sprites de daño: cargar todos los estados de daño disponibles
        self.sprites_daño = {}
        daño_paths = [
            ('full_health', 'Main Ship - Base - Full health'),
            ('slight_damage', 'Main Ship - Base - Slight damage'),
            ('damaged', 'Main Ship - Base - Damaged'),
            ('very_damaged', 'Main Ship - Base - Very damaged')
        ]
        for key, filename in daño_paths:
            sprite_path = get_asset_path(os.path.join('sprites', 'nave', 'Main Ship', 'Main Ship - Bases', 'PNGs', f'{filename}.png'))
            if os.path.exists(sprite_path):
                try:
                    s = AnimatedSprite(sprite_path, frame_rate=12, scale=1.35, loop=True)
                    if s.loaded:
                        self.sprites_daño[key] = s
                except Exception:
                    pass
        # Arrancar en estado full_health (o cualquiera disponible); si no hay ninguno,
        # queda None y dibujar() cae al pixel-art SP_NAVE como respaldo.
        self.sprite = self.sprites_daño.get('full_health') or next(iter(self.sprites_daño.values()), None)
        
        # Sprite de motor: cargar spritesheets de animación de motor por tipo
        self.sprites_motor = {}
        motor_tipos = [
            ('base', 'Base Engine'),
            ('burst', 'Burst Engine'),
            ('pulse', 'Big Pulse Engine'),
            ('supercharged', 'Supercharged Engine'),
        ]
        for key, nombre in motor_tipos:
            spritesheet = get_asset_path(os.path.join('sprites', 'nave', 'Main Ship', 'Main Ship - Engine Effects', 'PNGs', f'Main Ship - Engines - {nombre} - Spritesheet.png'))
            if os.path.exists(spritesheet):
                try:
                    s = AnimatedSprite(spritesheet, frame_rate=8, scale=0.6, loop=True, spritesheet_cols=4)
                    if s.loaded:
                        self.sprites_motor[key] = s
                except Exception:
                    pass
            # Fallback: motor individual
            if key not in self.sprites_motor:
                individual = get_asset_path(os.path.join('sprites', 'nave', 'Main Ship', 'Main Ship - Engines', 'PNGs', f'Main Ship - Engines - {nombre}.png'))
                if os.path.exists(individual):
                    try:
                        s = AnimatedSprite(individual, frame_rate=8, scale=1.0, loop=True)
                        if s.loaded:
                            self.sprites_motor[key] = s
                    except Exception:
                        pass
        
        # Sprite de escudo: un solo sprite unificado (Invincibility Shield)
        self.sprites_escudo = {}
        ruta_escudo = get_asset_path(os.path.join('sprites', 'nave', 'Main Ship', 'Main Ship - Shields', 'PNGs', 'Main Ship - Shields - Invincibility Shield.png'))
        if os.path.exists(ruta_escudo):
            try:
                s = AnimatedSprite(ruta_escudo, frame_rate=10, scale=1.0, loop=True)
                if s.loaded:
                    self.sprites_escudo['escudo'] = s
            except Exception:
                pass
        
        # NOTA: Los sprites de armas NO se cargan aquí porque no coinciden con el arma actual
        # Las armas se manejan dinámicamente según el powerup activo en main.py
        self.sprites_arma_visual = {}
        armas_paths = [
            ('auto_cannon', 'Main Ship - Weapons - Auto Cannon'),
            ('rockets', 'Main Ship - Weapons - Rockets'),
            ('zapper', 'Main Ship - Weapons - Zapper'),
            ('big_space_gun', 'Main Ship - Weapons - Big Space Gun'),
        ]
        for key, filename in armas_paths:
            ruta = get_asset_path(os.path.join('sprites', 'nave', 'Main Ship', 'Main Ship - Weapons', 'PNGs', f'{filename}.png'))
            if os.path.exists(ruta):
                try:
                    frames = cortar_strip(ruta)
                    if frames:
                        self.sprites_arma_visual[key] = frames[0]
                except Exception:
                    pass

        # ── Dash ────────────────────────────────────────────────────────────
        self.dash_activo  = False
        self.dash_dir     = 0       # -1 izquierda, +1 derecha
        self.dash_fin     = 0       # ticks en que termina el dash
        self.dash_cd_fin  = 0       # ticks en que termina el cooldown

        # ── Cañones extra (lógica de disparo, sin sprite visual) ──────────
        # Nivel 1 = cañón derecho; nivel 2 = añade el izquierdo.
        # Cada cañón dispara un mini-misil cada CANON_INTERVALO ms (escalonados).
        self.canones = mejoras.get_valor("canones_extra")
        self.canon_next = {"der": 0, "izq": c.CANON_INTERVALO // 2}

        state.nave_x  = int(self.x)
        state.nave_y  = self.y
        state.nave_vel = self.vel
        state.vidas   = self.vidas

    def recibir_daño(self) -> bool:
        if self.mejoras.puede_esquivar():
            return False
        self.vidas -= 1
        state.vidas = self.vidas
        state.tiempo_ultimo_dano = pygame.time.get_ticks()
        self.actualizar_sprite_daño()
        return True
    
    def actualizar_sprite_daño(self):
        """Actualiza el sprite de la nave según el porcentaje de vida restante."""
        if not self.sprites_daño:
            return
        
        ratio_vida = self.vidas / self.vidas_max
        
        if ratio_vida > 0.75:
            if 'full_health' in self.sprites_daño:
                self.sprite = self.sprites_daño['full_health']
        elif ratio_vida > 0.5:
            if 'slight_damage' in self.sprites_daño:
                self.sprite = self.sprites_daño['slight_damage']
        elif ratio_vida > 0.25:
            if 'damaged' in self.sprites_daño:
                self.sprite = self.sprites_daño['damaged']
        else:
            if 'very_damaged' in self.sprites_daño:
                self.sprite = self.sprites_daño['very_damaged']

    def _actualizar_canones(self, ta):
        """Dispara mini-misiles desde los cañones laterales SOLO cuando el arma es auto_cannon,
        alternando ['der','izq'] para fuego de ametralladora."""
        if self.canones <= 0 or state.arma_actual != "auto_cannon":
            return
        intervalo = c.CANON_INTERVALO_RAPIDO if getattr(self.habilidades, 'fuego_amigo', False) else c.CANON_INTERVALO
        lados = [("der", int(self.x) + c.NAVE_A - 6)]
        if self.canones >= 2:
            lados.insert(1, ("izq", int(self.x) - 2))
        for lado, cx in lados:
            if ta >= self.canon_next.get(lado, 0):
                u.spawn_bullet(cx - 6, int(self.y) + 6, 12, 22, 0, -c.MINI_MISIL_V, "mini_misil")
                self.canon_next[lado] = ta + intervalo

    def actualizar_movimiento(self, ta):
        k = pygame.key.get_pressed()

        # ── Dash con Z + flecha (si está desbloqueado) ────────────────────────
        dash_desbloqueado = getattr(self.habilidades, "dash", False)
        z_pulsado = k[pygame.K_z]
        
        if (dash_desbloqueado
                and z_pulsado
                and not self.dash_activo
                and ta >= self.dash_cd_fin):
            # Detectar Z + flecha izquierda o derecha
            if k[pygame.K_LEFT]:
                # Z + flecha izquierda - dash a la izquierda
                self.dash_activo = True
                self.dash_dir = -1
                self.dash_fin = ta + DASH_DURACION_MS
                self.dash_cd_fin = ta + DASH_ENFRIAMIENTO
            elif k[pygame.K_RIGHT]:
                # Z + flecha derecha - dash a la derecha
                self.dash_activo = True
                self.dash_dir = 1
                self.dash_fin = ta + DASH_DURACION_MS
                self.dash_cd_fin = ta + DASH_ENFRIAMIENTO

        # ── Movimiento ───────────────────────────────────────────────────────
        # Aplicar speed boost si está activo
        vel_actual = self.vel
        if state.speed_boost_activo:
            vel_actual *= c.speed_boost_multiplier

        if self.dash_activo:
            self.x += DASH_VEL * self.dash_dir
            if ta >= self.dash_fin:
                self.dash_activo = False
        else:
            if k[pygame.K_LEFT]:
                self.x -= vel_actual
            if k[pygame.K_RIGHT]:
                self.x += vel_actual

        x_min = int(c.ANCHO * c.MARGEN_X)
        x_max = int(c.ANCHO * (1 - c.MARGEN_X)) - c.NAVE_A
        self.x = max(0.0, min(float(x_max), max(float(x_min), self.x)))
        state.nave_x = int(self.x)
        state.nave_y = self.y

        self._actualizar_canones(ta)

        return pygame.Rect(int(self.x), self.y, c.NAVE_A, c.NAVE_B)

    def mover_libre(self, teclas, dt):
        self.vel_x = 0.0
        self.vel_y = 0.0
        if teclas[pygame.K_w]:
            self.vel_y = -300
        if teclas[pygame.K_s]:
            self.vel_y = 300
        if teclas[pygame.K_a]:
            self.vel_x = -300
        if teclas[pygame.K_d]:
            self.vel_x = 300
        if self.vel_x != 0.0 and self.vel_y != 0.0:
            diag = math.sqrt(2)
            self.vel_x /= diag
            self.vel_y /= diag

        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        self.x = max(50.0, min(float(c.ANCHO - 50 - c.NAVE_A), self.x))
        self.y = max(50.0, min(float(c.ALTO - 50 - c.NAVE_B), self.y))

        state.nave_x = int(self.x)
        state.nave_y = self.y

        # En modo esquiva los cañones no disparan (coherente con el disparo manual).
        return pygame.Rect(int(self.x), int(self.y), c.NAVE_A, c.NAVE_B)

    def dibujar(self, pantalla, ta):
        # Keep existing invincibility flash behavior
        flash_condition = state.invencible and not getattr(c, 'disable_flashes', False) and (ta // 150) % 2 == 0
        if not flash_condition:
            # Dibujar motor si está disponible (debajo de la nave)
            tipo_motor = getattr(state, 'tipo_motor', 'base')
            sprite_motor = self.sprites_motor.get(tipo_motor) or self.sprites_motor.get('base')
            if sprite_motor is not None and getattr(sprite_motor, 'loaded', False):
                motor_x = int(self.x + c.NAVE_A / 2)
                motor_y = int(self.y + c.NAVE_B - 5)
                frame = sprite_motor.get_frame(ta)
                if frame is not None:
                    glow_r = max(18, max(frame.get_size()))
                    glow = _glow((c.NEON_NARANJA if tipo_motor == 'supercharged' else
                                  c.NEON_CIAN if tipo_motor in ('pulse', 'burst') else
                                  c.NEON_AMARILLO), glow_r)
                    pantalla.blit(glow, (motor_x - glow_r, motor_y - glow_r))
                    pantalla.blit(frame, frame.get_rect(center=(motor_x, motor_y)))
            
            # Dibujar escudo si está activo
            if state.escudo_activo:
                tipo_escudo = getattr(state, 'tipo_escudo', 'escudo')
                sprite_escudo = self.sprites_escudo.get(tipo_escudo)
                if sprite_escudo is not None and getattr(sprite_escudo, 'loaded', False):
                    escudo_x = int(self.x + c.NAVE_A / 2)
                    escudo_y = int(self.y + c.NAVE_B / 2)
                    alpha = int(150 + 100 * math.sin(ta / 180))
                    escudo_base = sprite_escudo.get_frame(ta)
                    if escudo_base is not None:
                        if not hasattr(self, '_escudo_surf') or self._escudo_surf is None or self._escudo_surf.get_size() != escudo_base.get_size():
                            self._escudo_surf = pygame.Surface(escudo_base.get_size(), pygame.SRCALPHA)
                        self._escudo_surf.fill((0, 0, 0, 0))
                        self._escudo_surf.blit(escudo_base, (0, 0))
                        self._escudo_surf.set_alpha(alpha)
                        pantalla.blit(self._escudo_surf, self._escudo_surf.get_rect(center=(escudo_x, escudo_y)))

                    # Hexagonal holographic overlay (energy shield pattern)
                    hex_w, hex_h = escudo_base.get_size() if escudo_base else (c.NAVE_A, c.NAVE_B)
                    if not hasattr(self, '_hex_surf') or self._hex_surf is None or self._hex_surf.get_size() != (int(hex_w), int(hex_h)):
                        self._hex_surf = pygame.Surface((int(hex_w), int(hex_h)), pygame.SRCALPHA)
                        for gy in range(0, int(hex_h), 10):
                            offset_x = (gy // 10) % 2 * 5
                            for gx in range(-10, int(hex_w) + 10, 10):
                                x0 = gx + offset_x
                                y0 = gy
                                pygame.draw.line(self._hex_surf, (*c.NEON_CIAN, 18), (x0, y0), (x0 + 10, y0), 1)
                                pygame.draw.line(self._hex_surf, (*c.NEON_CIAN, 18), (x0, y0), (x0 + 5, y0 - 8), 1)
                                pygame.draw.line(self._hex_surf, (*c.NEON_CIAN, 18), (x0 + 10, y0), (x0 + 5, y0 - 8), 1)
                    hex_alpha = int(70 + 50 * math.sin(ta / 140))
                    self._hex_surf.set_alpha(hex_alpha)
                    pantalla.blit(self._hex_surf, self._hex_surf.get_rect(center=(escudo_x, escudo_y)))

                    # Pulsing edge glow
                    glow_r = max(6, int(max(escudo_base.get_size()) / 8))
                    glow = _glow(c.NEON_CIAN, glow_r)
                    pantalla.blit(glow, (escudo_x - glow_r, escudo_y - glow_r))
            
            # Try animated sprite first; fallback to pixel-draw
            sprite = getattr(self, 'sprite', None)
            if sprite is not None and getattr(sprite, 'loaded', False):
                cx = int(self.x + c.NAVE_A / 2)
                cy = int(self.y + c.NAVE_B / 2)
                drawn = sprite.draw(pantalla, cx, cy, ta, center=True)
                if not drawn:
                    u.draw_sprite(pantalla, c.SP_NAVE, int(self.x), self.y, c.NEON_VERDE, tam=7)
            else:
                u.draw_sprite(pantalla, c.SP_NAVE, int(self.x), self.y, c.NEON_VERDE, tam=7)
            
            arma_activa = None
            if state.arma_actual == "auto_cannon":
                arma_activa = self.sprites_arma_visual.get('auto_cannon')
            elif state.arma_actual == "rockets":
                arma_activa = self.sprites_arma_visual.get('rockets')
            elif state.arma_actual == "zapper":
                arma_activa = self.sprites_arma_visual.get('zapper')
            elif state.arma_actual == "big_space_gun":
                arma_activa = self.sprites_arma_visual.get('big_space_gun')
            if arma_activa is not None:
                ax = int(self.x + c.NAVE_A / 2)
                ay = int(self.y + c.NAVE_B * 0.35)
                pantalla.blit(arma_activa, arma_activa.get_rect(center=(ax, ay)))

            # Cañones laterales: sprites removidos; solo queda la lógica de disparo.
