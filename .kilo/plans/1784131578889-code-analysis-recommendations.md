# Análisis de código y recomendaciones — Space Invaders: Neo v3.0.0D

## 1. Resumen ejecutivo

Proyecto de juego arcade en Python/Pygame (~6.140 líneas, 30+ módulos). La lógica de juego
está centralizada en un bucle principal pesado (`core/game.py`, ~828 líneas) que orquesta
estado global mutable (`game_state.py`), sistemas de enemigos/balas/jugador y múltiples menús.

**Estado actual: funcional en las rutas felices, pero inestable y con deuda técnica alta.**
Evidencia directa:
- `error_log.txt` acumula **145 errores** (2026-07-12 → 2026-07-15) con 7 tipos distintos de
  excepciones no controladas en el bucle principal.
- Los tests existentes (`test_sanity.py`, `test_*.py`) referencian una **API antigua de `main`**
  que ya no existe tras refactorizar `main.py` → `core/game.py`, por lo que están **rotos** y
  no detectan regresiones.
- Directorios `src/`, `ui/`, `tests/` están **vacíos** (solo `__pycache__`): andamiaje de
  estructura nunca realizado.

No es un proyecto nuevo; es un refactoring intermedio con partes modernas (caché de fuentes/sprites,
`Renderer` aislado, `GameState`) conviviendo con anti-patrones (mutación de módulos importados,
listas planas para entidades, if/switch masivos).

## 2. Hallazgos por categoría

### 2.1 Corrección / bugs (alta prioridad)

- **`misil_daño` UnboundLocalError (bug actual, reproducible).** En `balas.py:220` se usa
  `misil_daño` dentro de la rama de splash de `rocket`/`misil`, pero solo se asigna en la rama
  `if tipo_b in ("misil",):` (líneas 235/239). Con `tipo_b == "rocket"` la variable nunca se
  asigna → `UnboundLocalError`. Además, al estar asignada en *algún* punto de la función, Python
  la trata como local en toda la función. Impacto: caída del bucle al disparar cohetes.
  - Fix: inicializar `misil_daño`/`radio` al inicio del bloque de impacto o calcularlos antes
    de la rama de splash.
- **`apply_settings` no recrea superficies (bug de config).** `utilidades.apply_settings`
  (línea 75-81) hace `import main` y busca `main.recrear_superficies()` o
  `main.game_instance.renderer`. La ruta real actual es `game_instance.renderer.recrear_superficies`,
  pero durante `__init__` `game_instance` es `None` → el `hasattr` falla y **el cambio de
  `render_scale` en ajustes no se aplica** hasta reinicio. Riesgo de circular import encubierto.
- **Tests obsoletos.** `test_sanity.py` llama `main.prev_estado`, `main.menu_desarrollador`,
  `main.habilidades`, `main.main(max_frames=...)` — ninguno existe en `main.py` actual.
  `tests/` está vacío. No hay forma automatizada de validar el juego.
- **`error_log.txt` nunca se rota/purga** (74 KB) y crece sin límite; `_manejar_error`
  (`core/game.py:633`) captura *cualquier* excepción y revierte a MENU tras 5 fallos, enmascarando
  bugs en producción.

### 2.2 Rendimiento

- **Recreación de listas cada frame** en `_actualizar_particulas` (`game.py:562-569`) y
  `_actualizar_numeros_daño`: dos list comprehensions/frame sobre todas las entidades. Con
  partículas (pool cap 2000) y mucho daño en pantalla, esto es O(n) de asignación constante.
- **Detección de colisiones O(n·m)** (balas × enemigos, balas enemigas × nave) con bucles
  anidados y copias `state.balas_enemigas[:]`. Aceptable para conteos bajos/medios, pero
  `boss_rush`/`endless` escalan mal.
- **`get_vignette`** (`utilidades.py:219`) cachea por (ancho,alto,color,fuerza) — bien. Pero se
  recrea `pygame.Surface` de pantalla completa en `dibujar_overlay_pausa` y en
  `dibujar_transicion` en *cada* frame con fade activo; se puede cachear.
