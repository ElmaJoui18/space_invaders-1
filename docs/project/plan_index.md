# Índice de Planes — Space Invaders: Neo

**Fecha:** 2026-12-18
**Fuente:** `.kilo/plans/` (30 archivos trackeados)
**Objetivo:** Estado único por plan → consolidar en backlog/ADRs

---

## Taxonomía de estados

| Código | Significado | Acción |
|--------|-------------|--------|
| **VIGENTE** | Pendiente de implementar; decisión válida | Mover a backlog (GitHub Issues) o ADR |
| **IMPLEMENTADO** | Ya en código; cerrar plan | Mover a `CHANGELOG.md` / ADR histórico |
| **SUPERSEDIDO** | Reemplazado por plan posterior | Archivar; referenciar al que lo sustituye |
| **ARCHIVADO** | Histórico; sin acción pendiente | Mover a `docs/archive/plans/` |
| **DUPLICADO** | Contenido idéntico/solapado a otro | Eliminar uno; referenciar al canónico |

---

## Catálogo de planes (30)

| # | Archivo | Tamaño | Fecha | Tema principal | Estado propuesto | Acción | Reemplazado por / Notas |
|---|---------|--------|-------|----------------|------------------|--------|-------------------------|
| 1 | `1783746979308-safety-net-stability.md` | 5.6 KiB | 2026-07-17 | Red de seguridad / estabilidad | **ARCHIVADO** | Mover a archive | Base para tooling posterior |
| 2 | `1783750030717-release-hygiene-gitignore.md` | 3.5 KiB | 2026-07-17 | Higiene release / .gitignore | **IMPLEMENTADO** | → ADR / CHANGELOG | Parcial: .gitignore actualizado en este ciclo |
| 3 | `1783792080908-gameplay-enhancements-plan.md` | 13 KiB | 2026-11-18 | Mejoras gameplay | **VIGENTE** | → Backlog / ADR | Prioridad alta |
| 4 | `1783822604702-nave-sprites-plan.md` | 6.0 KiB | 2026-07-17 | Sprites nave | **IMPLEMENTADO** | → ADR | Sprites nave ya en `sprites/nave/` |
| 5 | `1783822604702-tension-y-juice-plan.md` | 6.4 KiB | 2026-07-17 | Tension & juice (game feel) | **VIGENTE** | → Backlog | Parcialmente implementado |
| 6 | `1783997497902-audit-architecture-scaling-plan.md` | 7.9 KiB | 2026-07-17 | Auditoría arquitectura/escalado | **SUPERSEDIDO** | Archivar | Reemplazado por #30 |
| 7 | `1783999128508-enemy-sprite-animation-plan.md` | 7.2 KiB | 2026-07-17 | Animaciones sprites enemigos | **IMPLEMENTADO** | → ADR | Enemigos animados en `alien.py` |
| 8 | `1784083644068-main-refactor-analysis.md` | 4.8 KiB | 2026-07-17 | Análisis refactor main | **SUPERSEDIDO** | Archivar | Reemplazado por #30 |
| 9 | `1784131578889-code-analysis-recommendations.md` | 10.7 KiB | 2026-07-17 | Recomendaciones análisis código | **SUPERSEDIDO** | Archivar | Reemplazado por #30 |
| 10 | `1784131578889-visual-improvements-plan.md` | 6.5 KiB | 2026-07-17 | Mejoras visuales | **VIGENTE** | → Backlog | Parcial (menú, galería) |
| 11 | `1784152415955-enemy-hp-and-new-powerups.md` | 6.7 KiB | 2026-11-18 | HP enemigos + powerups nuevos | **VIGENTE** | → Backlog / ADR | Prioridad alta |
| 12 | `1784152415955-game-modes-optimization.md` | 10.2 KiB | 2026-07-17 | Optimización 6 modos | **VIGENTE** | → Backlog | Pendiente |
| 13 | `1784152415955-ui-hud-menu-redesign.md` | 10.8 KiB | 2026-07-17 | Rediseño UI/HUD/menú | **IMPLEMENTADO** | → ADR | Galería, menú dev, animaciones hechos |
| 14 | `1784223697962-dificultad-balanced-plan.md` | 12.8 KiB | 2026-07-17 | Dificultad balanceada | **SUPERSEDIDO** | Archivar | Reemplazado por #15 |
| 15 | `1784225843161-difficulty-overhaul.md` | 9.5 KiB | 2026-11-18 | Revisión dificultad (overhaul) | **VIGENTE** | → Backlog / ADR | Prioridad alta |
| 16 | `1784226337738-aumentar-dificultad-game.md` | 3.1 KiB | 2026-07-17 | Aumentar dificultad | **SUPERSEDIDO** | Archivar | Reemplazado por #15 |
| 17 | `1784227553375-mejora-eventos-enemigos-clima.md` | 5.0 KiB | 2026-07-17 | Eventos enemigos + clima | **VIGENTE** | → Backlog | Parcial (climate_system.py existe) |
| 18 | `1784250874123-packaging-exe-deb.md` | 4.0 KiB | 2026-07-17 | Empaquetado .exe/.deb | **IMPLEMENTADO** | → ADR | `.spec`, CI, workflow existen |
| 19 | `1784259520332-gallery-dev-menu.md` | 19.2 KiB | 2026-11-18 | Galería en menú dev | **IMPLEMENTADO** | → ADR | `galeria.py` + menú dev integrado |
| 20 | `1787528120318-fix-klaed-sprite-paths.md` | 2.4 KiB | 2026-11-18 | Fix rutas sprites Kla'ed | **IMPLEMENTADO** | → CHANGELOG | Fix puntual |
| 21 | `1787528120318-ux-ui-menu-dedup.md` | 4.8 KiB | 2026-08-30 | UX/UI menú deduplicación | **IMPLEMENTADO** | → ADR | `menu_base.py`, animaciones |
| 22 | `1787531161604-performance-fixes-1vida.md` | 4.2 KiB | 2026-11-18 | Fixes performance 1 vida | **IMPLEMENTADO** | → CHANGELOG | Fix puntual |
| 23 | `1787532847298-bugfix-sweep-cleanup.md` | 2.2 KiB | 2026-08-23 | Barrido bugfix/limpieza | **DUPLICADO** | **Eliminar** | Duplicado de #24 |
| 24 | `1787535400000-bugfix-sweep-cleanup.md` | 4.0 KiB | 2026-08-23 | Barrido bugfix/limpieza | **ARCHIVADO** | Mantener canónico | Duplicado de #23 |
| 25 | `1787535400000-menu-animations-transitions.md` | 10.5 KiB | 2026-08-31 | Animaciones/transiciones menú | **IMPLEMENTADO** | → ADR | `ui/menu_animations.py` |
| 26 | `1787535400000-performance-powerups-text-fixes.md` | 12.5 KiB | 2026-08-23 | Performance, powerups, texto | **IMPLEMENTADO** | → ADR | Parcial (powerups, texto) |
| 27 | `1788718502481-menu-visual-overhaul.md` | 4.5 KiB | 2026-09-06 | Overhaul visual menú | **SUPERSEDIDO** | Archivar | Reemplazado por #13/#25 |
| 28 | `1789081468389-powerup-dedup.md` | 2.7 KiB | 2026-09-08 | Deduplicación powerups | **IMPLEMENTADO** | → ADR | `sprites_powerups.py` consolidado |
| 29 | `1793200000000-mejoras-estabilidad-arquitectura-tooling.md` | 11.8 KiB | 2026-10-27 | Estabilidad, arquitectura, tooling | **VIGENTE** | → ADR maestro | Base para calidad actual (mypy/ruff/pytest) |
| 30 | `ship-weapon-sprite-mapping.md` | 13.5 KiB | 2026-09-08 | Mapeo sprites armas/naves | **VIGENTE** | → ADR referencia | Documentación técnica assets |

