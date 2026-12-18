# Plan: Animaciones de Menú y Transiciones de Pantalla

## Objetivo
Agregar animaciones de menú y transiciones de pantalla usando únicamente código (sin sprites nuevos ni assets externos). Todo se logra con `pygame.draw`, transformaciones de `Surface`, interpolación matemática (sin/cos, lerp) y manejo de alpha.

## Estado Actual
- **Transiciones**: Ya existe `dibujar_transicion()` en `utilidades.py` con fade básico (alpha blend). Controlado por `state.fade_alpha` y `state.fade_target`.
- **Estrellas**: Ya existe `state.estrellas` (lista de tuplas `(x, y, velocidad)`) con actualización en `_actualizar_estrellas()`. Actualmente son 1 pixel, 1 capa, velocidad única.
- **Texto**: Usa clase `PFont` con `blit_c()` (centrado) y `blit()` (izquierda). Coordenadas Y hardcodeadas en algunos lugares.
- **Menú**: Clase `MenuBase` con métodos `dibujar_lados()`, `dibujar_centro()`, `dibujar_titulo()`, etc.

## Requisitos del Usuario
1. **Transición fade in/out** entre estados del juego
2. **Texto animado**: Todos los textos flotan con `sin()`, opciones parpadean cuando el indicador está sobre ellas
3. **Fondo parallax**: 2-3 capas de profundidad, visible en todos los menús y en esquinas del gameplay (áreas del HUD)
4. **Corregir centrado**: Reemplazar coordenadas hardcodeadas por centrado dinámico

## Plan de Implementación

### Fase 1: Sistema de Fondo Parallax (`ui/parallax_starfield.py`)
Crear nuevo módulo para manejar el fondo de estrellas con múltiples capas.

**Estructura:**
```python
class ParallaxLayer:
    """Una capa de estrellas con velocidad y tamaño propios."""
    def __init__(self, num_stars, speed_range, size_range, color_range):
        self.stars = [...]  # (x, y, size, color, speed)
    
    def actualizar(self, dt):
        # Mover estrellas hacia abajo, wrap around
    
    def dibujar(self, surface, area=None):
        # Dibujar estrellas como rectángulos/círculos pequeños
        # area = rectángulo limitante (opcional, para esquinas del HUD)

class ParallaxStarfield:
    """Administra múltiples capas de parallax."""
    def __init__(self):
        self.layers = [
            ParallaxLayer(80, (0.1, 0.3), (1, 2), [(180, 190, 210), (140, 150, 170)]),  # Lejanas
            ParallaxLayer(50, (0.3, 0.6), (2, 3), [(200, 210, 230), (160, 170, 190)]),  # Medias
            ParallaxLayer(30, (0.6, 1.2), (2, 4), [(230, 240, 255), (200, 220, 255)]),  # Cercanas
        ]
    
    def actualizar(self, dt)
    def dibujar(self, surface, area=None)
```

**Puntos clave:**
- Cada capa tiene diferente velocidad (parallax), tamaño y color
- Las estrellas se dibujan como `pygame.draw.rect` o `pygame.draw.circle`
- El parámetro `area` permite limitar el dibujo a rectángulos específicos (esquinas del HUD en gameplay)
- Las estrellas hacen wrap around cuando salen de la pantalla

### Fase 2: Mejorar Transiciones (`utilidades.py`)
Mejorar el sistema de fade existente para que sea más suave y configurable.

**Cambios:**
```python
def dibujar_transicion(pantalla, state):
    """Fade mejorado con curva de interpolación suave."""
    alpha = getattr(state, 'fade_alpha', 0)
    if alpha > 0:
        # ... existente ...
        # Agregar: usar lerp para transición más suave
        # Agregar: soporte para diferentes tipos de transición (fade to black, fade to color)
```

**Mejoras:**
- La transición actual ya funciona, pero se puede mejorar la curva de interpolación
- Agregar función `iniciar_transicion(estado_destino, duracion_ms)` para controlar duración
- El fade actual usa paso fijo `max(8, int(abs(fade_target - fade_alpha) * 0.35))` - se puede hacer más suave con lerp

