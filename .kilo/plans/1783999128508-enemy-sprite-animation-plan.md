# Enemy Sprite & Animation System Plan

## Current State

- `alien.SpriteEnemigo` loads base/destruction/engine/shield/weapon sprites per level range.
- `alien.dibujar_enemigos` draws static base sprites with simple procedural effects (laser, shield for `shielder`, health bars).
- Player uses `jugador.AnimatedSprite` for engines, shields, and damage states.
- Bullets use `cortar_strip` + time-based frame selection for animation.
- Destruction uses `animacion_destruccion.AnimacionDestruccion`.

## Design Decisions

### 1. Animation Strategy
- **Base sprites**: Single-frame images → add **procedural movement animations** (bob, tilt, shadow) rather than frame-based.
- **Destruction**: Already sprite-sheet based → keep existing `cortar_strip` + `AnimacionDestruccion`.
- **Engines/Weapons/Shields**: Single-frame → add **time-based alpha/glow pulsing** and **brief flash states**.
- New animated sprite sheets can be added later by extending `SpriteEnemigo` with frame caches.

### 2. Animation State Storage
- Extend each `Enemy`'s `ctrl` dict with:
  - `anim_timer` – random offset per enemy so they don't bob in sync.
  - `shoot_flash_timer` – timestamp until which a weapon flash is visible.
  - `shield_anim_timer` – per-enemy phase offset for shield pulsing.
- No new data structures; uses existing `ctrl` dict to avoid changing `Enemy` dataclass.

### 3. Modularity for New Enemy Types
- Keep `MAPEO_SPRITES` / `MAPEO_NAIRAN` / `MAPEO_NAUTOLAN` as the single source of truth for type → sprite name.
- Add a `SPRITE_ANIM_CONFIG` dict mapping type to animation parameters (bob amplitude, tilt factor, engine offset, etc.).
- `dibujar_enemigos` reads config and applies effects generically; type-specific visuals remain in explicit branches.

## Implementation Steps

### Step 1: Add animation config to `alien.py`
Add a `SPRITE_ANIM_CONFIG` dict:
```python
SPRITE_ANIM_CONFIG = {
    "comun": {"bob": 2, "tilt": 0.15, "engine_offset": 4},
    "torreta": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "zigzag": {"bob": 3, "tilt": 0.2, "engine_offset": 4},
    "bomber": {"bob": 1.5, "tilt": 0.1, "engine_offset": 6},
    "fantasma": {"bob": 1, "tilt": 0.05, "engine_offset": 0},
    "kamikaze": {"bob": 2.5, "tilt": 0.25, "engine_offset": 4},
    "tanque": {"bob": 1, "tilt": 0.05, "engine_offset": 8},
    "sniper": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "shielder": {"bob": 1, "tilt": 0.08, "engine_offset": 4},
    "assassin": {"bob": 2, "tilt": 0.2, "engine_offset": 4},
    "swarm": {"bob": 3, "tilt": 0.3, "engine_offset": 2},
    "destroyer": {"bob": 0.5, "tilt": 0.03, "engine_offset": 10},
    "laser": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "comandante": {"bob": 1, "tilt": 0.08, "engine_offset": 6},
    "francotirador_apoyo": {"bob": 0, "tilt": 0, "engine_offset": 0},
    "protector": {"bob": 1, "tilt": 0.06, "engine_offset": 6},
}
```
Default: `{"bob": 1.5, "tilt": 0.1, "engine_offset": 4}`.

### Step 2: Initialize animation timers in enemy creation
In `_generar_grupo` and `_inicializar_enemigos_clasicos`, add:
```python
datos.ctrl.setdefault("anim_timer", random.uniform(0, math.tau))
```
This ensures each enemy has a unique animation phase.

### Step 3: Extend `SpriteEnemigo` to cache scaled engine/shield/weapon frames
Add `_escalar_y_cachear` helper and caches:
- `_motor_scaled_cache[(tipo, w, h)]` → list[Surface]
- `_escudo_scaled_cache[(tipo, w, h)]` → list[Surface]
- `_arma_scaled_cache[(tipo, w, h)]` → list[Surface]

