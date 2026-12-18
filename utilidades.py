import math
import os
import random
import sys
from typing import Any, cast

import pygame

import constantes as c
from game_state import state

pygame.font.init()


def get_asset_path(relative_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, relative_path)


def get_user_data_path(filename: str) -> str:
    if sys.platform == "win32":
        base = os.path.join(
            os.environ.get("APPDATA", os.path.expanduser("~")), "space-invaders-neo"
        )
    else:
        base = os.path.join(os.path.expanduser("~"), ".local", "share", "space-invaders-neo")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, filename)


_RUTA_FUENTES = get_asset_path("fonts")


def _cargar_fuente(nombre_archivo: str | None, size_base: int, bold: bool) -> pygame.font.Font:
    if nombre_archivo is None:
        return pygame.font.SysFont("monospace", size_base, bold=bold)
    try:
        from pygame import font as _font

        ruta = os.path.join(_RUTA_FUENTES, nombre_archivo)
        if os.path.exists(ruta):
            return _font.Font(ruta, size_base)
    except Exception:
        pass
    try:
        return pygame.font.SysFont("monospace", size_base, bold=bold)
    except Exception:
        return pygame.font.SysFont(None, size_base, bold=bold)


class PFont:
    def __init__(
        self,
        size_base: int,
        escala: int,
        bold: bool = True,
        antialias: bool = True,
        archivo: str | None = None,
    ) -> None:
        self._f = _cargar_fuente(archivo, size_base, bold)
        self._e = escala
        self._aa = antialias
        self._cache: dict[Any, Any] = {}
        self._cache_order: list[Any] = []
        self._cache_max = 512

    def _surf(self, texto: str, color: tuple[int, int, int]) -> pygame.Surface:
        key = (str(texto), tuple(color), self._e, self._aa)
        surf = self._cache.get(key)
        if surf is not None:
            return cast(pygame.Surface, surf)
        raw = self._f.render(str(texto), self._aa, color)
        surf = pygame.transform.scale(raw, (raw.get_width() * self._e, raw.get_height() * self._e))
        if len(self._cache_order) >= self._cache_max:
            old = self._cache_order.pop(0)
            if old in self._cache:
                del self._cache[old]
        self._cache_order.append(key)
        self._cache[key] = surf
        return surf

    def blit(
        self, surf: pygame.Surface, texto: str, x: int, y: int, color: tuple[int, int, int]
    ) -> pygame.Rect:
        s = self._surf(texto, color)
        surf.blit(s, (x, y))
        return s.get_rect(topleft=(x, y))

    def blit_c(
        self,
        surf: pygame.Surface,
        texto: str,
        cx: int,
        y: int,
        color: tuple[int, int, int],
    ) -> None:
        s = self._surf(texto, color)
        surf.blit(s, (cx - s.get_width() // 2, y))

    def ancho(self, texto: str) -> int:
        return self._surf(texto, (0, 0, 0)).get_width()

    def alto(self, texto: str) -> int:
        return self._surf(texto, (0, 0, 0)).get_height()

    def size(self, texto: str) -> tuple[int, int]:
        s = self._surf(texto, (0, 0, 0))
        return (s.get_width(), s.get_height())

    def wrap(self, texto: str, max_ancho: int) -> list[str]:
        """Divide el texto en lineas que no superen max_ancho (en px ya escalados)."""
        palabras = str(texto).split()
        lineas = []
        actual = ""
        for palabra in palabras:
            prueba = (actual + " " + palabra).strip()
            if self.ancho(prueba) <= max_ancho or not actual:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        if actual:
            lineas.append(actual)
        return lineas


# Estetica 80s/90s: Press Start 2P para interfaces, VT323 para texto de sistema.
# Fuentes pixel-art con render sin antialias para mantener el look retro.
_F_INTERFAZ = "PressStart2P.ttf"
_F_SISTEMA = "VT323.ttf"

# Interfaces (menus, botones, titulos de pantalla) - Press Start 2P es ancha:
# se mantiene pequena para que los textos largos quepan en el lienzo.
F_UI = PFont(7, 2, bold=False, antialias=False, archivo=_F_INTERFAZ)
F_MENU = PFont(8, 2, bold=False, antialias=False, archivo=_F_INTERFAZ)
F_TITULO = PFont(11, 2, bold=False, antialias=False, archivo=_F_INTERFAZ)

# Texto de sistema / HUD general (descripciones largas, arbol de habilidades, tutorial)
F_HUD = PFont(16, 2, bold=False, antialias=False, archivo=_F_SISTEMA)

_render_scale_change_callback: Any = None


def set_render_scale_change_callback(cb: Any) -> None:
    global _render_scale_change_callback
    _render_scale_change_callback = cb


def apply_settings(settings: dict[str, Any]) -> None:
    fs = settings.get("font_scale")
    if isinstance(fs, int) and fs > 0:
        F_UI._e = fs
        F_HUD._e = fs
        F_MENU._e = fs
        F_TITULO._e = max(2, fs)
    state.disable_flashes = bool(settings.get("disable_flashes", state.disable_flashes))
    try:
        c.disable_flashes = state.disable_flashes  # type: ignore[attr-defined]
    except Exception:
        pass
    ei = settings.get("efectos_intensidad")
    if isinstance(ei, (int, float)):
        state.efectos_intensidad = max(0.0, min(1.0, float(ei)))

    rs = settings.get("render_scale", c.RENDER_SCALE)
    try:
        rs = float(rs)
    except Exception:
        rs = 1.0
    c.RENDER_SCALE = max(0.4, min(1.0, rs))
    if _render_scale_change_callback is not None:
        try:
            _render_scale_change_callback()
        except Exception:
            pass


def escalar_sprite(surf: pygame.Surface, ancho: int, alto: int) -> pygame.Surface:
    return pygame.transform.scale(surf, (ancho, alto))


def draw_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    alpha: int = 200,
    border_color: tuple[int, int, int] = c.UI_PANEL_BORDE,
    fill_color: tuple[int, int, int] = c.UI_PANEL,
    radius: int = 4,
) -> None:
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    panel.fill((*fill_color, alpha))
    pygame.draw.rect(panel, (*border_color, alpha), (0, 0, rect.width, rect.height), 1)
    surface.blit(panel, (rect.x, rect.y))


def draw_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    valor: float | int,
    maximo: float | int,
    fondo_color: tuple[int, int, int] = (30, 30, 40),
    borde_color: tuple[int, int, int] = c.UI_PANEL_BORDE,
    relleno_color: tuple[int, int, int] = c.NEON_VERDE,
    glow_color: tuple[int, int, int] | None = None,
) -> None:
    if maximo <= 0:
        return
    pygame.draw.rect(surface, fondo_color, rect)
    pygame.draw.rect(surface, borde_color, rect, 1)
    lleno = int(rect.width * max(0.0, min(1.0, valor / maximo)))
    if lleno > 0:
        relleno = pygame.Surface((lleno, rect.height), pygame.SRCALPHA)
        relleno.fill(relleno_color)
        surface.blit(relleno, (rect.x, rect.y))
        if glow_color:
            brillo = pygame.Surface((lleno, 1), pygame.SRCALPHA)
            brillo.fill((*glow_color, 80))
            surface.blit(brillo, (rect.x, rect.y))


