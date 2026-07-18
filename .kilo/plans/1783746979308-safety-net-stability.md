# Plan: Red de seguridad (estabilidad sin cambiar jugabilidad)

## Contexto

El usuario reporta que el código se le "rompe" con frecuencia (4 veces). Dos causas
estructurales detectadas al analizar el proyecto:

1. **`main.py` no tiene `if __name__ == "__main__":` ni `main()`** — el `while True:`
   del juego corre al nivel superior del módulo. Por eso **no se puede importar ni
   probar** sin lanzar todo el juego, y los errores (p.ej. `NameError: musica_actual`,
   menú dev sin ruta de inicio) solo aparecen en runtime.
2. **Dos funciones de reset con nombres casi idénticos**: `GameState.resetear_juego()`
   (en `game_state.py`, definida pero aparentemente nunca llamada) y `u.reset_juego()`
   (en `utilidades.py`, la que sí usa `main.py`). Mismo aspecto, comportamiento distinto
   → trampa para futuras ediciones.

Objetivo: reducir la probabilidad y el impacto de futuras roturas **sin tocar la
jugabilidad**. No se agregan features nuevas.

## No-goals

- No cambiar reglas, balance, controles ni visuales del juego.
- No refactorizar la lógica de enemigos/balas/fondo más allá de lo estrictamente necesario.

## Tareas (ordenadas)

### Tarea 1 — Hacer `main.py` importable y testeable (enabler)
- Envolver **solo el bloque `while True:`** (y su contenido) en `def main(max_frames=None):`.
  El código de setup (imports, `pygame.init()`, creación de `nave`, menús, etc.) queda a
  nivel de módulo.
- Al inicio de `main()`, declarar los globals de módulo que el loop reasigna. Determinar
  el set exacto con grep de asignaciones (`<nombre> =` / `<nombre> +=`) **dentro** del
  cuerpo del loop. Por inspección inicial seguros: `nave`, `veces_esquiva` (ampliar según
  grep). `state` no necesita `global` (es acceso a atributos).
- Agregar un contador de frames; si `max_frames is not None` y se alcanza, `return`.
- Al final del archivo: `if __name__ == "__main__": main()`.
- Riesgo: la indentación es mecánica pero grande. Mitigación: `py_compile` + `test_sanity.py`
  + arranque manual tras el cambio.

### Tarea 2 — `test_sanity.py` (prueba headless de cordura)
- Antes de importar `pygame`/`main`, fijar drivers dummy:
  `os.environ["SDL_VIDEODRIVER"] = "dummy"` y `os.environ["SDL_AUDIODRIVER"] = "dummy"`.
- Importar `main` (corre el setup con superficie dummy; los blits funcionan).
- Ejercitar los bloques de construcción directamente con datos sintéticos:
  - `menu_desarrollador` flujo completo (password → SELECT_LEVEL → DEV_MENU → INICIAR JUEGO)
    y comprobar que devuelve `JUGAR_DEV:<nivel>:<modo>`.
  - `alien.actualizar_enemigos(ta, rect)` y `balas.actualizar_balas(ta, rect, habilidades)`
    con enemigos/balas de prueba.
  - `state.resetear_juego()` / `u.reset_juego()`.
  - `main.main(max_frames=120)` para correr 120 frames reales del loop (sin eventos) y
    validar que no lanza.
- Si todo pasa, imprimir "SANITY OK" y salir 0; si hay excepción, propagarla (fallo).
- Comando: `python test_sanity.py`. Se ejecuta tras cada edición.

### Tarea 3 — Envolver el loop en try/except (resiliencia)
- Dentro de `main()`, envolver el cuerpo de cada iteración (manejo de eventos + update +
  draw) en `try: ... except Exception:`. **No** capturar `SystemExit`/`KeyboardInterrupt`
  para que salir funcione.
- En la excepción: volcar `traceback.format_exc()` a `error_log.txt` (append) y, como
  recuperación segura, poner `state.estado = "MENU"` (si no lo es ya) para no crashear a
  escritorio.
- Llevar un contador de errores consecutivos; si supera ~5, hacer `sys.exit(1)` con mensaje
  para evitar bucle infinito de crashes.
- Efecto: errores como los anteriores se convierten en "vuelve al menú + log" en vez de
  cierre duro, y el usuario tiene un archivo para ver qué falló.

### Tarea 4 — Limpiar la función de reset duplicada
- `grep` confirma que `GameState.resetear_juego()` solo aparece en su definición
  (`game_state.py:149`) y no se llama. Eliminar el método muerto para evitar confusiones.
- Mantener `u.reset_juego()` (en `utilidades.py`) como única función canónica de reset.
- Riesgo: mínimo (código muerto). Validar con grep tras borrar.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|--------|------------|
| La indentación de Tarea 1 introduce un typo / rompe el loop | `py_compile main.py` + `python test_sanity.py` + arranque manual; diff pequeño y mecánico (solo el `while`). |
| Faltan globals en `main()` → `nave`/`tipo_nivel` desincronizados | grep de asignaciones dentro del loop antes de implementar; la prueba headless de 120 frames lo detecta. |
| El try/except de Tarea 3 enmascara bugs de lógica | El `error_log.txt` mantiene el traceback; además es mejor un crash recuperable que uno duro en un juego. |
| `pygame`/audio falla en headless | drivers `dummy` para video y audio; si el mixer falla, se captura y se continúa. |

## Validación

1. `python -m py_compile main.py menu.py alien.py balas.py jugador.py utilidades.py game_state.py`
2. `python test_sanity.py` → debe imprimir "SANITY OK" y salir 0.
3. `python main.py` arranca normalmente, se puede jugar, el menú desarrollador inicia el
   nivel seleccionado (ya verificado en sesión previa).
4. (Opcional) Forzar un error temporal en `iniciar_nivel` para confirmar que el try/except
   escribe `error_log.txt` y regresa a MENU en vez de cerrar; luego revertir.

## Preguntas abiertas

- ¿Prefiere que `test_sanity.py` también corra los `test_sprites.py` / `test_enemigos_sprites.py`
  existentes en modo dummy? (No incluido para mantener el plan pequeño; se puede añadir.)
