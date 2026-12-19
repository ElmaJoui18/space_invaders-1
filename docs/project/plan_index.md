# Índice de Planes — Space Invaders: Neo

**Fecha:** 2026-12-19
**Fuente:** `.kilo/plans/` (planes restantes) + `docs/archive/plans/` + `docs/architecture/ADR/`

---

## Taxonomía de estados

| Código | Significado | Acción |
|--------|-------------|--------|
| **VIGENTE** | Pendiente de implementar; decisión válida | → Backlog (GitHub Issues) o ADR |
| **IMPLEMENTADO** | Ya en código; cerrar plan | → ADR histórico / CHANGELOG |
| **SUPERSEDIDO** | Reemplazado por plan posterior | → `docs/archive/plans/` |
| **ARCHIVADO** | Histórico; sin acción pendiente | → `docs/archive/plans/` |
| **DUPLICADO** | Contenido idéntico/solapado a otro | Eliminar; referenciar canónico |

---

## Estado actual (tras consolidación 2026-12-19)

| Estado | Cantidad | Ubicación |
|--------|----------|-----------|
| **VIGENTE** | 9 | `.kilo/plans/` (ver tabla abajo) |
| **IMPLEMENTADO → ADR** | 5 | `docs/architecture/ADR/001-005` |
| **SUPERSEDIDO** | 6 | `docs/archive/plans/` |
| **ARCHIVADO** | 2 | `docs/archive/plans/` |
| **DUPLICADO** | 1 | **Eliminado** (`bugfix-sweep-cleanup` duplicado) |
| **TOTAL ORIGINAL** | 30 | — |

---

## Planes VIGENTE (en `.kilo/plans/` — requieren acción)

| # | Archivo | Tema | Prioridad | Acción propuesta |
|---|---------|------|-----------|------------------|
| 1 | `1783792080908-gameplay-enhancements-plan.md` | Mejoras gameplay | **Alta** | → GitHub Issue + ADR |
| 2 | `1783822604702-tension-y-juice-plan.md` | Game feel / juice | Media | → GitHub Issue |
| 3 | `1784131578889-visual-improvements-plan.md` | Mejoras visuales | Media | → GitHub Issue |
| 4 | `1784152415955-enemy-hp-and-new-powerups.md` | HP enemigos + powerups | **Alta** | → GitHub Issue + ADR |
| 5 | `1784152415955-game-modes-optimization.md` | Optimización 6 modos | Media | → GitHub Issue |
| 6 | `1784152415955-ui-hud-menu-redesign.md` | Rediseño UI/HUD/menú | **Alta** | → GitHub Issue (parcial hecho) |
| 6 | `1784225843161-difficulty-overhaul.md` | Revisión dificultad | **Alta** | → GitHub Issue + ADR |
| 7 | `1784227553375-mejora-eventos-enemigos-clima.md` | Eventos enemigos + clima | Media | → GitHub Issue |
| 8 | `1793200000000-mejoras-estabilidad-arquitectura-tooling.md` | Estabilidad/arquitectura/tooling | **Crítica** | **ADR 005** (base actual) |
| 9 | `ship-weapon-sprite-mapping.md` | Mapeo sprites armas/naves | Media | → ADR referencia |

> **Nota:** Algunos planes "IMPLEMENTADO" parcial (ej. ui-hud-menu-redesign, tension-y-juice) tienen partes pendientes; revisar cada uno al migrar a Issues.

---

## Planes IMPLEMENTADO → ADR (creados 2026-12-19)

| ADR | Título | Plan origen | Estado |
|-----|--------|-------------|--------|
| **001** | Galería en Menú de Desarrollador | `1784259520332-gallery-dev-menu.md` | ✅ Hecho |
| **002** | Consolidación Powerups a Tipos Únicos | `1789081468389-powerup-dedup.md` | ✅ Hecho |
| **003** | Empaquetado Multiplataforma y CI/CD | `1784250874123-packaging-exe-deb.md` | ✅ Hecho |
| **004** | Animaciones y Transiciones de Menú | `1787535400000-menu-animations-transitions.md` | ✅ Hecho |
| **005** | Estabilidad, Arquitectura y Tooling (BASE) | `1793200000000-mejoras-estabilidad-arquitectura-tooling.md` | **VIGENTE** |

> Otros planes IMPLEMENTADO (release-hygiene, nave-sprites, enemy-sprite-animation, packaging, ux-ui-menu-dedup, performance-fixes, menu-animations, performance-powerups-text-fixes, powerup-dedup) → documentados en CHANGELOG / ADRs menores pendientes.

---

## Planes SUPERSEDIDO / ARCHIVADO (en `docs/archive/plans/`)

| Archivo | Motivo | Reemplazado por |
|---------|--------|-----------------|
| `1783997497902-audit-architecture-scaling-plan.md` | Supersedido | ADR 005 |
| `1784083644068-main-refactor-analysis.md` | Supersedido | ADR 005 |
| `1784131578889-code-analysis-recommendations.md` | Supersedido | ADR 005 |
| `1784223697962-dificultad-balanced-plan.md` | Supersedido | `1784225843161-difficulty-overhaul.md` |
| `1784226337738-aumentar-dificultad-game.md` | Supersedido | `1784225843161-difficulty-overhaul.md` |
| `1788718502481-menu-visual-overhaul.md` | Supersedido | `1784152415955-ui-hud-menu-redesign.md` |
| `1783746979308-safety-net-stability.md` | Archivado (base) | ADR 005 |
| `1787535400000-bugfix-sweep-cleanup.md` | Archivado (canónico) | — |

---

## Plan DUPLICADO (eliminado)

| Archivo eliminado | Duplicado de |
|-------------------|--------------|
| `1787532847298-bugfix-sweep-cleanup.md` | `1787535400000-bugfix-sweep-cleanup.md` (canónico archivado) |

---

## Próximos pasos

1. **Crear GitHub Issues** para los 9 planes VIGENTE con label `plan-source`
2. **Migrar planes IMPLEMENTADO restantes** a ADRs menores o CHANGELOG
3. **Añadir `.kilo/plans/` a `.gitignore`** (tras confirmar migración completa)
4. **Crear `docs/project/backlog.md`** o usar GitHub Projects como fuente única

---

## Referencias

- `docs/architecture/ADR/` — Decisiones arquitectónicas (001-005)
- `docs/archive/plans/` — Planes históricos (8 archivos)
- `.kilo/plans/` — Planes vigentes (9 archivos)
- `docs/architecture/ADR/005-stability-architecture-tooling.md` — Base de calidad actual

---

**Actualizado:** 2026-12-19 — Consolidación completada: 8 planes archivados, 1 duplicado eliminado, 5 ADRs creados, tests consolidados en `tests/`
