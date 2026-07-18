# Plan: Rediseño de UI, Menús y HUD

## Objetivo
Mejorar la estética visual de la interfaz de usuario del juego para lograr una apariencia más pulida, cohesiva y profesional, manteniendo la arquitectura existente de Pygame y el estado centralizado.

## Estado Actual
- **Motor:** Pygame 2.5+, renderizado 2D con primitivas custom.
- **Paleta:** Neón cyberpunk saturada (verde, rosa, cian, rojo, amarillo, naranja, púrpura, azul, blanco magenta).
- **Tipografía:** Solo `monospace` con 3 tamaños (`PFont` con escala 3–5).
- **HUD:** Dos paneles laterales fijos (15% ancho c/u) con texto denso.
- **Menús:** Bordes laterales con gradiente alpha, panel central, selector `>>`.
- **Problemas identificados:**
  - Contraste agresivo sin matices (muchos colores neón puros).
  - Jerarquía visual plana (mismo peso visual en muchos elementos).
  - Sin uso de blur, glassmorphism o gradientes suaves.
  - Tipografía limitada a una sola familia.
  - Paneles del HUD muy densos y con alineación rígida.
  - Inconsistencias menores entre menús (colores de borde, fondos).

---

## Decisión 1: Paleta de Colores
**Mantener la identidad neón pero introducir capas semánticas y descansos visuales.**

- **Colores base (fondos):**
  - `FONDO_MENU`: `(12, 8, 24)` → más oscuro y neutro.
  - `FONDO_JUEGO`: `(4, 4, 12)` → casi negro con tinte azulado.
  - `FONDO_GAMEOVER`: `(30, 4, 12)` → rojo muy oscuro.
  - `FONDO_SIGUIENTE`: `(4, 14, 20)` → azul petróleo oscuro.

- **Colores neón (acentos) — reducir saturación en ~15%:**
  - `NEON_VERDE`: `(50, 220, 20)` (antes `(57, 255, 20)`).
  - `NEON_ROSA`: `(230, 20, 120)` (antes `(255, 0, 127)`).
  - `NEON_AMARILLO`: `(240, 240, 30)` (antes `(255, 255, 0)`).
  - `NEON_NARANJA`: `(240, 100, 10)` (antes `(255, 110, 0)`).
  - `NEON_CIAN`: `(10, 220, 220)` (antes `(0, 255, 255)`).
  - `NEON_PURPURA`: `(140, 20, 230)` (antes `(157, 0, 255)`).
  - `NEON_AZUL`: `(10, 120, 230)` (antes `(0, 140, 255)`).
  - `NEON_ROJO`: `(220, 20, 20)` (antes `(255, 0, 0)`).
  - `NEON_BLANCO`: `(210, 235, 240)` → tinte frío, menos cegador.

- **Nuevos colores neutros para UI:**
  - `UI_PANEL`: `(16, 16, 24)` → fondo de paneles translúcidos.
  - `UI_PANEL_BORDE`: `(60, 70, 90)` → borde sutil de paneles.
  - `UI_TEXTO_SECUNDARIO`: `(140, 150, 170)` → texto de ayuda / labels pequeños.
  - `UI_TEXTO_ATENUADO`: `(90, 100, 120)` → items bloqueados o deshabilitados.

- **Regla de uso:**
  - Usar acentos neón **solo** en: selección actual, barras de recurso, estados activos, alerts.
  - Texto informativo (nivel, puntos, ayudas) usar `UI_TEXTO_SECUNDARIO` o `NEON_BLANCO`.
  - Fondos nunca usar negro puro; siempre tener un tinte de color.

## Decisión 2: Tipografía
**Mantener `monospace` pero ampliar el sistema de fuentes y suavizar rendering.**

- Añadir fuente secundaria de UI:
  - `F_UI = PFont(10, 3, bold=False)` → texto de ayuda, etiquetas, valores.
  - `F_HUD = PFont(9, 3, bold=True)` → HUD compacto.
  - `F_MENU = PFont(11, 3, bold=True)` → opciones de menú.
  - `F_TITULO = PFont(14, 4, bold=True)` → títulos.

- **Line-height:** Aumentar espaciado entre líneas en HUD y menús un ~25%.
  - En HUD: `y += 35` en vez de `y += 28`.
  - En menús: espaciado entre opciones `72` en vez de `70`.

- **Alias / antialiasing:** `PFont` actualmente renderiza sin antialiasing. Cambiar a `pygame.font.SysFont(..., antialias=True)` y cachear por `(texto, color, escala)`.

