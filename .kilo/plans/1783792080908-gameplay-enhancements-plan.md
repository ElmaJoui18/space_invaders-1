# Plan: Mejoras de Jugabilidad - Space Invaders Neo v3.0

## Objetivo
Transformar la jugabilidad de oleada única y predecible a un sistema con formaciones variables, eventos dinámicos, cooperación enemiga y ritmo variado, manteniendo compatibilidad con modos especiales y sistemas existentes.

## Alcance
Solo archivos: `game_state.py`, `alien.py`, `main.py`, `constantes.py`.
No se modifica: `jugador.py`, `balas.py`, `hud.py`, `tienda.py`, `menu.py`, `audio.py`.

---

## 1. Sistema de Olas y Formaciones

### 1.1. Estado global (game_state.py)
Agregar campos en `GameState.__init__`:
- `self.formacion_actual = "grid"` - Tipo de formación de la ola actual
- `self.grupos_ola = []` - Lista de grupos de enemigos por ola. Cada grupo es `{"enemigos": [...], "formacion": str, "entrada_completa": bool}`
- `self.ola_actual = 0` - Índice del grupo de ola activo
- `self.timer_transicion_ola = 0` - Pausa entre olas
- `self.olas_pendientes = True` - Si quedan olas por spawnear

### 1.2. Constantes (constantes.py)
Agregar:
```python
FORMACION_GRID = "grid"
FORMACION_V_SHAPE = "v_shape"
FORMACION_LINEA = "linea"
FORMACION_ESCALONADA = "escalonada"
FORMACION_CRUCERO = "crucero"

FORMACIONES_POR_NIVEL = {
    # nivel_min: [formaciones_posibles]
    1: [FORMACION_GRID],
    3: [FORMACION_GRID, FORMACION_LINEA],
    6: [FORMACION_GRID, FORMACION_LINEA, FORMACION_ESCALONADA],
    10: [FORMACION_GRID, FORMACION_V_SHAPE, FORMACION_ESCALONADA],
    15: [
        FORMACION_GRID,
        FORMACION_V_SHAPE,
        FORMACION_LINEA,
        FORMACION_ESCALONADA,
        FORMACION_CRUCERO,
    ],
}
```

### 1.3. Inicialización de enemigos (alien.py)
Modificar `inicializar_enemigos(nivel_actual)`:
- Si `nivel_actual % 10 == 0` (nivel de jefe): no cambiar, mantener lógica actual de jefe.
- Si `tipo_nivel in ["esquiva", "endless", "boss_rush", "time_attack", "challenge"]`: no cambiar, mantener lógica actual.
- Para niveles normales 1-99:
  1. Seleccionar `num_grupos = min(3, 1 + nivel_actual // 8)` (1 grupo niveles 1-7, 2 grupos 8-15, 3 grupos 16+)
  2. Seleccionar formación aleatoria permitida para el nivel.
  3. Crear `num_grupos` grupos. Cada grupo tiene `enemigos_base = 4 + nivel_actual // 3` enemigos.
  4. Cada grupo se genera con la formación elegida. Solo el primer grupo se agrega a `state.enemigos`. Los demás se guardan en `state.grupos_ola`.
  5. Primera ola siempre es `FORMACION_GRID`.

### 1.4. Lógica de transición de olas (alien.py)
Nueva función `actualizar_transicion_olas(ta)`:
- Si `state.enemigos` está vacío Y `state.balas_enemigas` está vacío Y `state.olas_pendientes`:
  - Si `timer_transicion_ola == 0`: iniciar timer de 2.5 segundos, mostrar notificación "PREPARANDO SIGUIENTE OLA".
  - Si timer expiró: spawnear siguiente grupo de ola, incrementar `ola_actual`.
  - Si no hay más grupos: `state.olas_pendientes = False`, nivel completo.
- Actualizar `timer_transicion_ola` cada frame.

