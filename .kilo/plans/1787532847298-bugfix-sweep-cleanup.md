# Bugfix sweep — limpieza de código muerto y errores pendientes

## Estado actual
Los fixes de sprites (Kla'ed→Kla_ed) y performance (P0-P3) ya están aplicados. Ahora queda limpiar el código muerto que dejó el fix P0 y verificar que no haya errores pendientes antes de agregar contenido nuevo.

## Issues confirmados

### 1. Código muerto del fix P0 — `_vinieta_alpha_prev` y `superficie_vinieta_roja`
**Archivos:** `core/renderer.py`, `core/game.py`

- `renderer.py:17` declara `self.superficie_vinieta_roja = None` en `__init__`, pero esa superficie ya no se usa después del fix P0 (se reemplazó por `_vinieta_roja_var`).
- `renderer.py:18` y `renderer.py:35` setean `self._vinieta_alpha_prev = -1`, pero esa variable ya no se lee en `dibujar_vinieta_roja`.
- `game.py:50` escribe `state._vinieta_alpha_prev = -1`, un atributo dinámico que no existe en `game_state.py` y que nunca se lee. Es basura en el estado global.

### 2. `state.prev_estado` declarado pero nunca usado
**Archivo:** `core/game.py:95`

`self.prev_estado = None` se asigna en `__init__` pero no hay lecturas de `prev_estado` en todo el código. Muerte seca.

## Plan de fixes

### Fix 1 — Eliminar código muerto de viñeta roja
**`core/renderer.py`:**
- Eliminar línea 17: `self.superficie_vinieta_roja = None`
- Eliminar línea 18: `self._vinieta_alpha_prev = -1`
- Eliminar línea 35: `self._vinieta_alpha_prev = -1`

**`core/game.py`:**
- Eliminar línea 50: `state._vinieta_alpha_prev = -1`

### Fix 2 — Eliminar `prev_estado`
**`core/game.py`:**
- Eliminar línea 95: `self.prev_estado = None`

### Fix 3 — Verificar no-regresión
- `python3 -m py_compile core/renderer.py core/game.py` → 0 errores
- `grep -n "_vinieta_alpha_prev|superficie_vinieta_roja\b|prev_estado" core/renderer.py core/game.py` → 0 hits
- `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 -m pytest -q` → pasar (si pygame disponible)

## Validación adicional (sin ejecutar)
- Confirmar que `dibujar_vinieta_roja` solo usa `self._vinieta_roja_var[idx]` (ya verificado)
- Confirmar que no hay más referencias a `_vinieta_alpha_prev` en código fuente (solo en `.kilo/plans/*.md`, out of scope)
- Confirmar que `prev_estado` no se usa en ningún otro archivo
