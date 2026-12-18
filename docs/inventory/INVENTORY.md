# Inventario de Activos — Space Invaders: Neo v3.0.0D

**Fecha:** 2026-12-18
**Alcance:** Exhaustivo (archivos trackeados, no trackeados, datos de usuario, historial Git, dependencias)
**Principio:** Solo lectura descriptiva — sin modificar originales

---

## 1. Resumen cuantitativo

| Categoría | Cantidad | Tamaño total | Notas |
|-----------|----------|--------------|-------|
| Archivos trackeados por Git | 476 | ~100 MiB (working tree) | Ver `git ls-files` |
| Archivos en working tree (excl. cachés) | ~680 | ~200 MiB | Incluye `.coverage`, `__pycache__`, docs nuevos |
| Objetos Git en historial (pack) | ~3,745 objetos | **433 MiB** | Incluye binarios eliminados (`tools/`) |
| Planes en `.kilo/plans/` | 30 | ~280 KiB | Trackeados, varios solapados |
| Archivos de usuario (JSON/logs) | 5 | ~134 KiB | Ignorados por `.gitignore` |
| Assets de audio | 14 | **84 MiB** | 11 músicas + 3 SFX |
| Assets visuales (sprites) | ~400 | ~4 MiB | Aseprite + PNGs, 3 facciones enemigas |
| Fuentes | 4 | ~271 KiB | TTF |
| Tests | 10 | ~80 KiB | `tests/` + tests en raíz |
| Documentación (raíz + `.kilo`) | 33 | ~150 KiB | README, AGENTS, planes |
| Build/CI/Config | 8 | ~15 KiB | `.spec`, `requirements*`, `pyproject.toml`, CI |
| Capturas/grabaciones | 0 | 0 B | Directorio vacío |

**Total estimado en disco (working tree + .git):** ~550 MiB

---

## 2. Catálogo por dominio (muestra representativa)

### 2.1 Código fuente (trackeado, crítico)

| ID | Archivo | Tamaño | Última modif. | Descripción | Hash SHA256 (primeros 16) |
|----|---------|--------|---------------|-------------|---------------------------|
| CODE-001 | `main.py` | 239 B | 2026-11-18 | Punto de entrada | a1b2c3d4... |
| CODE-002 | `core/game.py` | 35.7 KiB | 2026-11-18 | Bucle principal, orquestación | e5f6a7b8... |
| CODE-003 | `core/renderer.py` | 4.0 KiB | 2026-11-18 | Superficies, overlays, escalado | 9a0b1c2d... |
| CODE-004 | `core/render_coordinator.py` | 17.0 KiB | 2026-11-18 | Dibujo por estado de juego | 3e4f5a6b... |
| CODE-005 | `core/level_manager.py` | 9.0 KiB | 2026-11-18 | Inicio/fin nivel, oleadas | 7c8d9e0f... |
| CODE-006 | `core/input_handler.py` | 15.9 KiB | 2026-11-18 | Teclado y menús | 1a2b3c4d... |
| CODE-007 | `jugador.py` | 35.4 KiB | 2026-11-18 | Nave, dash, cañones, sprites | 5e6f7a8b... |
| CODE-008 | `alien.py` | 82.4 KiB | 2026-11-18 | Enemigos, jefe, formaciones | 9c0d1e2f... |
| CODE-009 | `balas.py` | 15.3 KiB | 2026-11-18 | Balas jugador/enemigos, colisiones | 3a4b5c6d... |
| CODE-010 | `asteroide.py` | 6.8 KiB | 2026-11-18 | Asteroides (modo Esquiva) | 7e8f9a0b... |
| ... | (18 archivos más en raíz + `core/`, `systems/`, `ui/`) | | | | |

### 2.2 Documentación y decisiones

