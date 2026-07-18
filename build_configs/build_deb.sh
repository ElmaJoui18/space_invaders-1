#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIST_DIR="$PROJECT_ROOT/dist"
BUILD_DIR="$PROJECT_ROOT/build"
DEB_DIR="$PROJECT_ROOT/build/deb"
DEB_PKG="space-invaders-neo"
DEB_VERSION="1.0.0"
DEB_ARCH="amd64"

echo "============================================================"
echo " Space Invaders Neo - Build Linux .deb"
echo "============================================================"
echo ""
echo "Project root: $PROJECT_ROOT"
echo ""

# Use a temporary venv to avoid PEP 668 issues
VENV_DIR="$BUILD_DIR/.deb_venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "[INFO] Creating temporary virtualenv..."
    python3 -m venv "$VENV_DIR"
fi
echo "[OK] Virtualenv ready."

# Install project dependencies and pyinstaller in venv
echo "[INFO] Installing project dependencies in venv..."
"$VENV_DIR/bin/pip" install --quiet --upgrade pip 2>&1 | tail -3 || true
"$VENV_DIR/bin/pip" install --quiet pyinstaller 2>&1 | tail -3 || true
if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
    "$VENV_DIR/bin/pip" install --quiet -r "$PROJECT_ROOT/requirements.txt" 2>&1 | tail -5
else
    "$VENV_DIR/bin/pip" install --quiet pygame numpy opencv-python-headless 2>&1 | tail -5
fi
echo "[OK] Dependencies installed."

# Verify pygame is available in venv
echo "[INFO] Verifying pygame in venv..."
if "$VENV_DIR/bin/python" -c "import pygame; print('pygame', pygame.version.ver)" 2>&1; then
    echo "[OK] pygame is available."
else
    echo "[FAIL] pygame is not available in venv."
    exit 1
fi

# Clean
rm -rf "$BUILD_DIR/pkg" "$DIST_DIR"
mkdir -p "$DIST_DIR"
mkdir -p "$DEB_DIR"

# Build Linux binary (onedir mode)
echo "[INFO] Building Linux binary with PyInstaller..."
cd "$PROJECT_ROOT"
"$VENV_DIR/bin/python" -m PyInstaller --noconfirm --onedir --name "$DEB_PKG" \
    --collect-all pygame \
    --add-data "fonts:fonts" \
    --add-data "sprites:sprites" \
    --add-data "assets:assets" \
    --add-data "ajustes.json:." \
    --add-data "progreso.json:." \
    --add-data "logros.json:." \
    --add-data "high_scores.json:." \
    --hidden-import=pygame \
    --hidden-import=pygame.font \
    --hidden-import=pygame.mixer \
    --hidden-import=pygame.image \
    --hidden-import=numpy \
    --hidden-import=cv2 \
    --hidden-import=media_capture \
    --hidden-import=galeria \
    --hidden-import=menu \
    --hidden-import=core.game \
    --hidden-import=core.renderer \
    --hidden-import=systems.powerup_system \
    --hidden-import=systems.climate_system \
    --hidden-import=sprites_powerups \
    --hidden-import=fondo_animado \
    --hidden-import=animacion_destruccion \
    --hidden-import=sistema_notificaciones \
    main.py 2>&1 | tail -20

if [ ! -d "$DIST_DIR/$DEB_PKG" ]; then
    echo "[FAIL] Build failed."
    exit 1
fi
echo "[OK] Linux binary built."

# Create .deb structure
echo "[INFO] Creating .deb package..."
mkdir -p "$DEB_DIR/DEBIAN"
mkdir -p "$DEB_DIR/usr/share/games/$DEB_PKG"
mkdir -p "$DEB_DIR/usr/share/applications"
mkdir -p "$DEB_DIR/usr/share/icons/hicolor/256x256/apps"
mkdir -p "$DEB_DIR/usr/bin"

# Copy binary and assets
cp -r "$DIST_DIR/$DEB_PKG/"* "$DEB_DIR/usr/share/games/$DEB_PKG/"

# Create wrapper script
cat > "$DEB_DIR/usr/bin/$DEB_PKG" << 'EOF'
#!/usr/bin/env bash
cd /usr/share/games/space-invaders-neo
exec /usr/share/games/space-invaders-neo/space-invaders-neo "$@"
EOF
chmod +x "$DEB_DIR/usr/bin/$DEB_PKG"

# Create .desktop file
cat > "$DEB_DIR/usr/share/applications/$DEB_PKG.desktop" << EOF
[Desktop Entry]
Name=Space Invaders Neo
Comment=Arcade space shooter
Exec=$DEB_PKG
Icon=$DEB_PKG
Terminal=false
Type=Application
Categories=Game;ArcadeGame;
Keywords=game;arcade;space;shooter;
EOF

# Copy icon if exists
if [ -f "$PROJECT_ROOT/assets/icon.png" ]; then
    cp "$PROJECT_ROOT/assets/icon.png" "$DEB_DIR/usr/share/icons/hicolor/256x256/apps/$DEB_PKG.png"
elif [ -f "$PROJECT_ROOT/sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png" ]; then
    cp "$PROJECT_ROOT/sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png" "$DEB_DIR/usr/share/icons/hicolor/256x256/apps/$DEB_PKG.png"
fi

# Create control file
cat > "$DEB_DIR/DEBIAN/control" << EOF
Package: $DEB_PKG
Version: $DEB_VERSION
Architecture: $DEB_ARCH
Maintainer: Space Invaders Neo Team
Depends: libc6 (>= 2.35), libasound2, libsdl2-2.0-0, libgl1, libx11-6, libxext6, libxrender1, libxrandr2, libxi6, libxcursor1, libxinerama1, libxfixes3, libxss1, libxtst6
Section: games
Priority: optional
Homepage: https://github.com/your-repo/space-invaders-neo
Description: Space Invaders Neo - Arcade space shooter with modern mechanics
 A retro-inspired arcade shooter with modern mechanics, featuring multiple game modes,
 enemy factions, skill trees, and media capture capabilities.
EOF

# Build .deb
DEB_FILE="$DIST_DIR/${DEB_PKG}_${DEB_VERSION}_${DEB_ARCH}.deb"
dpkg-deb --build "$DEB_DIR" "$DEB_FILE"

echo ""
echo "[SUCCESS] .deb package built: $DEB_FILE"
echo ""
echo "To install:"
echo "  sudo dpkg -i $DEB_FILE"
echo ""
