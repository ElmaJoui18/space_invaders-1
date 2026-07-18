# Plan: Optimización y Completado de Modos de Juego

## Estado Actual Confirmado

### Modos existentes en la lógica
| Modo | Código | Accesible desde menú | Lógica implementada |
|------|--------|----------------------|---------------------|
| `normal` | `"normal"` | Sí (JUGAR) | ✅ Completa |
| `esquiva` | `"esquiva"` | NO (solo dev menu) | ✅ Completa |
| `endless` | `"endless"` | Sí | ✅ Completa |
| `boss_rush` | `"boss_rush"` | Sí | ⚠️ Incompleto |
| `time_attack` | `"time_attack"` | Sí | ⚠️ Incompleto |
| `challenge` | `"challenge"` | Sí | ⚠️ Incompleto |

### EspecialModesMenu actual
- `opciones` define 4 modos + VOLVER = 5 items.
- `niveles_desbloqueo`: ENDLESS(1), BOSS_RUSH(40), TIME_ATTACK(74), CHALLENGE(80).
- **ESQUIVA NO ESTÁ** en este menú. Solo se accede vía `MenuDesarrollador` (`modos = ["NORMAL", "ESQUIVA", "ENDLESS"]`).

---

## Problema 1: "Solo muestra tres opciones"

### Diagnóstico
Revisando el loop de renderizado en `menu.py:295-324`, **todas las opciones se iteran y dibujan** (incluyendo bloqueadas). No hay filtrado previo.

Causas probables del síntoma "solo veo 3":
1. **`nivel_maximo` bajo**: Si el jugador está entre nivel 1-39, solo ENDLESS está desbloqueado. Los otros 3 modos aparecen en gris `BLOQUEADO - NIVEL X`. Si el usuario interpreta "bloqueado = no existe", cuenta 1 modo + VOLVER = 2, o quizás 3 si confunde algo.
2. **`esquiva` ausente del menú**: El menú de modos especiales NO incluye ESQUIVA. Si el usuario espera ver ESQUIVA como opción independiente, verá solo 4 modos en total (endless, boss_rush, time_attack, challenge) y si varios están bloqueados, la percepción es "pocas opciones".
3. **Posible bug de render**: No hay truncado en el loop, pero si `nivel_maximo` se corrompe o es 0, todos los modos excepto ENDLESS se muestran bloqueados.

### Solución
- **Causa raíz más probable**: Falta de visibilidad de ESQUIVA + bloqueos por nivel. No es un bug de render, es de diseño/flujo.
- **Fix de UX**: Añadir ESQUIVA al `SpecialModesMenu` con su propio requisito (ej: nivel 1, igual que endless) y mostrar claramente los modos bloqueados en gris con etiqueta "BLOQUEADO - NIVEL X".
- **Fix de datos**: Asegurar que `nivel_maximo` se inicializa correctamente en `GameState.__init__` y persiste en `guardado.guardar/cargar`.

---

## Problema 2: Lógica incompleta de modos

### Diagnóstico
Solo `esquiva` y `endless` tienen ramas dedicadas en `_verificar_fin_nivel` y `iniciar_nivel`. Los demás caen en el `else` (lógica de nivel normal):

```python
# core/game.py:599-620
if self.tipo_nivel == "esquiva":
    ...
elif self.tipo_nivel == "endless":
    ...
else:  # ← boss_rush, time_attack, challenge caen AQUÍ
    if len(state.enemigos) == 0 ...:
        if state.nivel % 10 == 0:
            alien.iniciar_jefe(ta)  # lógica de nivel NORMAL
        else:
            state.estado = "SIGUIENTE_NIVEL"
```

Esto significa que:
- **BOSS_RUSH**: after derrotar un jefe, avanza a nivel 11, 12... hasta 19 (vacíos), luego nivel 20 (otro jefe). No hay "rush de jefes consecutivos".
- **TIME_ATTACK**: Solo registra `time_attack_inicio`, nunca limita tiempo ni evalúa puntuación.
- **CHALLENGE**: Elige `challenge_objetivo` pero nunca lo evalúa.

---

## Plan de Implementación

### Tarea 1: Unificar la arquitectura de modos
**Archivos**: `game_state.py`, `core/game.py`