def get_pulse_alpha(
    tiempo: float, velocidad: int = 7, min_alpha: int = 140, max_alpha: int = 255
) -> int:
    pulso = int((math.sin(tiempo * velocidad) + 1) * 90) + 75
    return max(min_alpha, min(max_alpha, pulso))


def draw_sprite(
    surf: pygame.Surface,
    patron: list[list[int]],
    x: int,
    y: int,
    color: tuple[int, int, int],
    tam: int = 4,
    color2: tuple[int, int, int] = c.NEON_BLANCO,
    alpha: int = 255,
) -> None:
    colores_constantes = {
        c.NEON_VERDE,
        c.NEON_ROSA,
        c.NEON_AMARILLO,
        c.NEON_NARANJA,
        c.NEON_CIAN,
        c.NEON_PURPURA,
        c.NEON_AZUL,
        c.NEON_BLANCO,
        (255, 255, 255),
    }

    def clamp_color(col: Any) -> tuple[int, int, int] | Any:
        if isinstance(col, tuple) and len(col) == 3:
            return (
                max(0, min(255, int(col[0]))),
                max(0, min(255, int(col[1]))),
                max(0, min(255, int(col[2]))),
            )
        return col

    color = clamp_color(color)
    color2 = clamp_color(color2)

    use_cache = color in colores_constantes and color2 in colores_constantes

    cols = len(patron[0])
    rows = len(patron)

    if alpha < 255:
        tmp = pygame.Surface((cols * tam, rows * tam), pygame.SRCALPHA)
        for ri, row in enumerate(patron):
            for ci, v in enumerate(row):
                if v == 1:
                    pygame.draw.rect(tmp, (*color, alpha), (ci * tam, ri * tam, tam, tam))
                elif v == 2:
                    pygame.draw.rect(tmp, (*color2, alpha), (ci * tam, ri * tam, tam, tam))
        surf.blit(tmp, (x, y))
    else:
        if use_cache:
            cache_key = (id(patron), color, color2, tam)
            if cache_key not in c.sprite_cache:
                tmp = pygame.Surface((cols * tam, rows * tam))
                for ri, row in enumerate(patron):
                    for ci, v in enumerate(row):
                        if v == 1:
                            pygame.draw.rect(tmp, color, (ci * tam, ri * tam, tam, tam))
                        elif v == 2:
                            pygame.draw.rect(tmp, color2, (ci * tam, ri * tam, tam, tam))
                c.sprite_cache[cache_key] = tmp
            surf.blit(c.sprite_cache[cache_key], (x, y))
        else:
            tmp = pygame.Surface((cols * tam, rows * tam))
            for ri, row in enumerate(patron):
                for ci, v in enumerate(row):
                    if v == 1:
                        pygame.draw.rect(tmp, color, (ci * tam, ri * tam, tam, tam))
                    elif v == 2:
                        pygame.draw.rect(tmp, color2, (ci * tam, ri * tam, tam, tam))
            surf.blit(tmp, (x, y))


