# ADR 004: Sistema de Animaciones y Transiciones de Menú

**Fecha:** 2026-08-31 (plan original: 1787535400000-menu-animations-transitions.md)
**Estado:** IMPLEMENTADO

## Contexto
Menús estáticos sin feedback visual; necesidad de transiciones suaves, animaciones de entrada/salida, parallax starfield.

## Decisión
Crear `ui/menu_animations.py` y `ui/parallax_starfield.py`:
- `MenuAnimation`: clase base para animaciones (fade, slide, scale)
- `ParallaxStarfield`: fondo de estrellas con parallax multi-capa
- Integrar en `ui/menu_base.py` (`MenuBase`) para uso en todos los menús
- Transiciones: fade in/out, slide horizontal/vertical, scale pulse

## Consecuencias
- UX mejorada significativamente
- Código reutilizable para nuevos menús
- Dependencia: inicializar `parallax_starfield` en `Game.__init__` (fix crítico)

## Referencias
- Plan original: `.kilo/plans/1787535400000-menu-animations-transitions.md` (archivado)
- Archivos: `ui/menu_animations.py`, `ui/parallax_starfield.py`, `ui/menu_base.py`