Load weapon/engine/shield as `AnimatedSprite`-compatible strips (use `cortar_strip` if wide).

### Step 4: Update `dibujar_enemigos` in `alien.py`
Replace current drawing with:

```python
def dibujar_enemigos(pantalla, ta):
    sistema_sprites = obtener_sistema_sprites()
    config = SPRITE_ANIM_CONFIG

    for datos in state.enemigos:
        rect_e = datos.rect
        cfg = config.get(datos.tipo, config.get("comun", {}))
        ctrl = datos.ctrl

        # 1. Animation phase
        anim_t = ctrl.get("anim_timer", 0)
        bob_y = math.sin(ta / 400 + anim_t) * cfg.get("bob", 1.5)
        tilt = math.cos(ta / 600 + anim_t) * cfg.get("tilt", 0.1) * datos.vx

        # 2. Engine effect (underneath)
        motor_sprite = sistema_sprites.sprites_motor.get(datos.tipo)
        if motor_sprite:
            # pulsing alpha
            alpha_m = int(180 + 75 * math.sin(ta / 180 + anim_t))
            # draw centered under enemy
            ...

        # 3. Base sprite with bob/tilt
        draw_rect = rect_e.move(0, int(bob_y))
        if tilt:
            # rotate sprite slightly based on tilt
            ...
        sistema_sprites.dibujar_sprite(pantalla, datos.tipo, draw_rect, ...)

        # 4. Weapon flash (if recently shot)
        shoot_timer = ctrl.get("shoot_flash_timer", 0)
        if ta < shoot_timer:
            arma_sprite = sistema_sprites.sprites_arma.get(datos.tipo)
            if arma_sprite:
                # draw muzzle flash
                ...

        # 5. Shield (shielder type or escudo_active)
        if datos.tipo == "shielder" and ctrl.get("shield_active", False):
            escudo_sprite = sistema_sprites.sprites_escudo.get(datos.tipo)
            if escudo_sprite:
                alpha_s = int(100 + 50 * math.sin(ta / 200 + ctrl.get("shield_anim_timer", 0)))
                ...
            else:
                # fallback procedural
                ...

        # 6. Health bar (unchanged)
        ...
```

### Step 5: Trigger weapon flash on shoot
In `actualizar_enemigos`, when an enemy fires:
```python
datos.ctrl["shoot_flash_timer"] = ta + 120  # 120ms flash
```

### Step 6: Shield destruction visual
When a shielder's shield drops, spawn a brief shield-break animation:
```python
if was_active and not ctrl.get("shield_active", False):
    # spawn shield break particles / flash
    u.spawn_particles(datos.rect.centerx, datos.rect.centery, 8, -3, 3, -3, 3, 15, 25, c.NEON_CIAN)
```

### Step 7: Enemy bullet sprite support (optional)
If enemy weapon sprites exist (e.g., `Nautolan - Wave.png`), extend `balas.py`:
- Add `_PROYECTIL_ENEMIGO_STRIP` mapping.
- Use scaled frames for enemy bullets when available.
- Fallback to current geometric shapes.

## Memory Efficiency
- All animated frames cached in `SpriteEnemigo` instance (already global singleton).
- Scaled frames cached in dicts keyed by `(tipo, w, h)`.
- Engine/shadow/glow surfaces reused across frames (only alpha changes).
- No per-frame allocation in hot loop.

## Validation
1. Run `python3 -m py_compile main.py alien.py balas.py jugador.py`.
2. Start game, verify enemies bob/tilt, engines pulse, shields animate, weapon flashes appear on shoot.
3. Verify destruction animations still work.
4. Verify level transitions reload sprites correctly.
5. Check memory with `tracemalloc` or similar for frame cache growth.

## Open Questions
1. **Engine sprite availability**: Do all enemy types have engine sprites in all 3 factions? If not, fallback to procedural glow.
2. **Weapon sprite mapping**: Should weapon sprites be per-enemy-type or per-bullet-type? Recommend per-enemy-type for simplicity.
3. **Performance target**: Keep draw calls per enemy ≤ 5 blits (engine + base + shield + flash + glow).
