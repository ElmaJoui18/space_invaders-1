# Plan: Empaquetado .exe (Windows) y .deb (Linux)

## Objetivo
Generar un ejecutable Windows portable y un paquete Debian/Ubuntu instalable para el juego, manteniendo retrocompatibilidad y empaquetado correcto de assets.

## Alcance
- `main.py` es el entry point y carga `core/game.py`.
- Assets necesarios en runtime: `fonts/`, `sprites/`, `assets/music/`, `assets/sfx/`, `ajustes.json`, `progreso.json`, `logros.json`, `high_scores.json`.
- Dependencia externa: `pygame>=2.5`.

## Fuera de alcance (esta fase)
- Icono personalizado del juego (no existe en el repo).
- Auto-updater o tienda de actualizaciones.
- Firma de código o code signing.
- Soporte para macOS (.app/.dmg).

## Decisión pendiente
1. **Nombre del ejecutable/paquete y ruta de icono**  
   Recomiendo: nombre interno `space-invaders-neo`, ejecutable `game.exe` en Windows, paquete `.deb` como `space-invaders-neo`.  
   Si quieres un icono personalizado, necesito la ruta de un `.ico` (Windows) y `.png` (Linux). Si no, uso un icono placeholder generado automáticamente.

## Plan de ejecución

### 1. Preparar proyecto para PyInstaller
- Crear `build_configs/pyinstaller.spec` para Windows y otro para Linux, o un solo spec con variables.
- Usar `main.py` como entry point.
- Incluir datas: `fonts/**/*.ttf`, `sprites/**/*`, `assets/music/**/*`, `assets/sfx/**/*`, `ajustes.json`, `progreso.json`, `logros.json`, `high_scores.json`.
- Establecer `console=False` en Windows (juego SDL) y `onefile=True` para `.exe` portable.
- En Linux, `onefile=False` por defecto es más estable; el `.deb` empaquetará la carpeta resultante.

### 2. Ejecutable Windows (.exe)
- Generar con PyInstaller en entorno Windows (o Wine cross-compile, aunque se recomienda build nativo).
- Comando esperado:
  ```bash
  pyinstaller --noconfirm --onefile --windowed --name "SpaceInvadersNeo" --add-data "fonts;fonts" --add-data "sprites;sprites" --add-data "assets;assets" --add-data "ajustes.json;." --add-data "progreso.json;." --add-data "logros.json;." --add-data "high_scores.json;." main.py
  ```
- El `.exe` resultante va en `dist/SpaceInvadersNeo.exe`.
- Prueba: ejecutar en Windows 10/11 sin Python instalado, verificar que carga sprites, fonts, audio y guardado.

### 3. Paquete Debian (.deb)
- Estructura de paquete:
  - `/usr/bin/space-invaders-neo` (script wrapper o symlink al ejecutable)
  - `/usr/share/games/space-invaders-neo/` (binario, fonts, sprites, assets, json)
  - `/usr/share/applications/space-invaders-neo.desktop`
  - `/usr/share/icons/hicolor/.../space-invaders-neo.png` (icono)
- Crear `.desktop` con categorías `Game;ArcadeGame;`.
- Empaquetar con `dpkg-deb --build space-invaders-neo_1.0.0_amd64`.
- Dependencias del paquete: `python3 (>=3.8)` no es necesario si se empaqueta como standalone, pero se recomienda declarar `libc6`, `libsdl2-2.0-0`, `libasound2` por robustez si se usan binarios dinámicos de pygame.

### 4. CI/CD (opcional pero recomendado)
- Agregar `release.yml` para GitHub Actions:
  - Job `build-windows`: ejecuta en `windows-latest`, instala pygame, corre PyInstaller, sube `.exe` como artifact.
  - Job `build-deb`: ejecuta en `ubuntu-latest`, instala dependencias, genera `.deb`, sube como artifact/release.

## Riesgos
- PyInstaller puede fallar con pygame si no se incluyen los SDL DLLs/libs. Solución: usar `--collect-all pygame` o agregar manualmente `libSDL2*.dll` en Windows.
- En Linux `.deb`, si se empaqueta como standalone, el binario suele ser un ELF con intérprete Python embebido; verificar `file` en el build.
- Assets grandes (sprites/audio) inflan el `.exe`. Si es problema, usar `--onedir` en lugar de `--onefile`.

## Validación
- Ejecutar el `.exe` en Windows sin Python instalado.
- Instalar `.deb` en Ubuntu/Debian con `sudo dpkg -i`, verificar menú de aplicaciones y ejecutable desde terminal.
- Confirmar que `fonts/PressStart2P.ttf`, `fonts/VT323.tto`, `sprites/`, `assets/` se empaquetan y cargan correctamente.
