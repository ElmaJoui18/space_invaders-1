# Plan de mejoras — Estabilidad, Arquitectura y Tooling (Scope B)

## Objetivo
Dejar el juego en un estado **jugable, testeable y mantenible** sin añadir mecánicas nuevas de jugabilidad. Prioridad: corregir bugs que impiden jugar, desacoplar la clase `Game`, introducir configuración data-driven y establecer tooling de calidad (lint, typecheck, CI).

---

## 1. Corrección de bugs críticos (estabilidad)

### Bug C1 — `balas.actualizar_balas` no existe (bloqueante)
**Síntoma:** `AttributeError: module 'balas' has no attribute 'actualizar_balas'` en cada frame de juego (`core/game.py:624`). Confirmado por 188 ocurrencias en `error_log.txt`. El juego no puede ejecutar una partida completa.

**Archivo afectado:** `balas.py`

**Tareas:**
1. Implementar `def actualizar_balas(ta, nave_rect, habilidades, clima, dt)` en `balas.py` que:
   - Mueva las balas del jugador (`state.balas`) y detecte colisión con enemigos (daño por tipo, destrucción, números de daño flotantes, partículas).
   - Mueva las balas enemigas (`state.balas_enemigas`) y detecte colisión con la nave (respetando escudo/invencibilidad) y con escudos protectores.
   - Maneje tipos: `normal`, `triple_shot`, `concentrado`, `misil`, `rocket`, `mini_misil`, `bomba`, `laser`, `homing`.
   - Respete el límite global de balas enemigas para no saturar.
   - Use `clima.colisiona_proyectil(rect)` para balas vs meteoritos/asteroides.
2. No cambiar firmas de funciones existentes (`dibujar_balas`, `_glow`, caches de sprites).

**Validación:** `python tests/test_balas.py` verde; iniciar partida normal y disparar sin crash.

---

### Bug C2 — `main()` no acepta `max_frames` (no testeable headless)
**Síntoma:** `test_sanity.py` llama `g.run(max_frames=3)` pero `Game.run()` ya lo soporta; el problema es que `main.py` no expone `main(max_frames=None)` ni guarda `game_instance` de forma reutilizable.

**Archivo afectado:** `main.py`

**Tareas:**
1. Cambiar `def main():` → `def main(max_frames=None):`.
2. Pasar `max_frames` a `game_instance.run(max_frames)`.
3. Mantener `if __name__ == "__main__": main()`.
4. No envolver el `while True:` a nivel de módulo (el setup ya está en `Game.__init__`).

**Validación:** `python test_sanity.py` → "SANITY OK", salida 0.

---

### Bug C3 — Tests rotos contra API antigua
**Síntoma:** `test_sanity.py` y `tests/` referencian `main.prev_estado`, `main.menu_desarrollador`, `main.habilidades`, `main.main(max_frames=...)` que no existen en la API actual.

**Archivos afectados:** `test_sanity.py`, `tests/test_balas.py`, `tests/test_gameplay_smoke.py`, `tests/test_persistence.py`, `tests/conftest.py`

**Tareas:**
1. Reescribir `test_sanity.py` contra la API actual (`core.game.Game`, `u.reset_juego`, `state`).
2. Mantener `tests/conftest.py` (drivers dummy + reset de estado) — ya está bien.
3. Añadir tests de regresión para:
   - `balas.actualizar_balas` con todos los tipos de bala (normal, misil, rocket, laser, bomba).
   - Colisión bala-enemigo destruye enemigo.
   - Colisión bala enemiga-nave reduce vida (con escudo bloquea).
   - `u.reset_juego()` deja estado limpio.
4. Ejecutar `pytest` headless (`SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy`).

**Validación:** `pytest -q` → todos los tests pasan.

---

### Bug C4 — `error_log.txt` crece sin límite y catch-all enmascara bugs
**Síntoma:** `error_log.txt` tiene 74 KB y crece entre sesiones. El `except Exception` en `core/game.py:924` captura todo y vuelve a MENU, enmascando bugs.

**Archivo afectado:** `core/game.py` (`_manejar_error`)

**Tareas:**
1. Rotar el log: si supera 200 KB, conservar los últimos 100 KB (ya parcialmente implementado; verificar que funciona).
2. Añadir timestamp y tipo de excepción a cada entrada.
3. En desarrollo, considerar relanzar la excepción en vez de tragarla (opcional, detrás de un flag).

**Validación:** `error_log.txt` no supera 200 KB tras varias sesiones.

---

## 2. Arquitectura (desacoplamiento de `Game`)

