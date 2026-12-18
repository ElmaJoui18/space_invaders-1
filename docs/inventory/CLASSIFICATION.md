# Clasificación Multidimensional — Space Invaders: Neo v3.0.0D

**Fecha:** 2026-12-18
**Base:** Inventario en `docs/inventory/INVENTORY.md`
**Principio:** Dos ejes ortogonales + atributos obligatorios (no un tercer eje)

---

## 1. Ejes de clasificación

### Eje 1 — Criticidad / Impacto si se pierde, corrompe o bloquea

| Nivel | Código | Criterios operativos |
|-------|--------|----------------------|
| **CRÍTICA** | C | Irreemplazable; recuperación > 1 semana; obligación legal/contrato; dependencias activas en producción; pérdida detiene el proyecto |
| **ALTA** | A | Recuperación 1-7 días; impacto significativo en funcionalidad clave; dependencias en desarrollo activo |
| **MEDIA** | M | Recuperación < 1 día; impacto en funcionalidad secundaria; trabajo alrededor disponible |
| **BAJA** | B | Regenerable automáticamente; sin dependencias; cómodo de recrear; sin obligaciones legales |

### Eje 2 — Frecuencia / Necesidad de uso prevista

| Nivel | Código | Criterios operativos |
|-------|--------|----------------------|
| **DIARIA / CONTINUA** | D | Se usa/necesita en cada sesión de desarrollo o ejecución del juego |
| **SEMANAL** | S | Se usa/necesita al menos una vez por semana en ciclo normal |
| **MENSUAL** | M | Se usa/necesita esporádicamente (releases, debugging específico) |
| **PERIÓDICA / OCASIONAL** | P | Se consulta/usa en hitos específicos (auditorías, migraciones, post-mortems) |
| **ARCHIVO / HISTÓRICO** | H | No se usa en operación; valor solo de referencia, auditoría o aprendizaje |

> **Nota clave para proyecto inactivo:** "Frecuencia" no es "último acceso", sino **necesidad prevista de reutilización** al reactivar el proyecto. Un asset crítico pero no tocado en meses puede ser **C-H** (crítico, archivo) si su valor es solo histórico, o **C-D** (crítico, diario) si es indispensable para reanudar desarrollo.

---

## 2. Atributos obligatorios (descriptores, NO ejes)

Cada ítem del inventario lleva estos metadatos (ya capturados en el inventario):

| Atributo | Ejemplo |
|----------|---------|
| **Tipo primario** | `CODE`, `DOC`, `AUDIO`, `SPRITE`, `DATA`, `PLAN`, `BUILD`, `TEST` |
| **Responsable / Steward** | Propietario del proyecto (único en este caso) |
| **Ubicación canónica** | Ruta relativa en repo o ruta externa |
| **Sensibilidad / Licencia** | `PÚBLICO`, `INTERNO`, `SENSIBLE`, `LICENCIA_PENDIENTE` |
| **Versión / Estado** | `v3.0.0D`, `vigente`, `supersedido`, `archivado` |
| **Hash SHA256** | Referencia a `docs/inventory/hashes.sha256` |
| **Relaciones** | Duplicados, supersede, depende-de, genera |

**Regla:** Una sola categoría primaria por ítem; secundarias como etiquetas. Evita fragmentación 3D.

---

## 3. Matriz de actuación (Criticidad × Frecuencia)

