@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo  Space Invaders Neo - Build Windows .exe
echo ============================================================
echo.

set "PROJECT_ROOT=%~dp0.."
set "DIST_DIR=%PROJECT_ROOT%\dist"
set "BUILD_DIR=%PROJECT_ROOT%\build"

echo Project root: %PROJECT_ROOT%
echo.

REM Use a temporary venv to keep dependencies isolated
set "VENV_DIR=%BUILD_DIR%\.exe_venv"
if not exist "%VENV_DIR%" (
    echo [INFO] Creating temporary virtualenv...
    python -m venv "%VENV_DIR%"
)
echo [OK] Virtualenv ready.

echo [INFO] Installing project dependencies in venv...
"%VENV_DIR%\Scripts\pip.exe" install --quiet --upgrade pip 2>&1 | tail -3 || true
"%VENV_DIR%\Scripts\pip.exe" install --quiet pyinstaller 2>&1 | tail -3 || true
if exist "%PROJECT_ROOT%\requirements.txt" (
    "%VENV_DIR%\Scripts\pip.exe" install --quiet -r "%PROJECT_ROOT%\requirements.txt" 2>&1 | tail -5
) else (
    "%VENV_DIR%\Scripts\pip.exe" install --quiet pygame numpy opencv-python-headless pillow 2>&1 | tail -5
)
echo [OK] Dependencies installed.

echo [INFO] Verifying pygame in venv...
"%VENV_DIR%\Scripts\python.exe" -c "import pygame; print('pygame', pygame.version.ver)" 2>&1
if errorlevel 1 (
    echo [FAIL] pygame is not available in venv.
    pause
    exit /b 1
)
echo [OK] pygame is available.

REM Clean previous build artifacts
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"
if exist "%BUILD_DIR%\space-invaders-neo" rmdir /s /q "%BUILD_DIR%\space-invaders-neo"
if exist "%BUILD_DIR%\space-invaders-neo-win" rmdir /s /q "%BUILD_DIR%\space-invaders-neo-win"

echo [INFO] Building Windows binary with PyInstaller...
cd /d "%PROJECT_ROOT%"
"%VENV_DIR%\Scripts\python.exe" -m PyInstaller --noconfirm --onedir --name "space-invaders-neo" ^
    --collect-all pygame ^
    --add-data "fonts;fonts" ^
    --add-data "sprites;sprites" ^
    --add-data "assets;assets" ^
    --add-data "ajustes.json;." ^
    --add-data "progreso.json;." ^
    --add-data "logros.json;." ^
    --add-data "high_scores.json;." ^
    --add-data "tools/ffmpeg.exe;tools" ^
    --add-data "tools/ffprobe.exe;tools" ^
    --add-data "tools/ffplay.exe;tools" ^
    --hidden-import=pygame ^
    --hidden-import=pygame.font ^
    --hidden-import=pygame.mixer ^
    --hidden-import=pygame.image ^
    --hidden-import=numpy ^
    --hidden-import=cv2 ^
    --hidden-import=media_capture ^
    --hidden-import=galeria ^
    --hidden-import=menu ^
    --hidden-import=core.game ^
    --hidden-import=core.renderer ^
    --hidden-import=systems.powerup_system ^
    --hidden-import=systems.climate_system ^
    --hidden-import=sprites_powerups ^
    --hidden-import=fondo_animado ^
    --hidden-import=animacion_destruccion ^
    --hidden-import=sistema_notificaciones ^
    --hidden-import=PIL ^
    --hidden-import=PIL.Image ^
    space-invaders-neo.spec 2>&1 | tail -20

if not exist "%DIST_DIR%\space-invaders-neo" (
    echo [FAIL] Build failed.
    pause
    exit /b 1
)

echo [OK] Windows binary built.
echo [INFO] Packaging for itch.io...

set "ITCH_DIR=%BUILD_DIR%\itch-build"
if exist "%ITCH_DIR%" rmdir /s /q "%ITCH_DIR%"
mkdir "%ITCH_DIR%"

xcopy /E /I /Y "%DIST_DIR%\space-invaders-neo\*" "%ITCH_DIR%\"

echo [OK] itch.io package ready: %ITCH_DIR%
echo.
echo To upload to itch.io:
echo   1. Zip the contents of %ITCH_DIR%
echo   2. Upload the zip to itch.io as a Windows build
echo.

pause
