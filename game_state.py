# game_state.py
# Clase para encapsular el estado global del juego
# Esta clase centraliza todas las variables de estado que antes estaban en constantes.py

import random
from typing import Any


class GameMode:
    NORMAL = "normal"
    ESQUIVA = "esquiva"
    ENDLESS = "endless"
    BOSS_RUSH = "boss_rush"
    TIME_ATTACK = "time_attack"
    CHALLENGE = "challenge"


class GameState:
    """Clase que encapsula todo el estado mutable del juego."""

    def __init__(self) -> None:
        # Estado del juego
        self.estado = "MENU"
        self.opcion_seleccionada = 0
        self.pausa_opcion = 0
        self.pausa_opciones = ["REANUDAR", "AJUSTES", "MENU PRINCIPAL", "SALIR"]
        self.modo_actual = GameMode.NORMAL

        # Estado DEV (desarrollador)
        self.habilidades_desbloqueadas = False

        # Difficulty scaling
        self.difficulty_multiplier = 1.0
        self.max_difficulty_multiplier = 3.0

        # Fade system
        self.fade_alpha = 0
        self.fade_target = 0
        self.fade_color = (0, 0, 0)
        self.fade_timer = 0.0
        self._vinieta_alpha_prev = -1

        # Posición de la nave
        self.nave_x = 0
        self.nave_y = 0
        self.nave_vel = 5
        self.nave_daño = 1.0

        # Nodriza (enemigo especial)
        self.nodriza_activa = False
        self.nodriza_x = -100.0  # float para movimiento suave
        self.nodriza_y = 50

        # Balas y proyectiles
        self.balas: list[Any] = []
        self.balas_enemigas: list[Any] = []

        # Powerups
        self.powerups: list[Any] = []
        self.ranuras_powerups: list[Any] = []
        self.timer_homing_fin = 0
        self.municion_misil = 0
        self.ultimate_misiles_timer = 0
        self.cargando_fuego_concentrado = False
        self.arma_actual = "normal"
        self.zapper_uso_fin = 0
        self.zapper_cd_fin = 0
        self.rockets_uso_fin = 0
        self.rockets_cd_fin = 0

        # Escudos y efectos activos
        self.escudo_activo = False
        self.escudo_absoluto_activo = False
        self.escudo_timer_fin = 0
        self.escudo_duracion = 5000
        self.tipo_escudo = "escudo"
        self.triple_shot_activo = False
        self.triple_shot_timer_fin = 0
        self.triple_shot_duracion = 8000
        self.speed_boost_activo = False
        self.speed_boost_timer_fin = 0
        self.speed_boost_duracion = 6000
        self.speed_boost_multiplier = 1.5
        self.tipo_motor = "base"
        self.motor_timer_fin = 0

        # Escudos y partículas
        self.escudos: list[Any] = []
        self.particulas: list[Any] = []
        self.particle_pool: list[Any] = []

        # Sistema de números de daño flotantes
        self.damage_numbers: list[Any] = []

        # Puntuación y progreso
        self.puntos = 0
        self.puntos_bancados = False
        self.puntos_proxima_vida = 5000
        self.nivel = 1
        self.nivel_maximo = 1
        self.vidas = 3

        # Invencibilidad
        self.invencible = False
        self.tiempo_invencible_fin = 0

        # Enemigos
        self.enemigos: list[Any] = []

        # Sistema de olas y formaciones
        self.formacion_actual = "grid"
        self.grupos_ola: list[Any] = []
        self.ola_actual = 0
        self.timer_transicion_ola = 0
        self.olas_pendientes = False

        # Eventos dinámicos de nivel
        self.eventos_nivel: list[Any] = []
        self.nivel_eventos_activos: list[Any] = []
        self.nivel_inicio_timer = 0
        self.primera_muerte_nivel = False
        self.enemigos_iniciales_nivel = 0

        # Cooperación enemiga y barrage coordinado
        self.modo_especial = False
        self.barrage_timer = 0
        self.jugador_marcado = False
        self.jugador_marcado_fin = 0

        # Jefe (boss)
        self.jefe: dict[str, Any] = {
            "activo": False,
            "fase": 1,
            "nombre": "NÚCLEO NODRIZA",
            "x": 70,
            "y": 60,
            "ancho": 0,
            "alto": 180,
            "vel_x": 2.6,
            "vel_y": 0,
            "partes": [],
            "vida_fase2": 180,
            "vida_fase3": 220,
            "timer_fase2": 0,
            "timer_fase3": 0,
            "timer_fase4": 0,
            "timer_ataque": 0,
            "timer_escudo": 0,
            "escudo_abierto": False,
            "fase4_objetivo": 0,
            "fase4_vidas": [],
            "fase4_relevo": 0,
        }
        self.jefe_derrotado_nivel = False

        # Sistema de combos
        self.combo_count = 0
        self.combo_timer = 0
        self.combo_max_time = 3000

        # Modo esquiva
        self.timer_esquiva = 0.0

        # Sistemas de modos especiales
        self.modo_actual = GameMode.NORMAL
        self.boss_rush_contador = 0
        self.time_attack_inicio = 0
        self.time_attack_mejor = 0
        self.time_attack_duracion = 120
        self.time_attack_tiempo_restante = 120
        self.challenge_objetivo: str | None = None
        self.challenge_cumplido = False
        self.challenge_inicio_dano = 0
        self.challenge_inicio_tiempo = 0
        self.challenge_kills = 0

        # Sistema de clima/entorno
        self.clima_activo: str | None = None
        self.clima_timer = 0
        self.clima_duracion = 0
        self.clima_alpha_actual = 1.0
        self.clima_fade_dir = 0
        self.clima_meteoritos: list[Any] = []
        self.clima_asteroides: list[Any] = []
        self.clima_fragmentos: list[Any] = []

        # Dificultad dinámica
        self.difficulty_multiplier = 1.0
        self.max_difficulty_multiplier = 3.0

        # Screen shake (vibración de pantalla)
        self.screen_shake_intensity = 0.0
        self.screen_shake_duration = 0.0
        self.screen_shake_timer = 0.0
        self.screen_shake_offset_x = 0.0
        self.screen_shake_offset_y = 0.0

        # Hit-stop (micro-congelación en impactos fuertes)
        self.hitstop_hasta = 0

        # Flash de pantalla (destello de color breve, p.ej. daño recibido)
        self.flash_color: tuple[int, int, int] | None = None  # tupla RGB o None
        self.flash_alpha = 0.0  # alpha actual (decae con el tiempo)
        self.flash_decay = 6.0  # cuánto baja el alpha por frame

        # Fondo animado
        self.estrellas: list[Any] = []

        # Accessibility / opciones de UI
        self.disable_flashes = False
        # Intensidad global de efectos: 0.0 (off), 0.6 (bajo), 1.0 (alto)
        self.efectos_intensidad = 1.0
        # Depuración: overlay de hitboxes
        self.debug_hitboxes = False
        # Transición visual de pantalla
        self.fade_alpha = 0
        self.fade_target = 0

        # Feedback de UI (T10/T18): timestamps para reaccionar a eventos.
        self.tiempo_ultimo_dano = -99999  # último impacto recibido por la nave
        self.tiempo_ultima_accion = 0  # última entrada del jugador (idle)

    def inicializar_pantalla(self, ancho: int, alto: int) -> None:
        """Inicializa valores que dependen del tamaño de pantalla."""
        from utilidades import calcular_x_nave_centro

        self.nave_x = calcular_x_nave_centro(ancho)
        self.nave_y = alto - 80
        self.jefe["ancho"] = max(240, int(ancho * (1 - 2 * 0.15)) - 40)
        self.estrellas = [
            (random.randint(0, ancho), random.uniform(0, alto), random.uniform(0.3, 1.8))
            for _ in range(180)
        ]

    def resetear_progreso_sesion(self) -> None:
        """Resetea datos de la sesión actual sin borrar mejoras persistentes."""
        self.puntos = 0
        self.puntos_bancados = False
        self.combo_count = 0
        self.combo_timer = 0
        self.invencible = False
        self.tiempo_invencible_fin = 0
        # Reset de olas, eventos y cooperación
        self.formacion_actual = "grid"
        self.grupos_ola = []
        self.ola_actual = 0
        self.timer_transicion_ola = 0
        self.olas_pendientes = False
        self.eventos_nivel = []
        self.nivel_eventos_activos = []
        self.nivel_inicio_timer = 0
        self.primera_muerte_nivel = False
        self.enemigos_iniciales_nivel = 0
        self.modo_especial = False
        self.modo_actual = GameMode.NORMAL
        self.barrage_timer = 0
        self.boss_rush_contador = 0
        self.time_attack_inicio = 0
        self.time_attack_mejor = 0
        self.time_attack_duracion = 120
        self.time_attack_tiempo_restante = 120
        self.challenge_objetivo = None
        self.challenge_cumplido = False
        self.challenge_inicio_dano = 0
        self.challenge_inicio_tiempo = 0
        self.challenge_kills = 0
        self.arma_actual = "normal"
        self.motor_timer_fin = 0
        self.tipo_motor = "base"
        self.clima_activo = None
        self.clima_timer = 0
        self.clima_duracion = 0
        self.clima_alpha_actual = 1.0
        self.clima_fade_dir = 0
        self.clima_meteoritos = []
        self.clima_asteroides = []
        self.clima_fragmentos = []


state = GameState()
