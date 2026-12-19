# ADR 005: Estabilidad, Arquitectura y Tooling de Calidad (BASE ACTUAL)

**Fecha:** 2026-10-27 (plan original: 1793200000000-mejoras-estabilidad-arquitectura-tooling.md)
**Estado:** VIGENTE — Base de calidad actual

## Contexto
Proyecto necesitaba estabilización: tests flaky, lint inconsistente, tipos incompletos, parpadeos al disparar, cierres al iniciar.

## Decisiones implementadas
1. **Tests**: 21/21 pasando, 37.46% cobertura (requerido 35%)
2. **Lint**: `ruff check .` limpio en archivos modificados (4 pre-existing en `alien.py`)
3. **Types**: `mypy .` — 46 archivos, 0 errores
4. **Fixes críticos**:
   - `core/game.py:751` - `pc_p` en `draw.rect` (era `pc`)
   - `jugador.py:213` - variable `mode` no usada eliminada
   - `jugador.py:725` - variable `hex_alpha` no usada eliminada
   - `core/render_coordinator.py` - usar `obtener_sistema_powerups()` no `self.g.sistema_powerups_sprites`
   - `game_state.py` - añadir `self.max_difficulty_multiplier = 3.0`
   - `balas.py` - eliminar `trigger_screen_shake` en `_aplicar_daño_enemigo`
   - `core/game.py` - inicializar `self.parallax_starfield` en `__init__`
   - `ui/menu_base.py` - `pygame.transform.scale` en lugar de `smoothscale` en fuentes

## Tooling configurado
- `pyproject.toml`: ruff (line-length=100, target=py39), mypy (py311, strict)
- `pytest.ini`: configuración tests
- CI: `.github/workflows/ci.yml` (pytest, ruff, mypy)

## Estado actual
- ✅ Tests: 21/21 pass
- ✅ Ruff: 0 errores en archivos modificados
- ✅ Mypy: 0 errores
- ✅ Cobertura: 37.46% (>35% requerido)

## Próximos pasos (VIGENTE)
- Mantener quality gates en CI
- Resolver 4 warnings pre-existing en `alien.py` (ruff)
- Documentar ADRs para decisiones arquitectónicas futuras

## Referencias
- Plan original: `.kilo/plans/1793200000000-mejoras-estabilidad-arquitectura-tooling.md` (en .kilo/plans/)
- Commits de fixes: múltiples en historial reciente