---

## Resumen por estado

| Estado | Cantidad | Archivos |
|--------|----------|----------|
| **VIGENTE** | 7 | #3, #5, #10, #11, #12, #15, #17, #29, #30 |
| **IMPLEMENTADO** | 10 | #2, #4, #7, #13, #18, #19, #20, #21, #22, #25, #26, #28 |
| **SUPERSEDIDO** | 6 | #6, #8, #9, #14, #16, #27 |
| **ARCHIVADO** | 2 | #1, #24 |
| **DUPLICADO** | 1 | #23 (eliminar) |
| **TOTAL** | **30** | |

> Nota: Algunos "IMPLEMENTADO" pueden tener partes pendientes; revisar cada uno al migrar.

---

## Plan de migración

1. **Crear `docs/archive/plans/`** y mover `SUPERSEDIDO` + `ARCHIVADO` + `DUPLICADO` (eliminar #23)
2. **Para cada `VIGENTE`:**
   - Si es decisión arquitectónica → crear ADR en `docs/architecture/ADR/`
   - Si es tarea/feature → crear Issue en GitHub con label `plan-source`
   - Referenciar plan original en Issue/ADR
3. **Para cada `IMPLEMENTADO`:**
   - Extraer decisión clave → ADR histórico
   - Registrar en `CHANGELOG.md` con fecha y commit
4. **Eliminar `.kilo/plans/` del tracking** (añadir a `.gitignore` o mover a `docs/archive/plans/`)
5. **Crear `docs/project/backlog.md`** o usar GitHub Projects como fuente única de verdad

---

## Próximos pasos (requieren aprobación)

- [ ] Aprobar clasificación de estados arriba
- [ ] Crear estructura `docs/archive/plans/` y mover
- [ ] Generar ADRs desde planes `VIGENTE` + `IMPLEMENTADO` clave
- [ ] Crear Issues GitHub para planes `VIGENTE` accionables
- [ ] Añadir `.kilo/plans/` a `.gitignore` (tras mover)

---

## Registro de cambios

| Fecha | Autor | Cambio |
|-------|-------|--------|
| 2026-12-18 | Consultor | Clasificación inicial de 30 planes con taxonomía de 5 estados. |