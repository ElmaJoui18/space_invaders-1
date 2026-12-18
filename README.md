# Space Invaders: Neo Version v3.0.0D

Videojuego de tipo *shoot 'em up* espacial construido en Python con Pygame. Versión 3.0.0D.

## Características

- 6 modos de juego: Normal, Esquiva, Endless, Boss Rush, Time Attack, Challenge.
- Sistema de progresión persistente (mejoras, habilidades, árbol de habilidades, tienda).
- Powerups temporales (escudo, triple disparo, velocidad, misiles teledirigidos, daño en área).
- Jefe (NÚCLEO NODRIZA) con 4 fases y patrones de ataque.
- Sistema de combos, vidas extra y dificultad dinámica.
- Efectos visuales: partículas, screen shake, hit-stop, vinieta roja, números de daño flotantes.
- Capturas de pantalla (F5) y grabación de video (F6) mediante OpenCV / FFmpeg.
- Modo desarrollador, overlay de hitboxes y desactivación de destellos para accesibilidad.
- Pruebas automatizadas con pytest; lint con ruff; tipado estático con mypy.

## Requisitos del sistema

- Python >= 3.9
- Dependencias: ver `requirements.lock` (pygame>=2.5, numpy, opencv-python-headless, pillow, pytest>=7, ruff, mypy).
- En Fedora / KDE Wayland: `sudo dnf install SDL2-devel SDL2_ttf-devel SDL2_image-devel SDL2_mixer-devel wayland-devel libxkbcommon-devel mesa-libGL-devel libX11-devel libXi-devel`.

## Comandos de ejecución

```bash
# Ejecución normal (XWayland fallback)
SDL_VIDEODRIVER=x11 python main.py

# Ejecución en Wayland nativo
SDL_VIDEODRIVER=wayland python main.py

# Modo headless (sin pantalla, para CI / pruebas)
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python main.py
```

## Calidad de código

```bash
# Lint
ruff check .

# Formateo
ruff format .

# Tipado estático
mypy .

# Pruebas
pytest
```

## Controles en juego

| Acción | Tecla |
|--------|-------|
| Movimiento | Flechas izquierda / derecha |
| Disparar | Espacio |
| Dash | Z + flecha izquierda / derecha |
| Fuego concentrado | Mantener arriba y soltar |
| Batallón | B (si desbloqueado) |
| Guardar powerup | G |
| Usar ranura 1 / 2 | 1 / 2 |
| Ultimate | U (cuando barra llena) |
| Pausa | P / ESC |
| Captura de pantalla | F5 |
| Grabar video | F6 (alterna iniciar / detener) |

## Estructura del proyecto

```
main.py                 # Punto de entrada
core/
  game.py               # Bucle principal y orquestación
  renderer.py           # Superficies, overlays, render scale
  render_coordinator.py # Dibujo por estado de juego
  level_manager.py      # Inicio/fin de nivel, transiciones de ola
  input_handler.py      # Entrada de teclado y menús
jugador.py              # Nave, dash, sprites de daño/motor/escudo
alien.py                # Enemigos, jefe, formaciones de ola
balas.py                # Balas del jugador y enemigas
asteroide.py            # Asteroides (modo Esquiva)
sprites_powerups.py     # Sprites y mapeo de powerups
animacion_destruccion.py# Animaciones de explosión
fondo_animado.py        # Fondo de estrellas
mejoras.py              # Sistema de mejoras persistentes
habilidades.py          # Habilidades activas y ultimates
skill_tree.py           # Árbol de habilidades desbloqueables
tienda.py               # Tienda de mejoras
logros.py               # Sistema de logros
high_scores.py          # Tabla de récords
guardado.py             # Persistencia JSON
audio.py                # Música y efectos de sonido
hud.py                  # Interfaz en pantalla
sistema_notificaciones.py# Notificaciones flotantes
media_capture.py        # Capturas y grabación de video
menu.py                 # Menús (principal, ajustes, desarrollador, etc.)
galeria.py              # Galería de enemigos, facción, eventos, nave
ui/                     # Componentes de UI (menú base, animaciones, parallax)
sistemas/               # Sistemas de powerups y clima
tests/                  # Pruebas pytest
```

## Archivos de datos persistentes

- `ajustes.json` — configuración (volúmenes, pantalla, resolución, brillo, dificultad, controles).
- `progreso.json` — progreso del jugador (nivel máximo, veces de esquiva, mejor tiempo Time Attack).
- `high_scores.json` — tabla de récords.
- `logros.json` — logros desbloqueados.
- `error_log.txt` — registro de errores con rotación automática.

## Directorio de capturas

- `capturas/screenshots/captura_YYYYMMDD_HHMMSS.png` — capturas de pantalla (F5).
- `capturas/recordings/grabacion_YYYYMMDD_HHMMSS/video.mp4` — grabaciones de video (F6).
