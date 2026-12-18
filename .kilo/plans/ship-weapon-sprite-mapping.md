# Ship Weapon Systems & Sprite Mapping - Implementation Plan

## Problem Summary

The ship weapon systems and sprite mapping have several issues:
1. **Weapon sprites not loading correctly** across all ship variations - only 4 weapons loaded, projectile mapping inconsistent
2. **Ship damage sprites not appearing** - silent failures in loading, fallback to pixel-art
3. **Projectile/firing effects not matching ship** - projectile sprite mapping inconsistent with weapon types
4. **Animation effects failing** - engine effects, shield rendering, auto-detection of spritesheets broken

## Asset Inventory

### Player Ship Sprites (`sprites/nave/Main Ship/`)
- **Bases** (4 damage states): Full health, Slight damage, Damaged, Very damaged
- **Engine Effects** (4 types × 3 variants): Base/Burst/Big Pulse/Supercharged × Idle/Powering/Spritesheet
- **Engines** (4 types): Base, Big Pulse, Burst, Supercharged (individual PNGs)
- **Shields** (4 types): Invincibility, Front, Front+Side, Round
- **Weapons** (4 types): Auto Cannon, Big Space Gun, Rockets, Zapper
- **Projectiles** (4 types): Auto cannon bullet, Big Space Gun, Rocket, Zapper

### Powerup Sprites (`sprites/extras/`)
- **Weapons**: Rocket, Big Space Gun 2000, Auto Cannons, Zapper
- **Engines**: Base, Burst, Big Pulse, Supercharged
- **Shields**: Invincibility, Front, Front+Side, All around

### Enemy Sprites (3 factions × 3 ranges)
- **Kla_ed** (levels 1-35): 8 enemy types, each with Base/Destruction/Engine/Shield/Weapons
- **Nairan** (levels 36-65): Similar structure
- **Nautolan** (levels 66-100): Similar structure

---

## Issues Identified

### 1. Weapon Sprite Loading (jugador.py:263-277)
- Only 4 weapon overlays loaded: auto_cannon, rockets, zapper, big_space_gun
- Uses `cortar_strip()` which expects horizontal strips but weapon PNGs may be single frames
- Loaded as static first frame only (`frames[0]`), no animation support
- Missing: homing, misil, triple_shot, speed_boost visual overlays

### 2. Damage Sprite Loading (jugador.py:202-219)
- Silent try/except failures - no logging when sprites fail to load
- `AnimatedSprite` auto-detection (lines 50-70) may incorrectly split single frames
- Scale 1.35 applied but not verified against actual sprite dimensions
- Fallback to pixel-art `SP_NAVE` when sprites fail (line 476)

### 3. Projectile Sprite Mapping (balas.py:19-27)
```python
_PROYECTIL_STRIP = {
    "normal": Auto cannon bullet.png,
    "misil": Rocket.png,
    "mini_misil": Rocket.png,  # Same as misil
    "homing": Zapper.png,       # Mismatch: homing uses zapper sprite
    "concentrado": Big Space Gun.png,
    "auto_cannon": Auto cannon bullet.png,
    "rocket": Rocket.png,
}
```
Issues:
- `homing` uses Zapper.png (should be distinct)
- `mini_misil` and `misil` share Rocket.png
- `concentrado` uses Big Space Gun.png (correct for big_space_gun weapon)
- No sprite for `triple_shot` projectiles
- `auto_cannon` and `normal` share same bullet sprite
- **Missing projectile sprites**: Missile.png, Mini Missile.png, Homing.png, Triple Shot.png, Zapper.png do not exist in assets
- Missing types will use programmatic placeholder surfaces (colored rectangles with glow)

### 4. Engine Effects (jugador.py:223-247)
- Loads spritesheets with `spritesheet_cols=4` but auto-detection may override
- Fallback to individual PNGs if spritesheet fails
- Glow color hardcoded per engine type (lines 425-427) but doesn't match all types
- Engine position offset hardcoded (-5 Y offset)

### 5. Shield Rendering (jugador.py:432-467)
- Only loads `Invincibility Shield` sprite (line 251)
- Other shield types (Front, Front+Side, Round) have PNGs but aren't loaded
- Hexagonal overlay generated procedurally (lines 450-462)
- Glow color hardcoded to NEON_CIAN