| Criticidad \ Frecuencia | **D** Diaria | **S** Semanal | **M** Mensual | **P** Periódica | **H** Archivo |
|-------------------------|--------------|---------------|---------------|-----------------|---------------|
| **C Crítica** | **MAESTRO ACTIVO**<br>• Backup 3-2-1<br>• Control acceso estricto<br>• Versionado semántico<br>• Monitorización integridad<br>• SoT designada | **MAESTRO ACTIVO**<br>• Backup 3-2-1<br>• Versionado<br>• Prueba restauración trimestral | **MAESTRO ESTABLE**<br>• Backup 3-2-1<br>• Etiqueta release<br>• Prueba restauración semestral | **ARCHIVO MAESTRO**<br>• Integridad verificada<br>• Plan migración/acceso<br>• Restauración anual | **ARCHIVO MAESTRO**<br>• Solo lectura<br>• Integridad anual<br>• No eliminar sin aprobación legal |
| **A Alta** | **COPIA TRABAJO + BACKUP**<br>• Backup diario<br>• Acceso controlado | **COPIA TRABAJO + BACKUP**<br>• Backup semanal<br>• Revisión mensual | **VERSIÓN ETIQUETADA**<br>• Backup mensual<br>• Prueba semestral | **ARCHIVO GESTIONADO**<br>• Responsable asignado<br>• Retención definida | **ARCHIVO GESTIONADO**<br>• Revisión disposición anual |
| **M Media** | **COPIA TRABAJO**<br>• Backup ligero<br>• Regenerable si procede | **COPIA TRABAJO**<br>• Backup semanal | **VERSIÓN REFERENCIA**<br>• Backup mensual | **REVISIÓN CONSERVACIÓN**<br>• Decidir: mantener/archivar/eliminar | **REVISIÓN DISPOSICIÓN**<br>• Aprobar eliminación si sin valor |
| **B Baja** | **EFÍMERA / REGENERABLE**<br>• Sin backup dedicado<br>• Script de regeneración | **EFÍMERA**<br>• Regenerar bajo demanda | **DESCARTABLE**<br>• Eliminar si no usado 90 días | **ELIMINAR**<br>• Salvo obligación legal | **ELIMINAR**<br>• Salvo obligación legal |

---

## 4. Clasificación aplicada al inventario

### 4.1 Código fuente (dominio CODE)

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| CODE-001 | `main.py` | **C** | **D** | C-D | Maestro activo, SoT, backup 3-2-1 |
| CODE-002 | `core/game.py` | **C** | **D** | C-D | Maestro activo, SoT |
| CODE-003 | `core/renderer.py` | **C** | **D** | C-D | Maestro activo |
| CODE-004 | `core/render_coordinator.py` | **C** | **D** | C-D | Maestro activo |
| CODE-005 | `core/level_manager.py` | **C** | **S** | C-S | Maestro activo |
| CODE-006 | `core/input_handler.py` | **C** | **S** | C-S | Maestro activo |
| CODE-007 | `jugador.py` | **C** | **D** | C-D | Maestro activo |
| CODE-008 | `alien.py` | **C** | **D** | C-D | Maestro activo |
| CODE-009 | `balas.py` | **C** | **S** | C-S | Maestro activo |
| CODE-010 | `asteroide.py` | **A** | **M** | A-M | Versión etiquetada (modo Esquiva) |
| CODE-011 | `audio.py` | **A** | **S** | A-S | Copia trabajo + backup |
| CODE-012 | `habilidades.py` | **A** | **M** | A-M | Versión etiquetada |
| CODE-013 | `skill_tree.py` | **A** | **M** | A-M | Versión etiquetada |
| CODE-014 | `tienda.py` | **A** | **M** | A-M | Versión etiquetada |
| CODE-015 | `logros.py` | **M** | **P** | M-P | Revisión conservación |
| CODE-016 | `high_scores.py` | **M** | **P** | M-P | Revisión conservación |
| CODE-017 | `guardado.py` | **C** | **D** | C-D | Maestro activo (persistencia) |
| CODE-018 | `hud.py` | **A** | **S** | A-S | Copia trabajo + backup |
| CODE-019 | `menu.py` | **C** | **D** | C-D | Maestro activo |
| CODE-020 | `galeria.py` | **A** | **M** | A-M | Versión etiquetada |
| CODE-021 | `sprites_powerups.py` | **A** | **S** | A-S | Copia trabajo + backup |
| CODE-022 | `animacion_destruccion.py` | **M** | **M** | M-M | Versión referencia |
| CODE-023 | `fondo_animado.py` | **M** | **S** | M-S | Copia trabajo |
| CODE-024 | `sistema_notificaciones.py` | **M** | **M** | M-M | Versión referencia |
| CODE-025 | `mejoras.py` | **A** | **M** | A-M | Versión etiquetada |
| CODE-026 | `media_capture.py` | **M** | **P** | M-P | Revisión conservación |
| CODE-027 | `utilidades.py` | **C** | **D** | C-D | Maestro activo (shared utils) |
| CODE-028 | `constantes.py` | **C** | **D** | C-D | Maestro activo |
| CODE-029 | `game_state.py` | **C** | **D** | C-D | Maestro activo (singleton estado) |
| CODE-030 | `core/__init__.py` + `systems/__init__.py` + `ui/__init__.py` | **B** | **H** | B-H | Eliminar si vacíos (son vacíos) |