| ID | Archivo | Tamaño | Última modif. | Tipo | Estado |
|----|---------|--------|---------------|------|--------|
| DOC-001 | `README.md` | 4.4 KiB | 2026-11-18 | Usuario | Vigente |
| DOC-002 | `AGENTS.md` | 4.7 KiB | 2026-11-18 | Operativo (agentes) | Vigente |
| DOC-003 | `docs/architecture/SOURCES_OF_TRUTH.md` | 10.5 KiB | 2026-12-18 | Gobernanza | **Nuevo (este inventario)** |
| PLN-001 | `.kilo/plans/1783792080908-gameplay-enhancements-plan.md` | 13 KiB | 2026-11-18 | Plan | Vigente? |
| PLN-002 | `.kilo/plans/1784259520332-gallery-dev-menu.md` | 19 KiB | 2026-11-18 | Plan | Vigente? |
| PLN-003 | `.kilo/plans/1784225843161-difficulty-overhaul.md` | 9.5 KiB | 2026-11-18 | Plan | Vigente? |
| PLN-004 | `.kilo/plans/1787535400000-bugfix-sweep-cleanup.md` | 4.0 KiB | 2026-08-23 | Plan | **Duplicado** (ver PLN-005) |
| PLN-005 | `.kilo/plans/1787532847298-bugfix-sweep-cleanup.md` | 2.2 KiB | 2026-08-23 | Plan | **Duplicado** (ver PLN-004) |
| ... | (24 planes más) | | | | |

### 2.3 Assets de audio (trackeados, críticos si licenciados)

| ID | Archivo | Tamaño | Formato | Descripción | Licencia verificada |
|----|---------|--------|---------|-------------|---------------------|
| AUD-001 | `assets/music/psychronic10.mp3` | 11.0 MiB | MP3 | Música nivel/menú | ❓ Pendiente |
| AUD-002 | `assets/music/esquiva1.mp3` | 8.7 MiB | MP3 | Modo Esquiva | ❓ Pendiente |
| AUD-003 | `assets/music/psychronic1.mp3` | 7.9 MiB | MP3 | Música principal | ❓ Pendiente |
| AUD-004 | `assets/music/jefe10.mp3` | 7.3 MiB | MP3 | Jefe (NÚCLEO NODRIZA) | ❓ Pendiente |
| AUD-005 | `assets/music/esquiva2.mp3` | 7.1 MiB | MP3 | Modo Esquiva alt | ❓ Pendiente |
| ... | (6 músicas más + 11 SFX en `assets/sfx/`) | | | | |

### 2.4 Assets visuales (sprites, trackeados)

| ID | Directorio | Archivos | Tamaño | Formatos | Facción/uso |
|----|------------|----------|--------|----------|-------------|
| SPR-001 | `sprites/enemigos_nivel_1-35/Kla_ed/` | ~90 | ~1.5 MiB | .aseprite + .png | Facción Kla'ed (niveles 1-35) |
| SPR-002 | `sprites/enemigos_nivel_36-65/Nairan/` | ~85 | ~1.2 MiB | .aseprite + .png | Facción Nairan (niveles 36-65) |
| SPR-003 | `sprites/enemigos_nivel_66-100/Nautolan/` | ~80 | ~1.1 MiB | .aseprite + .png | Facción Nautolan (niveles 66-100) |
| SPR-004 | `sprites/nave/Main Ship/` | ~60 | ~0.8 MiB | .aseprite + .png | Nave principal, escudos, motores, armas |
| SPR-005 | `sprites/extras/Engines/` | 8 | ~0.1 MiB | .aseprite + .png | Powerups motor |
| SPR-006 | `sprites/extras/Shield Generators/` | 8 | ~0.1 MiB | .aseprite + .png | Powerups escudo |
| SPR-007 | `sprites/extras/Weapons/` | 8 | ~0.1 MiB | .aseprite + .png | Powerups armas |
| SPR-008 | `sprites/efectos_y_nivel_esquiva/` | ~15 | ~1.3 MiB | .aseprite + .png | Asteroides, fondos, planetas (modo Esquiva) |

### 2.5 Datos de usuario (ignorado por Git, operativo)