- Añadir enum/clase de modos en `game_state.py`:
  ```python
  class GameMode:
      NORMAL = "normal"
      ESQUIVA = "esquiva"
      ENDLESS = "endless"
      BOSS_RUSH = "boss_rush"
      TIME_ATTACK = "time_attack"
      CHALLENGE = "challenge"
  ```
- Reemplazar todas las comparaciones `self.tipo_nivel == "xxx"` por `self.tipo_nivel == GameMode.XXX`.
- Centralizar estado de modo en `state`:
  ```python
  self.modo_actual = GameMode.NORMAL
  self.boss_rush_contador = 0
  self.time_attack_inicio = 0
  self.time_attack_mejor = 0
  self.challenge_objetivo = None
  self.challenge_cumplido = False
  ```

### Tarea 2: Completar BOSS_RUSH
**Archivos**: `core/game.py`, `alien.py`, `game_state.py`

- En `_verificar_fin_nivel`, añadir rama dedicada:
  ```python
  elif self.tipo_nivel == GameMode.BOSS_RUSH:
      if state.jefe_derrotado_nivel and not state.jefe["activo"]:
          state.boss_rush_contador += 1
          if state.boss_rush_contador >= 10:  # 10 jefes = victoria
              state.estado = "GAMEOVER"  # o SIGUIENTE_NIVEL con victoria
          else:
              state.nivel += 10  # saltar al próximo jefe (10, 20, 30...)
              self.iniciar_nivel(modo=GameMode.BOSS_RUSH)
  ```
- En `alien.py:928`, asegurar que `modo_especial` sigue saltando olas y usando lógica clásica para jefes.
- Añadir HUD: contador `JEFES: X/10` en el panel derecho.

### Tarea 3: Completar TIME_ATTACK
**Archivos**: `core/game.py`, `hud.py`

- Añadir temporizador en `game_state.py`:
  ```python
  self.time_attack_duracion = 120  # segundos
  self.time_attack_tiempo_restante = self.time_attack_duracion
  ```
- En `_actualizar_logica_juego`, decrementar `time_attack_tiempo_restante` cada frame.
- En `_verificar_fin_nivel`:
  ```python
  elif self.tipo_nivel == GameMode.TIME_ATTACK:
      if state.time_attack_tiempo_restante <= 0:
          state.estado = "GAMEOVER"
      elif len(state.enemigos) == 0 and not state.jefe["activo"]:
          # Bonus por tiempo restante
          bonus = int(state.time_attack_tiempo_restante * 100)
          state.puntos += bonus
          state.estado = "SIGUIENTE_NIVEL"
  ```
- En `hud.py`, mostrar timer en el panel derecho (formato `MM:SS`).

### Tarea 4: Completar CHALLENGE
**Archivos**: `core/game.py`, `game_state.py`, `hud.py`

- Añadir evaluadores en `game_state.py`:
  ```python
  self.challenge_inicio_dano = 0
  self.challenge_inicio_tiempo = 0
  self.challenge_kills = 0
  ```
- Al iniciar challenge, guardar estado inicial:
  ```python
  state.challenge_inicio_dano = state.vidas
  state.challenge_inicio_tiempo = pygame.time.get_ticks()
  state.challenge_kills = 0
  ```
- Evaluar en `_verificar_fin_nivel`:
  ```python
  elif self.tipo_nivel == GameMode.CHALLENGE:
      cumplido = True
      if state.challenge_objetivo == "no_damage":
          cumplido = state.vidas >= state.challenge_inicio_dano
      elif state.challenge_objetivo == "speed_kills":
          cumplido = (pygame.time.get_ticks() - state.challenge_inicio_tiempo) < 30000
      elif state.challenge_objetivo == "only_homming":
          cumplido = state.challenge_kills >= 10
      state.challenge_cumplido = cumplido
      if len(state.enemigos) == 0 and not state.jefe["activo"]:
          if cumplido:
              state.puntos += 5000
          state.estado = "SIGUIENTE_NIVEL"
  ```
- En `hud.py`, mostrar objetivo y estado del challenge.
- En `balas.py` o `alien.py`, incrementar `state.challenge_kills` al matar enemigo (solo si `challenge_objetivo == "only_homming"` y el arma es homing).

