# Plan: Overhaul de dificultad (sin enemigos nuevos)

## Objetivo
Aumentar enormemente la dificultad del juego base aplicando nerfs al jugador y buffs mecánicos a enemigos, **sin agregar tipos de enemigos nuevos**. Validar que las mecánicas actuales funcionan bien en niveles altos.

## Decisiones de diseño resueltas

| Decisión | Elección | Motivo |
|---|---|---|
| ¿Selector de dificultad o endurecer base? | Endurecer base + agregar selector Normal/Hard/Extreme en menú | No rompe progreso existente; Hard es el nuevo "Normal" del plan |
| ¿Aplicar a todos los modos? | Sí, pero con escala menor en Esquiva/Boss Rush | Esquiva ya es difícil por diseño propio |
| ¿Eliminar mecánicas del jugador? | No, solo nerf valores | El usuario pidió "sin agregar enemigos, solo mecánicas" |
| ¿Enemigos nuevos? | No | Restricción explícita del usuario |

---

## 1. Nerfs al jugador

### 1.1 Reducir vida base y regeneración
- **`mejoras.py:46-54`**: Reducir `vidas_iniciales` base de 3 a **2**.
- **`mejoras.py:85-93`**: `vidas_iniciales` nivel 0 retorna **2** en vez de 1.
- **`game_state.py:90`**: Reducir `self.vidas` inicial de 3 a 2.
- **`game_state.py:517-521`** y **`508-512`**: Aumentar `puntos_proxima_vida` de 8000 a **15000**.
- **`tienda.py:9-16`**: Aumentar precio de "Escudo Extra" y ajustar bonos.

### 1.2 Reducir invencibilidad post-golpe
- **`balas.py:346`**: Reducir `state.tiempo_invencible_fin` de `ta + 3000` a **`ta + 1200`**.
- **`jugador.py:295-302`**: Mantener lógica de `puede_esquivar()` intacta (no tocar).

### 1.3 Reducir duración de powerups/escudos
- **`constantes.py:195-198`**:
  - `escudo_duracion`: 5000 → **3000**
  - `triple_shot_duracion`: 8000 → **5000**
  - `speed_boost_duracion`: 6000 → **4000**
  - `speed_boost_multiplier`: 1.5 → **1.25**
- **`systems/powerup_system.py:56-59`**: Reducir homing de 5000ms a **3000ms**.
- **`habilidades.py:44-49`**: Reducir `ultimate_duracion`:
  - barrido_cosmico: 2000 → **1200**
  - escudo_absoluto: 5000 → **3000**
  - tormenta_misiles: 3000 → **2000**
- **`habilidades.py:46`**: Aumentar `ultimate_cooldown_max` de 30000 a **45000**.

### 1.4 Reducir efectividad de cañones laterales
- **`constantes.py:154-155`**: Aumentar `CANON_INTERVALO` de 7000 a **9000**.
- **`constantes.py:155`**: Aumentar `CANON_INTERVALO_RAPIDO` de 4000 a **5500**.
- **`jugador.py:325-336`**: Reducir velocidad de mini-misil `MINI_MISIL_V` de 7 a **6**.

### 1.5 Ajustar dash
- **`jugador.py:171-173`**: Aumentar `DASH_ENFRIAMIENTO` de 3000 a **4000**.
- **`jugador.py:172`**: Reducir `DASH_DURACION_MS` de 200 a **150**.

---

## 2. Buffs a enemigos (mecánicas, sin tipos nuevos)

### 2.1 Arreglar y amplificar escala de dificultad
- **`constantes.py:201`**: Aumentar `difficulty_increase_rate` de 0.02 a **0.06**.
- **`game_state.py:173`**: Aumentar `max_difficulty_multiplier` de 3.0 a **6.0**.

