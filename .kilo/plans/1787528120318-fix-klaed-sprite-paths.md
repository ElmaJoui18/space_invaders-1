# Fix `Kla'ed` → `Kla_ed` sprite path mismatch

## Problem

The filesystem directory is `sprites/enemigos_nivel_1-35/Kla_ed/` with files named `Kla_ed - *.png`, but the codebase still references the old `Kla'ed` (apostrophe). This causes `SpriteEnemigo.cargar_sprites()` to bail out silently at the `os.path.exists(base_path)` guard, so levels 1–35 load with zero sprites. The same mismatch breaks enemy projectile sprite paths in `balas.py` and gallery image paths in `galeria.py`.

## Scope

Only the **rango 1–35** (Kla faction) is affected. Nairan (36–65) and Nautolan (66–100) paths are correct.

## Files to edit (4 files, 19 literal replacements)

| File | Lines | Replacements |
|---|---|---|
| `alien.py` | 41, 217, 256, 274, 291, 310, 327, 343 | 8 × `Kla'ed` → `Kla_ed` |
| `balas.py` | 34, 39 | 2 × `Kla'ed` → `Kla_ed` |
| `galeria.py` | 166–173 | 8 × `Kla'ed` → `Kla_ed` |
| `test_enemigos_sprites.py` | 41 | 1 × `Kla'ed` → `Kla_ed` |

## Change details

In `alien.py` line 41 the `RANGOS_SPRITES` tuple becomes:
```python
((1, 35, "enemigos_nivel_1-35", "Kla_ed", "Kla_ed"),)
```

The 7 folder-guard comparisons (`if rango[3] == "Kla'ed"`) become `== "Kla_ed"`. This preserves the correct branch for the Kla_ed pack (`Base`, `Engine`, `Shield`, `Weapons` subdirectories instead of the Nairan-style `Designs - Base`, `Engine Effects`, `Shields`).

In `balas.py` lines 34, 39: change path prefixes and filenames from `Kla'ed` to `Kla_ed` (matches `Kla_ed - Bullet.png`, `Kla_ed - Torpedo.png`).

In `galeria.py` lines 166–173: same path + filename prefix change.

In `test_enemigos_sprites.py` line 41: `Kla'ed` → `Kla_ed`.

## Verification

1. `python3 -m py_compile alien.py balas.py galeria.py test_enemigos_sprites.py` — 0 errors.
2. Read-only smoke check (headless): construct `SpriteEnemigo()` for nivel 1, assert `se.sprites` is non-empty for each tipo.
3. Read-only path check: `balas._PROYECTIL_ENEMIGO["normal"][0]` and `["bomba"][0]` should `os.path.exists()`.
4. Run `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 -m pytest tests/` — all pass.
5. Launch game headless briefly, verify enemies render on nivel 1.

## Notes

- `.kilo/plans/*.md` and `build/space-invaders-neo/Analysis-00.toc` also contain `Kla'ed` references but are planning/build docs, not executed code. Out of scope for this fix.
- No rename of the directory/files is needed; the filesystem is already correct.