### 1.5. Formaciones específicas
- **GRID**: Actual, matriz de filas/columnas con espaciado.
- **LINEA**: Todos enemigos en una sola fila, y avanzan juntos.
- **V_SHAPE**: 1 enemigo arriba centro, 2 abajo izquierda/derecha, 4 más abajo, etc.
- **ESCALONADA**: Filas desplazadas (fila impar offset +50%, fila par offset normal).
- **CRUCERO**: 2 grupos pequeños a los lados y 1 grupo central más fuerte.

---

## 2. Eventos Dinámicos de Nivel

### 2.1. Estado global (game_state.py)
Agregar:
- `self.eventos_nivel = []` - Lista de eventos pendientes. Cada evento: `{"tipo": str, "trigger": str, "activado": bool, "datos": dict}`
- `self.nivel_eventos_activos = []` - Eventos actualmente en progreso

### 2.2. Constantes (constantes.py)
Agregar tipos de evento:
```python
EVENTO_REFUERZO = "refuerzo"
EVENTO_ALARMA = "alarma"
EVENTO_CLIMA = "clima"
EVENTO_ULTIMO_EMPEÑO = "ultimo_empenno"
```

### 2.3. Inicialización de eventos (alien.py)
Nueva función `generar_eventos_nivel(nivel)`:
- Para niveles >= 4, generar 1-2 eventos aleatorios por nivel.
- Eventos posibles:
  - **REFUERZO**: trigger="50%_muertos". Al matar 50% de enemigos, spawnear grupo de refuerzo de 3-5 enemigos.
  - **ALARMA**: trigger="primer_muerte". Al matar el primer enemigo, velocidad de movimiento de enemigos restantes +20%.
  - **CLIMA**: trigger="timer_30s". A los 30 segundos, activar clima aleatorio si no hay clima activo.
  - **ULTIMO_EMPEÑO**: trigger="20%_restantes". Quedando 20% de enemigos, spawnear 2 enemigos kamikaze desde bordes.
- Agregar eventos a `state.eventos_nivel`.

### 2.4. Evaluación de eventos (alien.py)
Nueva función `actualizar_eventos_nivel(ta)`:
- Iterar eventos no activados.
- Evaluar triggers:
  - `50%_muertos`: contar enemigos iniciales vs muertos.
  - `primer_muerte`: detectar primera muerte (ya existe `state.combo_count`, usar flag).
  - `timer_30s`: comparar `ta` con `state.nivel_inicio_timer`.
  - `20%_restantes`: contar enemigos actuales vs iniciales.
- Al activar: ejecutar efecto, marcar como activado, mostrar notificación.

---

## 3. Cooperación Enemiga

### 3.1. Tipos de enemigos nuevos (alien.py)
Agregar en `inicializar_enemigos` y `actualizar_enemigos`:
- **COMANDANTE** (`"comandante"`):
  - HP: 8 + nivel * 2
  - Radio de influencia: 120px
  - Efecto: enemigos dentro del radio reciben +25% velocidad de movimiento y -15% tiempo entre disparos.
  - Visual: sprite propio o rectángulo especial con borde dorado.
  - Spawn: nivel >= 8, probabilidad 0.08, máximo 1 por nivel.
- **FRANCO_TIRADOR_APOYO** (`"francotirador_apoyo"`):
  - HP: 3 + nivel // 3
  - Efecto: cuando dispara, marca la posición del jugador para snipers/torretas cercanas (dentro de 300px) por 3 segundos, ignorando coberturas.
  - Spawn: nivel >= 10, probabilidad 0.05, máximo 1 por nivel.
- **PROTECTOR** (`"protector"`):
  - HP: 12 + nivel * 3
  - Movimiento lento
  - Efecto: enemigos detrás de él (misma x, y menor) reciben daño reducido en 40%.
  - Spawn: nivel >= 12, probabilidad 0.06, máximo 2 por nivel.

### 3.2. Lógica de cooperación (alien.py)
Modificar `actualizar_enemigos`:
- Después de mover cada enemigo, verificar si está en rango de un comandante/protector.
- Aplicar modificadores en `datos.vx` y timers de disparo según estado de buff.
- Para francotirador_apoyo: al disparar, buscar torretas/snipers cercanos y reducir su `next_shot` / `recarga_fin` en 2 segundos.
- Para protector: antes de aplicar daño a enemigos, verificar si hay protector en misma columna. Si hay, reducir daño aplicado.