### 4.2 Documentación y decisiones (dominio DOC / PLAN)

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| DOC-001 | `README.md` | **C** | **D** | C-D | Maestro activo (entrada pública) |
| DOC-002 | `AGENTS.md` | **A** | **S** | A-S | Copia trabajo + backup (reglas agentes) |
| DOC-003 | `docs/architecture/SOURCES_OF_TRUTH.md` | **C** | **P** | C-P | Archivo maestro (gobernanza) |
| PLN-001 | `gameplay-enhancements-plan.md` | **A** | **P** | A-P | Archivo gestionado (vigente?) |
| PLN-002 | `gallery-dev-menu.md` | **A** | **P** | A-P | Archivo gestionado (implementado?) |
| PLN-003 | `difficulty-overhaul.md` | **A** | **P** | A-P | Archivo gestionado (vigente?) |
| PLN-004/005 | `bugfix-sweep-cleanup.md` (x2) | **M** | **H** | M-H | **Duplicados** → consolidar, archivar uno |
| PLN-006 | `powerup-dedup.md` | **A** | **P** | A-P | Archivo gestionado (parcialmente hecho) |
| PLN-007 | `performance-fixes-1vida.md` | **A** | **P** | A-P | Archivo gestionado |
| PLN-008 | `menu-visual-overhaul.md` | **M** | **H** | M-H | Revisión disposición |
| PLN-009 | `ship-weapon-sprite-mapping.md` | **A** | **P** | A-P | Archivo gestionado (referencia assets) |
| PLN-010 | `mejoras-estabilidad-arquitectura-tooling.md` | **C** | **P** | C-P | Archivo maestro (tooling/calidad) |
| ... | (20 planes restantes) | **M** | **H** | M-H | Revisión: vigente/supersedido/archivar |

> **Regla para planes:** Cada plan recibe estado explícito: `VIGENTE` (pendiente implementar), `IMPLEMENTADO` (hecho, mover a ADR/changelog), `SUPERSEDIDO` (reemplazado por otro), `ARCHIVADO` (histórico). Crear `docs/project/plan_index.md` con esta taxonomía.

### 4.3 Assets de audio (dominio AUDIO)

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| AUD-001..011 | Música (`assets/music/*.mp3`) | **A** | **D** | A-S | Copia trabajo + backup; **verificar licencia** |
| AUD-012..022 | SFX (`assets/sfx/*.wav`) | **A** | **D** | A-S | Copia trabajo + backup; **verificar licencia** |

> Si alguna música/sprite es **CC0 / propia / licencia confirmada** → **C-D** (maestro activo). Si **licencia incierta** → **A-S** hasta resolver; no distribuir hasta confirmar.