### Tarea 5: Añadir ESQUIVA a SpecialModesMenu
**Archivos**: `menu.py`

- Añadir entrada en `SpecialModesMenu.__init__`:
  ```python
  self.opciones = [
      ("MODO ENDLESS", "ENDLESS", "Nivel 1"),
      ("MODO ESQUIVA", "ESQUIVA", "Nivel 1"),
      ("BOSS RUSH", "BOSS_RUSH", "Nivel 40"),
      ("TIME ATTACK", "TIME_ATTACK", "Nivel 74"),
      ("CHALLENGE MODE", "CHALLENGE", "Nivel 80"),
      ("VOLVER", "BACK", None),
  ]
  self.niveles_desbloqueo["ESQUIVA"] = 1
  ```
- Asegurar que el flujo de retorno al menú preserve `nivel_maximo` (ya lo hace en `_manejar_eventos_menu`).

### Tarea 6: Añadir HUD específico por modo
**Archivos**: `hud.py`, `core/game.py`

- En `HUD._dibujar_panel_derecho`, añadir sección condicional:
  - **BOSS_RUSH**: `JEFES: X/10` (usar `state.boss_rush_contador`).
  - **TIME_ATTACK**: Timer countdown `MM:SS`.
  - **CHALLENGE**: Objetivo + indicador de éxito/fracaso.
  - **ENDLESS**: Nivel actual (ya se muestra).
  - **ESQUIVA**: Timer countdown (ya existe en `core/game.py:799-827`).
- En `core/game.py`, asegurar que `_render` llama al HUD con los datos correctos del modo.

### Tarea 7: Persistencia y reseteo
**Archivos**: `game_state.py`, `utilidades.py`, `guardado.py`

- En `reset_juego()` (`utilidades.py`), resetear TODOS los campos de modo:
  ```python
  state.modo_actual = GameMode.NORMAL
  state.boss_rush_contador = 0
  state.time_attack_inicio = 0
  state.time_attack_mejor = 0
  state.time_attack_tiempo_restante = 120
  state.challenge_objetivo = None
  state.challenge_cumplido = False
  state.challenge_kills = 0
  ```
- En `guardado.py`, persistir `time_attack_mejor` (mejor tiempo) y `boss_rush_contador` si aplica.

### Tarea 8: Testing y validación
**Archivos**: tests nuevos en `tests/` o `test_sanity.py`

- Test unitario: seleccionar cada modo desde `SpecialModesMenu` y verificar que `state.modo_actual` se setea correctamente.
- Test unitario: simular `_verificar_fin_nivel` para cada modo y verificar transiciones de estado.
- Test de integración: iniciar cada modo, matar todos los enemigos, verificar que el estado cambia a `SIGUIENTE_NIVEL` o `GAMEOVER` según corresponda.
- Verificar que ESQUIVA aparece en `SpecialModesMenu` y es seleccionable.

---

## Riesgos
- **Cambios en `_verificar_fin_nivel`**: Es una función crítica. Si se introduce un bug, el juego no avanza de nivel. Mitigar: tests exhaustivos de cada rama de modo.
- **Rendimiento HUD**: Añadir texto condicional por modo aumenta draw calls. Mitigar: solo renderizar secciones activas del modo.
- **Persistencia**: Asegurar que `reset_juego()` no se lleva `nivel_maximo` ni `veces_esquiva`.

---

## Preguntas Pendientes
1. ¿Debe ESQUIVA tener requisito de nivel o estar siempre disponible? **Recomendación**: nivel 1 (siempre disponible), igual que ENDLESS.
2. ¿BOSS_RUSH debe tener 10 jefes fijos o progresivo? **Recomendación**: 10 jefes fijos, victoria al derrotarlos todos.
3. ¿TIME_ATTACK debe ser 2 minutos fijos o configurable? **Recomendación**: 2 minutos fijos para simplicidad.
4. ¿CHALLENGE debe repetir el objetivo si falla, o avanzar al siguiente nivel con otro aleatorio? **Recomendación**: repetir el mismo objetivo hasta cumplirlo, luego avanzar.
