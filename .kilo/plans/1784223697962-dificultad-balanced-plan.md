# Plan: Aumento Significativo y Equilibrado de Dificultad — Space Invaders Neo v3.0.0D

## 1. Resumen Ejecutivo

El juego actual usa un solo parámetro de dificultad (`difficulty_multiplier`, 1.0→3.0, +0.02/s) que escala HP y velocidad enemiga. Es insuficiente para un reto real sin volverse frustrante. Se propone un sistema de **4 presets de dificultad** que modifica múltiples parámetros de forma coherente, además de ajustes de diseño y mecánicas que incrementan la presión sin eliminar la sensación de juego limpio.

---

## 2. Diagnóstico Actual

| Aspecto | Estado Actual | Problema |
|---|---|---|
| Dificultad global | 1 solo multiplicador (max 3.0) | Demasiado plano; solo escala HP/velocidad |
| Ajustes JSON | `"dificultad": "normal"` almacenado pero no usado | Inexistente en menú de ajustes |
| Enemigos | Spawneo por niveles y oleadas | Patrones predecibles, poca coordinación |
| Jefes | 4 fases fijas | Patrones repetitivos entre niveles |
| Eventos | Refuerzo, Alarma, Clima, Último empeño | Trigger sencillos, impacto limitado |
| Powerups | 25% drop chance | Jugador puede acumular ventajas |
| Clima | Niebla/meteoritos/asteroides visual | Sin impacto mecánico real |
| Tienda entre niveles | Compra de consumibles | Puede saturar la dificultad con preparación |

---

## 3. Ajustes de Diseño (Visceral / Feedback)

### 3.1 Paleta de Peligro por Dificultad
- **Normal**: paleta actual.
- **Difícil/Experto**: añadir overlay de viñeta roja más intenso cuando `vidas <= 2`; aumenta inmersión de peligro sin penalizar mecánicamente.
- Archivo: `core/renderer.py`, `game_state.py`.

### 3.2 Indicadores de Amenaza Visual
- Enemigos con `hp > umbral` muestran barra de vida pequeña debajo (solo en Difícil+).
- Balas enemigas con velocidad > `BALA_ENE_V * 1.5` dejan estela roja más brillante.
- Archivo: `alien.py`, `balas.py`.

### 3.3 Audio Reactivo
- La intensidad musical ya sube a 1.25 cuando `vidas <= 1`. Extender:
  - `vidas <= 2`: 1.15
  - `jefe activo`: 1.4 (ya existe)
- Archivo: `core/game.py:468-473`.

---

## 4. Mecánicas de Juego (Gameplay)

### 4.1 IA Enemiga Mejorada ( alien.py )

| Mecánica | Normal | Difícil | Experto |
|---|---|---|---|
| Zigzag | Cambia dirección cada 2s | Cambia cada 1.2s | Cambia cada 0.8s + predicción de posición jugador |
| Kamikaze | Velocidad fija | +15% velocidad | Busca punto de impacto al lado del jugador |
| Fantasma | Visible 3s, invisible 2s | Visible 2s, invisible 3s | Invisible hasta 5s, se vuelve visible solo al disparar |
| Sniper | Dispara cada 3s | Dispara cada 2s | Dispara cada 1.5s + mira láser de 0.5s antes de disparar |
| Torreta | Ráfaga de 5 | Ráfaga de 7 | Ráfaga de 9 con spread de ±2 balas |
| Bomber | Lanza bomba cada 4s | Cada 3s | Lanza 2 bombas en ángulo |
| Comandante | +10% vel a aliados | +20% vel + disparo de alerta cada 8s | +30% vel + buff de daño (1→2) a aliados |
| Protector | Escudo en 1 aliado | Escudo en 2 aliados | Escudo en área (3x3) alrededor de sí mismo |
| Destroyer | Ráfaga cada 3s | Ráfaga cada 2s | Ráfaga cada 1.5s + knockback al jugador |
| Assassin | Teletransportación cada 4s | Cada 3s | Aparece detrás del jugador si está a >400px |
| Swarm | 1 HP, movimiento errático | 1 HP, movimiento errático + dispersión | 1 HP, movimiento enjambre con separación para cubrir más área |
| Laser | Rayo continuo de 1.5s | Rayo de 2s | Rayo de 2.5s + pequeño daño de área al expirar |

Implementación: ampliar `alien.py:1120+` (función `actualizar_enemigos`) con ramas por dificultad usando `state.dificultad_actual`.

### 4.2 Coordinación Enemiga (Barrage Mejorado)
- Actualmente `barrage_timer` existe pero no se usa visiblemente. Implementar:
  - **Normal**: sin cambios.
  - **Difícil**: 20% de enemigos no torreta/sniper entran en `modo_barrage` (disparan en oleadas sincronizadas cada 4s).
  - **Experto**: 40% en modo barrage + kamikazes spawn en pair para distraer mientras disparan.
- Archivo: `alien.py`, `game_state.py`.

