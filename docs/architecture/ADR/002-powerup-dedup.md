# ADR 002: Consolidación de Powerups a Tipos Únicos

**Fecha:** 2026-09-08 (plan original: 1789081468389-powerup-dedup.md)
**Estado:** IMPLEMENTADO

## Contexto
`sprites_powerups.py` tenía `MAPEO_POWERUPS` con 4 pares de powerups compartiendo sprite:
- homing/rockets → mismo sprite
- misil/big_space_gun → mismo sprite  
- triple_shot/auto_cannon → mismo sprite
- speed_boost/motor_supercharged → mismo sprite

## Decisión
Consolidar a un solo tipo por categoría:
- Solo `escudo` (eliminar duplicados de escudo)
- Solo `motor_supercharged` (eliminar `speed_boost` duplicado)
- Mantener `speed_boost` como tipo aparte si tiene lógica distinta
- Actualizar `sprites_powerups.py` y lógica relacionada

## Consecuencias
- Reduce confusión en código y UI
- Simplifica lógica de spawn/recogida
- Requiere actualizar referencias en código

## Referencias
- Plan original: `.kilo/plans/1789081468389-powerup-dedup.md` (archivado)
- Archivo: `sprites_powerups.py`
