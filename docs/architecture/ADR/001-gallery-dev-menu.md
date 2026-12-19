# ADR 001: Galería en Menú de Desarrollador

**Fecha:** 2026-11-18 (plan original: 1784259520332-gallery-dev-menu.md)
**Estado:** IMPLEMENTADO
**Commit:** cf9c0f0 (feat: add gallery, media capture, Windows build workflow and packaging)

## Contexto
Se requería agregar una sección "Galería" al menú de desarrollador, accesible tras contraseña, con submenús navegables para enemigos (por facción), eventos y nave principal. Incluir scroll con rueda del mouse y visualización de sprites.

## Decisión
Crear `galeria.py` con clases:
- `MenuGaleria`: submenú principal (ENEMIGOS, EVENTOS, NAVE, VOLVER)
- `GaleriaEnemigos`: selección de facción (KLA'ED, NAIRAN, NAUTOLAN)
- `GaleriaFaccion`: lista de enemigos con scroll vertical (rueda mouse + teclas)
- `GaleriaEventos`: lista de eventos con scroll
- `GaleriaNave`: visualización de nave principal

Integración en `menu.py` -> `MenuDesarrollador` nuevo estado `GALERIA`.

## Consecuencias
- Positivo: Acceso visual a assets del juego para debugging/diseño
- Negativo: Añade complejidad al menú dev; requiere mantenimiento si cambian sprites
- Archivos añadidos: `galeria.py`, modificaciones en `menu.py`, `core/game.py`

## Referencias
- Plan original: `.kilo/plans/1784259520332-gallery-dev-menu.md` (archivado)
- Commit: `cf9c0f0`