### 4.4 Assets visuales (dominio SPRITE)

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| SPR-001 | Enemigos Kla'ed (niveles 1-35) | **C** | **D** | C-D | Maestro activo |
| SPR-002 | Enemigos Nairan (niveles 36-65) | **C** | **D** | C-D | Maestro activo |
| SPR-003 | Enemigos Nautolan (niveles 66-100) | **C** | **D** | C-D | Maestro activo |
| SPR-004 | Nave principal (bases, motores, escudos, armas) | **C** | **D** | C-D | Maestro activo |
| SPR-005 | Powerups motor (`extras/Engines/`) | **A** | **S** | A-S | Copia trabajo + backup |
| SPR-006 | Powerups escudo (`extras/Shield Generators/`) | **A** | **S** | A-S | Copia trabajo + backup |
| SPR-007 | Powerups armas (`extras/Weapons/`) | **A** | **S** | A-S | Copia trabajo + backup |
| SPR-008 | Efectos Esquiva (asteroides, fondos, planetas) | **A** | **M** | A-M | Versión etiquetada (modo específico) |
| — | Archivos `.aseprite` (fuentes editables) | **A** | **P** | A-P | Archivo gestionado (fuente) |
| — | Archivos `.png` (exportados runtime) | **C** | **D** | C-D | Maestro activo (lo que usa el juego) |

> Los pares `.aseprite` + `.png` son redundancia controlada: `.aseprite` = fuente (A-P), `.png` = runtime (C-D).

### 4.5 Datos de usuario (dominio DATA) — **NO VERSIONADOS**

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| DAT-001 | `ajustes.json` | **A** | **D** | A-S | Backup externo diario (cloud/NAS) |
| DAT-002 | `high_scores.json` | **M** | **P** | M-P | Backup externo semanal |
| DAT-003 | `logros.json` | **A** | **P** | A-P | Backup externo semanal |
| DAT-004 | `progreso.json` | **C** | **D** | C-S | Backup externo diario (progreso crítico) |
| DAT-005 | `error_log.txt` | **A** | **M** | A-M | Rotación mensual + backup externo; **sensible** (rutas absolutas) |

> **Regla de oro:** Estos archivos **nunca** entran a Git. Política de backup 3-2-1 externa obligatoria.

### 4.6 Tests (dominio TEST)

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| TST-001 | `test_integration.py` | **C** | **D** | C-D | Maestro activo (CI gate) |
| TST-002 | `test_regresion_modos.py` | **C** | **D** | C-D | Maestro activo (CI gate) |
| TST-003 | `test_gameplay_smoke.py` | **A** | **D** | A-S | Copia trabajo + backup |
| TST-004 | `test_persistence.py` | **A** | **S** | A-S | Copia trabajo + backup |
| TST-005 | `test_balas.py` | **M** | **M** | M-M | Versión referencia |
| TST-006 | `test_assets_rutas.py` | **A** | **S** | A-S | Copia trabajo + backup |
| TST-007 | `conftest.py` | **C** | **D** | C-D | Maestro activo |
| TST-008 | `test_sanity.py` | **A** | **S** | A-S | Copia trabajo + backup |
| TST-009 | `test_sprites.py` | **M** | **M** | M-M | Versión referencia |
| TST-010 | `test_enemigos_sprites.py` | **M** | **M** | M-M | Versión referencia |
| — | Tests en raíz (`test_*.py`) | **M** | **H** | M-H | **Mover a `tests/`** y reclasificar |

### 4.7 Build, CI, Config (dominio BUILD)

| ID | Activo | Criticidad | Frecuencia | Celda | Acción |
|----|--------|------------|------------|-------|--------|
| BLD-001 | `space-invaders-neo.spec` | **A** | **P** | A-P | Archivo gestionado (release) |
| BLD-002 | `requirements.txt` | **C** | **D** | C-D | Maestro activo (deps) |
| BLD-003 | `requirements.lock` | **C** | **D** | C-D | Maestro activo (reproducibilidad) |
| BLD-004 | `pyproject.toml` | **C** | **D** | C-D | Maestro activo (config proyecto) |
| BLD-005 | `pytest.ini` | **A** | **S** | A-S | Copia trabajo + backup |
| BLD-006 | `.github/workflows/ci.yml` | **C** | **D** | C-D | Maestro activo (CI gate) |
| BLD-007 | `.gitignore` | **C** | **D** | C-D | Maestro activo (incompleto → corregir) |

### 4.8 Objetos en historial Git (no en working tree)

