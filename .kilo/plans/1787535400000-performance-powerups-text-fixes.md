# Performance optimization + powerup fixes + text/size cleanup

## Estado actual
Los bugfixes de limpieza (código muerto, transiciones, duplicación alien.py, singleton notificaciones) ya están aplicados y compilan. P0-P2 del plan anterior están implementados. Ahora quedan pendientes:
1. Ráfaga de velocidad segundos después de iniciar nivel
2. Lentitud al entrar a modo 1 vida
3. Enemigos invisibles
4. Enemigo laser no hace daño

---

## Issues confirmados

### 1. Lag al iniciar nivel con 1 vida

El lag NO es específico de `vidas=1`, pero el usuario lo percibe ahí porque la viñeta roja añade trabajo visual extra inmediato. Las causas reales son:

**A. `recrear_superficies()` en `core/renderer.py:22-35`**
- Hace 16 `base.copy()` de una superficie full-screen (1000×900 ≈ 3.4 MB cada una ≈ 54 MB en un solo frame)
- Se ejecuta en `__init__` y cada vez que cambia `RENDER_SCALE`
- Fix: pre-renderizar solo cuando `RENDER_SCALE` realmente cambie, con un flag `_vinieta_roja_dirty`

**B. `obtener_sistema_powerups()` en `core/game.py:975`**
- Se llama cada frame en `_render_juego()`
- En la primera llamada construye `SpritesPowerups()` y carga todos los sprites de powerups desde disco
- Fix: inicializar `self.sistema_powerups_sprites` una sola vez en `Game.__init__()`, no en el render loop

**C. `alien.inicializar_enemigos()` en `core/game.py:221`**
- Cruzar límite de rango de sprites (nivel 35→36, 65→66) dispara `cargar_sprites()` con decenas de `pygame.image.load()` + `smoothscale()`
- No es evitable sin async loading, pero se puede mitigar con un mensaje de carga
- Fix: mostrar un frame de "CARGANDO..." antes de `inicializar_enemigos()` cuando se detecta cambio de rango

### 2. Powerups que no funcionan

**A. Handlers faltantes en `systems/powerup_system.py`**
- `POWERUP_HANDLERS` no tiene entradas para `"rockets"`, `"zapper"`, `"big_space_gun"`
- Si se spawnea uno de estos powerups, `activar()` hace partículas pero nunca cambia `state.arma_actual`

**B. Sprites faltantes en `sprites_powerups.py`**
- `MAPEO_POWERUPS` no tiene entradas para `"rockets"`, `"zapper"`, `"big_space_gun"`

**C. Drop tables en `balas.py:252,270`**
- Solo dropean `"homing", "misil", "escudo", "triple_shot", "speed_boost", "motor_*"`
- Las armas del skill tree (`auto_cannon`, `rockets`, `zapper`, `big_space_gun`) NUNCA caen como powerup en juego normal

**D. Bug de ammo en `systems/powerup_system.py`**
- `_activar_auto_cannon()`: suma `municion_auto_cannon` siempre, pero solo activa el arma si `habilidades.arma_auto_cannon` es True. Si el skill está bloqueado, el jugador recibe ammo inútil.
- `_manejar_misil()`: suma `municion_misil` siempre, pero solo activa `big_space_gun` si el skill está desbloqueado.

**E. Hotkeys funcionan pero powerup pickup no**
- `K_3`/`K_4`/`K_5`/`K_6` en `core/game.py:462-473` SÍ asignan `state.arma_actual` correctamente
- Pero si el powerup no existe en el drop table ni en los handlers, el jugador no puede obtener estas armas en juego normal

### 3. Texto y tamaños

**A. `galeria.py` — desborde vertical**
- `GaleriaFaccion.dibujar()`: `item_alto = 150` fijo, texto largo se desborda
- `GaleriaNave.dibujar()`: `item_alto = 260` fijo, mismo problema
- `GaleriaEventos.dibujar()`: `item_alto = 180` fijo

**B. `hud.py` — slots hardcodeados**
- `_dibujar_ranuras()`: offsets fijos asumen panel de 200 px exactos
- Si `MARGEN_X` cambia, los slots se salen del panel

---

## Plan de implementación

### P0 — Optimización de startup (renderer + powerup sprites)

**`core/renderer.py`:**
1. Agregar flag `_vinieta_roja_dirty = True` en `__init__`
2. En `recrear_superficies()`, solo reconstruir `_vinieta_roja_var` si `_vinieta_roja_dirty` es True o cambió `RENDER_SCALE`
3. Setear `_vinieta_roja_dirty = False` después de construir
4. Exponer método `marcar_sucio()` para llamar desde `apply_settings` cuando cambie `RENDER_SCALE`

