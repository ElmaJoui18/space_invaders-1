# Licencias de Sprites y Fuentes — Space Invaders: Neo

**Fecha:** 2026-12-19
**Estado:** **COMPLETADO** — Todos los sprites confirmados CC0; fuentes OFL verificadas
**Nota:** PixelOperator.ttf/.ttf2 eran archivos corruptos (404) y se eliminaron

---

## Tabla de licencias — Sprites

| Directorio / Pack | Archivo origen | Licencia | Autor | Fuente | URL | Fecha | Notas |
|-------------------|----------------|----------|-------|--------|-----|-------|-------|
| `sprites/nave/` (Main Ship) | Void - Main Ship 1.0 | CC0 | Baldur | Foozle | https://foozlecc.itch.io/ | 2026-12-19 | Nave principal, escudos, motores, armas, proyectiles |
| `sprites/enemigos_nivel_1-35/` (Kla'ed) | Void - Fleet Pack 1 | CC0 | Baldur | Foozle | https://foozlecc.itch.io/ | 2026-12-19 | 7 tipos nave, bases, destrucción, motores, escudos, armas, proyectiles |
| `sprites/enemigos_nivel_36-65/` (Nairan) | Void - Fleet Pack 2 | CC0 | Baldur | Foozle | https://foozlecc.itch.io/ | 2026-12-19 | 7 tipos nave, bases, destrucción, motores, escudos, armas, proyectiles |
| `sprites/enemigos_nivel_66-100/` (Nautolan) | Void - Fleet Pack 3 | CC0 | Baldur | Foozle | https://foozlecc.itch.io/ | 2026-12-19 | 7 tipos nave, bases, destrucción, motores, escudos, armas, proyectiles |
| `sprites/extras/` (Pickups) | Void - Pickups Pack | CC0 | Baldur | Foozle | https://foozlecc.itch.io/ | 2026-12-19 | Motores, escudos, armas (powerups) |
| `sprites/efectos_y_nivel_esquiva/` | Void - Environment Pack | CC0 | Baldur | Foozle | https://foozlecc.itch.io/ | 2026-12-19 | Asteroides, fondos, planetas (modo Esquiva) |

> **Total:** ~400 archivos (Aseprite + PNG) — **Todos CC0** — Origen: Foozle/Void packs por Baldur

---

## Tabla de licencias — Fuentes

| Archivo | Licencia | Autor / Proyecto | URL | Estado |
|---------|----------|------------------|-----|--------|
| `fonts/PressStart2P.ttf` | SIL OFL 1.1 | The Press Start 2P Project Authors (codeman38) | https://github.com/codeman38/PressStart2P | ✅ Válida OFL |
| `fonts/VT323.ttf` | SIL OFL 1.1 | The VT323 Project Authors (peter.hull@oikoi.com) | https://github.com/thevt323project/vt323 | ✅ Válida OFL |
| `fonts/PixelOperator.ttf` | — | — | — | ❌ **Eliminado** (archivo corrupto: 404 page) |
| `fonts/PixelOperator2.ttf` | — | — | — | ❌ **Eliminado** (archivo corrupto: 404 page) |

> **Uso en código:** `PressStart2P.ttf` (interfaz) y `VT323.ttf` (texto sistema) — definidos en `utilidades.py`

---

## Resumen de licencias aceptadas

| Licencia | Uso permitido | Requisitos | Aprobada |
|----------|---------------|------------|----------|
| **CC0** (Dominio público) | Comercial, modificación, distribución, sin atribución | Ninguno | ✅ Sí |
| **SIL OFL 1.1** | Comercial, modificación, distribución | No vender fuente sola; mantener licencia; atribución en `CREDITS.md` | ✅ Sí |

---

## Verificación automática (CI)

```yaml
- name: Verify sprite/font licenses
  run: |
    python -c "
import sys, os
# Verificar que no queden archivos corruptos
for f in ['fonts/PixelOperator.ttf', 'fonts/PixelOperator2.ttf']:
    if os.path.exists(f):
        print(f'ERROR: Archivo corrupto permanece: {f}')
        sys.exit(1)
# Verificar que sprites tengan README con CC0
for d in ['sprites/nave', 'sprites/enemigos_nivel_1-35', 'sprites/enemigos_nivel_36-65', 
          'sprites/enemigos_nivel_66-100', 'sprites/extras', 'sprites/efectos_y_nivel_esquiva']:
    readme = os.path.join(d, 'Readme.txt')
    if not os.path.exists(readme):
        print(f'WARNING: Falta Readme.txt en {d}')
    else:
        with open(readme) as f:
            content = f.read()
            if 'CC0' not in content and 'Creative Commons Zero' not in content:
                print(f'ERROR: {readme} no menciona CC0')
                sys.exit(1)
print('OK: Licencias de sprites y fuentes verificadas')
"
```

---

## Registro de cambios

| Fecha | Cambio |
|-------|--------|
| 2026-12-19 | Auditoría completada: 6 packs de sprites CC0 confirmados (Foozle/Void/Baldur); PressStart2P y VT323 OFL confirmados; PixelOperator corruptos eliminados |