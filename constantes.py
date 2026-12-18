import os
from typing import Any

# ═══════════════════════════════════════════════
#   PANTALLA Y PALETA
# ═══════════════════════════════════════════════
ANCHO, ALTO = 1000, 900
# Margen lateral del area de juego. Debe coincidir con el ancho de los paneles
# del HUD (izquierdo/derecho) para que enemigos, escudos y jefe no invadan la
# zona de informacion. El HUD deriva su ancho de este valor.
MARGEN_X = 0.20

# ═══════════════════════════════════════════════
#   RENDER SCALE (rendimiento en GPU integrada)
# ═══════════════════════════════════════════════
# RENDER_SCALE < 1.0 dibuja el mundo a una resolución interna menor y se
# amplía al display. Reduce drásticamente el costo de blit (fill-rate) en
# hardware modesto. La lógica de juego usa ANCHO/ALTO (virtual) y no cambia.
# Default ALTA (1.0) según preferencia del usuario; ajustable en AJUSTES.
RENDER_SCALE = 1.0
RENDER_W = ANCHO
RENDER_H = ALTO
NEON_VERDE = (50, 220, 20)
NEON_ROSA = (230, 20, 120)
NEON_AMARILLO = (240, 240, 30)
NEON_NARANJA = (240, 100, 10)
NEON_CIAN = (10, 220, 220)
NEON_PURPURA = (140, 20, 230)
NEON_AZUL = (10, 120, 230)
NEON_ROJO = (220, 20, 20)
NEON_BLANCO = (210, 235, 240)
NEON_MAGENTA = (240, 20, 240)

FONDO_ESPACIO = (5, 5, 12)
FONDO_MENU = (12, 8, 24)
FONDO_JUEGO = (4, 4, 12)
FONDO_CARGA = (4, 4, 12)
FONDO_GAMEOVER = (30, 4, 12)
FONDO_SIGUIENTE = (4, 14, 20)

UI_PANEL = (16, 16, 24)
UI_PANEL_BORDE = (60, 70, 90)
UI_TEXTO_SECUNDARIO = (140, 150, 170)
UI_TEXTO_ATENUADO = (90, 100, 120)

UI_PANEL_FONDO = (20, 20, 30)
UI_ITEM_BLOQUEADO = (60, 65, 75)
UI_ITEM_BLOQUEADO_INDICADOR = (80, 85, 95)
UI_BLOQUEO_TEXTO = (120, 50, 50)
UI_ITEM_FONDO = (40, 40, 50)

ASTEROIDE_CLARO = (136, 136, 136)
ASTEROIDE_OSCURO = (200, 200, 200)

UI_SEPARADOR = (40, 45, 55)
UI_RANURA_FONDO = (30, 30, 38)
UI_ULTIMATE_FONDO = (26, 26, 34)
UI_BARRA_TICK = (200, 200, 200)
UI_BARRA_FONDO = (30, 30, 40)

# Colores de powerups (fuente única de verdad para el sistema de powerups).
COLOR_POWERUP = {
    "escudo": NEON_VERDE,
    "triple_shot": NEON_AMARILLO,
    "speed_boost": NEON_NARANJA,
}

# Colores de estela (trail) por tipo de proyectil
TRAIL_COLOR = {
    "normal": NEON_AMARILLO,
    "triple_shot": NEON_AMARILLO,
}

# Colores de glow para escudos por tipo
SHIELD_GLOW_COLOR = {
    "escudo": NEON_CIAN,
}

# Colores de glow para motores por tipo
MOTOR_GLOW_COLOR = {
    "base": NEON_AMARILLO,
    "burst": NEON_CIAN,
    "pulse": NEON_CIAN,
    "supercharged": NEON_NARANJA,
}

