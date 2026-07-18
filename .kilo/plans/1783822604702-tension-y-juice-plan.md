# Plan: Arte local — Explosiones (sprite sheets) + pulido de la nave

## Contexto / alcance acordado
- **El jefe se difiere para otra ocasión.** Se trabaja SOLO con assets que YA existen
  localmente (sin ir al cyber). Dos frentes:
  1. **Explosiones con sprite sheets** ya presentes en el repo.
  2. **Pulido de la nave del jugador** (corregir un bug de init).
- Estilo coherente: Kenney / Foozle "Void" top-down sci-fi (los enemigos ya son de ahí).

## Hechos verificados en el código / assets
- **Sprite sheets de destrucción YA EXISTEN** (tiras de fotogramas), medidos:
  - `sprites/enemigos_nivel_1-35/Kla'ed/Destruction/PNGs/Kla'ed - Dreadnought - Destruction.png` = **1536×128** → tira horizontal de **12 frames** (128×128 c/u).
  - `Kla'ed - Fighter - Destruction.png` = **576×64** → **9 frames** (64×64).
  - Equivalentes en `enemigos_nivel_36-65/Nairan/...` y `enemigos_nivel_66-100/Nautolan/...`
    (mismas proporciones por facción).
  - Estas tiras son la animación de explosión de cada nave ⇒ reutilizables como
    frames de `AnimacionDestruccion`.
- `AnimatedSprite` (`jugador.py:13`) auto-divide sheets, pero su detección solo prueba
  6/5/4/3/2 columnas ⇒ **NO sirve** para 9 ni 12 frames. Hay que dividir con conteo
  explícito (ver Fase C).
- **Nave del jugador** (`jugador.py`): ya carga el pack "Main Ship" con `sprites_daño`
  (Full/Slight/Damaged/Very damaged), `sprite_motor` y `sprite_escudo`, y `dibujar`
  (433) los usa con fallback a `c.SP_NAVE`. **BUG**: `self.sprite` se inicializa con un
  *directorio* como AnimatedSprite en loop (`preferred_paths`, 193-206) → animaría los 4
  estados de daño cíclicamente (incorrecto); luego lo sobreescribe `actualizar_sprite_daño`.
- `AnimacionDestruccion` (`animacion_destruccion.py`) ya está implementada e instanciada
  (`obtener_animaciones()` en main.py:87; `actualizar`/`dibujar` en el loop 739-740),
  pero **NADIE llama `.agregar()`** ⇒ hoy las muertes son solo partículas + SFX.
- SFX: `assets/sfx/explosion.wav`; `_snd('explosion')` (alien.py) / `audio.play('explosion')`
  (balas.py ya importa `audio`).

---

## FASE A — Nave del jugador: corregir init (jugador.py)
- En `__init__`, reemplazar el bloque `preferred_paths` (líneas 193-208) por inicializar
  `self.sprite = self.sprites_daño.get('full_health')` (ya cargado arriba en el bucle
  `daño_paths`, líneas 212-226). Si no hay ninguno, `self.sprite = None` (el `dibujar`
  ya cae a `c.SP_NAVE`).
- No tocar `dibujar` ni `actualizar_sprite_daño` (funcionan). Verificar que
  `sprite_motor` (Spritesheet de motores ya presentes) y `sprite_escudo` cargan bien.
- Resultado: la nave arranca en estado `full_health` correcto y se descarta el loop de dir.

## FASE B — Explosiones con los sheets locales (animacion_destruccion.py + balas.py/alien.py)
- Añadir helper (en `animacion_destruccion.py` o `utilidades.py`):
  `cortar_strip(ruta, n_frames)` → divide la imagen en `n_frames` rectángulos iguales por
  ancho y devuelve la lista de surfaces (cacheado por ruta+`n_frames` para no recortar
  por muerte).
- Mapa de frames por facción (derivar la facción del nivel con `obtener_rango_actual` de
  alien.py, igual que `SpriteEnemigo`):
  - Kla'ed: `Kla'ed - {TIPO} - Destruction.png`, **12 frames** (128×128).
  - Nairan: `Nairan - {TIPO} - Destruction.png`, **12 frames** (128×128).
  - Nautolan: `Nautolan Ship - {TIPO}.png`, **12 frames** (128×128).
  - Fallback genérico: si el tipo concreto no existe, usar `Fighter`/`Dreadnought`.
- `frames_explosion(rect, faccion, tipo)` → `cortar_strip(...)` y escalar cada frame al
  tamaño de `rect` (la caja del enemigo muerto). Compatible con
  `AnimacionDestruccion.agregar(frames, rect)`.
- Empalmar en las muertes (hoy solo partículas):
  - Enemigo común: `balas.py` muerte normal (~156) y misil/mini_misil (~130) → además de
    `spawn_particles`, llamar `obtener_animaciones().agregar(frames_explosion(...), rect)`
    y `audio.play('explosion')` (único SFX por muerte).
  - Asteroide: si aplica, reusar `Asteroid 01 - Explode` (aseprite) o partículas.
- Conservar partículas pequeñas en *impacto* (no en destrucción) para no recargar el look.
- (El jefe queda en código por ahora; cuando se implemente, se le añade su propia
  explosión grande con esta misma técnica.)

---

## Archivos afectados
- `jugador.py`: init de `self.sprite` (Fase A).
- `animacion_destruccion.py`: `cortar_strip` / `frames_explosion` (cache de frames).
- `balas.py`: muerte de enemigo → `obtener_animaciones().agregar(...)` + 1 SFX.
- `constantes.py` (opcional): `EXPLOSION_FRAMES = 12`, rutas base de destruction.
- Assets: **ninguno nuevo** (todo local).

## Riesgos y mitigaciones
- **Conteo de frames**: las tiras son 12 frames (128×128) para naves grandes y 9 para
  Fighter; usar conteo explícito (no la auto-detección de 6 de `AnimatedSprite`).
  Verificar dividiendo ancho/frame = entero exacto.
- **Escala por muerte**: cachear los frames recortados una vez y solo `smoothscale` al
  tamaño de `rect` en el `agregar` (el `AnimacionDestruccion` ya blitea los frames).
- **Doble SFX**: centralizar en un único `audio.play('explosion')` por muerte.
- **Performance**: al ser PC potente está bien; de todos modos cachear surfaces (no
  recortar por muerte). `convert_alpha()` al cargar.
- **Fallback**: si falta una tira concreta, usar `Fighter`/`Dreadnought` de la facción;
  si falta todo, conservar partículas (no romper).

## Validación
- `python3 -m py_compile` de los módulos tocados.
- `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 test_sanity.py` → SANITY OK.
- Headless: cargar una tira `Destruction` con `cortar_strip` y confirmar que devuelve
  12 surfaces de 128×128 (o 9 para Fighter) sin error.
- Headless: matar un enemigo y verificar `obtener_animaciones().animaciones` crece y se
  vacía tras unos frames (la animación termina y se remueve); confirmar 1 solo SFX.
- Prueba visual: explosiones con la tira del enemigo muerto; nave del jugador con el pack
  "Main Ship" y estados de daño correctos (sin loop de daño).

## Open questions
- ¿Escala de la explosión = tamaño del enemigo muerto, o un poco más grande (1.2×) para
  más impacto? (Recomendado: 1.0×–1.2× del `rect`.)
- ¿Mantener partículas además de la animación de explosión, o reemplazar del todo?
  (Recomendado: animación principal + pocas partículas de impacto.)
