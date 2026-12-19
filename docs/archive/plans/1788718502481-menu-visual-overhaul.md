# Mejora visual de menús — plan de implementación

## Objetivo
Mejorar el diseño visual de los menús sin modificar la lógica de navegación, inputs ni estados. Enfoque: selector animado, texto seleccionado con pulso de escala, fondo estelar completo visible, paneles laterales mejorados y opcionalmente textura de panel.

## Decisiones ya tomadas
- Opción A para el fondo estelar: reemplazar el `fill` opaco por un overlay semi-transparente, dibujar el parallax completo ANTES del menú.
- No eliminar código existente; todo es aditivo o reemplazo por helpers equivalentes.
- `calcular_escala_pulso()` ya existe en `ui/menu_animations.py` pero no se usa; se activará en `menu_base.py`.

## Archivos afectados

### 1. `ui/menu_base.py`
Cambios:
- Añadir método `dibujar_fondo_menu(pantalla)` que aplica un overlay semi-transparente de `FONDO_MENU` (alpha 120-140 recomendado) en lugar de `pantalla.fill(c.FONDO_MENU)`.
- Modificar `dibujar_indicador()` para aplicar `calcular_escala_pulso()` y `calcular_alpha_parpadeo()` al indicador, más un glow circular detrás.
- Modificar `dibujar_opciones_simple()` para aplicar `calcular_escala_pulso()` al texto de la opción seleccionada antes de hacer blit.
- Modificar `dibujar_lados()` para mejorar el degrade y añadir scanlines sutiles opcionales en los paneles laterales.

Precauciones:
- `MenuBase` no tiene acceso a `parallax_starfield`; el fondo estelar se dibuja desde `game.py` antes de llamar a `menu.dibujar()`.
- Importar `math` en `menu_base.py` solo si se implementa el glow con `math.sin`; si se usa solo `MenuAnimations`, no hace falta.

### 2. `core/game.py`
Cambios:
- En `_render()`, para cada estado de menú (`MENU`, `MODOS_ESPECIALES`, `AJUSTES`, `MENU_DEV`, `GALERIA`, `GALERIA_ENEMIGOS`, `GALERIA_FACCION`, `GALERIA_EVENTOS`, `GALERIA_NAVE`), dibujar `self.parallax_starfield.dibujar(self.pantalla)` ANTES de llamar a `menu.dibujar()`.
- Mantener `_dibujar_parallax_lados()` como está o eliminarlo si ya no aporta; recomendado mantenerlo por seguridad visual en los bordes.

### 3. `menu.py`
Cambios:
- Reemplazar `pantalla.fill(c.FONDO_MENU)` por `self.dibujar_fondo_menu(pantalla)` en:
  - `MenuPrincipal.dibujar()`
  - `SettingsMenu.dibujar()`
  - `SpecialModesMenu.dibujar()`
  - `MenuDesarrollador.dibujar()` y los 4 métodos internos (`_dibujar_password`, `_dibujar_dev_home`, `_dibujar_select_level`, `_dibujar_dev_menu`)

### 4. `galeria.py`
Cambios:
- Reemplazar `pantalla.fill(c.FONDO_MENU)` por `self.dibujar_fondo_menu(pantalla)` en:
  - `MenuGaleria.dibujar()`
  - Cualquier sub-clase de galería que tenga su propio `dibujar()` (`GaleriaEnemigos`, `GaleriaFaccion`, `GaleriaEventos`, `GaleriaNave`)

### 5. `utilidades.py` (opcional, solo si se quiere textura de panel)
Cambios:
- Añadir parámetro opcional `textura=None` a `draw_panel()`.
- Si `textura` no es None, tilear la textura sobre el panel antes de dibujar el borde.
- Si no se implementa ahora, marcar como mejora futura para no dispersar el alcance.

## Orden de implementación recomendado
1. `ui/menu_base.py`: selector animado + texto con pulso + helper `dibujar_fondo_menu()`
2. `core/game.py`: dibujar parallax completo antes de cada menú
3. `menu.py`: reemplazar fills por `dibujar_fondo_menu()`
4. `galeria.py`: reemplazar fills por `dibujar_fondo_menu()`
5. `utilidades.py` (opcional): textura de panel

## Validación
- Ejecutar `python main.py` y verificar:
  - Los menús principales muestran estrellas en TODO el fondo (no solo laterales).
  - El selector ">>" tiene escala pulsante y glow.
  - El texto de la opción seleccionada tiene pulso de escala sin perder legibilidad.
  - Los paneles laterales tienen degrade mejorado y no se ven planos.
  - Navegación por teclado (arriba/abajo/enter/escape) funciona igual que antes.
  - No hay regresiones en `SettingsMenu`, `SpecialModesMenu`, `MenuDesarrollador` ni galerías.

## Riesgos
- El overlay semi-transparente con alpha muy alto puede oscurecer demasiado las estrellas. Ajustar alpha entre 120 y 140.
- `calcular_escala_pulso` con escala >1.05 puede verse borroso en fuentes pequeñas. Limitar a 1.04-1.05.
- Si se añaden más menús en el futuro, deben recordar usar `dibujar_fondo_menu()` en lugar de `fill`.

## Pregunta pendiente (opcional, si se quiere definir ahora)
¿Alpha del overlay semi-transparente? Recomiendo `alpha=130`. Si prefieres más estrellas visibles, usa `alpha=110`. Si prefieres más legibilidad, usa `alpha=150`.