### 2.2 Corregir fórmula de disparo enemigo (crítico)
- **`alien.py:1215`**: Reemplazar fórmula actual por:
  ```python
  shot_chance = max(
      4,
      int(max(30, 120 - state.nivel * 6) / max(0.5, getattr(c, "difficulty_multiplier", 1.0) * 0.7)),
  )
  ```
  Motivo: fórmula actual dispara MENOS a niveles altos porque el divisor crece más rápido que el numerador.

### 2.3 Aumentar densidad y capacidad de proyectiles
- **`alien.py:1393`**: Aumentar límite `len(state.balas_enemigas) < 45` a **< 100**.
- **`constantes.py:145`**: Aumentar `BALA_ENE_V` de 5.5 a **7.5**.
- **`constantes.py:146`**: Aumentar `BALA_ENE_W` de 14 a **16**.
- **`constantes.py:147`**: Aumentar `BALA_ENE_H` de 24 a **28**.

### 2.4 Aumentar frecuencia de eventos y presión
- **`alien.py:1039`**: Cambiar `random.randint(1, 2)` a **`random.randint(2, 3)`** eventos por nivel (mínimo nivel 4).
- **`alien.py:1040-1044`**: Agregar trigger `"25%_muertos"` además de `"50%_muertos"` para eventos de refuerzo.
- **`alien.py:1024`**: Reducir `DURACION_TRANSICION_OLA` de 2500 a **800** en niveles >= 15; a **1500** en niveles < 15.

### 2.5 Buffs de comportamiento enemigo
- **`alien.py:1266`**: Reducir cooldown de bomba de 2000ms a **1400ms**.
- **`alien.py:1280`**: Reducir cooldown de sniper de 3600ms a **2400ms**.
- **`alien.py:1331`**: Reducir intervalo de burst de destroyer de 1800-2800 a **1200-2000**.
- **`alien.py:1250`**: Reducir recarga de torreta de 3500ms a **2200ms**.
- **`alien.py:1299`**: Reducir cooldown de shielder de 2600ms a **1800ms**.
- **`alien.py:1372`**: Aumentar velocidad de bala de francotirador apoyo de 7.5 a **8.5**.
- **`alien.py:1230`**: Aumentar velocidad de retorno kamikaze de 3.0 a **4.5**.

### 2.6 Hacer que el clima afecte la jugabilidad (modo normal)
- **`systems/climate_system.py:23-32`**:
  - `niebla`: Añadir overlay que reduce alcance visual del jugador (no solo dibujar partículas).
  - `meteoritos`: Hacer que impacten con la nave (1 de daño, invencibilidad breve).
  - `asteroides`: Permitir aparición en modo normal, no solo esquiva.

### 2.7 Aumentar frecuencia de kamikaze y refuerzos
- **`alien.py:1197`**: Cambiar condición `max(10, 50 - state.nivel * 2)` a **`max(5, 40 - state.nivel * 3)`**.
- **`alien.py:1082-1088`**: En evento `EVENTO_ULTIMO_EMPEÑO`, añadir 1 kamikaze extra por lado.

---

## 3. Nuevas mecánicas (sin enemigos nuevos)

### 3.1 Sistema de calor de armas
- **Nuevo archivo o extender `habilidades.py`**: Añadir `arma_calor` (0-100).
  - Disparar continuo aumenta calor en +8/frame.
  - Si calor >= 100: arma se sobrecalienta, 2s sin poder disparar, se vacía a 0.
  - El calor baja a -3/frame cuando no disparas.
  - Se muestra en HUD como barra sutil.
- **Archivos afectados**: `habilidades.py`, `hud.py`, `core/game.py:_disparar()`.

### 3.2 "Focus fire" enemigo (balas dirigen mejor)
- **`alien.py`**: Añadir flag `state.jugador_marcado` para enemigos élite (sniper, comandante, destroyer).
  - Si marcado, balas enemigas tienen +20% velocidad y reducen dispersión.
  - Duración 3s, se limpia con cooldown de 8s.
- **`balas.py`**: Usar flag para modificar velocidad/trayectoria de `state.balas_enemigas`.