- **Límite de longitud:** En HUD, truncar textos largos (`f"{nombre:.12}"`) para evitar overflow.

## Decisión 3: Jerarquía Visual
**Establecer niveles claros de importancia en cada pantalla.**

- **Nivel 1 (Título):** `F_TITULO`, color neón del tema, con subrayado decorativo o glow.
- **Nivel 2 (Valor principal):** `F_MENU`, color neón o blanco, tamaño grande.
  - Ej: nivel, puntos, nombre de arma actual.
- **Nivel 3 (Label / Contexto):** `F_UI`, color `UI_TEXTO_SECUNDARIO`, tamaño normal.
  - Ej: "VIDAS", "NIVEL", "PUNTOS", "ARMA".
- **Nivel 4 (Ayuda / detalle):** `F_HUD`, color `UI_TEXTO_ATENUADO`, tamaño pequeño.
  - Ej: controles, descripciones, timers pequeños.

- **Regla:** Nunca usar `F_TITULO` para valores numéricos; usar `F_MENU` o `F_UI`.

## Decisión 4: Efectos Visuales
**Introducir translucidez, bordes suaves y micro-animaciones.**

### 4.1 Translucidez / Glassmorphism
- Crear helper `ui.draw_panel(surface, rect, alpha=200, border_color=UI_PANEL_BORDE)` que dibuje:
  - Relleno `UI_PANEL` con alpha.
  - Borde de 1px en `border_color`.
  - Opcional: sombra interna (línea más clara arriba/izquierda, más oscura abajo/derecha).

- Aplicar en:
  - Paneles laterales del HUD (fondo translúcido en vez de opaco `(10, 25, 10)`).
  - Overlay de pausa (ya existe, mejorar con glass).
  - Tooltips / descripciones en skill tree y tienda.

### 4.2 Blur simulado (barato)
- Pygame no tiene blur nativo eficiente. Usar truco de “blur por muestreo”:
  - Dibujar contenido en superficie pequeña (1/2 res), escalar con `pygame.transform.smoothscale` al tamaño original.
  - Aplicar solo en overlays grandes (pausa, game over, skill tree panel lateral).
  - Cachear superficies blur para no recalcular cada frame.

### 4.3 Viñetas mejoradas
- Actualmente `get_vignette()` dibuja líneas horizontales/verticales. Cambiar a:
  - Gradiente radial (o al menos bordes con curva) para look más cinematográfico.
  - Si performance es problema, mantener líneas pero reducir `fuerza` por defecto a `120` y hacerla dinámica solo en peligro.

### 4.4 Animaciones sutiles
- **Pulse en selección:** Ya existe en skill tree (círculo naranja). Añadir pulse alpha (0.6–1.0) en:
  - Indicador `>>` de menús.
  - Barras de ultimate / cooldowns.
  - Nodos del skill tree cuando están disponibles (no comprados).
- **Transiciones de estado:** Ya existe `dibujar_transicion`. Mejorar con fade color-tinted (no solo negro) según destino:
  - Menú → Juego: fade desde `FONDO_MENU`.
  - Juego → Pausa: fade negro suave.
  - Pausa → Menú: fade desde negro a `FONDO_MENU`.

## Decisión 5: Consistencia de Componentes
**Estandarizar patrones visuales reutilizables.**

### 5.1 Botón / Item de menú
- Patrón actual: texto centrado + `>>` izquierda.
- Mejorado:
  - Fondo translúcido redondeado (o rect con radius 4px simulado con círculos en esquinas) cuando está seleccionado.
  - `>>` en color neón + glow (sombra del texto con offset 1px).
  - Texto no seleccionado: `UI_TEXTO_SECUNDARIO` o `NEON_BLANCO`.
  - Texto deshabilitado: `UI_TEXTO_ATENUADO`.

### 5.2 Barra de recurso
- Patrón actual: rect negro con borde neón + relleno sólido.
- Mejorado:
  - Fondo `(30, 30, 40)` con borde `UI_PANEL_BORDE`.
  - Relleno con gradiente vertical (más claro arriba, más oscuro abajo) simulando volumen.
  - Brillo superior: línea 1px en blanco con alpha 80.
  - Etiqueta centrada arriba (`F_UI`), valor centrado dentro de la barra si hay espacio.

### 5.3 Panel lateral HUD
- Eliminar fondo opaco `(10, 25, 10)` / `(10, 25, 10)`.
- Usar `draw_panel()` con `alpha=180` y `border_color=NEON_VERDE` (izq) / `NEON_VERDE` (der).
- Añadir separadores horizontales sutiles (`(40, 45, 55)`, 1px) entre secciones (VIDAS, POWERUPS, ARMA, etc.).
- Iconos pequeños (círculos de 6px) de color neón junto a labels de sección para rápida identificación.