### 4.3 Patrones de Bala Enemiga (Bullet Hell Ligero)
- Agregar patrones de spread en fases avanzadas de jefes y eventos:
  - **Normal**: patrones actuales.
  - **Difícil**: jefes disparan spread de 3 balas en fases 2 y 4.
  - **Experto**: spread de 5 + balas con homing leve (velocidad reducida, pero se desvían 20% hacia jugador).
- Archivo: `alien.py` (fases de jefe), `balas.py`.

### 4.4 Clima con Impacto Mecánico
- Actualmente el clima es decorativo. Convertirlo en hazard activo:
  - **Meteoritos**: spawn proyectiles que caen desde arriba (no solo visual).
  - **Asteroides**: spawn objetos físicos que rebotan y bloquean disparos.
  - **Niebla**: reduce `NAVE_A` visualmente 20% (hitbox igual, pero feedback de “ceguera”).
- Archivo: `systems/climate_system.py`, `core/game.py`.

### 4.5 Powerup Scarcity y Riesgo
- **Normal**: 25% drop chance.
- **Difícil**: 18% drop chance, pero powerups de escudo son más comunes (compensación).
- **Experto**: 12% drop chance, powerups maliciosos posibles (5% de spawn como “trampa”: daño al jugador o ralentiza).
- Archivo: `balas.py:250-251, 268-269, 305-306`.

### 4.6 Tienda Limitada por Dificultad
- En **Difícil**: precios x1.5.
- En **Experto**: precios x2.0, solo se permiten 2 compras por nivel.
- Archivo: `tienda.py`.

### 4.7 Eventos Dinámicos Más Agresivos
- Aumentar probabilidad de activación:
  - Normal: 30% (actual).
  - Difícil: 50%.
  - Experto: 70%.
- Nuevo trigger: `"timer_15s"` para eventos adicionales en niveles largos.
- Archivo: `alien.py:1031-1052`.

### 4.8 Sistema de Marcado (Marked Player)
- Implementar `jugador_marcado` (ya existe en state pero no se usa):
  - Cuando marcado, enemigos ignoran formación y convergen al jugador.
  - Duración: 3s (Normal), 5s (Difícil), 7s (Experto).
  - Cooldown: 20s.
- Archivo: `alien.py`, `core/game.py`.

---

## 5. Configuraciones de Dificultad (Sistema de Presets)

### 5.1 Nuevos Presets

```python
DIFFICULTY_PRESETS = {
    "facil": {
        "label": "FÁCIL",
        "difficulty_increase_rate": 0.008,
        "max_difficulty_multiplier": 1.8,
        "vidas_iniciales_bonus": 1,
        "escudo_duracion_mult": 1.5,
        "powerup_drop_chance": 0.35,
        "enemy_hp_mult": 0.75,
        "enemy_speed_mult": 0.85,
        "barrage_chance": 0.0,
        "shop_price_mult": 0.75,
        "shop_max_buys": 99,
        "event_chance": 0.2,
        "marked_duration": 2000,
    },
    "normal": {
        "label": "NORMAL",
        "difficulty_increase_rate": 0.02,
        "max_difficulty_multiplier": 3.0,
        "vidas_iniciales_bonus": 0,
        "escudo_duracion_mult": 1.0,
        "powerup_drop_chance": 0.25,
        "enemy_hp_mult": 1.0,
        "enemy_speed_mult": 1.0,
        "barrage_chance": 0.0,
        "shop_price_mult": 1.0,
        "shop_max_buys": 99,
        "event_chance": 0.3,
        "marked_duration": 3000,
    },
    "dificil": {
        "label": "DIFÍCIL",
        "difficulty_increase_rate": 0.035,
        "max_difficulty_multiplier": 4.5,
        "vidas_iniciales_bonus": -1,
        "escudo_duracion_mult": 0.75,
        "powerup_drop_chance": 0.18,
        "enemy_hp_mult": 1.3,
        "enemy_speed_mult": 1.15,
        "barrage_chance": 0.2,
        "shop_price_mult": 1.5,
        "shop_max_buys": 3,
        "event_chance": 0.5,
        "marked_duration": 5000,
    },
    "experto": {
        "label": "EXPERTO",
        "difficulty_increase_rate": 0.05,
        "max_difficulty_multiplier": 6.0,
        "vidas_iniciales_bonus": -2,
        "escudo_duracion_mult": 0.5,
        "powerup_drop_chance": 0.12,
        "enemy_hp_mult": 1.6,
        "enemy_speed_mult": 1.3,
        "barrage_chance": 0.4,
        "shop_price_mult": 2.0,
        "shop_max_buys": 2,
        "event_chance": 0.7,
        "marked_duration": 7000,
    },
}
```

### 5.2 Aplicación de Presets
- **Archivos a modificar**: `constantes.py`, `game_state.py`, `core/game.py`, `ajustes.json`, `menu.py`.
- `state.dificultad_actual` almacena el preset activo.
- `utilidades.apply_settings()` lee `ajustes.json["dificultad"]` y aplica el preset correspondiente al iniciar.
- El menú de AJUSTES debe mostrar y permitir cambiar la dificultad (ciclando entre los 4 valores).