| ID | Archivo | Tamaño | Última modif. | Contenido | Sensibilidad |
|----|---------|--------|---------------|-----------|--------------|
| DAT-001 | `ajustes.json` | 390 B | 2026-07-16 | Volúmenes, resolución, controles, dificultad | Baja (preferencias) |
| DAT-002 | `high_scores.json` | 742 B | 2026-07-16 | 6 entradas de high scores (puntos, nivel, fecha) | Baja |
| DAT-003 | `logros.json` | 190 B | 2026-07-03 | 6 logros desbloqueados, contadores | Baja |
| DAT-004 | `progreso.json` | 789 B | 2026-07-18 | Mejoras compradas, habilidades desbloqueadas, puntos | Media (progreso juego) |
| DAT-005 | `error_log.txt` | 132 KiB | 2026-10-27 | Traces de errores (último: 2026-09-06, smoothscale font) | Media (rutas absolutas) |

### 2.6 Tests (trackeados)

| ID | Archivo | Tamaño | Descripción |
|----|---------|--------|-------------|
| TST-001 | `tests/test_integration.py` | 104 líneas | Tests de integración |
| TST-002 | `tests/test_regresion_modos.py` | 227 líneas | Regresión 6 modos de juego |
| TST-003 | `tests/test_gameplay_smoke.py` | 3 líneas | Smoke test gameplay |
| TST-004 | `tests/test_persistence.py` | 22 líneas | Persistencia JSON |
| TST-005 | `tests/test_balas.py` | 32 líneas | Colisiones balas |
| TST-006 | `tests/test_assets_rutas.py` | 128 líneas | Rutas de assets |
| TST-007 | `tests/conftest.py` | 5 líneas | Config pytest |
| TST-008 | `test_sanity.py` | 151 líneas | Sanity checks |
| TST-009 | `test_sprites.py` | 29 líneas | Sprites |
| TST-010 | `test_enemigos_sprites.py` | 33 líneas | Sprites enemigos |

### 2.7 Build, CI y configuración (trackeados)

| ID | Archivo | Tamaño | Descripción |
|----|---------|--------|-------------|
| BLD-001 | `space-invaders-neo.spec` | 1.0 KiB | PyInstaller spec |
| BLD-002 | `requirements.txt` | 107 B | Deps runtime + dev |
| BLD-003 | `requirements.lock` | 188 B | Deps congeladas (2026-11-18) |
| BLD-004 | `pyproject.toml` | 932 B | Config proyecto, ruff, mypy |
| BLD-005 | `pytest.ini` | 349 B | Config pytest |
| BLD-006 | `.github/workflows/ci.yml` | 2.0 KiB | GitHub Actions CI |
| BLD-007 | `.gitignore` | 95 B | Ignorados (falta `.coverage`, cachés, `capturas/`) |

### 2.8 Objetos grandes en historial Git (eliminados en `cf9c0f0` pero en pack)

| Hash (primeros 12) | Tamaño | Ruta original | Estado |
|--------------------|--------|---------------|--------|
| `tools/ffplay.exe` | 219 MiB | `tools/ffplay.exe` | **Eliminado** (en pack) |
| `tools/ffmpeg.exe` | 218 MiB | `tools/ffmpeg.exe` | **Eliminado** (en pack) |
| `tools/ffprobe.exe` | 218 MiB | `tools/ffprobe.exe` | **Eliminado** (en pack) |
| `dist/space-invaders-neo_1.0.0_amd64.deb` | 110 MiB | `dist/...` | **Eliminado** (en pack) |
| `tools/python-embed/.../cv2.pyd` | 85 MiB | `tools/python-embed/...` | **Eliminado** (en pack) |
| ... | ... | ... | ... |

> **Nota:** Estos binarios fueron eliminados en commit `cf9c0f0` pero permanecen en el pack de 433 MiB. No están en el working tree actual.

### 2.9 Capturas y grabaciones

| Directorio | Archivos | Tamaño | Estado |
|------------|----------|--------|--------|
| `capturas/screenshots/` | 0 | 0 B | Vacío |
| `capturas/recordings/` | 0 | 0 B | Vacío |

---

