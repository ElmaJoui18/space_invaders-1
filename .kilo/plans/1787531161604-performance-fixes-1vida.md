# Performance fixes — lag con 1 vida y optimizaciones generales

## Problema reportado
Lag noticeable cuando `state.vidas <= 1`. El usuario percibe baja de FPS específicamente en esa condición.

## Diagnóstico

### Causa principal (P0) — Viñeta roja en `core/renderer.py:52-61`
```python
pulso = 0.5 + 0.5 * math.sin(ta / 320)  # cambia cada frame
alpha = int(120 * pulso * state.efectos_intensidad)  # cambia cada frame
if alpha != self._vinieta_alpha_prev:
    self.superficie_vinieta_roja.set_alpha(alpha)  # FULL-SCREEN set_alpha — CARO
    self._vinieta_alpha_prev = alpha
pantalla.blit(self.superficie_vinieta_roja, (0, 0))  # blit full-screen cada frame
```
- `set_alpha()` sobre una superficie de ~2M píxeles (1920×1080) con per-pixel alpha cada frame.
- Sumado a la viñeta normal (`dibujar_vinieta`) que también hace blit full-screen cada frame.
- Resultado: 2 blits full-screen por frame + 1 `set_alpha()` full-surface por frame solo cuando `vidas <= 1`.

### Causas secundarias

**P1 — Copia de niebla cada frame (`core/game.py:959`)**
```python
niebla_copy = self.renderer.superficie_niebla.copy()  # superficie full-screen NUEVA cada frame
niebla_copy.set_alpha(...)
sj.blit(niebla_copy, (0, 0))
```
`Surface.copy()` de una superficie full-screen es extremadamente costoso (alloc + memcpy de ~8 MB por frame).

**P2 — Escalado full-screen durante shake (`core/renderer.py:36-41`)**
```python
pantalla.blit(pygame.transform.scale(sj, (c.ANCHO, c.ALTO)), (offx, offy))
```
Cuando hay screen shake, incluso con `RENDER_SCALE = 1.0`, se escala la superficie completa cada frame. Crea una superficie temporal de ~8 MB por frame.

**P3 — Asignación de listas en partículas y damage numbers (`core/game.py:699-716`)**
Se crea una lista nueva `vivas` cada frame. Con muchos elementos, genera presión de GC.

## Plan de fixes

### P0 — Viñeta roja: pre-renderizar variantes de alpha (4 archivos, 0 cambios de lógica)
**Archivo:** `core/renderer.py`

1. En `__init__` o `recrear_superficies`, pre-renderizar N variantes de `superficie_vinieta_roja` (ej: 16 niveles de alpha: 0, 8, 16, ..., 120).
2. En `dibujar_vinieta_roja`, seleccionar la variante pre-renderizada más cercana al alpha calculado. Eliminar `set_alpha()` del loop de juego.
3. El `blit` se mantiene, pero sin `set_alpha()` previo.

**Criterio de aceptación:** `set_alpha()` de la viñeta roja NO se llama dentro del loop de juego (solo en setup).

### P1 — Niebla: eliminar `.copy()` cada frame
**Archivo:** `core/game.py:957-961`

Opción A (barata): crear una segunda superficie `superficie_niebla_aux` en `recrear_superficies` y hacer `set_alpha()` sobre ella cada frame (sin alloc).
Opción B (mejor): pre-renderizar niebla a varios niveles de alpha, seleccionar closest.

**Criterio de aceptación:** no se llama a `.copy()` en el loop de render.

### P2 — Screen shake: evitar escala innecesaria cuando RENDER_SCALE = 1.0
**Archivo:** `core/renderer.py:36-41`

```python
def volcar_a_pantalla(self, pantalla, sj, offx, offy):
    pantalla.fill((0, 0, 0))
    if sj is pantalla:
        return  # ya estaba en pantalla directa
    if c.RENDER_SCALE >= 1.0:
        pantalla.blit(sj, (offx, offy))  # sin escala
    else:
        pantalla.blit(pygame.transform.scale(sj, (c.ANCHO, c.ALTO)), (offx, offy))
```

**Criterio de aceptación:** cuando `RENDER_SCALE >= 1.0` y hay shake, NO se crea superficie temporal de escala.

### P3 — Partículas y damage numbers: filtrar in-place
**Archivo:** `core/game.py:699-716`

En vez de crear lista `vivas` nueva, filtrar `state.particulas` y `state.damage_numbers` in-place con swap-and-pop o `remove()` en reverse. Reduce alloc de listas por frame.

**Criterio de aceptación:** no se asigna `state.particulas = vivas` ni `state.damage_numbers = vivos` en el loop.

## Orden de implementación
P0 → P1 → P2 → P3 (de mayor a menor impacto).

## Validación
1. `python3 -m py_compile core/renderer.py core/game.py`
2. Con `SDL_VIDEODRIVER=dummy`, arrancar juego, bajar a 1 vida, medir FPS con `time.perf_counter()` en `_render_juego`.
3. Confirmar que `set_alpha()` de viñeta roja no aparece en el traceback de profiling.
4. Confirmar que `.copy()` de niebla no aparece en el traceback.
