# Plan de Refactorización - main.py (Space Invaders v3.0.0)

## Hallazgos

### Eficiencia
- **Listas filtradas en bucle caliente**: `state.powerups = [p for p in state.powerups if p is not pu]` se ejecuta dentro de loops de juego (líneas ~632-634). Esto crea listas nuevas cada frame.
- **Dibujado de clima con `random.randint` por frame**: Las secciones de niebla/meteoritos/asteroides del clima generan números aleatorios cada frame en lugar de pre-generar posiciones o usar semillas.
- **Uso de `globals()`**: `recrear_superficies()` asigna variables globales vía `globals()['superficie_juego']` en lugar de encapsularlas en un objeto de renderizado.
- **Mezcla de lógica y renderizado en un solo bucle**: El método `main()` maneja input, update, render y gestión de estados en un solo bloque de >600 líneas, dificultando optimizaciones por frame.

### Legibilidad
- **Bucle principal gigante**: `main()` supera las 700 líneas con anidamientos profundos (eventos, update, draw).
- **Función `dibujar_tutorial` hardcodeada**: Coordenadas Y calculadas manualmente en lugar de usar un layout declarativo.
- **Cadenas de ternarios profundas**: Línea ~630 con `c.NEON_CIAN if ... else (c.NEON_ROSA if ... else (...))` reduce legibilidad.
- **Variables globales dispersas**: `tipo_nivel`, `timer_esquiva`, `asteroides`, `musica_actual`, etc. declaradas en módulo sin encapsulación.

### Seguridad
- **Manejo de excepciones silencioso**: El catch-all en líneas ~890-904 atrapa todas las excepciones y hace `sys.exit(1)` tras 5 errores consecutivos sin garantizar guardado limpio del estado.
- **Acceso sin validación a `state`**: Accesos directos como `state.powerups.pop(0)` sin verificar índices en `handle_input` podrían lanzar `IndexError`.
- **Uso de `globals()`**: Riesgo de colisión de nombres y dificulta análisis estático.

### Buenas prácticas
- **God file**: `main.py` concentra inicialización, input, update, render, save/load.
- **Falta de patrones ECS/State**: No hay separación entre sistemas (render, audio, input, gameplay).
- **Mezcla de concerns**: La función `iniciar_nivel()` resetea estado, cambia música, genera enemigos, configura clima y modos especiales en un solo lugar.

## Recomendaciones accionables

### 1. Extraer `Game` como clase principal (prioridad alta)
- Mover toda la lógica de `main()` a métodos de una clase `Game`:
  - `handle_events(dt)`
  - `update(dt)`
  - `render(surface)`
  - `change_state(new_state)`
- Beneficio: elimina variables globales, agrupa estado, facilita testing.

### 2. Introducir un `Renderer` dedicado (prioridad alta)
- Encapsular superficies (`superficie_juego`, `superficie_niebla`, `superficie_flash`, `superficie_vinieta_roja`) en un objeto.
- Eliminar `globals()` en `recrear_superficies()`.
- Centralizar toda la lógica de blit, shake, fade y overlays.

### 3. Refactorizar manejo de input por estado (prioridad media)
- Implementar un mapa de `{estado: InputHandler}` o un método `handle_input(ev)` por estado dentro de la clase `Game`.
- Evitar la cascada gigante de `if state.estado == ...`.

### 4. Optimizar filtrado de entidades en bucle caliente (prioridad media)
- Usar listas filtradas o eliminar por índice invertido en lugar de crear listas nuevas por comprensión dentro del update.
- Pre-generar posiciones aleatorias del clima por nivel en lugar de por frame.

### 5. Centralizar gestión de powerups (prioridad media)
- Extraer la lógica de activación de powerups (líneas ~600-634) a un método `PowerupSystem.update(dt, nave_rect)`.
- Usar un diccionario de handlers por tipo en lugar de `if/elif` encadenados.

### 6. Mejorar manejo de errores (prioridad baja-media)
- Antes de `sys.exit(1)` en el catch, intentar guardar progreso de forma segura.
- Loggear con trazas más ricas (frame number, estado actual, nivel).

### 7. Eliminar código muerto o muerto aparente (prioridad baja)
- Línea ~812: `if state.escudo_activo: pass` - verificar si debe dibujarse algo.
- Variables como `errores_consecutivos` solo se usan en el catch; evaluar si aportan valor real.

## Orden sugerido de implementación
1. Crear clase `Game` y mover inicialización y bucle principal.
2. Crear clase `Renderer` y migrar superficies.
3. Refactorizar input handling a mapa de handlers.
4. Extraer sistemas (PowerupSystem, ClimateSystem) para limpiar el update.
5. Optimizar filtrado de listas en update.
6. Mejorar manejo de excepciones.

## Validación
- Ejecutar el juego y recorrer todos los estados (MENU, JUEGO, PAUSA, TIENDA, GAMEOVER, SIGUIENTE_NIVEL, MODOS_ESPECIALES, TUTORIAL, MENU_HABILIDADES, MENU_DEV, AJUSTES).
- Verificar que no se pierden superficies, música o estado al cambiar de nivel.
- Medir FPS antes/después con perfilador si es posible.