| Activo | Criticidad | Frecuencia | Celda | Acción |
|--------|------------|------------|-------|--------|
| Binarios `tools/*.exe`, `tools/python-embed/*`, `dist/*.deb` | **B** | **H** | B-H | **Purgar del historial** (`git filter-repo` / BFG) tras backup; no distribuir |

### 4.9 Capturas / grabaciones (dominio MEDIA)

| Activo | Criticidad | Frecuencia | Celda | Acción |
|--------|------------|------------|-------|--------|
| `capturas/screenshots/` | **B** | **H** | B-H | Añadir a `.gitignore`; retención 30 días externo |
| `capturas/recordings/` | **B** | **H** | B-H | Añadir a `.gitignore`; retención 30 días externo |

---

## 5. Resumen por celda de la matriz

| Celda | Cuenta (aprox) | Ejemplos representativos |
|-------|----------------|--------------------------|
| **C-D** | 18 | `main.py`, `core/game.py`, `jugador.py`, `alien.py`, `README.md`, `requirements*.txt`, CI, `progreso.json` (externo) |
| **C-S** | 6 | `core/level_manager.py`, `core/input_handler.py`, `balas.py` |
| **C-P** | 2 | `SOURCES_OF_TRUTH.md`, `mejoras-estabilidad-arch-tool.md` |
| **A-D / A-S** | 22 | Audio, sprites powerups, `audio.py`, `menu.py`, `hud.py`, tests integración/regresión |
| **A-M / A-P** | 12 | Planes vigentes, specs, assets modo Esquiva |
| **M-D / M-S / M-M** | 15 | Tests unitarios, `logros.py`, `high_scores.py`, animaciones |
| **M-P / M-H** | 20 | Planes antiguos, docs secundaria, `.aseprite` fuentes |
| **B-H** | 8 | `__init__.py` vacíos, binarios historial, capturas, cachés |

---

## 6. Acciones inmediatas derivadas (requieren aprobación)

| Acción | Celda origen | Prioridad |
|--------|--------------|-----------|
| Completar `.gitignore` (`.coverage`, cachés, `capturas/`) | C-D (`.gitignore` mismo) | **Alta** |
| Verificar licencias audio/sprites | A-S (assets) | **Alta** |
| Backup externo 3-2-1 para 5 JSONs + `error_log.txt` | C-S / A-S (datos usuario) | **Alta** |
| Crear `docs/project/plan_index.md` con estados | A-P / M-H (planes) | **Media** |
| Consolidar/mover tests de raíz a `tests/` | M-H | **Media** |
| Evaluar `git filter-repo` para purgar `tools/`, `dist/` (433→~15 MiB) | B-H (historial) | **Media** |
| Extraer decisiones de planes vigentes → `docs/architecture/ADR/` | C-P / A-P | **Media** |
| Tag `v3.0.0D` en commit `f3fe239` tras validación | C-D | **Baja** |

---

## 7. Gobernanza de la clasificación

- **Revisión:** Cada 6 meses o al reactivar proyecto; disparador: cambio de criticidad/uso, nueva dependencia, auditoría legal.
- **Cambio de celda:** Requiere evidencia (logs de acceso, análisis de dependencias, opinión de steward) y registro en changelog.
- **Disposición (eliminar):** Solo para celdas B-H, M-H, M-P tras aprobación escrita y backup verificado. Nunca para C-* ni A-* sin migración validada.
- **Métricas:** % items clasificados, % items en C-D sin backup 3-2-1, % planes sin estado, % assets sin licencia verificada.

---

## 8. Registro de cambios

| Fecha | Autor | Cambio |
|-------|-------|--------|
| 2026-12-18 | Consultor | Clasificación inicial basada en inventario y ejes Criticidad × Frecuencia. |

---

**Nota:** Esta clasificación es **descriptiva y orientativa**. No ejecuta movimientos, borrados ni cambios de permisos. Cada acción de disposición (mover, archivar, eliminar, purgar historial) requiere aprobación explícita, respaldo previo y registro de decisión.