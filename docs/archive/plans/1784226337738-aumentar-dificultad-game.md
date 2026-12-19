# Aumento de dificultad sin añadir enemigos

## Contexto actual
- El juego está basado en Space Invaders con múltiples modos y un sistema de escalado de dificultad mediante `state.difficulty_multiplier`, `state.nivel`, y parámetros de enemigos.
- La dificultad actual se controla por velocidad de disparo, salud de enemigos, frecuencia de aparición, y multiplicador de dificultad.

## Palancas de dificultad existentes
1. **Velocidad y salud de enemigos** (archivos `alien.py`, `asteroide.py`).
2. **Frecuencia de aparición** (`alien.inicializar_enemigos`, `Asteroide.crear_desde_borde`).
3. **Recursos del jugador** (vidas, power‑ups, cooldowns de armas, recarga de ultimate).
4. **Escalado de dificultad** (`state.difficulty_multiplier`, `c.difficulty_increase_rate`, `state.max_difficulty_multiplier`).
5. **Modos especiales** (BOSS_RUSH, TIME_ATTACK, CHALLENGE) con parámetros propios.

## Cambios propuestos
1. **Incrementar velocidad de movimiento de enemigos** un 40 % (modificar constantes de velocidad en `alien.py` y `asteroide.py`).
2. **Incrementar salud de enemigos** un 50 % (ajustar valores de `hp` en `alien.py`).
3. **Reducir frecuencia de aparición de power‑ups** a la mitad (disminuir `c.max_ranuras` o tasa de generación en `state.powerups`).
4. **Aumentar cooldowns de armas especiales** (zapper, rockets, ultimate) en un 100 % (modificar `c.ARMA_ESPECIAL_USO_MS` y temporizadores en `Game._actualizar_logica_juego`).
5. **Aumentar la tasa de crecimiento del multiplicador de dificultad** (incrementar `c.difficulty_increase_rate` de 0.05 a 0.1 dt) y elevar el techo a 3.0 (`state.max_difficulty_multiplier = 3.0`).
6. **Reducir puntos necesarios para vida extra** (disminuir `state.puntos_proxima_vida` en 30 %).
7. **Ajustar patrones de disparo del jefe** para que los proyectiles sean más densos y la frecuencia de disparo aumente (modificar `alien.iniciar_jefe` y `alien.actualizar_jefe`).
8. **Modo Esquiva**: incrementar objetivo de asteroides a 12 y velocidad mínima a 80 u, además de acelerar la cuenta regresiva del temporizador.

## Riesgos y consideraciones
- Cambios muy agresivos pueden tornar el juego injugable; se recomienda probar progresivamente.
- Ajustes de cooldown y salud deben mantener equilibrio entre riesgo y recompensa.
- Los modos especiales deben seguir ofreciendo desafíos diferenciados sin romper la lógica de victoria/derrota.

## Validación
1. Ejecutar el juego y jugar varias rondas para observar:
   - Mayor velocidad y salud de enemigos.
   - Menor disponibilidad de power‑ups.
   - Cooldowns más largos.
   - Incremento más rápido del multiplicador de dificultad.
2. Registrar métricas de supervivencia y puntuación comparando con la versión base.
3. Ajustar valores iterativamente hasta alcanzar el nivel de dificultad deseado sin causar caídas de FPS o errores críticos.

## Preguntas abiertas
- ¿Qué factor de aumento de dificultad considera “enormemente” (2×, 3×, etc.)?
- ¿Qué modos de juego deben verse más afectados (modo normal, esquiva, boss rush)?
- ¿Debe ajustarse también la salud del jugador o solo la de los enemigos?