### Fase 3: Animaciones de Menú (`ui/menu_animations.py`)
Crear módulo para manejar animaciones de texto en menús.

**Estructura:**
```python
class MenuAnimations:
    """Maneja animaciones para elementos de menú."""
    
    @staticmethod
    def calcular_offset_flotacion(tiempo, amplitud=4, velocidad=2.5):
        """Calcula offset Y para efecto de flotación con sin()."""
        return int(math.sin(tiempo * velocidad) * amplitud)
    
    @staticmethod
    def calcular_alpha_parpadeo(tiempo, velocidad=5, min_alpha=100, max_alpha=255):
        """Calcula alpha para efecto de parpadeo/blink."""
        t = (math.sin(tiempo * velocidad) + 1) / 2  # 0 a 1
        return int(min_alpha + (max_alpha - min_alpha) * t)
    
    @staticmethod
    def calcular_escala_pulso(tiempo, velocidad=3, min_scale=1.0, max_scale=1.05):
        """Calcula escala para efecto de pulso en texto seleccionado."""
        t = (math.sin(tiempo * velocidad) + 1) / 2
        return min_scale + (max_scale - min_scale) * t
```

### Fase 4: Integrar Animaciones en `MenuBase`
Modificar `ui/menu_base.py` para usar las animaciones.

**Cambios en `MenuBase`:**
```python
class MenuBase:
    def __init__(self):
        self.tiempo_animacion = 0  # Acumulador de tiempo para animaciones
    
    def actualizar_animacion(self, dt):
        self.tiempo_animacion += dt
    
    def dibujar_titulo_animado(self, pantalla, texto, color, y=None):
        """Dibuja título con efecto de flotación."""
        y_base = y if y is not None else 70
        offset_y = MenuAnimations.calcular_offset_flotacion(self.titulo_animacion)
        # ... dibujar con y + offset_y
    
    def dibujar_opcion_animada(self, pantalla, texto, y, seleccionada, color_sel, color_no_sel):
        """Dibuja opción con flotación + parpadeo si está seleccionada."""
        offset_y = MenuAnimations.calcular_offset_flotacion(self.tiempo_animacion)
        if seleccionada:
            alpha = MenuAnimations.calcular_alpha_parpadeo(self.tiempo_animacion)
            # Dibujar con alpha modificado
```

### Fase 5: Integrar en `core/game.py`
Modificar el game loop para actualizar y dibujar las animaciones.

**Cambios en `_render()`:**
```python
def _render(self, ta):
    # ... existente ...
    if state.estado == "MENU":
        self.menu_principal.actualizar_animacion(dt)
        self.menu_principal.dibujar(self.pantalla)
        self.parallax_starfield.dibujar(self.pantalla)  # Fondo parallax
    # ... otros estados ...
```

**Cambios en `run()`:**
```python
# Inicializar parallax_starfield en __init__
self.parallax_starfield = ParallaxStarfield()

# En el loop principal:
self.parallax_starfield.actualizar(dt)
```

### Fase 6: Fondo en Gameplay (Esquinas del HUD)
Modificar el render del gameplay para mostrar estrellas solo en las esquinas.

**En `_render_juego()`:**
```python
def _render_juego(self, ta):
    # ... existente ...
    # Dibujar parallax solo en áreas del HUD (esquinas izquierda y derecha)
    hud_izq = pygame.Rect(0, 0, int(c.ANCHO * 0.15), c.ALTO)
    hud_der = pygame.Rect(int(c.ANCHO * 0.85), 0, int(c.ANCHO * 0.15), c.ALTO)
    self.parallax_starfield.dibujar(sj, area=hud_izq)
    self.parallax_starfield.dibujar(sj, area=hud_der)
```

### Fase 7: Centrado Dinámico de Texto
Reemplazar coordenadas hardcodeadas por centrado dinámico.