- **`guardado.guardar_progreso`** (`guardado.py:78`) hace lectura+escritura de archivo JSON
  completo en cada avance de progreso (p.ej. `veces_esquiva`). I/O de disco frecuente en bucle.
- **Positivo:** caché de superficies de texto (`PFont._surf`), caché de sprites (`c.sprite_cache`),
  pool de partículas, superficie de render off-screen con `RENDER_SCALE` — buenas decisiones.

### 2.3 Legibilidad / mantenibilidad

- **Métodos gigantes**: `Game` mezcla input, transiciones de estado, lógica de nivel, render y
  audio. `_actualizar_logica_juego` (líneas 431-504) hace ~15 responsabilidades distintas.
- **Lógica duplicada**: la fórmula de centrado de la nave
  `int(c.ANCHO*c.MARGEN_X) + (int(c.ANCHO*(1-c.MARGEN_X)) - int(c.ANCHO*c.MARGEN_X) - c.NAVE_A)//2`
  aparece **12 veces** (game.py `__init__`, `iniciar_nivel`, `reset_juego`, etc.) con
  variaciones. Debe ser una sola función `calcular_x_nave()`.
- **Números mágicos** dispersos: alphas, offsets, duraciones, coordenadas hardcodeadas en
  `_render`/`_render_juego` y `dibujar_tutorial`.
- **Imports perezosos inconsistentes** dentro de métodos (`from menu import SpecialModesMenu`,
  `import alien as alien_module`) en lugar de nivel de módulo.
- **Mezcla de idiomas** (es/en) en nombres y comentarios — acordar convención.
- **Uso de `dir()` para chequear variable local** (`game.py:498` `if 'nave_rect' in dir()`) —
  frágil/incierto.

### 2.4 Escalabilidad / diseño

- **Todo es global mutable**: `state` (singleton `GameState`), `c.ANCHO/ALTO/RENDER_SCALE`
  mutados en runtime por múltiples módulos (`core/game.py:41`, `utilidades.py`). Acoplamiento
  temporal fuerte; difícil testear o reutilizar.
- **Sin configuración data-driven**: tipos de enemigo, armas y powerups se describen con
  `if/elif` y listas literales repetidas (ver `balas.py:232/254/289`). Añadir contenido exige
  editar N sitios.
- **Sistemas a medias**: `systems/climate_system.py`, `systems/powerup_system.py` existen pero
  gran parte de la lógica de clima/powerups sigue en `game.py` y `alien.py`. Inconsistencia
  arquitectónica (¿ECS? ¿sistemas? hoy es híbrido ad-hoc).
- **Entidades como listas** `[Rect, vx, vy, tipo, ...]` (balas) y dicts (`state.jefe`) en lugar
  de objetos/clases con métodos — propenso a errores de índice y difícil de extender.

### 2.5 Seguridad

- Superficie pequeña (app local offline), **sin `eval/exec`, sin red**. Pero:
- **Cargas de JSON sin esquema** (`progreso.json`, `high_scores.json`, `ajustes.json`,
  `logros.json`): `guardado.py` valida tipos parcialmente, pero `high_scores.py`/`logros.py`/
  `mejoras.py` deben sanear entradas (p.ej. `state.puntos` podría ser manipulado). Recomendar
  validación/clamp de campos numéricos al cargar.
- **`error_log.txt` escribe `traceback.format_exc()` en claro** — información de rutas locales;
  aceptable para app local, pero no enviar a telemetría sin anonimizar.
- **Menú dev con "inmortalidad/vidas=999"** accesible por password hardcodeado (`urabe10` en
  test) — considerar gating por entorno.

### 2.6 Arquitectura / patrones / testing / tooling

- **Sin `requirements.txt`/`pyproject.toml`**, sin `flake8`/`ruff`/`mypy`, sin CI, sin `.gitignore`
  de `error_log.txt`/JSON de runtime (sí hay `.gitignore` básico).
- **Sin type hints** en la mayoría de firmas (algunas usan `str | None` ya).
- `tests/`, `src/`, `ui/` vacíos: estructura prometida no cumplida → confusión.