### 3.3. Ataques coordinados
- **Barrage sincronizado**: Cuando hay >= 3 enemigos vivos y al menos 1 es torreta/sniper, cada 8-12 segundos todos disparan simultáneamente.
- Implementar en `actualizar_enemigos` con `ctrl["barrage_timer"]` por nivel o global.

---

## 4. Ritmo y Pacing Variado

### 4.1. Olas con breathing room (alien.py, main.py)
- Entre grupos de ola, pausa de 2.5 segundos con notificación "PREPARANDO SIGUIENTE OLA".
- Durante la pausa, el jugador puede reposicionarse.
- Después de 2 olas completadas, tercera ola tiene enemigos con +1 HP y +15% velocidad.

### 4.2. Escalación interna de olas
- Cada ola subsecuente tiene enemigos más fuertes:
  - Ola 1: enemigos base del nivel.
  - Ola 2: enemigos base + 20% HP, probabilidad de tipos especiales aumentada.
  - Ola 3: enemigos base + 40% HP, spawn de 1 comandante o protector garantizado si nivel >= correspondiente.

### 4.3. Ola final "last stand"
- Último grupo de ola (si hay 3 grupos) se marca como `ultima_ola = True`.
- Enemigos de última ola se mueven 15% más rápido.
- Al matar el último enemigo, notificación "SECTOR LIMPIO" y transición a siguiente nivel.

### 4.4. Variantes de spawn
- Algunos enemigos entran desde bordes laterales en vez de aparecer arriba.
- Implementar con flag `desde_borde` en datos del enemigo y lógica de spawn en `actualizar_transicion_olas`.

---

## 5. Cambios en main.py

### 5.1. `iniciar_nivel(modo=None)`
- Para modos normales (no especiales), después de `alien.inicializar_enemigos(state.nivel)`:
  1. Llamar `alien.generar_eventos_nivel(state.nivel)`.
  2. Establecer `state.nivel_inicio_timer = pygame.time.get_ticks()`.
  3. Establecer `state.primera_muerte_nivel = False`.
  4. Establecer `state.enemigos_iniciales_nivel = len(state.enemigos)`.
  5. Establecer `state.ola_actual = 0`.
  6. Establecer `state.olas_pendientes = len(state.grupos_ola) > 0` (pero el primer grupo ya está en enemigos, así que realmente es `len(state.grupos_ola)`).

### 5.2. Loop principal (estado JUEGO)
Después de `balas.actualizar_balas(...)` y antes de comprobar victoria:
- Llamar `alien.actualizar_transicion_olas(ta)`.
- Llamar `alien.actualizar_eventos_nivel(ta)`.
- Modificar condición de victoria:
  ```python
  if len(state.enemigos) == 0 and len(state.balas_enemigas) == 0 and not state.olas_pendientes:
      # victoria (mantener lógica actual)
  ```
- Agregar marcador `state.primera_muerte_nivel = True` cuando se detecte primera muerte.

### 5.3. Modos especiales
- En `iniciar_nivel`, si `modo in ["esquiva", "endless", "boss_rush", "time_attack", "challenge"]`:
  - No generar grupos de ola ni eventos.
  - Mantener `state.grupos_ola = []`, `state.eventos_nivel = []`.

---

## 6. Cambios en alien.py

### 6.1. Funciones nuevas
- `generar_eventos_nivel(nivel)`: genera eventos aleatorios.
- `actualizar_transicion_olas(ta)`: maneja transición entre olas.
- `actualizar_eventos_nivel(ta)`: evalúa y activa eventos.
- `aplicar_buffs_comandante(enemigos, comandante)`: aplica buffs de comandante.
- `verificar_ataque_ coordinado(ta)`: gestiona barrages sincronizados.

### 6.2. Funciones modificadas
- `inicializar_enemigos(nivel_actual)`: soporta formaciones y grupos de ola.
- `actualizar_enemigos(ta, nave_rect)`: incluye lógica de cooperación y buffs.

