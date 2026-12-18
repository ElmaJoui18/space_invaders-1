# Plan: Vida enemiga mejorada + nuevos powerups en nivel

## Objetivo
- Que los enemigos se sientan más sólidos y con contraste visual de vida.
- Añadir powerups nuevos que aparezcan durante el juego, no solo al matar enemigos.

## Estado actual
- Enemigos ya tienen `hp`, pero:
  - Solo el jefe muestra barra de vida.
  - Enemigos normales mueren rápido y no hay feedback visual de resistencia.
  - Powerups existentes: homing, misil, escudo, triple_shot, speed_boost, auto_cannon, motor_base, motor_burst, motor_pulse, motor_supercharged.
  - Spawn de powerup al matar enemigos: 25% de probabilidad, elección aleatoria de la lista anterior.

---

## Decisión 1: Vida enemiga

### 1.1 Escalado de HP por nivel
- Aumentar el multiplicador base de HP en `_generar_grupo` para que los enemigos de niveles altos sean más tanques.
- Propuesta:
  - `hp_mult` base en oleadas: `1.0 + 0.2 * g` (ya existe).
  - HP base por tipo en `_roll_tipo`: multiplicar por `1 + nivel_actual * 0.03` (tope 3.0).
  - Enemigos "tanque" y "destroyer": multiplicador adicional x1.5.

### 1.2 Barra de vida en enemigos normales
- Mostrar una barra pequeña (4px alto, ancho proporcional al ancho del enemigo) encima del sprite cuando `hp > 1`.
- Color: verde si `hp_ratio > 0.5`, amarillo si `> 0.25`, rojo si `< 0.25`.
- Solo dibujar si `state.debug_hitboxes` o si el enemigo recibió daño reciente (cooldown 2s).
- Implementación en `alien.py:dibujar_enemigos()`.

### 1.3 Enemigos élite (nuevo tipo visual)
- 10% de probabilidad en niveles >= 10 de que un enemigo "comun" sea élite.
- Elite: HP x2, tamaño sprite +20%, borde neón cyan, nombre "ELITE" flotante.
- Drop garantizado: al morir, suelta SIEMPRE un powerup (no 25%).
- Implementación: añadir flag `elite: bool` en `Enemy.ctrl`.

---

## Decisión 2: Nuevos powerups

### 2.1 Tipos nuevos
| Powerup | Nombre visual | Color | Efecto | Duración / Condición |
|---------|---------------|-------|--------|----------------------|
| `vida_extra` | VIDA +1 | NEON_VERDE | +1 vida inmediata | Permanente |
| `daño_boost` | DAÑO x2 | NEON_ROJO | Daño duplicado | 15 segundos |
| `escudo_temporal` | ESCUDO | NEON_CIAN | Invencibilidad | 8 segundos |
| `disparo_rapido` | RAPIDO | NEON_AMARILLO | Cadencia de disparo x3 | 12 segundos |
| `puntos_x2` | PTS x2 | NEON_PURPURA | Puntuación doble | 20 segundos |

### 2.2 Implementación en `game_state.py`
Añadir en `GameState.__init__`:
```python
self.daño_boost_activo = False
self.daño_boost_timer_fin = 0
self.disparo_rapido_activo = False
self.disparo_rapido_timer_fin = 0
self.puntos_x2_activo = False
self.puntos_x2_timer_fin = 0
```

### 2.3 Implementación en `systems/powerup_system.py`
Añadir handlers:
```python
"vida_extra": lambda pu, h: _activar_vida_extra(pu),
"daño_boost": lambda pu, h: _activar_daño_boost(pu, h),
"escudo_temporal": lambda pu, h: _activar_escudo_temporal(pu, h),
"disparo_rapido": lambda pu, h: _activar_disparo_rapido(pu, h),
"puntos_x2": lambda pu, h: _activar_puntos_x2(pu, h),
```