### 5.3 Curva de Dificultad por Nivel
- Añadir `state.nivel_dificultad_override` para modos especiales (Challenge, Time Attack, Boss Rush) que ignore el preset y use su propia lógica.
- En niveles normales, la dificultad efectiva = `preset_base * (1 + nivel * 0.02)`, limitada por `max_difficulty_multiplier`.

---

## 6. Archivos Afectados

| Archivo | Cambios |
|---|---|
| `constantes.py` | Añadir `DIFFICULTY_PRESETS`, parámetros de IA por dificultad. |
| `game_state.py` | Añadir `dificultad_actual`, `jugador_marcado`, `jugador_marcado_fin`, `barrage_timer` (ya existe). |
| `core/game.py` | Leer preset en `iniciar_nivel` y `reset_juego`. Aplicar `vidas_iniciales_bonus`. Pasar dificultad a sistemas. |
| `alien.py` | Ramas de comportamiento por dificultad en `actualizar_enemigos`, `inicializar_enemigos`, `actualizar_jefe`. Implementar marcado y barrage. |
| `balas.py` | Ajustar drop chance de powerups por dificultad. Spread de balas en jefes. |
| `systems/climate_system.py` | Convertir meteoritos/asteroides en hazards activos. |
| `tienda.py` | Aplicar `shop_price_mult` y `shop_max_buys`. |
| `menu.py` (SettingsMenu) | Añadir selector de dificultad. |
| `ajustes.json` | Usar campo `"dificultad"` existente. |
| `utilidades.py` | `apply_settings` lee dificultad. `reset_juego` aplica preset. |
| `habilidades.py` | Ajustar `escudo_duracion` y `ultimate_duracion` por multiplicador de dificultad. |
| `mejoras.py` | Ajustar valores base si `dificultad_actual` es "facil" o "experto". |

---

## 7. Consideraciones de Balance (No Frustración)

1. **Safe zones garantizadas**: El jugador siempre debe tener al menos 1 segundo de reacción ante patrones nuevos.
2. **Teachable moments**: Cada comportamiento nuevo debe aparecer primero en niveles bajos (ej: sniper con mira láser se introduce en nivel 10, no en nivel 50).
3. **Compensaciones justas**:
   - Si drops bajan en Difícil/Experto, la tienda es más barata en Fácil y más cara en Experto, pero siempre disponible.
   - Escudos duran menos en alta dificultad, pero el jugador puede prepararse con la tienda.
4. **Límites duros**:
   - `max_difficulty_multiplier` nunca supera 6.0 (Experto).
   - Velocidad enemiga nunca supera 1.5x la base (evita proyectiles imposibles).
   - Balas enemigas nunca superan 8 píxeles por frame de velocidad.
5. **Feedback claro**:
   - Notificaciones al activarse eventos nuevos: “¡ALERTA! Enemigos en modo barrage.”
   - HUD muestra indicador de dificultad activa en esquina superior derecha.

---

## 8. Plan de Validación

1. **Pruebas unitarias existentes**: Ejecutar `pytest tests/` después de cambios para confirmar que no se rompe nada.
2. **Prueba de humo** (`tests/test_gameplay_smoke.py`): Ejecutar 100 frames en cada dificultad y confirmar que no hay crashes.
3. **Prueba de balance manual**:
   - Jugar 5 niveles en cada preset (Fácil, Normal, Difícil, Experto).
   - Medir tiempo promedio de muerte y número de vidas restantes.
   - Ajustar parámetros si:
     - Fácil: muerte en < 30s o vidas > 5 al terminar nivel 5.
     - Experto: muerte en > 120s o vidas > 2 al terminar nivel 5.
4. **Prueba de regresión de jefes**: Confirmar que jefes en nivel 10 sigu siendo derrotables en Experto sin exploits.

---

## 9. Orden de Implementación Recomendado

1. **Sprint 1 — Infraestructura de dificultad** (constantes.py, game_state.py, ajustes.json, utilidades.py, menu.py).
2. **Sprint 2 — Aplicar multiplicadores base** (core/game.py, alien.py: HP/velocidad en spawn).
3. **Sprint 3 — IA mejorada** (alien.py: comportamientos por dificultad, marcado, barrage).
4. **Sprint 4 — Patrones de bala y clima** (balas.py, systems/climate_system.py).
5. **Sprint 5 — Powerups, tienda y eventos** (balas.py, tienda.py, alien.py eventos).
6. **Sprint 6 — Pulido y validación** (HUD, feedback, tests, ajustes finos).

---

## 10. Riesgos y Mitigaciones

| Riesgo | Mitigación |
|---|---|
| IA nueva rompe rendimiento en hardware modesto | Usar `c.RENDER_SCALE` y limitar cálculos de pathfinding a 1 enemigo a la vez (priorizar más cercano). |
| Dificultad Experto es imposible | Limitar `max_difficulty_multiplier` a 6.0 y agregar “suavizado” cuando jugador muere 2 veces seguidas (baja temporalmente multiplicador 0.5). |
| Cambios rompen partidas guardadas | `ajustes.json` y `progreso.json` no dependen de estos campos nuevos; migración no requerida. |
| Código de alien.py se vuelve inmantenible | Centralizar ramas de dificultad en helper `_get_diff_modifier(key)` que devuelve el valor según preset. |