**En `MenuBase` y subclases:**
```python
def dibujar_titulo(self, pantalla, texto, color, y=None):
    y = y if y is not None else 70
    for linea in u.F_TITULO.wrap(texto, int(c.ANCHO * 0.6)):
        # Usar blit_c que ya centra automáticamente
        u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, color)
        y += u.F_TITULO.alto(linea) + 6
    return y
```

**Nota:** El sistema `PFont.blit_c()` ya centra automáticamente. El problema es cuando se usa `blit()` con coordenadas X hardcodeadas. Se debe reemplazar por `blit_c()` donde sea posible.

## Archivos a Crear/Modificar

### Crear:
1. `ui/parallax_starfield.py` - Sistema de estrellas parallax
2. `ui/menu_animations.py` - Funciones de animación (flotación, parpadeo, pulso)

### Modificar:
1. `ui/menu_base.py` - Integrar animaciones
2. `menu.py` - Usar métodos animados
3. `galeria.py` - Usar métodos animados
4. `core/game.py` - Integrar parallax y animaciones en el loop
5. `utilidades.py` - Mejorar `dibujar_transicion()`
6. `game_state.py` - Agregar `fade_duration` y `fade_start_time` para transiciones configurables

## Detalles Técnicos

### Efecto de Flotación
```python
offset_y = int(math.sin(tiempo * velocidad) * amplitud)
# tiempo: acumulador de segundos
# velocidad: radianes por segundo (2-4 para flotación suave)
# amplitud: píxeles de desplazamiento (3-6)
```

### Efecto de Parpadeo (Blink)
```python
t = (math.sin(tiempo * velocidad) + 1) / 2  # Normalizado 0-1
alpha = int(min_alpha + (max_alpha - min_alpha) * t)
# Aplicar alpha a la Surface del texto antes de blitear
```

### Parallax de Estrellas
- Capa 1 (lejana): velocidad 0.1-0.3, tamaño 1-2px, color gris claro
- Capa 2 (media): velocidad 0.3-0.6, tamaño 2-3px, color blanco grisáceo
- Capa 3 (cercana): velocidad 0.6-1.2, tamaño 2-4px, color blanco brillante

### Fade Mejorado
```python
# En lugar de paso fijo, usar lerp con duración configurable
progreso = min(1.0, (tiempo_actual - fade_start) / fade_duration)
alpha = int(255 * (1 - progreso))  # De 255 a 0
```

## Orden de Implementación
1. Crear `ui/parallax_starfield.py`
2. Crear `ui/menu_animations.py`
3. Modificar `ui/menu_base.py` para integrar animaciones
4. Modificar `menu.py` y `galeria.py` para usar animaciones
5. Modificar `core/game.py` para integrar parallax y animaciones
6. Mejorar `dibujar_transicion()` en `utilidades.py`
7. Agregar fondo parallax en esquinas del gameplay
8. Verificar centrado dinámico de texto

## Validación
- `python -m py_compile ui/parallax_starfield.py ui/menu_animations.py ui/menu_base.py menu.py galeria.py core/game.py utilidades.py`
- Verificar que el menú principal muestra:
  - Título flotando suavemente
  - Todas las opciones flotando
  - Opción seleccionada parpadea
  - Fondo de estrellas con parallax visible
- Verificar que las transiciones entre estados son suaves
- Verificar que en gameplay las estrellas solo aparecen en esquinas del HUD
- Verificar que todo el texto está correctamente centrado

## Riesgos y Mitigaciones
- **Rendimiento**: Múltiples capas de estrellas pueden afectar FPS. Mitigación: limitar número de estrellas por capa, usar `pygame.draw.rect` en lugar de superficies complejas.
- **Compatibilidad**: Las animaciones no deben romper la navegación por teclado. Mitigación: las animaciones solo afectan el render, no la lógica de input.
- **Accesibilidad**: El parpadeo puede ser molesto para algunos usuarios. Mitigación: respetar `state.disable_flashes` para desactivar parpadeo.