Y las funciones helper:
```python
def _activar_vida_extra(pu, h):
    if state.vidas < state.nave_vidas_max:
        state.vidas += 1


def _activar_daño_boost(pu, h):
    state.daño_boost_activo = True
    state.daño_boost_timer_fin = pygame.time.get_ticks() + 15000


def _activar_escudo_temporal(pu, h):
    state.escudo_activo = True
    state.tipo_escudo = "escudo_round"
    state.escudo_timer_fin = pygame.time.get_ticks() + 8000


def _activar_disparo_rapido(pu, h):
    state.disparo_rapido_activo = True
    state.disparo_rapido_timer_fin = pygame.time.get_ticks() + 12000


def _activar_puntos_x2(pu, h):
    state.puntos_x2_activo = True
    state.puntos_x2_timer_fin = pygame.time.get_ticks() + 20000
```

### 2.4 Colores en `constantes.py`
Extender `COLOR_POWERUP`:
```python
"vida_extra": NEON_VERDE,
"daño_boost": NEON_ROJO,
"escudo_temporal": NEON_CIAN,
"disparo_rapido": NEON_AMARILLO,
"puntos_x2": NEON_PURPURA,
```

### 2.5 Spawn en nivel
- Modificar el spawn aleatorio actual (25% al matar enemigo) para incluir los nuevos tipos:
  ```python
  random.choice(
      [
          "homing",
          "misil",
          "escudo",
          "triple_shot",
          "speed_boost",
          "motor_base",
          "motor_burst",
          "motor_pulse",
          "motor_supercharged",
          "vida_extra",
          "daño_boost",
          "escudo_temporal",
          "disparo_rapido",
          "puntos_x2",
      ]
  )
  ```
- Añadir spawn fijo en oleadas: cada 3 oleadas, un powerup guaranteed aparece en el centro de la formación.

### 2.6 Integración con daño y puntuación
- En `balas.py`, al calcular daño:
  ```python
  daño = int(round(daño_base * state.nave_daño))
  if state.daño_boost_activo:
      daño *= 2
  ```
- Al sumar puntos:
  ```python
  puntos_ganados = puntos_base * multiplicador
  if state.puntos_x2_activo:
      puntos_ganados *= 2
  state.puntos += puntos_ganados
  ```

### 2.7 HUD
- En `hud.py`, mostrar iconos pequeños en el panel izquierdo debajo de POWERUPS:
  - Daño boost: cruz roja
  - Disparo rápido: reloj amarillo
  - Puntos x2: signo $ púrpura
- Usar `u.F_HUD` con color neón correspondiente y texto abreviado.

---

## Tareas de implementación

| # | Tarea | Archivos | Prioridad |
|---|-------|----------|-----------|
| 1 | Aumentar HP base enemigos y añadir élite | `alien.py` | Alta |
| 2 | Dibujar barra de vida en enemigos normales | `alien.py` | Alta |
| 3 | Añadir estados de powerups nuevos en `GameState` | `game_state.py` | Alta |
| 4 | Añadir handlers y colores en `powerup_system.py` y `constantes.py` | `systems/powerup_system.py`, `constantes.py` | Alta |
| 5 | Integrar daño boost y puntos x2 en `balas.py` | `balas.py` | Media |
| 6 | Añadir powerups a spawn aleatorio y spawn fijo en oleadas | `balas.py`, `alien.py` | Media |
| 7 | Mostrar powerups nuevos en HUD | `hud.py` | Media |
| 8 | Añadir reset en `utilidades.py:reset_juego()` | `utilidades.py` | Baja |
| 9 | Tests y validación | `tests/` | Alta |

---

## Riesgos
- **Rendimiento**: Dibujar muchas barras de vida pequeñas puede afectar FPS. Mitigar: solo dibujar si `hp < hp_max` o si está en pantalla y no está demasiado lejos.
- **Balance**: Aumentar HP puede hacer el juego más lento. Mitigar: compensar con mayor drop de powerups.
- **Sprite élite**: Si no hay sprite diferenciado, usar un borde neón dibujado con primitivas.

---

## Preguntas
1. ¿Quieres que el powerup `vida_extra` reemplace a alguno existente, o se sume a la lista?
2. ¿Quieres que el powerup `daño_boost` afecte también a los misiles y cañones laterales?
3. ¿Quieres que los enemigos élite aparezcan desde nivel 1 o desde un nivel mínimo?