## 3. Recomendaciones priorizadas (orden de ejecución)

1. **Estabilidad primero — corregir bugs de correctitud**
   - Fix `misil_daño`/`radio` en `balas.py` (inicializar antes de la rama de splash).
   - Reparar `apply_settings` para invocar `game_instance.renderer.recrear_superficies()`
     post-init y eliminar el `import main` (inyectar el `Renderer` o usar callback).
   - Rotar/purgar `error_log.txt` (tamaño máx + timestamp) y reducir verbosidad del catch-all.
   - Añadir validación/clamp al cargar JSON de progreso/puntuaciones.

2. **Restaurar red de seguridad de tests**
   - Reescribir `test_sanity.py` contra la API actual (`core.game.Game`, `game_instance`)
     o moverlo a `tests/` e importar correctamente.
   - Añadir `pytest` + un `conftest` con driver headless (`SDL_VIDEODRIVER=dummy`) ya usado.
   - Tests de regresión para los bugs 1 (cohete) y para transiciones de estado.

3. **Legibilidad y deuda rápida**
   - Extraer `calcular_x_nave(ancho, margen, nave_a)` y usarlo en los 12 sitios.
   - Dividir `Game` en módulos: `input_handler`, `level_manager`, `game_loop`,
     `render_coordinator` (o al menos extraer métodos cohesivos).
   - Reemplazar `if 'nave_rect' in dir()` por valor `None` explícito.
   - Mover imports perezosos a nivel de módulo.

4. **Rendimiento**
   - Evitar recrear listas en bucles calientes: filtrar in-place o usar generadores; reutilizar
     `particle_pool` ya existente de forma consistente.
   - Cachear superficies de overlay de pausa/transición.
   - Delegar guardado de progreso a escritura diferida (batch/timeout) en vez de por-evento.
   - Para `endless`/`boss_rush`, considerar partición espacial (grid simple) para colisiones.

5. **Escalabilidad / diseño (medio plazo)**
   - Tabla de config data-driven (dict/JSON) para enemigos, armas y powerups; reemplazar cadenas
     `if/elif` y listas literales repetidas.
   - Modelar balas/jefe como clases (`dataclass`/objetos) en lugar de listas/dicts.
   - Consolidar sistemas: mover lógica de clima/powerups de `game.py`/`alien.py` a
     `systems/*` y que `Game` solo orqueste.
   - Reducir acoplamiento global: pasar `state`/`constantes` como dependencias en lugar de
     importar y mutar módulos.

6. **Tooling y calidad**
   - Añadir `requirements.txt`/`pyproject.toml` con `pygame`, `pytest`, `ruff`.
   - Configurar `ruff`/`mypy` y un workflow CI mínimo que corra los tests headless.
   - Decidir estructura real (`src/`, `ui/`) y borrar carpetas vacías o implementarlas.

## 4. Pasos de validación

- `pytest` (headless) verde tras refactor de tests; incluir caso de prueba que dispara
  `rocket`/`misil` sin excepción.
- Smoke test manual: iniciar partida normal, modo esquiva, boss (nivel 10), `boss_rush`,
  `time_attack`, `challenge`; verificar que no crece `error_log.txt`.
- Cambiar `render_scale` en ajustes y confirmar que la superficie de juego se recrea sin reinicio.
- `ruff check .` y `mypy` (modo incremental) sin errores nuevos en archivos tocados.
- Cargar un `progreso.json`/`high_scores.json` con valores corruptos y confirmar que el juego
  no crashea (degrada a defaults).

## 5. Riesgos / preguntas abiertas

- El refactor de `main.py` → `core/game.py` dejó la capa de tests y `main` desalineados;
  conviene confirmar si `main.py` debe seguir siendo el único punto de entrada (hoy solo crea
  `Game` y llama `run`).
- ¿Se quiere una arquitectura ECS/sistemas completa o solo desacoplar lo suficiente para
  mantenibilidad? (La recomendación 5 es incremental, no rewrite total).
- Decidir política de `error_log.txt` (¿mantener catch-all o dejar propagar en dev?).
