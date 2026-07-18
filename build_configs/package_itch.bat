@echo off
setlocal enabledelayedexpansion

set "BUILD_DIR=%~dp0..\build"
set "ITCH_DIR=%BUILD_DIR%\itch-build"
set "ZIP_DIR=%BUILD_DIR%\itch-zip"

echo ============================================================
echo  Space Invaders Neo - Package for itch.io
echo ============================================================
echo.

if not exist "%ITCH_DIR%" (
    echo [FAIL] itch build directory not found: %ITCH_DIR%
    echo Run build_exe.bat first.
    pause
    exit /b 1
)

if exist "%ZIP_DIR%" rmdir /s /q "%ZIP_DIR%"
mkdir "%ZIP_DIR%"

echo [INFO] Creating zip package...
powershell -Command "Compress-Archive -Path '%ITCH_DIR%\*' -DestinationPath '%ZIP_DIR%\space-invaders-neo-windows.zip' -Force"

if exist "%ZIP_DIR%\space-invaders-neo-windows.zip" (
    echo [OK] Package created: %ZIP_DIR%\space-invaders-neo-windows.zip
    echo.
    echo Upload this file to itch.io as a Windows build.
) else (
    echo [FAIL] Failed to create zip package.
)

pause
