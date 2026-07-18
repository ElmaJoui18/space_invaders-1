# Plan: Mejora de Eventos de Enemigos y Clima

## Objetivo
Convertir eventos decorativos en mecánicas con impacto real en el gameplay, manteniendo la arquitectura modular existente.

## Fase 1: Clima con gameplay real (prioridad alta)
**Archivos afectados:** `systems/climate_system.py`, `core/game.py`, `game_state.py`

### Cambios
1. **Meteoritos (`meteoritos`)**
   - Dejar de ser solo círculos naranjas decorativos.
   - Spawnear proyectiles que caen desde arriba con física simple (velocidad y, sin x).
   - Colisionar contra el jugador (daño + screen shake) y contra enemigos (daño a enemigos).
   - Radio visual 4-6px, velocidad 3-6 px/frame, daño 1 al jugador, daño instantáneo a enemigos.
   - Mantener duración 15-30s y 30% probabilidad desde nivel 5.

2. **Asteroides (`asteroides`)**
   - Círculos grises más grandes (radio 8-14px) que caen más lento.
   - Al impactar contra el suelo o escudos, se destruyen generando fragmentos pequeños.
   - Bloquean proyectiles del jugador y enemigos mientras están en pantalla.
   - No matan al jugador de un golpe, pero knockback + daño 1.

3. **Niebla (`niebla`)**
   - Ya tiene overlay semitransparente. Agregar reducción de rango de disparo enemigo (los enemigos disparan con menor precisión o menor frecuencia dentro de la niebla).
   - El jugador ve igual (no hay penalización de visibilidad para mantener legibilidad).

4. **Transiciones**
   - Al activarse o expirar, fade in/out durante ~1s en lugar de encendido/apagado instantáneo.
   - Guardar `clima_alpha_actual` en `game_state.py` para interpolación.

5. **Actualización en game loop**
   - Ya se corrigió la llamada a `ClimateSystem.actualizar(ta)` en `core/game.py`.
   - Agregar `ClimateSystem.actualizar_impactos()` o integrar colisiones en `actualizar()`.

### Riesgos
- Rendimiento: meteoritos/asteroides se limitan a máx 5-8 proyectiles activos simultáneos.
- Legibilidad: niebla no debe oscurecer HUD ni proyectiles críticos.

---

## Fase 2: Eventos de enemigos expandidos (prioridad media)
**Archivos afectados:** `alien.py`, `constantes.py`, `game_state.py`, `core/game.py`

### Cambios
1. **Variantes por nivel**
   - Niveles 4-6: refuerzos básicos, alarma, clima, último empeño.
   - Niveles 7-9: agregar eventos `oleada_rapida` (spawn rápido 3 oleadas chicas en 5s) y `escudo_emergencia` (enemigos aparecen con escudo temporal 8s).
   - Niveles 10+: eventos `doble_jefe` (si hay jefe, spawnea un mini-jefe acompañante) y `retirada_táctica` (enemigos bajan velocidad pero disparan más).

2. **Eventos reactivos al jugador**
   - Agregar trigger `jugador_poco_vida` (vidas <= 2): spawn de kamikazes o refuerzos.
   - Trigger `jugador_alto_score` (puntos > X * nivel): evento `bonus_oculto` (spawn de enemigo que da muchos puntos pero es difícil).
   - Se evalúan en `actualizar_eventos_nivel` además de los triggers actuales.

3. **Encadenamiento**
   - Si `EVENTO_REFUERZO` se activa y hay enemigos vivos, 20% probabilidad de encadenar `EVENTO_ALARMA` automáticamente.
   - Implementar con `state.eventos_nivel` aceptando eventos generados dinámicamente.

4. **Stack de eventos activos**
   - Permitir que 2-3 eventos estén activos simultáneamente (hoy se limita a 1-2 generados, pero todos se activan una sola vez).
   - Cambiar `activado` a `terminado` para saber cuándo un evento completó su efecto (ej: refuerzos murieron, timer de alarma terminó).

### Riesgos
- Complejidad: eventos encadenados pueden crear cascadas infinitas. Limitar a max 3 eventos activos simultáneos.
- Balance: eventos reactivos pueden castigar o recompensar demasiado. Usar multiplicadores escalados por nivel.

---

## Fase 3: Integración clima + enemigos (prioridad baja)
**Archivos afectados:** `alien.py`, `systems/climate_system.py`

### Cambios
1. Evento `EVENTO_CLIMA` avanzado: elegir clima basado en composición de enemigos (si hay muchos snipers → niebla; si hay muchos kamikazes → meteoritos para obligar movimiento).
2. Enemigos con resistencia/ventaja según clima (ej: kamikazes se mueven más rápido con niebla; tanques reciben menos daño de meteoritos).
3. Logros/logros.json: agregar logros por sobrevivir a climas extremos o eventos combinados.

---

## Orden de implementación
1. Fase 1 (clima gameplay) — 1 archivo principal + ajustes menores.
2. Fase 2 (eventos enemigos) — modificar `alien.py` y `game_state.py`.
3. Fase 3 (integración) — si Fase 1 y 2 funcionan bien.

## Validación
- Jugar niveles 5-10 en modo NORMAL y verificar:
  - Clima se activa, dura, expira y tiene impacto visible.
  - Meteoritos/asteroides dañan al jugador y pueden matar enemigos.
  - Eventos de enemigos se activan en los triggers correctos.
  - No hay crashes ni memory leaks con eventos repetidos.
- Correr tests existentes (`tests/`) para confirmar que no se rompe nada.

## Fuera de scope (por ahora)
- Nuevos sprites visuales para meteoritos/asteroides (se mantienen círculos por simplicidad).
- Sistema de logros/achievements.
- Rediseño completo de dificultad.
