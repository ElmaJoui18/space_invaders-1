import math
import os
from typing import Any

import pygame

import constantes as c
import utilidades as u
from balas import _glow
from game_state import state
from utilidades import get_asset_path

NAVE_VEL_BASE = 5


# Simple AnimatedSprite with folder search and PIL fallback
class AnimatedSprite:
    def __init__(
        self,
        name_or_path: str,
        frame_rate: int = 12,
        scale: float = 1.0,
        loop: bool = True,
        spritesheet_cols: int | None = None,
    ) -> None:
        self.frames: list[pygame.Surface] = []
        self.frame_rate: int = max(1, int(frame_rate))
        self.frame_dur_ms: int = int(1000 / self.frame_rate)
        self.loop: bool = loop
        self.scale: float = float(scale) if scale else 1.0
        self.spritesheet_cols: int | None = spritesheet_cols
        paths = self._resolve_paths(name_or_path)
        for p in paths:
            self._load_spritesheet(p)
        self.loaded: bool = len(self.frames) > 0

    def _load_spritesheet(self, path: str) -> None:
        """Carga un spritesheet o imagen individual y lo divide en frames."""
        surf = self._load_image(path)
        if not surf:
            return

        # Si se especificó spritesheet_cols explícitamente, usarlo y NO hacer auto-detección
        if self.spritesheet_cols is not None and surf.get_width() > surf.get_height():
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
        elif self.spritesheet_cols is None and surf.get_width() > surf.get_height() * 1.5:
            # Auto-detección solo si NO se especificó spritesheet_cols
            # Intentar dividirlo en frames de igual tamaño
            possible_cols = [6, 5, 4, 3, 2]
            frames_found = False
            for cols in possible_cols:
                frame_width = surf.get_width() // cols
                frame_height = surf.get_height()

                # Verificar que todos los frames tengan el mismo tamaño
                if frame_width * cols == surf.get_width():
                    # Validar que los frames sean visualmente distintos (no duplicados)
                    frames: list[pygame.Surface] = []
                    for i in range(cols):
                        frame_rect = pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                        frame_surf = surf.subsurface(frame_rect).copy()

                        if abs(self.scale - 1.0) > 0.001:
                            w = max(1, int(frame_surf.get_width() * self.scale))
                            h = max(1, int(frame_surf.get_height() * self.scale))
                            frame_surf = pygame.transform.smoothscale(frame_surf, (w, h))

                        frames.append(frame_surf)

                    # Validar que los frames no sean idénticos (evitar dividir imágenes estáticas)
                    if self._frames_are_distinct(frames):
                        self.frames.extend(frames)
                        frames_found = True
                        break

            if not frames_found:
                # Si no se pudo dividir o frames no son distintos, cargar como imagen individual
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

    def _frames_are_distinct(self, frames: list[pygame.Surface]) -> bool:
        """Verifica que los frames sean visualmente distintos (no idénticos)."""
        if len(frames) < 2:
            return True
        # Comparar el primer frame con los demás usando una muestra de píxeles
        first = frames[0]
        sample_points: list[tuple[int, int]] = [
            (0, 0),
            (first.get_width() // 2, first.get_height() // 2),
            (first.get_width() - 1, first.get_height() - 1),
        ]
        for frame in frames[1:]:
            identical = True
            for x, y in sample_points:
                if x < frame.get_width() and y < frame.get_height():
                    if frame.get_at((x, y)) != first.get_at((x, y)):
                        identical = False
                        break
            if not identical:
                return True
        return False

    def _resolve_paths(self, name: str) -> list[str]:
        """Resuelve rutas de assets priorizando coincidencias exactas."""
        # 1. Si es archivo exacto
        if os.path.isfile(name):
            return [name]
        # 2. Si es directorio
        if os.path.isdir(name):
            return sorted(
                [
                    os.path.join(name, f)
                    for f in os.listdir(name)
                    if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".gif"))
                ]
            )

        # 3. Buscar en carpetas de assets con coincidencia exacta de nombre de archivo
        base_dirs: list[str] = [
            "sprites",
            "assets",
            os.path.join("assets", "sprites"),
            os.path.join("sprites", "nave"),
        ]
        lname: str = str(name).lower()

        # Primero: búsqueda exacta de archivo en carpetas conocidas
        for bd in base_dirs:
            bd_abs = get_asset_path(bd)
            if not os.path.isdir(bd_abs):
                continue
            for root, dirs, files in os.walk(bd_abs):
                for f in files:
                    if (
                        f.lower() == lname + ".png"
                        or f.lower() == lname + ".jpg"
                        or f.lower() == lname + ".jpeg"
                        or f.lower() == lname + ".bmp"
                        or f.lower() == lname + ".gif"
                    ):
                        return [os.path.join(root, f)]

        # Segundo: buscar directorio que coincida exactamente con el nombre
        for bd in base_dirs:
            bd_abs = get_asset_path(bd)
            if not os.path.isdir(bd_abs):
                continue
            for root, dirs, files in os.walk(bd_abs):
                if os.path.basename(root).lower() == lname:
                    imgs: list[str] = [
                        os.path.join(root, f)
                        for f in files
                        if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".gif"))
                    ]
                    if imgs:
                        return sorted(imgs)

        # Tercero: búsqueda parcial en nombre de archivo (fallback)
        for bd in base_dirs:
            bd_abs = get_asset_path(bd)
            if not os.path.isdir(bd_abs):
                continue
            imgs2: list[str] = []
            for root, dirs, files in os.walk(bd_abs):
                for f in files:
                    if lname in f.lower() and f.lower().endswith(
                        (".png", ".jpg", ".jpeg", ".bmp", ".gif")
                    ):
                        imgs2.append(os.path.join(root, f))
            if imgs2:
                return sorted(imgs2)

        return []

    def _load_image(self, path: str) -> pygame.Surface | None:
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
                try:
                    surf = pygame.image.fromstring(data, size, "RGBA")
                    try:
                        surf = surf.convert_alpha()
                    except Exception:
                        pass
                    return surf
                except Exception:
                    return None
            except Exception:
                return None

    def get_frame(self, ta_ms: int) -> pygame.Surface | None:
        if not self.loaded:
            return None
        # Usar división flotante para animación más suave a bajas FPS
        idx = int(ta_ms / self.frame_dur_ms)
        if not self.loop and idx >= len(self.frames):
            idx = len(self.frames) - 1
        else:
            idx = idx % len(self.frames)
        return self.frames[idx]

    def draw(self, surface: pygame.Surface, x: int, y: int, ta_ms: int, center: bool = False) -> bool:
        frame = self.get_frame(ta_ms)
        if frame is None:
            return False
        if center:
            surface.blit(frame, (int(x - frame.get_width() // 2), int(y - frame.get_height() // 2)))
        else:
            surface.blit(frame, (int(x), int(y)))
        return True


# ── Dash ────────────────────────────────────────────────────────────────────

DASH_VEL: int = 25  # píxeles por frame durante el dash (más rápido)
DASH_DURACION_MS: int = 200  # ms que dura el desplazamiento (un poco más largo)
DASH_ENFRIAMIENTO: int = 3000  # ms de cooldown entre dashes (3 segundos, sincronizado con habilidades.py)


class Nave:
    def __init__(self, mejoras: Any, habilidades: Any) -> None:
        self.mejoras: Any = mejoras
        self.habilidades: Any = habilidades

        self.vidas: int = mejoras.get_valor("vidas_iniciales")
        self.vidas_max: int = mejoras.get_valor("vidas_max")
        self.vel: float = NAVE_VEL_BASE * mejoras.get_valor("velocidad")
        self.daño: float = mejoras.get_valor("daño")
        state.nave_daño = self.daño

        area_left: int = int(c.ANCHO * c.MARGEN_X)
        area_right: int = int(c.ANCHO * (1 - c.MARGEN_X))
        self.x: float = float(area_left + (area_right - area_left - c.NAVE_A) / 2)
        self.y: float = float(c.ALTO - 80)
        self.vel_x: float = 0.0
        self.vel_y: float = 0.0

        # Sprite base: se asigna tras cargar los estados de daño (full_health).
        # (Antes se cargaba un directorio completo como animación en loop, lo que
        # mezclaba cíclicamente los 4 estados de daño; eso era un bug.)
        self.sprite: Any = None

        # Sprites de daño: cargar todos los estados de daño disponibles
        self.sprites_daño: dict[str, AnimatedSprite] = {}
        daño_paths: list[tuple[str, str]] = [
            ("full_health", "Main Ship - Base - Full health"),
            ("slight_damage", "Main Ship - Base - Slight damage"),
            ("damaged", "Main Ship - Base - Damaged"),
            ("very_damaged", "Main Ship - Base - Very damaged"),
        ]
        for key, filename in daño_paths:
            sprite_path: str = get_asset_path(
                os.path.join(
                    "sprites",
                    "nave",
                    "Main Ship",
                    "Main Ship - Bases",
                    "PNGs",
                    f"{filename}.png",
                )
            )
            if os.path.exists(sprite_path):
                try:
                    s: AnimatedSprite = AnimatedSprite(
                        sprite_path, frame_rate=12, scale=1.35, loop=True
                    )
                    if s.loaded:
                        # Validar dimensiones después de escalar
                        frame = s.get_frame(0)
                        if frame and frame.get_width() > 0 and frame.get_height() > 0:
                            self.sprites_daño[key] = s
                            print(
                                f"[Nave] Sprite de daño cargado: {key} ({frame.get_width()}x{frame.get_height()})"
                            )
                        else:
                            print(
                                f"[Nave] ADVERTENCIA: Sprite de daño {key} tiene dimensiones inválidas"
                            )
                    else:
                        print(f"[Nave] ADVERTENCIA: Sprite de daño {key} no se pudo cargar")
                except Exception as e:
                    print(f"[Nave] ERROR cargando sprite de daño {key}: {e}")
        # Arrancar en estado full_health (o cualquiera disponible); si no hay ninguno,
        # queda None y dibujar() cae al pixel-art SP_NAVE como respaldo.
        self.sprite = self.sprites_daño.get("full_health") or next(
            iter(self.sprites_daño.values()), None
        )

        # Sprite de motor: cargar spritesheets de animación de motor por tipo
        self.sprites_motor: dict[str, AnimatedSprite] = {}
        motor_tipos: list[tuple[str, str]] = [
            ("base", "Base Engine"),
            ("burst", "Burst Engine"),
            ("pulse", "Big Pulse Engine"),
            ("supercharged", "Supercharged Engine"),
        ]
        for key, nombre in motor_tipos:
            spritesheet: str = get_asset_path(
                os.path.join(
                    "sprites",
                    "nave",
                    "Main Ship",
                    "Main Ship - Engine Effects",
                    "PNGs",
                    f"Main Ship - Engines - {nombre} - Spritesheet.png",
                )
            )
            if os.path.exists(spritesheet):
                try:
                    s = AnimatedSprite(
                        spritesheet, frame_rate=8, scale=0.6, loop=True, spritesheet_cols=4
                    )
                    if s.loaded:
                        self.sprites_motor[key] = s
                except Exception:
                    pass
            # Fallback: motor individual
            if key not in self.sprites_motor:
                individual: str = get_asset_path(
                    os.path.join(
                        "sprites",
                        "nave",
                        "Main Ship",
                        "Main Ship - Engines",
                        "PNGs",
                        f"Main Ship - Engines - {nombre}.png",
                    )
                )
                if os.path.exists(individual):
                    try:
                        s = AnimatedSprite(individual, frame_rate=8, scale=1.0, loop=True)
                        if s.loaded:
                            self.sprites_motor[key] = s
                    except Exception:
                        pass

        # Sprite de escudo: un solo sprite unificado (Invincibility Shield)
        self.sprites_escudo: dict[str, AnimatedSprite] = {}
        ruta_escudo: str = get_asset_path(
            os.path.join(
                "sprites",
                "nave",
                "Main Ship",
                "Main Ship - Shields",
                "PNGs",
                "Main Ship - Shields - Invincibility Shield.png",
            )
        )
        if os.path.exists(ruta_escudo):
            try:
                s = AnimatedSprite(
                    ruta_escudo, frame_rate=10, scale=1.0, loop=True, spritesheet_cols=6
                )
                if s.loaded:
                    self.sprites_escudo["escudo"] = s
                    print(f"[Nave] Sprite de escudo cargado: escudo ({len(s.frames)} frames)")
            except Exception as e:
                print(f"[Nave] ERROR cargando sprite de escudo: {e}")

        # NOTA: Los sprites de armas NO se cargan aquí porque no coinciden con el arma actual
        # Las armas se manejan dinámicamente según el powerup activo en main.py
        self.sprites_arma_visual: dict[str, Any] = {}
        # (key, filename, cols) - cols = ancho / 48 (alto=48)
        armas_config: list[tuple[str, str, int]] = [
            ("triple_shot", "Main Ship - Weapons - Auto Cannon", 7),
        ]
        for key, filename, cols in armas_config:
            ruta: str = get_asset_path(
                os.path.join(
                    "sprites", "nave", "Main Ship", "Main Ship - Weapons", "PNGs", f"{filename}.png"
                )
            )
            if os.path.exists(ruta):
                try:
                    s2: AnimatedSprite = AnimatedSprite(
                        ruta, frame_rate=12, scale=1.0, loop=True, spritesheet_cols=cols
                    )
                    if s2.loaded:
                        self.sprites_arma_visual[key] = s2

                        print(f"[Nave] Sprite de arma cargado: {key} ({len(s2.frames)} frames)")
                except Exception as e:
                    print(f"[Nave] ERROR cargando sprite de arma {key}: {e}")

        # Placeholders programáticos para armas sin sprite PNG (solo triple_shot)
        placeholder_armas: dict[str, tuple[int, int, int]] = {
            "triple_shot": c.NEON_AMARILLO,
        }
        for key, color in placeholder_armas.items():
            placeholder: pygame.Surface = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.rect(placeholder, (*color, 200), (4, 4, 24, 24), border_radius=4)
            pygame.draw.rect(placeholder, color, (6, 6, 20, 20), 2, border_radius=3)
            self.sprites_arma_visual[key] = placeholder
            print(f"[Nave] Placeholder de arma creado: {key}")

        # ── Dash ────────────────────────────────────────────────────────────
        self.dash_activo: bool = False
        self.dash_dir: int = 0  # -1 izquierda, +1 derecha
        self.dash_fin: int = 0  # ticks en que termina el dash
        self.dash_cd_fin: int = 0  # ticks en que termina el cooldown

        # ── Cañones extra (lógica de disparo, sin sprite visual) ──────────
        # Nivel 1 = cañón derecho; nivel 2 = añade el izquierdo.
        # Cada cañón dispara un mini-misil cada CANON_INTERVALO ms (escalonados).
        self.canones: int = mejoras.get_valor("canones_extra")
        self.canon_next: dict[str, int] = {"der": 0, "izq": c.CANON_INTERVALO // 2}

        state.nave_x = int(self.x)
        state.nave_y = int(self.y)
        state.nave_vel = self.vel
        state.vidas = self.vidas

    def recibir_daño(self) -> bool:
        if self.mejoras.puede_esquivar():
            return False
        self.vidas -= 1
        state.vidas = self.vidas
        state.tiempo_ultimo_dano = pygame.time.get_ticks()
        self.actualizar_sprite_daño()
        return True

    def actualizar_sprite_daño(self) -> None:
        """Actualiza el sprite de la nave según el porcentaje de vida restante."""
        if not self.sprites_daño:
            return

        ratio_vida: float = self.vidas / self.vidas_max

        if ratio_vida > 0.75:
            if "full_health" in self.sprites_daño:
                self.sprite = self.sprites_daño["full_health"]
        elif ratio_vida > 0.5:
            if "slight_damage" in self.sprites_daño:
                self.sprite = self.sprites_daño["slight_damage"]
        elif ratio_vida > 0.25:
            if "damaged" in self.sprites_daño:
                self.sprite = self.sprites_daño["damaged"]
        else:
            if "very_damaged" in self.sprites_daño:
                self.sprite = self.sprites_daño["very_damaged"]

    def actualizar_movimiento(self, ta: int, dt: float) -> pygame.Rect:
        k: Any = pygame.key.get_pressed()

        # ── Dash con Z + flecha (si está desbloqueado) ────────────────────────
        dash_desbloqueado: bool = getattr(self.habilidades, "dash", False)
        z_pulsado: bool = k[pygame.K_z]

        if dash_desbloqueado and z_pulsado and not self.dash_activo and ta >= self.dash_cd_fin:
            if k[pygame.K_LEFT]:
                self.dash_activo = True
                self.dash_dir = -1
                self.dash_fin = ta + DASH_DURACION_MS
                self.dash_cd_fin = ta + DASH_ENFRIAMIENTO
            elif k[pygame.K_RIGHT]:
                self.dash_activo = True
                self.dash_dir = 1
                self.dash_fin = ta + DASH_DURACION_MS
                self.dash_cd_fin = ta + DASH_ENFRIAMIENTO

        vel_actual: float = self.vel * dt * 60
        if state.speed_boost_activo:
            vel_actual *= c.speed_boost_multiplier

        if self.dash_activo:
            self.x += DASH_VEL * self.dash_dir * dt * 60
            if ta >= self.dash_fin:
                self.dash_activo = False
        else:
            if k[pygame.K_LEFT]:
                self.x -= vel_actual
            if k[pygame.K_RIGHT]:
                self.x += vel_actual

        x_min: int = int(c.ANCHO * c.MARGEN_X)
        x_max: int = int(c.ANCHO * (1 - c.MARGEN_X)) - c.NAVE_A
        self.x = max(0.0, min(float(x_max), max(float(x_min), self.x)))
        state.nave_x = int(self.x)
        state.nave_y = int(self.y)

        return pygame.Rect(int(self.x), self.y, c.NAVE_A, c.NAVE_B)

    def mover_libre(self, teclas: Any, dt: float) -> pygame.Rect:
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
            diag: float = math.sqrt(2)
            self.vel_x /= diag
            self.vel_y /= diag

        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        self.x = max(50.0, min(float(c.ANCHO - 50 - c.NAVE_A), self.x))
        self.y = max(50.0, min(float(c.ALTO - 50 - c.NAVE_B), self.y))

        state.nave_x = int(self.x)
        state.nave_y = int(self.y)

        # En modo esquiva los cañones no disparan (coherente con el disparo manual).
        return pygame.Rect(int(self.x), int(self.y), c.NAVE_A, c.NAVE_B)

    def dibujar(self, pantalla: pygame.Surface, ta: int) -> None:
        # Keep existing invincibility flash behavior
        flash_condition: bool = (
            state.invencible and not getattr(c, "disable_flashes", False) and (ta // 150) % 2 == 0
        )
        if not flash_condition:
            # Dibujar motor si está disponible (debajo de la nave)
            tipo_motor: str = getattr(state, "tipo_motor", "base")
            sprite_motor: Any = self.sprites_motor.get(tipo_motor) or self.sprites_motor.get(
                "base"
            )
            if sprite_motor is not None and getattr(sprite_motor, "loaded", False):
                frame: Any = sprite_motor.get_frame(ta)
                if frame is not None:
                    # Posición dinámica basada en dimensiones del sprite
                    motor_x: int = int(self.x + c.NAVE_A / 2)
                    motor_y: int = int(self.y + c.NAVE_B - frame.get_height() // 2)
                    # Intensidad del glow basada en speed boost
                    glow_intensity: float = 1.5 if state.speed_boost_activo else 1.0
                    glow_r: int = max(18, int(max(frame.get_size()) * glow_intensity))
                    glow_color: tuple[int, int, int] = c.MOTOR_GLOW_COLOR.get(
                        tipo_motor, c.NEON_AMARILLO
                    )
                    glow: pygame.Surface = _glow(glow_color, int(glow_r))
                    pantalla.blit(glow, (motor_x - glow_r, motor_y - glow_r))
                    pantalla.blit(frame, frame.get_rect(center=(motor_x, motor_y)))

            # Dibujar escudo si está activo
            if state.escudo_activo:
                tipo_escudo: str = getattr(state, "tipo_escudo", "escudo")
                sprite_escudo: Any = self.sprites_escudo.get(tipo_escudo) or self.sprites_escudo.get(
                    "escudo"
                )
                if sprite_escudo is not None and getattr(sprite_escudo, "loaded", False):
                    escudo_x: int = int(self.x + c.NAVE_A / 2)
                    escudo_y: int = int(self.y + c.NAVE_B / 2)
                    alpha: int = int(150 + 100 * math.sin(ta / 180))
                    escudo_base: Any = sprite_escudo.get_frame(ta)
                    if escudo_base is not None:
                        if (
                            not hasattr(self, "_escudo_surf")
                            or self._escudo_surf is None
                            or self._escudo_surf.get_size() != escudo_base.get_size()
                        ):
                            self._escudo_surf: pygame.Surface = pygame.Surface(
                                escudo_base.get_size(), pygame.SRCALPHA
                            )
                        self._escudo_surf.fill((0, 0, 0, 0))
                        self._escudo_surf.blit(escudo_base, (0, 0))
                        self._escudo_surf.set_alpha(alpha)
                        pantalla.blit(
                            self._escudo_surf,
                            self._escudo_surf.get_rect(center=(escudo_x, escudo_y)),
                        )

                    # Hexagonal holographic overlay (energy shield pattern) - pattern varies by shield type
                    if escudo_base is not None:
                        hex_w: int = escudo_base.get_width()
                        hex_h: int = escudo_base.get_height()
                    else:
                        hex_w = c.NAVE_A
                        hex_h = c.NAVE_B
                    cache_key: str = f"{tipo_escudo}_{int(hex_w)}x{int(hex_h)}"
                    if not hasattr(self, "_hex_cache"):
                        self._hex_cache: dict[str, pygame.Surface] = {}
                    if cache_key not in self._hex_cache:
                        self._hex_cache[cache_key] = pygame.Surface(
                            (int(hex_w), int(hex_h)), pygame.SRCALPHA
                        )
                        # Diferentes patrones según tipo de escudo
                        if tipo_escudo == "escudo_front":
                            # Front: líneas horizontales más densas en la parte superior
                            for gy in range(0, int(hex_h), 8):
                                for gx in range(-10, int(hex_w) + 10, 10):
                                    x0: int = gx
                                    y0: int = gy
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0, y0),
                                        (x0 + 8, y0),
                                        1,
                                    )
                        elif tipo_escudo == "escudo_sides":
                            # Sides: líneas verticales en los lados
                            for gx in range(0, int(hex_w), 8):
                                for gy in range(-10, int(hex_h) + 10, 10):
                                    x0 = gx
                                    y0 = gy
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0, y0),
                                        (x0, y0 + 8),
                                        1,
                                    )
                        elif tipo_escudo == "escudo_round":
                            # Round: patrón hexagonal completo
                            for gy in range(0, int(hex_h), 10):
                                offset_x: int = (gy // 10) % 2 * 5
                                for gx in range(-10, int(hex_w) + 10, 10):
                                    x0 = gx + offset_x
                                    y0 = gy
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0, y0),
                                        (x0 + 10, y0),
                                        1,
                                    )
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0, y0),
                                        (x0 + 5, y0 - 8),
                                        1,
                                    )
                        else:
                            # escudo (Invincibility): patrón hexagonal estándar
                            for gy in range(0, int(hex_h), 10):
                                offset_x = (gy // 10) % 2 * 5
                                for gx in range(-10, int(hex_w) + 10, 10):
                                    x0 = gx + offset_x
                                    y0 = gy
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0, y0),
                                        (x0 + 10, y0),
                                        1,
                                    )
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0, y0),
                                        (x0 + 5, y0 - 8),
                                        1,
                                    )
                                    pygame.draw.line(
                                        self._hex_cache[cache_key],
                                        (
                                            *c.SHIELD_GLOW_COLOR.get(
                                                tipo_escudo, c.NEON_CIAN
                                            ),
                                            18,
                                        ),
                                        (x0 + 10, y0),
                                        (x0 + 5, y0 - 8),
                                        1,
                                    )
                    if cache_key in self._hex_cache:
                        self._hex_cache[cache_key].set_alpha(
                            int(70 + 50 * math.sin(ta / 140))
                        )
                        pantalla.blit(
                            self._hex_cache[cache_key],
                            self._hex_cache[cache_key].get_rect(center=(escudo_x, escudo_y)),
                        )

                    # Pulsing edge glow - color según tipo de escudo
                    if escudo_base is not None:
                        glow_r = max(6, int(max(escudo_base.get_size()) / 8))
                    else:
                        glow_r = max(6, int(c.NAVE_A / 8))
                    glow_color = c.SHIELD_GLOW_COLOR.get(tipo_escudo, c.NEON_CIAN)
                    glow = _glow(glow_color, glow_r)
                    pantalla.blit(glow, (escudo_x - glow_r, escudo_y - glow_r))

            # Try animated sprite first; fallback to pixel-draw
            sprite: Any = getattr(self, "sprite", None)
            if sprite is not None and getattr(sprite, "loaded", False):
                cx: int = int(self.x + c.NAVE_A / 2)
                cy: int = int(self.y + c.NAVE_B / 2)
                drawn: bool = sprite.draw(pantalla, cx, cy, ta, center=True)
                if not drawn:
                    u.draw_sprite(pantalla, c.SP_NAVE, int(self.x), int(self.y), c.NEON_VERDE, tam=7)
            else:
                u.draw_sprite(pantalla, c.SP_NAVE, int(self.x), int(self.y), c.NEON_VERDE, tam=7)

            arma_activa: Any = None
            if state.arma_actual == "triple_shot":
                arma_activa = self.sprites_arma_visual.get("triple_shot")
            # Para arma "normal" no hay overlay visual (solo el disparo normal)

            if arma_activa is not None:
                ax: int = int(self.x + c.NAVE_A / 2)
                ay: int = int(self.y + c.NAVE_B * 0.35)
                # Si es AnimatedSprite, obtener frame actual; si es Surface estática, usar directamente
                if hasattr(arma_activa, "get_frame"):
                    frame2: Any = arma_activa.get_frame(ta)
                    if frame2 is not None:
                        pantalla.blit(frame2, frame2.get_rect(center=(ax, ay)))
                else:
                    # Placeholder estático
                    pantalla.blit(arma_activa, arma_activa.get_rect(center=(ax, ay)))

            # Cañones laterales: sprites removidos; solo queda la lógica de disparo.