def sprite_rect(
    surf: pygame.Surface,
    patron: list[list[int]],
    rect: pygame.Rect,
    color: tuple[int, int, int],
    tam: int = 4,
    color2: tuple[int, int, int] = c.NEON_BLANCO,
    alpha: int = 255,
) -> None:
    sw = len(patron[0]) * tam
    sh = len(patron) * tam
    draw_sprite(
        surf,
        patron,
        rect.x + (rect.width - sw) // 2,
        rect.y + (rect.height - sh) // 2,
        color,
        tam,
        color2,
        alpha,
    )


def guardar_puntos_sesion(mejoras: Any) -> None:
    mejoras.puntos += state.puntos
    state.puntos = 0


def spawn_bullet(
    x: float | int,
    y: float | int,
    w: int,
    h: int,
    dx: float | int,
    dy: float | int,
    tipo: str,
) -> None:
    state.balas.append([pygame.Rect(int(x), int(y), w, h), dx, dy, tipo])


def spawn_particles(
    cx: float | int,
    cy: float | int,
    count: int,
    vx_min: float,
    vx_max: float,
    vy_min: float,
    vy_max: float,
    life_min: int,
    life_max: int,
    color: tuple[int, int, int] | list[tuple[int, int, int]],
) -> None:
    for _ in range(count):
        vx = random.uniform(vx_min, vx_max)
        vy = random.uniform(vy_min, vy_max)
        life = random.randint(life_min, life_max)
        col = random.choice(color) if isinstance(color, (list, tuple)) else color
        if state.particle_pool:
            p = state.particle_pool.pop()
            p[0] = cx
            p[1] = cy
            p[2] = vx
            p[3] = vy
            p[4] = life
            p[5] = col
            if len(p) > 6:
                p[6] = life
            else:
                p.append(life)
        else:
            p = [cx, cy, vx, vy, life, col, life]
        state.particulas.append(p)


def trigger_screen_shake(intensidad: float, duracion_ms: int) -> None:
    factor = getattr(state, "efectos_intensidad", 1.0)
    if factor <= 0.0:
        return
    intensidad *= factor
    if (
        intensidad < state.screen_shake_intensity
        and pygame.time.get_ticks() < state.screen_shake_timer
    ):
        return
    state.screen_shake_intensity = intensidad
    state.screen_shake_duration = max(1.0, duracion_ms)
    state.screen_shake_timer = pygame.time.get_ticks() + duracion_ms


def update_screen_shake() -> None:
    if state.screen_shake_intensity > 0:
        ta = pygame.time.get_ticks()
        if ta < state.screen_shake_timer:
            remaining = (state.screen_shake_timer - ta) / state.screen_shake_duration
            intensity = state.screen_shake_intensity * remaining
            state.screen_shake_offset_x = random.uniform(-intensity, intensity)
            state.screen_shake_offset_y = random.uniform(-intensity, intensity)
        else:
            state.screen_shake_intensity = 0.0
            state.screen_shake_offset_x = 0.0
            state.screen_shake_offset_y = 0.0


def trigger_flash(
    color: tuple[int, int, int], alpha: int = 140
) -> None:
    if getattr(state, "disable_flashes", False):
        return
    factor = getattr(state, "efectos_intensidad", 1.0)
    if factor <= 0.0:
        return
    nuevo_alpha = alpha * factor
    if nuevo_alpha > state.flash_alpha:
        state.flash_color = color
        state.flash_alpha = nuevo_alpha


def update_flash() -> None:
    if state.flash_alpha > 0.0:
        state.flash_alpha = max(0.0, state.flash_alpha - state.flash_decay)
        if state.flash_alpha <= 0.0:
            state.flash_color = None


_vignette_cache: dict[Any, Any] = {}


