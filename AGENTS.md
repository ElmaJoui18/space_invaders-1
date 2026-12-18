# AGENTS.md — Space Invaders: Neo Version v3.0.0D

## Propósito del proyecto

Clon moderno de *Space Invaders* construido en Python con Pygame. Versión 3.0.0D. Arquitectura modular con estado centralizado, seis modos de juego, progresión persistente y herramientas de captura integradas.

## Archivos clave y responsabilidades

| Archivo | Responsabilidad |
|---------|-----------------|
| `main.py` | Punto de entrada; instancia `Game` y ejecuta `run()`. |
| `core/game.py` | `Game` class: bucle principal a 60 FPS, estados, lógica de juego, manejo de errores. |
| `core/renderer.py` | `Renderer`: superficies, overlays (flash, vinieta), renderizado escalado. |
| `core/render_coordinator.py` | `RenderCoordinator`: dibujo por estado (menú, juego, galería, tienda, etc.). |
| `core/level_manager.py` | `LevelManager`: inicio/fin de nivel, transiciones de ola, generación de enemigos. |
| `core/input_handler.py` | `InputHandler`: eventos de teclado y menús. |
| `game_state.py` | `GameState`: estado mutable global (`state` instancia singleton). `GameMode` enum. |
| `jugador.py` | `Nave`: movimiento, dash, sprites de daño/motor/escudo, cañones laterales. |
| `alien.py` | Enemigos, jefe (NÚCLEO NODRIZA), formaciones de ola, eventos de nivel. |
| `balas.py` | Balas del jugador y enemigas, colisiones. |
| `mejoras.py` / `habilidades.py` / `skill_tree.py` | Mejoras persistentes, habilidades activas, árbol de habilidades. |
| `tienda.py` / `logros.py` / `high_scores.py` / `guardado.py` | Tienda, logros, récords, persistencia JSON. |
| `audio.py` | Música y efectos de sonido, control de intensidad y volúmenes. |
| `hud.py` | HUD en pantalla durante el juego. |
| `sistema_notificaciones.py` | Notificaciones flotantes temporales. |
| `media_capture.py` | `MediaCapture`: capturas de pantalla (F5) y grabación de video (F6). |
| `menu.py` / `galeria.py` / `ui/` | Menús, galería y componentes de UI. |
| `sistemas/powerup_system.py` / `sistemas/climate_system.py` | Sistemas de powerups y clima/entorno. |
| `sprites_powerups.py` / `animacion_destruccion.py` / `fondo_animado.py` | Sprites de powerups, animaciones de destrucción, fondo de estrellas. |
| `constantes.py` | Constantes de juego, paleta de colores, sprites pixel art, formaciones. |
| `utilidades.py` | Utilidades generales (assets, partículas, renderizado de sprites). |

## Comandos disponibles

```bash
# Ejecutar el juego
SDL_VIDEODRIVER=x11 python main.py          # X11 / XWayland
SDL_VIDEODRIVER=wayland python main.py       # Wayland nativo
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python main.py  # Headless

# Calidad de código
ruff check .                                 # Lint
ruff format .                                # Formateo
mypy .                                       # Tipado estático

# Pruebas
pytest                                       # Suite completa
pytest tests/                                # Directorio de tests
```

## Convenciones de código

- **Sin comentarios** en el código a menos que el usuario lo solicite explícitamente.
- Estilo de ruff: línea máxima 100 caracteres, ignorar E501, importos isort con first-party conocido.
- mypy: Python 3.9, `warn_return_any = false`, `warn_unused_ignores = true`, `ignore_missing_imports = true`, `disallow_untyped_defs = false`.
- Estado centralizado: `game_state.state` es la instancia global; acceder a través de ella en lugar de pasar estado por parámetros cuando sea posible.
- Rutas de assets: usar `utilidades.get_asset_path()` para compatibilidad con PyInstaller (`_MEIPASS`).

## Problemas conocidos y correcciones previas (memoria del proyecto)

- `core/game.py`: no usar `self.g.sistema_powerups_sprites` (no existe); usar `obtener_sistema_powerups()`.
- `game_state.py`: `self.max_difficulty_multiplier = 3.0` requerido para evitar `AttributeError`.
- `ui/menu_base.py`: usar `pygame.transform.scale` en lugar de `smoothscale` en superficies de fuentes (evita cierre inmediato en menú).
- `balas.py`: eliminar `trigger_screen_shake` en `_aplicar_daño_enemigo` para evitar parpadeo excesivo al disparar enemigos.
- `core/game.py`: inicializar `self.parallax_starfield` en `__init__` para evitar cierre al iniciar el juego.

## Entorno documentado

- Fedora con KDE Plasma / Wayland; fallback X11 (`SDL_VIDEODRIVER=x11`).
- Dependencias del sistema: `SDL2-devel`, `SDL2_ttf-devel`, `SDL2_image-devel`, `SDL2_mixer-devel`, `wayland-devel`, `libxkbcommon-devel`, `mesa-libGL-devel`, `libX11-devel`, `libXi-devel`.

## Teclas de captura de media

- `F5`: captura de pantalla PNG en `capturas/screenshots/`.
- `F6`: alterna grabación de video en `capturas/recordings/` (OpenCV → FFmpeg → frames PNG fallback).