### 6. AnimatedSprite Auto-Detection Issues (jugador.py:50-77)
- Lines 50-70: Auto-detection tries 6,5,4,3,2 columns if width > 1.5× height
- May incorrectly split single-frame images into multiple frames
- No validation that frames are actually animation frames
- `cortar_strip()` in animacion_destruccion.py assumes square frames (w//h)

### 7. Projectile Rendering (balas.py:424-467)
- `_proyectil_scaled_frames()` scales to projectile rect size
- Fallback rendering uses hardcoded glow colors and shapes
- `homing` uses cyan glow + circle (lines 451-455)
- `auto_cannon` uses cyan glow + orange trail (lines 473-466)
- Trail rendering (lines 469-477) uses velocity but color mapping incomplete

---

## Implementation Plan

### Phase 1: Fix Sprite Loading & Path Resolution

#### Task 1.1: Fix AnimatedSprite Path Resolution
- **File**: `jugador.py` (AnimatedSprite class, lines 86-120)
- **Issue**: `_resolve_paths` searches too broadly, may find wrong files
- **Fix**: Prioritize exact path matches, add logging for failed loads
- **Validation**: All 4 damage states + 4 engine types + 4 weapon types load

#### Task 1.2: Fix Damage Sprite Loading
- **File**: `jugador.py` lines 202-219
- **Changes**:
  - Add logging for each sprite load attempt
  - Validate sprite dimensions after loading
  - Remove silent `pass` in except blocks
  - Verify scale 1.35 produces correct dimensions
- **Validation**: All 4 damage states load and display correctly at each health threshold

#### Task 1.3: Fix AnimatedSprite Auto-Detection
- **File**: `jugador.py` lines 50-77
- **Changes**:
  - Add `spritesheet_cols` parameter validation
  - Disable auto-detection when `spritesheet_cols` is explicitly provided
  - Add frame validation (check if frames are visually distinct)
  - Add option to disable auto-detection entirely
- **Validation**: Spritesheets with explicit cols load correctly; single frames not split

### Phase 2: Complete Weapon & Projectile Mapping

#### Task 2.1: Extend Weapon Visual Overlays (jugador.py:263-277)
- **Add missing weapon overlays** (4 existing + 4 missing):
  - Existing: `auto_cannon`, `rockets`, `zapper`, `big_space_gun` → load from PNGs
  - Missing: `homing`, `misil`, `triple_shot`, `speed_boost` → programmatic placeholders (colored rectangles with weapon-type glow)
- **File**: `jugador.py` lines 263-277
- **Changes**: Extend `armas_paths` for existing; add programmatic placeholder generation for missing
- **Validation**: All 8 weapon types show overlay when active; distinct visual per type

#### Task 2.2: Fix Projectile Sprite Mapping (balas.py:19-27)
- **File**: `balas.py` lines 19-27 (`_PROYECTIL_STRIP`)
- **New mapping**:
```python
_PROYECTIL_STRIP = {
    "normal": "Auto cannon bullet.png",
    "misil": "Rocket.png",
    "mini_misil": "Rocket.png",
    "homing": "Zapper.png",
    "concentrado": "Big Space Gun.png",
    "auto_cannon": "Auto cannon bullet.png",
    "rocket": "Rocket.png",
    "triple_shot": "Auto cannon bullet.png",
    "zapper": "Zapper.png",
    "big_space_gun": "Big Space Gun.png",
}
```
- **Missing types handled**: Missing distinct sprites (Missile, Mini Missile, Homing, Triple Shot) will use programmatic placeholder surfaces generated at runtime (colored rectangles with glow matching projectile type)
- **Validation**: Each weapon type shows projectile; distinct types have visually distinguishable appearance (color/glow/trail)

#### Task 2.3: Fix Projectile Rendering (balas.py:424-477)
- **File**: `balas.py` lines 424-477 (`dibujar_balas`)
- **Changes**:
  - Use correct frame indexing per projectile type
  - Fix trail color mapping per projectile type (use new `c.TRAIL_COLOR` constants from `constantes.py`)
  - Add distinct glow colors per projectile type
  - Fix trail rendering for all projectile types
  - Add programmatic placeholder surface generation for missing projectile sprites
- **Validation**: Each projectile type has distinct visual appearance (color/glow/trail)

### Phase 3: Engine & Shield Effects

#### Task 3.1: Fix Engine Effects (jugador.py:223-247, 417-429)
- **File**: `jugador.py` lines 223-247 (loading), 417-429 (rendering)
- **Changes**:
  - Ensure spritesheet_cols=4 is respected for engine spritesheets
  - Fix glow color mapping for all 4 engine types
  - Dynamic engine position based on sprite dimensions
  - Add engine glow intensity based on speed boost state
- **Validation**: All 4 engine types animate correctly with correct glow colors

#### Task 3.2: Complete Shield System (jugador.py:249-258, 432-467)
- **File**: `jugador.py` lines 249-258 (loading), 432-467 (rendering)
- **Changes**:
  - Load all 4 shield types: Invincibility, Front, Front+Side, Round
  - **Only Invincibility Shield drops as powerup**; other 3 types are visual variants for future skill tree unlocks
  - Select shield sprite based on `state.tipo_escudo`
  - Different glow colors per shield type
  - Adjust hex overlay pattern per shield type
- **Validation**: Each shield type shows distinct visual; only Invincibility drops in gameplay

### Phase 4: Animation & Effect Fixes

#### Task 4.1: Fix AnimatedSprite Frame Timing
- **File**: `jugador.py` lines 150-158 (`get_frame`)
- **Issue**: Frame timing uses integer division, may stutter at low FPS
- **Fix**: Use float division for smoother animation

#### Task 4.2: Fix Engine Animation (jugador.py:417-429)
- **Issue**: Engine frame index uses `ta // 100` (line 1444 in alien.py pattern)
- **Fix**: Use frame duration from AnimatedSprite instead of hardcoded 100ms

#### Task 4.3: Fix Shield Animation (jugador.py:439-462)
- **Issue**: Hex overlay regeneration on size change (lines 450-462)
- **Fix**: Cache hex surface per shield type/size combination

#### Task 4.4: Fix Projectile Animation (balas.py:428-431)
- **Issue**: Frame index uses `ta // 80` hardcoded
- **Fix**: Use frame duration from projectile sprite metadata

### Phase 5: Validation & Testing

#### Task 5.1: Create Sprite Validation Script
- **Create**: `test_sprite_mapping.py`
- **Checks**:
  - All asset paths exist
  - All sprite types load without error
  - Dimensions match expected values
  - Animations have correct frame counts

#### Task 5.2: Integration Testing
- **Test scenarios**:
  - All 4 damage states display correctly
  - All 4 engine types animate with correct glow
  - All 4 shield types render with distinct visuals
  - All weapon types show correct overlay + projectile
  - Damage transitions trigger sprite changes
  - Engine type changes reflect immediately

---

## File Changes Summary

| File | Changes |
|------|---------|
| `jugador.py` | Fix AnimatedSprite, damage sprites, engine loading, shield loading, weapon overlays, drawing logic |
| `balas.py` | Fix `_PROYECTIL_STRIP` mapping, projectile rendering, trail effects |
| `utilidades.py` | Optional: improve `cortar_strip` validation |
| `animacion_destruccion.py` | Optional: improve `cortar_strip` frame validation |
| `constantes.py` | Add `TRAIL_COLOR` constants per projectile type; add missing color constants for new weapon/projectile types; add shield glow colors |

---

## Validation Criteria

| Feature | Validation |
|---------|------------|
| Damage sprites | All 4 states display at correct health thresholds |
| Engine effects | 4 types animate, correct glow colors, position correct |
| Shield effects | Only Invincibility Shield drops; all 4 types load for rendering, distinct visuals, correct glow |
| Weapon overlays | All 8 weapon types show overlay when active; distinct visual per type (4 from PNG, 4 programmatic) |
| Projectiles | 10 types, distinct sprites, correct trails/glow |
| Animations | Smooth, correct frame rate, no stutter |

---

## Out of Scope

- Creating new sprite assets (PNG files) - requires artist
- Adding new weapon types beyond existing 8
- Changing enemy sprite system (separate system)
- Menu/UI sprite changes

---

## Dependencies

1. Phase 1 must complete before Phase 2 (loading fixes needed for weapons)
2. Phase 2 and 3 can run in parallel (independent systems)
3. Phase 4 depends on Phase 1 (AnimatedSprite fixes)
4. Phase 5 requires all previous phases complete

---

## Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| Missing sprite assets | High | Graceful fallback to pixel-art, log warnings |
| Spritesheet column mismatch | Medium | Validate frame count, fallback to single frame |
| Performance regression | Low | Cache scaled frames, limit particle counts |
| Breaking existing saves | Low | No data schema changes |

---

## Next Steps

1. **Immediate**: Fix AnimatedSprite auto-detection (Task 1.3) - blocks all sprite loading
2. **Parallel**: Fix damage sprite loading (Task 1.2) and weapon overlays (Task 2.1)
3. **Then**: Projectile mapping (Task 2.2) and rendering (Task 2.3)
4. **Then**: Engine/shield effects (Tasks 3.1, 3.2)
5. **Finally**: Animation fixes (Phase 4) and validation (Phase 5)

---

## Resolved Decisions

1. **Missing projectile sprites**: Programmatic placeholders (colored rectangles with glow) generated at runtime for missing types (Missile, Mini Missile, Homing, Triple Shot)
2. **Engine glow colors**: Keep current hardcoded palette (Supercharged=NEON_NARANJA, Pulse/Burst=NEON_CIAN, Base=NEON_AMARILLO)
3. **Shield types**: Only Invincibility Shield drops as powerup; Front, Front+Side, Round are visual variants for future skill tree unlocks
4. **Projectile trail colors**: Add `TRAIL_COLOR` constants to `constantes.py` per projectile type

---

## Recommended First Action

Start with **Task 1.3: Fix AnimatedSprite Auto-Detection** as it's the root cause of sprite loading failures across all systems. This single fix will likely resolve multiple downstream issues.