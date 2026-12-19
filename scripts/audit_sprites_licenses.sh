#!/usr/bin/env bash
# =============================================================================
# audit_sprites_licenses.sh — Auditoría de licencias de sprites y fuentes
# Space Invaders: Neo v3.0.0D
# =============================================================================

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AUDIT_FILE="$PROJECT_ROOT/docs/inventory/LICENSE_SPRITES_AUDIT.md"
LICENSE_FILE="$PROJECT_ROOT/docs/inventory/LICENSE_SPRITES.md"

log_info() { echo -e "\033[0;34m[INFO]\033[0m $*"; }
log_ok()   { echo -e "\033[0;32m[OK]\033[0m $*"; }
log_warn() { echo -e "\033[1;33m[WARN]\033[0m $*"; }
log_err()  { echo -e "\033[0;31m[ERR]\033[0m $*"; }

log_info "Iniciando auditoría de sprites y fuentes"
log_info "Proyecto: $PROJECT_ROOT"

# -----------------------------------------------------------------------------
# Paso 1: Inventario de sprites
# -----------------------------------------------------------------------------
log_info "Paso 1: Escaneando directorios de sprites..."

cat > "$AUDIT_FILE" <<'AUDEOF'
# Auditoría de Licencias — Sprites y Fuentes

**Fecha:** $(date +%F)
**Estado:** EN PROGRESO
**Alcance:** `sprites/`, `fonts/`

---

## 1. Inventario de directorios de sprites

| Directorio | Archivos | Tamaño | Formatos | Descripción |
|------------|----------|--------|----------|-------------|
AUDEOF

# Escanear sprites
find "$PROJECT_ROOT/sprites" -type f \( -name "*.png" -o -name "*.aseprite" -o -name "*.txt" \) | while read f; do
    size=$(stat -c%s "$f" 2>/dev/null || stat -f%z "$f" 2>/dev/null)
    rel="${f#$PROJECT_ROOT/}"
    echo "| \`$rel\` | 1 | $(numfmt --to=iec $size 2>/dev/null || echo "${size}B") | ${f##*.} | Sprite/asset |" >> "$AUDIT_FILE"
done

# Resumen por directorio
cat >> "$AUDIT_FILE" <<'AUDEOF'

---

## 2. Resumen por facción/directorio

| Directorio | PNGs | Aseprite | Total | Uso en juego |
|------------|------|----------|-------|--------------|
AUDEOF

for dir in "$PROJECT_ROOT/sprites"/*/; do
    [[ -d "$dir" ]] || continue
    name=$(basename "$dir")
    pngs=$(find "$dir" -name "*.png" | wc -l)
    ase=$(find "$dir" -name "*.aseprite" | wc -l)
    total=$((pngs + ase))
    echo "| \`sprites/$name/\` | $pngs | $ase | $total | Pendiente |" >> "$AUDIT_FILE"
done

# Fuentes
cat >> "$AUDIT_FILE" <<'AUDEOF'

---

## 3. Fuentes (fonts/)

| Archivo | Tamaño | Formato | Licencia conocida | Estado |
|---------|--------|---------|-------------------|--------|
AUDEOF

for f in "$PROJECT_ROOT/fonts"/*; do
    [[ -f "$f" ]] || continue
    size=$(stat -c%s "$f" 2>/dev/null || stat -f%z "$f" 2>/dev/null)
    name=$(basename "$f")
    case "$name" in
        PixelOperator.ttf)     license="SIL OFL 1.1 (verificar)"; status="⚠️ Verificar" ;;
        PixelOperator2.ttf)    license="SIL OFL 1.1 (verificar)"; status="⚠️ Verificar" ;;
        PressStart2P.ttf)      license="SIL OFL 1.1 (codeman38)"; status="✅ Probable OFL" ;;
        VT323.ttf)             license="SIL OFL 1.1 (Peter Hull)"; status="✅ Probable OFL" ;;
        *)                     license="Desconocida"; status="❓" ;;
    esac
    echo "| \`fonts/$name\` | $(numfmt --to=iec $(stat -c%s "$f" 2>/dev/null) 2>/dev/null || echo "?") | TTF | $license | $status |" >> "$AUDIT_FILE"
done

cat >> "$AUDIT_FILE" <<'AUDEOF'

---

## 4. Análisis de riesgo

| Factor | Evaluación |
|--------|------------|
| **Exposición actual** | Repo público en GitHub; binarios (.exe/.deb) incluirían sprites |
| **Fuentes Aseprite** | Archivos `.aseprite` son fuentes editables; si son propios, OK; si descargados, verificar licencia |
| **PNGs exportados** | Derivados de `.aseprite`; misma licencia que fuente |
| **Fuentes TTF** | PressStart2P y VT323 son SIL OFL 1.1 (comercial OK con atribución); PixelOperator verificar |
| **Costo sustitución** | Alto (cientos de sprites) pero factible con Kenney.nl, OpenGameArt, propios |

---

## 5. Próximos pasos

- [ ] Verificar origen de cada directorio de sprites (¿propios? ¿descargados? ¿comprados?)
- [ ] Buscar archivos `LICENSE.txt`, `README.txt`, `CREDITS.md` en subdirectorios
- [ ] Verificar licencias de fuentes TTF en sitios oficiales
- [ ] Documentar en `LICENSE_SPRITES.md` igual que audio
- [ ] Si hay assets sin licencia → buscar reemplazos CC0 (Kenney.nl, OpenGameArt, propios)

---

## 6. Fuentes CC0 recomendadas para sprites (si hay que reemplazar)

| Fuente | Tipo | Licencia | URL |
|--------|------|----------|-----|
| **Kenney.nl** | Sprites completos (space, UI, effects) | CC0 | https://kenney.nl/assets |
| **OpenGameArt** | Sprites space shooter, enemies, ships | CC0 / CC-BY | https://opengameart.org |
| **Pixel Frog** | Pixel art characters, enemies | CC0 | https://pixelfrog-assets.itch.io |
| **Pipe Cross** | Spaceships, enemies, bullets | CC0 | https://pipecross.itch.io |
| **CraftPix** | Algunos packs gratis CC0 | CC0 / Free | https://craftpix.net |
| **Itch.io** (filtrar "CC0") | Miles de packs | CC0 | https://itch.io/game-assets/free/tag-cc0 |

AUDEOF

log_ok "Auditoría base generada en: $AUDIT_FILE"
log_warn "REVISAR MANUALMENTE: origen de cada pack de sprites y licencias de fuentes"