def get_vignette(
    ancho: int, alto: int, color: tuple[int, int, int] = (0, 0, 0), fuerza: int = 170
) -> pygame.Surface:
    key = (ancho, alto, tuple(color), fuerza)
    surf = _vignette_cache.get(key)
    if surf is not None:
        return cast(pygame.Surface, surf)
    surf = pygame.Surface((ancho, alto), pygame.SRCALPHA).convert_alpha()
    borde = max(60, int(min(ancho, alto) * 0.22))
    for i in range(borde):
        a = int(fuerza * ((borde - i) / borde) ** 2)
        if a <= 0:
            continue
        col = (*color, a)
        pygame.draw.line(surf, col, (0, i), (ancho, i))
        pygame.draw.line(surf, col, (0, alto - 1 - i), (ancho, alto - 1 - i))
        pygame.draw.line(surf, col, (i, 0), (i, alto))
        pygame.draw.line(surf, col, (ancho - 1 - i, 0), (ancho - 1 - i, alto))
    _vignette_cache[key] = surf
    return surf


def dibujar_debug_hitboxes(
    pantalla: pygame.Surface, nave: Any, enemigos: list[Any]
) -> None:
    r = nave.rect if nave else pygame.Rect(state.nave_x, state.nave_y, c.NAVE_A, c.NAVE_B)
    pygame.draw.rect(pantalla, (80, 255, 80), r, 2)
    for ec in enemigos:
        pygame.draw.rect(pantalla, (255, 60, 60), ec.rect, 1)


def calcular_x_nave_centro(
    ancho: int | None = None, margen: float | None = None, nave_a: int | None = None
) -> int:
    if ancho is None:
        ancho = c.ANCHO
    if margen is None:
        margen = c.MARGEN_X
    if nave_a is None:
        nave_a = c.NAVE_A
    izq = int(ancho * margen)
    der = int(ancho * (1 - margen))
    return izq + (der - izq - nave_a) // 2


def reset_juego() -> None:
    state.puntos = 0
    state.puntos_proxima_vida = 5000
    state.nivel = 1
    state.vidas = 3
    state.puntos_bancados = False
    state.timer_homing_fin = 0
    state.municion_misil = 0
    state.arma_actual = "normal"
    state.invencible = False
    state.nodriza_activa = False
    state.difficulty_multiplier = 1.0
    state.combo_count = 0
    state.combo_timer = 0
    state.damage_numbers.clear()
    state.ranuras_powerups.clear()
    state.boss_rush_contador = 0
    state.time_attack_inicio = 0
    state.time_attack_mejor = 0
    state.time_attack_duracion = 120
    state.time_attack_tiempo_restante = 120
    state.challenge_objetivo = None
    state.challenge_cumplido = False
    state.challenge_inicio_dano = 0
    state.challenge_inicio_tiempo = 0
    state.challenge_kills = 0
    state.clima_activo = None
    state.clima_timer = 0
    state.clima_duracion = 0
    state.clima_alpha_actual = 1.0
    state.clima_fade_dir = 0
    state.clima_meteoritos = []
    state.clima_asteroides = []
    state.clima_fragmentos = []
    state.screen_shake_intensity = 0.0
    state.screen_shake_offset_x = 0.0
    state.screen_shake_offset_y = 0.0
    state.hitstop_hasta = 0
    state.flash_color = None
    state.flash_alpha = 0.0
    state.nave_x = calcular_x_nave_centro()
    state.nave_y = c.ALTO - 80
    state.balas.clear()
    state.powerups.clear()
    state.balas_enemigas.clear()
    state.particulas.clear()


_transicion_surf: Any = None
_transicion_color: Any = (0, 0, 0)


def dibujar_transicion(pantalla: pygame.Surface, state: Any) -> None:
    alpha = getattr(state, "fade_alpha", 0)
    if alpha > 0:
        global _transicion_surf, _transicion_color
        # Fallback color based on game state
        if state.estado == "JUEGO":
            default_color = c.FONDO_JUEGO
        elif state.estado == "MENU":
            default_color = c.FONDO_MENU
        elif state.estado == "GAMEOVER":
            default_color = c.FONDO_GAMEOVER
        elif state.estado == "SIGUIENTE_NIVEL":
            default_color = c.FONDO_SIGUIENTE
        else:
            default_color = (0, 0, 0)
        color = getattr(state, "fade_color", default_color)
        global _transicion_surf, _transicion_color
        if (
            _transicion_surf is None
            or _transicion_surf.get_size() != (c.ANCHO, c.ALTO)
            or _transicion_color != color
        ):
            _transicion_surf = pygame.Surface((c.ANCHO, c.ALTO), pygame.SRCALPHA)
            _transicion_color = color
        _transicion_surf.fill((*color, int(alpha)))
        pantalla.blit(_transicion_surf, (0, 0))
