# Plan: Sprites de nave — mecánicas para explotar assets

## Estado actual
- **En uso:** 4 bases de daño (Full/Slight/Damaged/Very), 1 spritesheet de motor (Base Engine fallback), 1 escudo (Invincibility), pickup icons en `sprites/extras/`.
- **Sin usar directo por jugador:** 4 armas montadas (`Weapons/PNGs/`), 4 proyectiles (`Main ship weapons/PNGs/`), 3 escudos adicionales (Round/Front/Front+Side), 4 tipos de motor con Idle/Powering, 1 diseño alternativo (aseprite, sin PNG).

## Objetivo
Implementar mecánicas que hagan uso de los PNGs ya presentes en `sprites/nave` sin descargar assets nuevos. Motor: **cosmética pura** (ruta A), sin cambios en estadísticas.

## Tareas detalladas

### 1. Proyectiles con sprite (`balas.py`)
**Archivos:** `balas.py`, opcionalmente `constantes.py`
**Cambios:**
- Cargar en `AnimatedSprite` (cortando strip manual) o como `pygame.Surface` estática desde `sprites/nave/Main ship weapons/PNGs/`:
  - `normal` -> `Auto cannon bullet.png` (128x32, 4 frames)
  - `misil` / `mini_misil` -> `Rocket.png` (96x32, 3 frames)
  - `homing` -> `Zapper.png` (256x32, 8 frames)
  - `concentrado` -> `Big Space Gun.png` (320x32, 10 frames)
- Reemplazar la superficie coloreada actual (`NEON_AMARILLO`/`NEON_ROSA`/`NEON_CIAN`) en `balas.py:dibujar_balas()` por el frame correspondiente rotando según tiempo.
- Cachear surfaces/frames por clave `(tipo_bala, tam)` para no recargar.
- Si un tipo no carga, fallback al color actual (no romper).

### 2. Overlay de arma montada (`jugador.py`)
**Archivos:** `jugador.py`
**Cambios:**
- En `Nave.__init__()`, cargar `Main Ship/Weapons/PNGs/*.png` en un dict `self.sprites_arma_visual`:
  - `Auto Cannon.png` (336x48)
  - `Rockets.png` (816x48)
  - `Zapper.png` (672x48)
  - `Big Space Gun.png` (576x48)
- Cada PNG es un spritesheet horizontal de 48px de alto; usar `cortar_strip` para obtener frames.
- En `Nave.dibujar()`, después de dibujar el fuselaje y antes de los cañones laterales:
  - Mapear `state.arma_activa` (o el powerup activo desde `state`) a un sprite de arma montada.
  - Blitear el frame correspondiente (frame 0 si no es animado) con blend `BLEND_ADD` o normal.
- Offset de blit: centrado en `(self.x + NAVE_A/2, self.y + NAVE_B*0.3)` con alpha.
- Si `arma_activa` es None, no dibujar overlay.

### 3. Escudos diferenciados (`sprites_powerups.py`, `balas.py`, `jugador.py`)
**Archivos:** `sprites_powerups.py`, `balas.py`, `jugador.py`
**Cambios:**
- **`sprites_powerups.py`**: ampliar `MAPEO_POWERUPS`:
  ```python
  'escudo': 'Invincibility Shield',
  'escudo_front': 'Front Shield',
  'escudo_sides': 'Front and Side Shield',
  'escudo_round': 'All around shield',
  ```
  Rutas en `sprites/extras/Shield Generators/PNGs/Pickup Icon - Shield Generator - {nombre}.png`.
- **`jugador.py` (sprites de escudo)**: cargar además de `Invincibility Shield.png`:
  - `Main Ship - Shields - Front Shield.png`
  - `Main Ship - Shields - Front and Side Shield.png`
  - `Main Ship - Shields - Round Shield.png`
  Usar `AnimatedSprite` si tienen múltiples frames, sino como Surface estática.
- **`jugador.py (dibujar)`**: según `state.tipo_escudo` o `state.escudo_activo`, dibujar el sprite de escudo correspondiente en lugar de solo `Invincibility Shield`. Alinear:
  - `Invincibility`: burbuja completa centrada.
  - `Round`: burbuja completa centrada (misma posición).
  - `Front`: arco frontal sobre la nave.
  - `Front and Side`: arco frontal + laterales.
- **`balas.py`**: modificar `_procesar_colisiones_bala_enemigo` (o equivalente):
  - Si `state.escudo_activo o state.escudo_absoluto_activo`:
    - `Round`/`All around`/`Invincibility`: bloquea todas las direcciones (actual).
    - `Front`: bloquea solo si la bala viene de arriba (`ec.rect.centery > nave.centery`).
    - `Front and Side`: bloquea si viene de arriba o laterales, no desde abajo.
  - Al bloquear: reproducir SFX de bloqueo + partículas pequeñas + destruir bala enemiga.
- **Nuevos powerups**: agregar spawn de `escudo_front`, `escudo_sides`, `escudo_round` en `main.py` (misma lógica que `escudo` actual).
- **HUD**: mostrar en el panel izquierdo el tipo de escudo activo con el pickup icon correspondiente.

### 4. Motor diferenciado (cosmético puro) (`jugador.py`)
**Archivos:** `jugador.py`
**Cambios:**
- En `Nave.__init__()`, cargar spritesheets de motores desde `sprites/nave/Main Ship/Main Ship - Engine Effects/PNGs/`:
  - `Base Engine - Spritesheet.png` (fallback, 4 frames)
  - `Burst Engine - Spritesheet.png`
  - `Big Pulse Engine - Spritesheet.png`
  - `Supercharged Engine - Spritesheet.png`
  - Estados idle alternativos: `Idle.png` por tipo (si no hay spritesheet, usar idle como frame único).
- En `Nave.dibujar()`, usar el spritesheet correspondiente al `tipo_motor` almacenado en `state` o `jugador`:
  - Si `tipo_motor` no está seteado, usar `Base Engine` (compatibilidad).
  - Cambiar a `Powering` si `state.speed_boost_activo` está activo (cualquier motor).
- Add en `tienda.py` o `sprites_powerups.py`: pickup de motor como powerup temporal (`speed_boost` ya existe, reusar) o items de tienda permanentes.
  - Opción recomendada: powerups temporales que cambian `state.tipo_motor` por 10-15s, con pickup icon en `sprites/extras/Engines/PNGs/`.
- No modificar velocidad, dash ni cooldowns. Solo sprite.

## Validación
- `python test_sanity.py`
- `py_compile` sobre `balas.py`, `jugador.py`, `sprites_powerups.py`
- Juicio visual: proyectiles con sprite correcto por tipo, overlay de arma visible sobre fuselaje, escudo se dibuja según tipo y bloquea según dirección, motor cambia sprite al recoger powerup.

## Riesgos
- `All around shield` en extras vs `Round Shield` en nave: se resuelve mapeando ambos nombres al mismo concepto en código.
- Fighter Design queda fuera por no tener PNG exportado.
- Escudos con animación: si los PNGs son estáticos, se dibujan como frame único (sin loop).
- Motores: si no se asigna `tipo_motor`, se mantiene `Base Engine` como default (backward-compatible). 