### 5.4 Notificaciones (toasts)
- Fondo: panel translúcido con borde izquierdo neón (4px).
- Texto: `F_UI`, `NEON_BLANCO`.
- Animación: fade-in rápido (100ms), mantiene 3s, fade-out 300ms.
- Stack: máximo 4, con separación 8px.

## Decisión 6: Skill Tree y Tienda
**Alinear con el nuevo sistema de componentes.**

### Skill Tree
- Panel izquierdo: usar `draw_panel()` con alpha=200.
- Nodos:
  - Disponible: `(220, 220, 240)` con borde `(80, 90, 110)`.
  - Comprado: `(20, 180, 100)` con borde `(10, 120, 60)` y glow leve.
  - Bloqueado: `(45, 45, 55)` con borde `(30, 30, 35)`.
- Conexiones: línea de 2px, color `(80, 90, 110)` si bloqueado, `(20, 180, 100)` si comprado.
- Texto info: `F_UI` para labels, `F_MENU` para nombre componente.

### Tienda
- Items:
  - Disponible: texto `NEON_BLANCO`, precio `NEON_AMARILLO`.
  - Comprado: texto `NEON_VERDE`, overlay `✓ COMPRADO` pequeño a la derecha.
  - Insuficiente: texto `UI_TEXTO_ATENUADO`, precio tachado (línea roja delgada).
- Fondo: `FONDO_SIGUIENTE` con panel central translúcido.

## Tareas de Implementación (Ordenadas)

| # | Tarea | Archivos afectados | Prioridad |
|---|-------|--------------------|-----------|
| 1 | Actualizar paleta en `constantes.py` | `constantes.py` | Alta |
| 2 | Mejorar `PFont` para antialiasing y nuevas escalas | `utilidades.py` | Alta |
| 3 | Crear helpers UI: `draw_panel()`, `draw_bar()` | `utilidades.py` | Alta |
| 4 | Rediseñar HUD lateral (paneles translúcidos, iconos, separadores) | `hud.py` | Alta |
| 5 | Rediseñar menú principal (fondo, selección, tipografía) | `menu.py` | Alta |
| 6 | Rediseñar Settings, Special Modes, Dev Menu | `menu.py` | Media |
| 7 | Mejorar overlay pausa y transiciones | `core/renderer.py`, `core/game.py` | Media |
| 8 | Rediseñar Skill Tree (colores, panel info, tooltips) | `skill_tree.py` | Media |
| 9 | Rediseñar Tienda (estilos de item, pricing visual) | `tienda.py` | Media |
| 10 | Mejorar notificaciones (toasts) | `sistema_notificaciones.py` | Baja |
| 11 | Añadir micro-animaciones (pulse alpha, transiciones tinted) | `utilidades.py`, `core/game.py` | Baja |
| 12 | Ajustar spacing/line-height global en UI | `hud.py`, `menu.py`, `skill_tree.py` | Baja |

## Criterios de Validación
1. **Visual:** Ejecutar el juego y revisar cada estado (MENU, AJUSTES, MODOS_ESPECIALES, MENU_HABILIDADES, TIENDA, JUEGO, PAUSA, GAMEOVER). Verificar contraste, jerarquía y cohesividad.
2. **Performance:** Medir FPS en `JUEGO` con efectos intensivos; no debe bajar de 55 FPS en hardware integrado (RENDER_SCALE=0.7).
3. **Consistencia:** Todos los menús deben compartir el mismo patrón de selección y panel translúcido.
4. **Accesibilidad:** Texto pequeño legible a 1080p; colores no deben saturar la vista en sesiones largas.
5. **Tests:** Ejecutar `pytest` (headless) para confirmar que no hay regresiones funcionales.

## Riesgos
- **Rendering sin antialiasing en fuentes:** Pygame SysFont con antialias consume más CPU. Mitigar: cachear todas las superficies en `PFont` (ya lo hace) y limitar textos únicos por frame.
- **Blur por smoothscale en overlays grandes:** Puede ser costoso en 4K. Mitigar: aplicar solo en overlays de pausa/game over (no en HUD) y cachear la superficie blur.
- **Cambios de color rompen sprites pixel-art:** Mitigar: solo cambiar colores de UI, nunca tocar sprites de juego.

## Preguntas Pendientes
Ninguna. Las decisiones de diseño están cerradas y el plan es ejecutable.
