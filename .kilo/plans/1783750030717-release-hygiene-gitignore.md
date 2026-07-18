# Plan: Higiene de release v3.0.0 — `.gitignore` + limpieza

## Contexto

Para finalizar v3.0.0 queremos pulidos menores de higiene, **sin tocar la jugabilidad ni el código de juego**.
La investigación encontró que el repo **no tiene `.gitignore`** y por tanto versiona artefactos de
máquina/partida que no deberían commitearse:

- `__pycache__/*.pyc` (incluido un `sprite_manager.cpython-312.pyc` **huérfano**: su `.py` ya no existe).
- JSON de runtime del jugador: `progreso.json`, `high_scores.json`, `logros.json` (leídos en runtime;
  `guardado._leer_datos`/`high_scores.cargar`/`logros.cargar` toleran archivo ausente → devuelven
  valores por defecto y el juego los regenera).
- `ajustes.json` (**no es leído por ningún `.py`**: dato legacy muerto).
- `error_log.txt` (lo genera el wrapper de resiliencia del loop en `main.py`).

Objetivo: que un clone limpio no traiga estado de máquina y que los artefactos generados queden ignorados.

## No-goals

- No cambiar reglas, balance, controles ni visuales.
- No tocar el resto del código (foco/audio/logging quedan fuera de este alcance, a petición del usuario).

## Tareas (ordenadas)

### Tarea 1 — Crear `.gitignore`
Crear `.gitignore` en la raíz con:
```
# Bytecode / caché de Python
__pycache__/
*.pyc

# Datos de runtime del jugador (se regeneran al ejecutar)
progreso.json
high_scores.json
logros.json
ajustes.json

# Log de errores generado por el loop de main.py
error_log.txt
```
**No ignorar** `sprites/` ni `assets/` (son parte del juego que sí se versiona).

### Tarea 2 — Dejar de trackear los artefactos ya commiteados
Con `git rm --cached` (mantiene los archivos en disco) para cada uno ya trackeado:
- `progreso.json`, `high_scores.json`, `logros.json`, `ajustes.json`
- `__pycache__/*.pyc` (incluye el huérfano `sprite_manager.cpython-312.pyc`)

Esto no borra nada del disco; un primer `run` recrea los JSON con valores por defecto.

### Tarea 3 — Borrar el `.pyc` huérfano del disco
Eliminar físicamente `__pycache__/sprite_manager.cpython-312.pyc` (referencia a un módulo borrado;
queda cubierto también por el `.gitignore` de Tarea 1, pero se limpia del disco para evitar
confusión).

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|--------|------------|
| `git rm --cached` borra archivos locales | Usar **siempre** `--cached` (no `git rm` sin flag); deja los archivos en disco. |
| Un clone fresco falla por falta de JSON | Verificado: los loaders toleran archivo ausente y lo regeneran; validar en Tarea 4. |
| Ignorar por error los assets del juego | El `.gitignore` lista solo `__pycache__/`, `*.pyc` y los 4 JSON + `error_log.txt`; `sprites/` y `assets/` NO se listan. |
| `ajustes.json` se usa en otro lado | Grepeado: ningún `.py` lo lee; es seguro ignorarlo/eliminarlo del tracking. |

## Validación

1. `python3 -m py_compile main.py menu.py alien.py balas.py jugador.py utilidades.py game_state.py sprites_powerups.py fondo_animado.py animacion_destruccion.py sistema_notificaciones.py`
2. `python3 test_sanity.py` → debe imprimir `SANITY OK` y salir 0 (incluye el caso de JSONs ausentes).
3. `git status` muestra solo los cambios esperados (nuevo `.gitignore` + archivos pasados a
   "untracked/ignored"), sin borrar archivos del disco.
4. (Opcional) `rm -f progreso.json high_scores.json logros.json ajustes.json && python3 test_sanity.py`
   para confirmar que el juego regenera los saves y arranca limpio; luego restaurarlos si se desea
   conservar el progreso local.