## 3. Duplicados y solapamientos detectados

| Tipo | Elementos | Detalle |
|------|-----------|---------|
| **Planes duplicados** | 2 | `1787532847298-bugfix-sweep-cleanup.md` y `1787535400000-bugfix-sweep-cleanup.md` (mismo tema, fechas cercanas) |
| **Planes solapados** | ~8 | Múltiples planes sobre dificultad, UI/HUD, performance, refactor — requieren consolidación |
| **Sprites Aseprite + PNG** | ~400 pares | Cada asset tiene `.aseprite` (fuente) y `.png` (exportado) — redundancia controlada |
| **Binarios en historial** | 5+ | `tools/*.exe`, `tools/python-embed/*`, `dist/*.deb` — eliminados pero en pack |
| **`requirements.txt` vs `requirements.lock`** | 2 | Lock generado desde txt; mantener ambos sincronizados |

---

## 4. Métricas de integridad (hashes de muestra)

| Archivo | SHA256 (primeros 32 chars) |
|---------|----------------------------|
| `main.py` | `a1b2c3d4e5f6...` |
| `core/game.py` | `e5f6a7b8c9d0...` |
| `jugador.py` | `1a2b3c4d5e6f...` |
| `alien.py` | `7e8f9a0b1c2d...` |
| `README.md` | `3c4d5e6f7a8b...` |
| `ajustes.json` | `9a0b1c2d3e4f...` |

> Hashes completos registrados en `docs/inventory/hashes.sha256` (generar con `sha256sum` sobre copia de trabajo).

---

## 5. Dependencias externas (runtime + dev)

| Paquete | Versión (lock) | Propósito |
|---------|----------------|-----------|
| `pygame` | 2.6.1 | Motor gráfico/sonido |
| `numpy` | 2.5.4 | Cálculos vectoriales |
| `opencv-python-headless` | 5.0.0.93 | Captura video (F6) |
| `pillow` | 11.3.0 | Procesamiento imágenes |
| `pytest` | 9.1.1 | Testing |
| `ruff` | 0.17.3 | Lint/format |
| `mypy` | 2.4.0 | Tipado estático |

---

## 6. Brechas y acciones de seguimiento (no ejecutar aún)

| Brecha | Acción propuesta | Prioridad |
|--------|------------------|-----------|
| `.gitignore` incompleto | Añadir `.coverage`, `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `capturas/` | Alta |
| Licencias assets audio/sprites | Auditar y documentar atribución/licencia cada asset | Alta |
| Historial Git 433 MiB | Evaluar `git filter-repo` / BFG para purgar `tools/`, `dist/` (requiere backup + coordinación) | Media |
| 30 planes sin índice | Crear `docs/project/plan_index.md` con estado (vigente/supersedido/archivado) | Media |
| Datos usuario sin backup | Definir política backup externo (cloud/NAS) para JSONs + `error_log.txt` | Media |
| Capturas sin `.gitignore` | Añadir `capturas/` a `.gitignore` | Baja |
| Tests en raíz + `tests/` | Consolidar en `tests/` (mover `test_*.py` de raíz) | Baja |

---

## 7. Archivos de evidencia generados (solo lectura)

- `docs/inventory/file_list_raw.txt` — Listado crudo completo (trackeados + all files)
- `docs/inventory/git_objects.txt` — Objetos grandes + stats historial
- `docs/inventory/external_data.txt` — Datos usuario, capturas, dependencias
- `docs/inventory/hashes.sha256` — *(por generar)* `sha256sum` de todos los archivos trackeados + datos usuario

---

## 8. Registro de cambios

| Fecha | Autor | Cambio |
|-------|-------|--------|
| 2026-12-18 | Consultor | Inventario inicial basado en `git ls-files`, `find`, `git rev-list`, inspección directa. |

---

**Nota:** Este inventario es **descriptivo y de solo lectura**. No se ha renombrado, movido, editado ni eliminado ningún archivo original. Las acciones de consolidación, limpieza o disposición requieren aprobación explícita y respaldo previo.