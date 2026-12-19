# Bugfix sweep — limpieza de código muerto y errores pendientes

## Issues confirmados

### 1. Código muerto del fix P0 — `_vinieta_alpha_prev` y `superficie_vinieta_roja`
**Archivos:** `core/renderer.py`, `core/game.py`

- `renderer.py:17` declara `self.superficie_vinieta_roja = None` en `__init__`, pero esa superficie ya no se usa después del fix P0 (se reemplazó por `_vinieta_roja_var`).
- `renderer.py:18` y `renderer.py:35` setean `self._vinieta_alpha_prev = -1`, pero esa variable ya no se lee en `dibujar_vinieta_roja`.
- `game.py:50` escribe `state._vinieta_alpha_prev = -1`, un atributo dinámico que no existe en `game_state.py` y que nunca se lee. Es basura en el estado global.

### 2. Sistema de transiciones roto — `fade_target` nunca se escribe, `fade_direction` nunca se lee
**Archivos:** `game_state.py`, `core/game.py`, `utilidades.py`

- `game_state.py:206` declara `self.fade_direction = 0` pero nunca se lee en ningún lado. Código muerto.
- `game.py:877` lee `fade_target = getattr(state, 'fade_target', 0)` pero **nunca se escribe** `state.fade_target` en todo el codebase. Siempre es 0.
- Como `fade_alpha` empieza en 0 y `fade_target` siempre es 0, la condición `fade_alpha != fade_target` nunca se cumple. Las transiciones de pantalla están completamente rotas.
- `utilidades.py:405` `dibujar_transicion` usa `fade_alpha` y `fade_color`, pero sin `fade_target` funcional el fade nunca se activa.

### 3. Duplicación de código en `alien.py` (líneas 255-358)
**Archivo:** `alien.py`

- Carga de sprites de motor duplicada (255-271 y 309-324)
- Carga de sprites de escudo duplicada (273-288 y 326-340)
- Carga de sprites de armas duplicada (290-307 y 342-358)

No es un bug runtime, pero es un riesgo de mantenimiento: si se modifica una rama y se olvida la otra, los sprites no se cargan consistentemente.

### 4. Singleton a nivel de módulo en `alien.py`
**Archivo:** `alien.py:13`

- `_notificaciones = obtener_notificaciones()` se ejecuta al importar el módulo.
- Si el sistema de notificaciones necesita resetearse (ej: reinicio de nivel), esta referencia global mantiene el estado viejo.

## Plan de fixes

### Fix 1 — Eliminar código muerto de viñeta roja
**`core/renderer.py`:**
- Eliminar línea 17: `self.superficie_vinieta_roja = None`
- Eliminar línea 18: `self._vinieta_alpha_prev = -1`
- Eliminar línea 35: `self._vinieta_alpha_prev = -1`

**`core/game.py`:**
- Eliminar línea 50: `state._vinieta_alpha_prev = -1`

### Fix 2 — Reparar sistema de transiciones de pantalla
**`game_state.py`:**
- Eliminar línea 206: `self.fade_direction = 0` (nunca se usa)
- En `__init__`, después de `self.fade_alpha = 0`, agregar: `self.fade_target = 0`

**`core/game.py`:**
- En `_manejar_cambio_estado` (alrededor de línea 375), al cambiar de estado, setear `state.fade_alpha = 255` y `state.fade_target = 0` para activar el fade in.

**`utilidades.py`:**
- Verificar que `dibujar_transicion` funcione correctamente con el flujo nuevo (ya lee `fade_alpha` y `fade_color` correctamente).

### Fix 3 — Eliminar duplicación en `alien.py`
**`alien.py`:**
- Eliminar bloques duplicados de carga de sprites (líneas 309-358), dejando solo la versión de líneas 255-307.

### Fix 4 — Eliminar singleton a nivel de módulo
**`alien.py`:**
- Eliminar línea 13: `_notificaciones = obtener_notificaciones()`
- Reemplazar `_notif(...)` por `obtener_notificaciones().agregar(...)` inline, o usar la instancia global existente en `game_state` si ya hay una.

## Validación post-fix
```bash
python3 -m py_compile core/renderer.py core/game.py alien.py game_state.py utilidades.py
# esperado: 0 errores

grep -n "_vinieta_alpha_prev|superficie_vinieta_roja\b" core/renderer.py core/game.py
# esperado: 0 hits

grep -n "fade_direction" game_state.py core/game.py utilidades.py
# esperado: 0 hits

grep -n "fade_target" core/game.py game_state.py
# esperado: solo la definición en game_state.py y la lectura en game.py
```