**`core/game.py`:**
1. En `Game.__init__()`, agregar: `self.sistema_powerups_sprites = obtener_sistema_powerups()`
2. En `_render_juego()`, reemplazar `obtener_sistema_powerups()` por `self.sistema_powerups_sprites`
3. En `iniciar_nivel()`, antes de `alien.inicializar_enemigos()`, detectar si `nivel % 35 == 0` o `nivel % 65 == 0` y mostrar frame de carga

### P1 — Reparar powerups de armas

**`sprites_powerups.py`:**
1. Agregar entradas en `MAPEO_POWERUPS` para `"rockets"`, `"zapper"`, `"big_space_gun"` (usar sprites existentes o placeholders)

**`systems/powerup_system.py`:**
1. Agregar handlers en `POWERUP_HANDLERS` para `"rockets"`, `"zapper"`, `"big_space_gun"`
2. Cada handler debe: setear `state.arma_actual`, activar el arma, y setear munición inicial
3. Corregir `_activar_auto_cannon()`: solo sumar munición si `habilidades.arma_auto_cannon` está desbloqueado
4. Corregir `_manejar_misil()`: solo sumar munición si `habilidades.arma_big_space_gun` está desbloqueado
5. Para armas no desbloqueadas: dropear como powerup pero mostrar "BLOQUEADO" en HUD

**`balas.py`:**
1. En ambos `random.choice([...])` de drop tables (líneas 252 y 270), agregar las armas desbloqueadas
2. Usar `getattr(state, 'habilidades', ...)` o pasar info de skills para filtrar drops

### P2 — Corrección de texto y tamaños

**`galeria.py`:**
1. Reemplazar `item_alto` fijo por cálculo dinámico basado en `F_HUD.alto()` + wrapping
2. En `GaleriaFaccion`, `GaleriaNave`, `GaleriaEventos`: calcular altura por item según contenido real

**`hud.py`:**
1. Hacer `_dibujar_ranuras()` relativo al `self.ancho_panel` en vez de offsets fijos
2. Centrar slots dentro del panel disponible

### P3 — Optimizaciones adicionales

**`core/renderer.py`:**
1. Cachear vignette normal (ya lo hace `utilidades.get_vignette()`, verificar que no se re-llame innecesariamente)
2. En `dibujar_vinieta_roja()`, saltar completamente si `state.efectos_intensidad <= 0` (ya lo hace)

**`alien.py`:**
1. En `cargar_sprites()`, solo hacer `pygame.transform.smoothscale` una vez por tipo y cachear por tamaño

---

## Issues confirmados (ronda 2)

### 4. Ráfaga de velocidad segundos después de iniciar nivel

**Causa raíz:** `core/game.py:889`
```python
dt = self.reloj.tick(60) / 1000.0
```
`reloj.tick(60)` devuelve ms desde el último frame. Si un frame anterior tuvo un pico de carga (sprites, `inicializar_enemigos`, loading frame), el siguiente `dt` es muy grande y **toda la lógica se multiplica por ese dt**: nave, enemigos, balas, clima, partículas. Eso produce la aceleración repentina.

- No hay clamp de `dt` en ningún lado del bucle principal.
- En `_actualizar_logica_juego()` se usa `dt` para movimiento de nave (`jugador.py:406`), enemigos (`alien.py`), balas (`balas.py:143`), clima (`climate_system.py`), etc.

**Fix:** Clamp `dt` a un máximo seguro en `core/game.py:889`:
```python
dt = min(self.reloj.tick(60) / 1000.0, 0.05)  # cap 50 ms ≈ 20 FPS mínimo
```

### 5. Lentitud al entrar a modo 1 vida

**Causa raíz:** Cuando `vidas <= 1`, `_render_juego()` dibuja **dos viñetas full-screen** cada frame:
- `dibujar_vinieta()` → `get_vignette()` cached + blit
- `dibujar_vinieta_roja()` → pre-render + blit

En hardware integrado, dos blits full-screen con alpha pueden bajar FPS noticeablemente. Además, el frame de carga agregado en niveles 36/66 añade un `pygame.display.flip()` extra justo al cambiar de nivel.

**Fix A:** Dibujar solo la viñeta roja cuando `vidas <= 1` (ya incluye oscurecimiento), saltar la viñeta normal en ese caso.

**Fix B:** El frame de carga ya está implementado pero hay que asegurar que no se superponga con el fade-in del nivel.

### 6. Algunos enemigos invisibles

**Causa raíz:** El enemigo `laser` no tiene sprite propio visible en `_PROYECTIL_ENEMIGO` (`balas.py:32-43`). Sus balas son del tipo `"laser"` pero `dibujar_balas()` solo busca sprites en `_PROYECTIL_STRIP` y `_PROYECTIL_ENEMIGO`. Como `"laser"` no está en ninguno de los dos, las balas del laser nunca se dibujan → el enemigo parece invisible o inofensivo.

Además, en `alien.py:1424-1426`, si `sistema_sprites.obtener_sprite(datos.tipo)` devuelve `None` (sprite no cargado), el enemigo no se dibuja en absoluto.