### Arch A1 — Extraer `calcular_x_nave()` único
**Síntoma:** La fórmula de centrado de la nave está duplicada en ~12 sitios (`game.py`, `reset_juego`, `alien.py`, etc.) con variaciones.

**Archivo afectado:** `utilidades.py` (ya existe `calcular_x_nave_centro` en la línea 349)

**Tareas:**
1. Verificar que `calcular_x_nave_centro` sea la fuente única de verdad.
2. Reemplazar todas las fórmulas inline duplicadas por llamadas a `calcular_x_nave_centro()`.
3. Eliminar duplicados.

**Validación:** `grep -rn "ANCHO \* MARGEN_X"` → 0 duplicados inline (solo en la función utilitaria).

---

### Arch A2 — Dividir `Game` en módulos cohesivos
**Síntoma:** `core/game.py` (~830 líneas) mezcla input, transiciones de estado, lógica de nivel, render, audio y gestión de sistemas.

**Archivos afectados:** `core/game.py`

**Tareas:**
1. Crear `core/input_handler.py`: `_manejar_keydown`, `_manejar_eventos_menu`, manejo de eventos de pygame.
2. Crear `core/level_manager.py`: `iniciar_nivel`, `_verificar_fin_nivel`, `_actualizar_transicion_olas`, `actualizar_eventos_nivel`.
3. Crear `core/render_coordinator.py`: `_render`, `_render_juego`, `_dibujar_parallax_lados`, `_actualizar_estrellas`, `dibujar_tutorial`.
4. `Game` solo orquesta: `__init__`, `run`, `_actualizar_logica_juego`, `_manejar_cambio_estado`, `_manejar_error`, `_manejar_gameover`.
5. No cambiar el comportamiento runtime; solo mover métodos.

**Validación:** `python -m py_compile core/*.py`; `python main.py` arranca y se puede jugar.

---

### Arch A3 — Configuración data-driven para enemigos, armas y powerups
**Síntoma:** Tipos de enemigo, armas y powerups se describen con `if/elif` y listas literales repetidas (`alien.py:_roll_tipo`, `balas.py:_PROYECTIL_ENEMIGO`, `systems/powerup_system.py:POWERUP_HANDLERS`). Añadir contenido exige editar N sitios.

**Archivos afectados:** `alien.py`, `balas.py`, `systems/powerup_system.py`, `sprites_powerups.py`, `constantes.py`

**Tareas:**
1. Definir en `constantes.py` diccionarios de configuración:
   - `ENEMY_CONFIG[tipo] = {hp_base, velocidad, puntaje, sprite, ...}`
   - `WEAPON_CONFIG[tipo] = {daño, velocidad, cadencia, sprite, ...}`
   - `POWERUP_CONFIG[tipo] = {duración, color, sprite, handler, ...}`
2. Reemplazar `if/elif` en `_roll_tipo` por lookup en `ENEMY_CONFIG`.
3. Reemplazar `_PROYECTIL_ENEMIGO` por lookup en `WEAPON_CONFIG`.
4. Reemplazar `POWERUP_HANDLERS` lambdas por lookup en `POWERUP_CONFIG`.
5. Drop tables en `balas.py` usan `POWERUP_CONFIG` filtrado por skills desbloqueados.

**Validación:** Añadir un nuevo tipo de enemigo requiere editar solo `constantes.py` (no `alien.py`).

---

### Arch A4 — Modelar entidades como objetos en lugar de listas/dicts
**Síntoma:** Balas son listas `[Rect, vx, vy, tipo, ...]`; el jefe es un `dict`; enemigos son `dataclass` pero con `ctrl: dict` genérico. Propenso a errores de índice (`b[0]`, `b[1]`, `b[2]`, `b[3]`).

**Archivos afectados:** `balas.py`, `alien.py`, `core/game.py`

**Tareas:**
1. Crear `@dataclass` `Bala(rect, vx, vy, tipo, daño)` en `balas.py` y migrar `state.balas` / `state.balas_enemigas` a usarlo.
2. Crear `@dataclass` `BossState(...)` y migrar `state.jefe`.
3. Acceso por atributo (`bala.rect`, `bala.vx`) en lugar de índice.
4. Mantener retrocompatibilidad con código que accede por índice durante la migración (hacerla incremental).

**Validación:** Tests de balas pasan con objetos en lugar de listas.

---

### Arch A5 — Consolidar sistemas en `systems/`
**Síntoma:** Lógica de clima y powerups está repartida entre `game.py`, `alien.py` y `systems/`. `systems/climate_system.py` y `systems/powerup_system.py` existen pero no son la única fuente de verdad.