### 6.3. Estructura de Enemy
No cambiar dataclass `Enemy`. Usar `ctrl` dict para flags de cooperación:
- `ctrl["buff_comandante"] = True/False`
- `ctrl["protegido"] = True/False`
- `ctrl["marcado"] = True/False` (marcado por francotirador_apoyo)

---

## 7. Cambios en game_state.py

### 7.1. Nuevos campos en GameState.__init__
```python
# Olas y formaciones
self.formacion_actual = FORMACION_GRID
self.grupos_ola = []
self.ola_actual = 0
self.timer_transicion_ola = 0
self.olas_pendientes = False

# Eventos de nivel
self.eventos_nivel = []
self.nivel_eventos_activos = []
self.nivel_inicio_timer = 0
self.primera_muerte_nivel = False
self.enemigos_iniciales_nivel = 0
```

### 7.2. Modificar `resetear_progreso_sesion`
Agregar reseteo de los campos de olas/eventos.

---

## 8. Notificaciones y Audio

### 8.1. Notificaciones (sistema_notificaciones.py)
No requiere cambios. Usar `notificaciones.agregar()` para:
- "PREPARANDO SIGUIENTE OLA" (NEON_CIAN)
- "¡REFUERZOS ENEMIGOS!" (NEON_ROJO)
- "¡ALARMA ACTIVADA! Velocidad enemiga aumentada" (NEON_AMARILLO)
- "CLIMA CAMBIADO: [tipo]" (NEON_BLANCO)
- "ÚLTIMO EMPEÑO: ¡KAMIKAZES ACERCÁNDOSE!" (NEON_ROJO)
- "COMANDANTE DETECTADO" (NEON_PURPURA)

### 8.2. Audio (audio.py)
No requiere cambios estructurales. Usar `audio.play()` para eventos:
- `'alarm'` al activar evento alarma.
- `'reinforcement'` al spawnear refuerzos.
- `'wave_clear'` al completar ola.
- Usar pistas de música existentes.

---

## 9. Validación y Pruebas

### 9.1. Pruebas manuales
1. Iniciar nivel 1: debe mostrar 1 ola en formación grid.
2. Nivel 8: debe mostrar 2 olas, formación aleatoria entre grid/línea/escalonada.
3. Nivel 16: debe mostrar 3 olas.
4. Nivel 10: debe ir directo a jefe, sin sistema de olas.
5. Modo esquiva: no debe activar sistema de olas/eventos.
6. Evento refuerzo: matar 50% de enemigos debe spawnear grupo extra.
7. Evento alarma: primera muerte debe aumentar velocidad enemigos.
8. Comandante: enemigos cercanos deben moverse más rápido.
9. Protector: enemigos detrás deben recibir menos daño.
10. Transición de ola: esperar 2.5s, siguiente ola aparece.

### 9.2. Regresión
- Verificar que modos especiales funcionan igual.
- Verificar que jefe de nivel 10 funciona igual.
- Verificar que mini-jefe cada 5 niveles sigue apareciendo.

---

## 10. Riesgos y Mitigaciones

| Riesgo | Mitigación |
|--------|-----------|
| Rendimiento con muchos enemigos | Limitar enemigos por ola a `max(12, 6 + nivel // 2)` |
| Complejidad de código en `alien.py` | Separar lógica en funciones pequeñas bien documentadas |
| Desbalance por buffs de comandante | Escalar buffs según nivel, limitar radio de influencia |
| Eventos que rompan flujo de nivel | Solo eventos de refuerzo/alarma en niveles 4+ |
| Incompatibilidad con modos | Guardias explícitos en `iniciar_nivel` |

---

## 11. Orden de Implementación Recomendado

1. Agregar campos a `game_state.py`
2. Agregar constantes de formación a `constantes.py`
3. Modificar `inicializar_enemigos` para soportar formaciones y grupos
4. Implementar `actualizar_transicion_olas`
5. Implementar eventos de nivel
6. Agregar enemigos de cooperación
7. Modificar loop principal en `main.py`
8. Ajustar pacing y notificaciones
9. Probar en niveles 1, 8, 16, 10, y modos especiales