**Fix A:** Agregar entrada `"laser"` en `_PROYECTIL_ENEMIGO` con un sprite de proyectil visible.

**Fix B:** Verificar que el sprite `Frigate` exista en todas las facciones (Kla_ed, Nairan, Nautolan). Si falta en alguna, el enemigo `laser` será invisible en esos niveles.

### 7. Enemigo laser no hace daño

**Causa raíz:** Hay dos problemas:

**A.** Las balas del laser (`tipo="laser"`) hacen 2 de daño en `balas.py:350`, pero **no tienen sprite** (ver issue 6). El jugador no ve el proyectil y percibe que no hace daño.

**B.** El rayo visual del laser (`alien.py:1460-1478`) es solo decorativo. No tiene detección de colisiones. El daño real viene de las balas, pero al ser invisibles el jugador no las esquiva.

**Fix:** Hacer que el rayo visual del laser también haga daño por contacto continuo, además de las balas. Esto le da al jugador feedback visual claro de cuándo está en la zona de peligro.

---

## Plan de implementación

### P0 — Clamp dt y evitar ráfagas de velocidad

**`core/game.py:889`:**
```python
dt = min(self.reloj.tick(60) / 1000.0, 0.05)
```

**`core/game.py` — loading frame:**
- El frame de carga ya existe, pero hay que asegurar que no se llame cuando no es necesario (solo en niveles 36 y 66, no en cada nivel).

### P1 — Viñeta roja optimizada para 1 vida

**`core/renderer.py:54-65`:**
- Cuando `vidas <= 1`, dibujar solo `dibujar_vinieta_roja()` y saltar `dibujar_vinieta()` (la roja ya incluye oscurecimiento + pulso).
- Esto reduce de 2 blits full-screen a 1 cuando el jugador está en modo crítico.

### P2 — Laser: balas visibles + daño del rayo

**`balas.py`:**
1. Agregar `"laser"` en `_PROYECTIL_ENEMIGO` con un sprite de proyectil rojo delgado.
2. Verificar que `dibujar_balas()` dibuje correctamente el sprite del laser.

**`alien.py`:**
1. En el bloque de dibujo del laser (líneas 1460-1478), además del rayo visual, hacer detección de colisión del `laser_rect` contra `nave_rect`.
2. Si colisiona y el jugador no tiene escudo/invencibilidad, aplicar daño continuo con cooldown (`daño_cooldown` en `ctrl`).
3. El daño del rayo debe ser menor que el de las balas (ej: 1 cada 0.5s) para no ser instantáneo pero sí peligroso.

### P3 — Verificar sprites faltantes

**`alien.py`:**
1. En `cargar_sprites()`, loguear o acumular sprites faltantes por facción/tipo para identificar cuáles faltan.
2. Si un sprite base falla, usar un fallback de pixel-art desde `constantes.py` en vez de dejar el enemigo invisible.

---

## Validación

```bash
# Compilación
python3 -m py_compile core/game.py core/renderer.py alien.py balas.py systems/powerup_system.py sprites_powerups.py hud.py galeria.py skill_tree.py game_state.py utilidades.py constantes.py

# Verificar clamp dt
grep -n "reloj.tick(60)" core/game.py

# Verificar laser en drop tables y proyectiles
grep -n '"laser"' balas.py alien.py

# Verificar que laser tiene sprite
grep -n "laser.*Frigate\|Frigate.*laser" alien.py
```

## Riesgos

- **P0**: Clamp dt muy agresivo (< 0.02) haría que el juego se sienta "a cámara lenta" en equipos lentos. 0.05 es un equilibrio probado.
- **P1**: Dibujar solo la viñeta roja en modo crítico puede perder el efecto de viñeta normal. Aceptable porque la roja ya incluye oscurecimiento.
- **P2**: El daño por rayo continuo puede ser muy fuerte si no se limita. Usar cooldown de 500ms y daño=1.
- **P3**: Acumular sprites faltantes puede consumir memoria. Usar un set en vez de una lista.

## Decisión tomada: Opción A

**¿Qué debe pasar cuando el jugador recoge un powerup de arma que aún no desbloqueó en el skill tree?**
→ **Opción A**: El powerup se guarda en `ranuras_powerups` como pending y se activa automáticamente al desbloquear el skill.

**Implementación de Opción A:**
1. En `systems/powerup_system.py`, al activar un powerup de arma:
   - Si `habilidades.[arma]` está desbloqueado: activar inmediatamente
   - Si no está desbloqueado: guardar en `ranuras_powerups` con flag `bloqueado=True`
2. En `habilidades.py`, al desbloquear un arma:
   - Llamar a `sistema_powerups.activar_pendientes(habilidades)` para activar cualquier powerup pendiente
3. En `hud.py`, mostrar ranuras bloqueadas con icono de candado y tooltip "Desbloquear en árbol de habilidades"

---

## Open question (para resolver antes de implementar)

Ninguna pendiente. El plan está listo para implementar.