**Archivos afectados:** `systems/powerup_system.py`, `systems/climate_system.py`, `core/game.py`, `alien.py`

**Tareas:**
1. Mover toda la lógica de powerups (activación, handlers, actualización) a `systems/powerup_system.py`.
2. Mover toda la lógica de clima a `systems/climate_system.py`.
3. `Game` solo llama a `sistema_poderups.actualizar(...)` y `sistema_clima.actualizar(...)`.
4. `alien.py` no toca `state.clima_*` directamente; delega al `ClimateSystem`.

**Validación:** `grep -rn "clima_activo\|clima_timer" alien.py core/game.py` → 0 (salvo llamadas al sistema).

---

## 3. Tooling y calidad

### Tool T1 — ruff + mypy
**Tareas:**
1. Añadir `ruff`, `mypy` a `requirements.txt` (dev).
2. Crear `pyproject.toml` con configuración de `ruff` (line-length 100, select E/F, ignore B008) y `mypy` (disallow_untyped_defs, ignore missing imports para pygame).
3. Corregir errores de lint/type en archivos tocados.
4. Añadir `ruff check .` y `mypy .` como pasos de validación.

**Validación:** `ruff check .` → 0 errores; `mypy .` → sin errores nuevos en archivos tocados.

---

### Tool T2 — CI mínimo (headless)
**Tareas:**
1. Crear `.github/workflows/ci.yml` (o equivalente) que:
   - Instale dependencias (`pip install -r requirements.txt`).
   - Ejecute `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy pytest -q`.
   - Ejecute `ruff check .`.
2. No requiere secrets ni cuenta de GitHub específica.

**Validación:** El workflow puede parsearse (no hace falta ejecutarlo en CI real).

---

### Tool T3 — Estructura de directorios
**Síntoma:** `src/`, `ui/`, `tests/` están vacíos o parcialmente llenos; confusión sobre dónde va el código.

**Tareas:**
1. `ui/` ya tiene `menu_base.py`, `menu_animations.py`, `parallax_starfield.py` — mantener.
2. `tests/` tiene tests — mantener y completar.
3. `src/` está vacío — eliminar o documentar que no se usa.
4. Actualizar `.gitignore` para incluir `error_log.txt`, `progreso.json`, `high_scores.json`, `__pycache__/`.

**Validación:** `ls src/` vacío o eliminado; `pytest` encuentra tests en `tests/`.

---

## 4. Riesgos y mitigaciones

| Riesgo | Mitigación |
|--------|------------|
| `balas.actualizar_balas` implementado incorrectamente → crash en juego | Tests de regresión en `tests/test_balas.py` cubren todos los tipos de bala antes de tocar `game.py`. |
| Refactor de `Game` introduce regresión de comportamiento | Mover métodos sin cambiar lógica; probar manualmente cada modo de juego tras cada extracción. |
| Config data-driven rompe balance | Mantener valores numéricos idénticos al migrar de `if/elif` a diccionarios; verificar con smoke test. |
| `ruff`/`mypy` generan muchos errores preexistentes | Aplicar solo a archivos tocados; no exigir limpieza total del codebase en este plan. |

---

## 5. Orden de implementación (rollout)

1. **C1** — Implementar `balas.actualizar_balas` (desbloquea el juego).
2. **C3** — Reescribir tests contra API actual + añadir regresión de balas.
3. **C2** — `main(max_frames=None)` para pruebas headless.
4. **C4** — Rotar `error_log.txt`.
5. **A1** — `calcular_x_nave_centro` único.
6. **A2** — Dividir `Game` en `input_handler.py`, `level_manager.py`, `render_coordinator.py`.
7. **A3** — Config data-driven en `constantes.py`.
8. **A4** — Entidades como dataclasses (balas, jefe).
9. **A5** — Consolidar sistemas en `systems/`.
10. **T1** — ruff + mypy + pyproject.toml.
11. **T2** — CI workflow.
12. **T3** — Estructura de directorios + .gitignore.

---

## 6. Validación final

```bash
# Lint y tipos
ruff check .
mypy .

# Tests headless
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy pytest -q

# Smoke test manual
python main.py  # arranca, se puede jugar nivel normal, nivel 10 (jefe), boss_rush, time_attack

# error_log.txt no crece sin límite
ls -lh error_log.txt  # < 200 KB
```

## 7. Out of scope
- Nuevas mecánicas de jugabilidad (armas, enemigos, powerups nuevos más allá de lo ya existente).
- Mejoras visuales/animaciones (menús, HUD, transiciones) — plan aparte.
- Reescritura completa a ECS.