### 3.3 Powerup drop rate reducida
- **`balas.py:250`**, **`balas.py:305`**, **`balas.py:269`**: Cambiar `random.randint(1, 100) <= 25` a **`<= 12`**.
- **`balas.py:251`**: Limitar powerup drop a 1 por kill (evitar cascadas).

### 3.4 Reacción en cadena de explosiones
- **`balas.py:224-243`** (splash de misil): Añadir que matar un enemigo con splash tiene 30% de causar pequeña explosión secundaria que daña a enemigos adyacentes (radio 40px, daño 1).
- No requiere nuevo sprite; reusar partículas existentes.

### 3.5 Enemigos "huida y llamada" (comportamiento existente ampliado)
- **`alien.py`**: Cuando enemigos no-kamikaze/torreta quedan con < 25% HP, 20% de probabilidad por frame de cambiar a estado `"huyendo"`.
  - Se mueven hacia bordes laterales más rápido.
  - Al salir de pantalla, invocar 1-2 enemigos comunes como refuerzo en bordes.

---

## 4. Validación y QA

### 4.1 Smoke tests existentes
- Ejecutar `pytest tests/test_gameplay_smoke.py -v` antes y después.
- Ejecutar `pytest tests/test_balas.py -v`.

### 4.2 Pruebas manuales de dificultad
1. Nivel 1 normal: verificar que no sea instant-death pero sí exigente.
2. Nivel 10: verificar que enemigos disparen más que antes.
3. Nivel 30+: verificar que clima afecte jugabilidad.
4. Jefe nivel 10: verificar que siga siendo posible derrotarlo sin bugs.
5. Verificar que dash/fuego concentrado/ultimate sigan funcionando.
6. Probar que powerups caigan correctamente con nueva tasa.

### 4.3 Métricas de balance
- Tiempo promedio de clear de nivel 1-5 (objetivo: 30-50s más que baseline).
- Ratio muertes por nivel (objetivo: 1.5-3x más muertes en nivel 10 que baseline).
- Densidad de balas enemigas en pantalla (objetivo: pico de 60-80 en nivel alto).

---

## 5. Orden de implementación sugerido

1. **Parche 1**: Nerfs numéricos simples (HP, powerup duration, invencibilidad, `constantes.py`).
2. **Parche 2**: Buffs enemigos (fórmula de disparo, velocidades, cooldowns, balas cap).
3. **Parche 3**: Mecánicas nuevas (calor de armas, focus fire, clima activo, chain reaction).
4. **Parche 4**: Ajuste fino según métricas de QA.

---

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| Jefe imposible por nerfs acumulados | Aumentar HP de jefe en 20% y reducir daño de sus patrones proporcionalmente |
| Clima activo rompa rendimiento en hardware modesto | Limitar meteoritos/asteroides a 3 en pantalla; reusar pool de partículas |
| Overheat frustrante en armas lentas | Reducir calor generado por disparo de rockets/big_space_gun a +4/frame |
| Powerup rate muy bajo = sensación de starvation | Mantener drop mínimo de 1 powerup cada 5 kills garantizado |

---

## 7. Archivos modificados

- `constantes.py`
- `game_state.py`
- `jugador.py`
- `alien.py`
- `balas.py`
- `habilidades.py`
- `hud.py`
- `systems/climate_system.py`
- `systems/powerup_system.py`
- `tienda.py`

---

## 8. Pregunta abierta

¿Debemos agregar un selector de dificultad en el menú principal (Normal / Hard / Extreme) o aplicar los cambios directamente a la base y que los modos especiales herede la nueva dificultad?

**Recomendación**: Agregar selector en `menu.py` + `game_state.py` campo `dificultad` (1.0 = Normal, 1.5 = Hard, 2.5 = Extreme). Los multiplicadores de esta dificultad se combinan con `state.difficulty_multiplier`. Esto permite al jugador elegir sin romper progreso guardado.