# ═══════════════════════════════════════════════
#   SPRITES PIXEL ART
# ═══════════════════════════════════════════════
SP_COMUN = [
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 1, 0, 0, 1, 0, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 1, 0, 0, 1, 0, 1, 0],
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
]
SP_TORRETA = [
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 1, 2, 1, 1, 2, 1, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
]
SP_SNIPER = [
    [0, 0, 0, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 2, 1, 2, 1, 2, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 0, 1, 1, 1, 1, 0, 1, 1],
    [1, 1, 0, 0, 1, 1, 0, 0, 1, 1],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
]
SP_SHIELDER = [
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 2, 2, 2, 2, 2, 2, 1, 0],
    [1, 2, 1, 1, 2, 2, 1, 1, 2, 1],
    [1, 2, 1, 1, 2, 2, 1, 1, 2, 1],
    [0, 1, 2, 2, 2, 2, 2, 2, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
]
SP_ASSASSIN = [
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
    [0, 1, 1, 1, 0, 0, 1, 1, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 0, 1, 1, 1, 1, 0, 1, 1],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 1, 0, 0],
]
SP_SWARM = [
    [0, 0, 1, 0, 1, 0, 1, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [1, 1, 0, 1, 1, 1, 0, 1, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 0, 1, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
]
SP_DESTROYER = [
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 2, 1, 1, 1, 1, 1, 2, 1, 0],
    [0, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1, 1],
    [1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
]
SP_KAMIKAZE = [
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 0, 0, 1, 1, 0, 0, 1, 0],
    [1, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
]
SP_TANQUE = [
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0],
    [0, 0, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0],
]
SP_ZIGZAG = [
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
    [0, 1, 0, 1, 2, 2, 1, 0, 1, 0],
    [1, 1, 1, 0, 1, 1, 0, 1, 1, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 1, 0, 1, 0, 1, 0, 0, 0],
]
SP_BOMBER = [
    [0, 0, 1, 1, 1, 1, 1, 1, 0, 0],
    [0, 1, 1, 2, 0, 0, 2, 1, 1, 0],
    [1, 1, 0, 0, 1, 1, 0, 0, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 0, 1, 1, 1, 1, 0, 1, 0],
    [0, 1, 0, 0, 1, 1, 0, 0, 1, 0],
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
]
SP_FANTASMA = [
    [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 1, 1, 2, 0, 2, 1, 1, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    [1, 0, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
]
SP_NAVE = [
    [0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 1, 2, 1, 2, 1, 0, 0, 0],
    [0, 0, 1, 0, 1, 0, 1, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 0],
    [1, 0, 1, 0, 0, 0, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
]

# ═══════════════════════════════════════════════
#   CONSTANTES DE JUEGO
# ═══════════════════════════════════════════════
pausa_opciones = ["REANUDAR", "AJUSTES", "MENU PRINCIPAL", "SALIR"]

# Tamaños de sprites (aumentados para mejor visualización)
# Nave principal: 35% más grande (48*1.35 ≈ 65)
NAVE_A, NAVE_B = 65, 65
# Enemigos regulares: uniforme 1.5× centrado en su arte base (64*1.5 = 96)
E_A, E_B = 96, 96
# Enemigos tipo jefe/tanque grandes: uniforme 1.5× centrado (128*1.5 = 192)
ET_A, ET_B = 192, 192
NOD_A, NOD_B = 80, 28
NODRIZA_VEL = 2.5
BALA_V = 8
ENEMY_SHOT_SPEED_MULT = 1.7  # velocidad de balas enemigas
BALA_ENE_V = 5.5 * ENEMY_SHOT_SPEED_MULT
BALA_ENE_W = 14
BALA_ENE_H = 24
BALA_ENE_BOMBA_W = 18
BALA_ENE_BOMBA_H = 26

# ═══════════════════════════════════════════════
#   CAÑONES EXTRA / MINI-MISIL / ARMAS ESPECIALES
# ═══════════════════════════════════════════════
CANON_INTERVALO = 600  # ms entre disparos de cada cañón (7 frames @ 12 FPS ≈ 583ms)
CANON_INTERVALO_RAPIDO = 400  # ms con fuego_amigo activo (más rápido)
MINI_MISIL_V = 7  # velocidad mini-misil
MINI_MISIL_DAÑO_MULT = 4  # daño = max(1, round(MULT * nave_daño))
MINI_MISIL_DAÑO_JEFE = 4  # daño fijo modesto contra el jefe
MINI_MISIL_RADIO = 70  # radio de splash (vs 130 del misil normal)
ARMA_ESPECIAL_USO_MS = 10000
ARMA_ESPECIAL_CD_NIVELES = 1
ROCKET_SPLASH_RADIO = 90
ROCKET_SPLASH_DAÑO = 3

# ═══════════════════════════════════════════════
#   FORMACIONES DE OLAS
# ═══════════════════════════════════════════════
FORMACION_GRID = "grid"
FORMACION_V_SHAPE = "v_shape"
FORMACION_LINEA = "linea"
FORMACION_ESCALONADA = "escalonada"
FORMACION_CRUCERO = "crucero"

FORMACIONES_POR_NIVEL = {
    1: [FORMACION_GRID],
    3: [FORMACION_GRID, FORMACION_LINEA],
    6: [FORMACION_GRID, FORMACION_LINEA, FORMACION_ESCALONADA],
    10: [FORMACION_GRID, FORMACION_V_SHAPE, FORMACION_ESCALONADA],
    15: [
        FORMACION_GRID,
        FORMACION_V_SHAPE,
        FORMACION_LINEA,
        FORMACION_ESCALONADA,
        FORMACION_CRUCERO,
    ],
}

# ═══════════════════════════════════════════════
#   EVENTOS DINÁMICOS DE NIVEL
# ═══════════════════════════════════════════════
EVENTO_REFUERZO = "refuerzo"
EVENTO_ALARMA = "alarma"
EVENTO_CLIMA = "clima"
EVENTO_ULTIMO_EMPEÑO = "ultimo_empenno"

DURACION_TRANSICION_OLA = 2500
RADIO_INFLUENCIA_COMANDANTE = 120
DURACION_MARCA_FRANCO = 3000

# Duraciones y multiplicadores de powerups
escudo_duracion = 5000
triple_shot_duracion = 8000
speed_boost_duracion = 6000
speed_boost_multiplier = 1.5

# Velocidad de aumento de dificultad por segundo (aumentada para mayor reto)
difficulty_increase_rate = 0.05

# Máximo de ranuras de powerups guardados
max_ranuras = 2

# Multiplicadores globales de enemigos (dificultad sin nuevos enemigos)
ENEMY_SPEED_MULT = 1.4  # velocidad de movimiento de enemigos
ENEMY_HP_MULT = 1.5  # salud base de enemigos
ENEMY_FIRE_RATE_MULT = 0.65  # divisor de cooldowns de disparo (menor = más frecuente)
POWERUP_DROP_CHANCE = 15  # % de soltar powerup al matar enemigo (antes 25)
ARMA_ESPECIAL_USO_MS = 10000  # ms de duración de armas especiales (sin cambio)

# Caching de sprites pre-renderizados (mejora de rendimiento)
sprite_cache: dict[Any, Any] = {}

# Índice de sprites para búsqueda rápida (mejora de rendimiento)
# Formato: {'nombre_sprite': ['ruta1', 'ruta2', ...]}
indice_sprites: dict[str, list[str]] = {}


def construir_indice_sprites() -> None:
    """Construye un índice de todos los sprites disponibles para búsqueda rápida."""
    global indice_sprites
    indice_sprites.clear()

    carpetas_busqueda = [
        "sprites",
        "assets",
        os.path.join("assets", "sprites"),
        os.path.join("sprites", "nave"),
    ]

    for carpeta_base in carpetas_busqueda:
        if not os.path.exists(carpeta_base):
            continue

        for root, dirs, files in os.walk(carpeta_base):
            for f in files:
                if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".gif")):
                    nombre_lower = f.lower()
                    # Indexar por nombre de archivo
                    if nombre_lower not in indice_sprites:
                        indice_sprites[nombre_lower] = []
                    indice_sprites[nombre_lower].append(os.path.join(root, f))

                    # Indexar por nombre sin extensión
                    nombre_sin_ext = os.path.splitext(nombre_lower)[0]
                    if nombre_sin_ext not in indice_sprites:
                        indice_sprites[nombre_sin_ext] = []
                    indice_sprites[nombre_sin_ext].append(os.path.join(root, f))


def buscar_sprite_en_indice(nombre: str) -> list[str]:
    """Busca un sprite en el índice de forma rápida."""
    global indice_sprites
    if not indice_sprites:
        construir_indice_sprites()

    lname = str(nombre).lower()

    # Búsqueda exacta
    if lname in indice_sprites:
        return sorted(indice_sprites[lname])

    # Búsqueda parcial en nombres de archivo
    resultados = []
    for key, rutas in indice_sprites.items():
        if lname in key:
            resultados.extend(rutas)

    return sorted(set(resultados))  # Eliminar duplicados y ordenar
