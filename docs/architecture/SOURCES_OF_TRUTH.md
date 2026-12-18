# Fuentes de Verdad (Sources of Truth) — Space Invaders: Neo v3.0.0D

**Fecha:** 2026-12-18
**Estado:** Borrador para validación
**Responsable:** Propietario del proyecto

---

## 1. Dominios de información identificados

| Dominio | Descripción | Candidatos principales |
|---------|-------------|------------------------|
| **Código fuente** | Lógica del juego, módulos, tests, configuración de build | Repositorio Git local (`main`), remotos `origin`/`upstream` |
| **Documentación y decisiones** | README, AGENTS.md, planes de arquitectura, ADRs | `README.md`, `AGENTS.md`, `.kilo/plans/` |
| **Activos visuales** | Sprites, animaciones, fondos, assets Aseprite | `sprites/`, `assets/` (parcial), `fonts/` |
| **Activos de audio** | Música, efectos de sonido | `assets/music/`, `assets/sfx/` |
| **Datos de usuario / guardados** | Progreso, ajustes, high scores, logros, logs de error | `progreso.json`, `ajustes.json`, `high_scores.json`, `logros.json`, `error_log.txt` |
| **Capturas y grabaciones** | Screenshots (F5), videos (F6) | `capturas/screenshots/`, `capturas/recordings/` |
| **Planes y actividades** | Documentos de planificación, checkpoints, análisis | `.kilo/plans/` (30 archivos), checkpoints de Cline en historial |
| **Build / empaquetado** | Spec PyInstaller, requirements, workflows CI | `space-invaders-neo.spec`, `requirements*.txt`, `.github/workflows/` |
| **Configuración de herramienta Kilo** | Agentes, comandos, memoria, planes internos | `.kilo/` (excluyendo `plans/`) |

---

## 2. Evidencia recolectada (solo lectura)

### 2.1 Remotos y ramas

```
origin   https://github.com/ElmaJoui18/space_invaders-1.git (fetch/push)
upstream https://github.com/fortune101010/space_invaders.git (fetch/push)
```

- **`origin/main`** y **`upstream/main`** apuntan al mismo commit: `5983eba` ("Initial commit", 2026-07-18). Solo contiene `README.md` (2 líneas).
- **`main` local** está en `f3fe239` ("Primer commit", 2026-12-18) con **12 commits por delante** del remoto.
- No existen **tags** en ninguno de los remotos ni en local.
- Ramas remotas: solo `main` en ambos remotos. No hay ramas de feature/release.

### 2.2 Historial local vs remotos

```
* f3fe239 (HEAD -> main) Primer commit
| *   594d432 cline checkpoint session=1787528013435_is7bd run=1
|/|\  
| | * 75878ab untracked files on cline checkpoint
| * d2b3789 index on main: cf9c0f0 feat: add gallery, media capture, Windows build workflow and packaging
|/  
| *   eee858a cline checkpoint session=17827871164_32vjx run=1
|/|\  
| | * 6a60de9 untracked files on cline checkpoint
| * c87dd19 index on main: cf9c0f0 feat: add gallery, media capture, Windows build workflow and packaging
|/  
 \ 
  * cf9c0f0 feat: add gallery, media capture, Windows build workflow and packaging
* 5983eba (upstream/main, upstream/HEAD, origin/main, origin/HEAD) Initial commit
```

- **Commits en local no publicados:** 12 commits (incluyendo 4 checkpoints de Cline, 2 índices de main, 1 merge de galería, 1 commit de galería, 1 "Primer commit").
- **Commit sustantivo principal:** `cf9c0f0` — añade galería, captura de media, workflow Windows y empaquetado (5588 archivos, +8940/-1042072 líneas; elimina binarios grandes de `tools/`).
- **Divergencia:** El remoto no refleja el trabajo real del proyecto. `origin` y `upstream` están en el commit inicial.

### 2.3 Archivos trackeados y tamaño

- **476 archivos trackeados** en `git ls-files`.
- **`.git` pack:** ~433 MiB (historial con binarios grandes en commits antiguos).
- **Assets:** `assets/music/` ~84 MiB, `sprites/` ~4 MiB, `fonts/` ~276 KiB.
- **Planes:** 30 archivos en `.kilo/plans/` (todos trackeados), varios con contenido duplicado/solapado (ej. dos "bugfix-sweep-cleanup").

### 2.4 Datos ignorados por `.gitignore`

```
__pycache__/
*.pyc
progreso.json
high_scores.json
logros.json
ajustes.json
error_log.txt
*.gif
```

- **No ignorados:** `.coverage`, cachés (`.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`), `capturas/` (vacía pero existe).

---

## 3. Evaluación por criterios

| Criterio | Código (local `main`) | `origin`/`upstream` remoto | Planes (`.kilo/plans/`) | Datos usuario | Capturas | Assets |
|----------|----------------------|----------------------------|-------------------------|---------------|----------|--------|
| **Autoridad/propietario** | Dueño local (work in progress) | Dueño remoto (stale) | Autor de cada plan | Jugador/usuario | Jugador | Autor/licencia |
| **Originalidad** | **Original** (trabajo actual) | Copia antigua (initial) | Originales (algunos derivados) | Originales | Originales | Originales / derivados |
| **Completitud** | Completo (todo el código actual) | Mínima (solo README) | Parcial (solapamientos) | Completo para sesión | Vacío actualmente | Completo |
| **Exactitud** | Validado por tests (21/21 pass) | No valida estado actual | Variable | Consistente | N/A | Verificar licencias |
| **Actualidad** | **Más reciente** (2026-12-18) | Antigua (2026-07-18) | Mezcla (jul-nov 2026) | Actual por sesión | Vacío | Estable |
| **Unicidad** | **Candidato a maestro** | No (stale) | Múltiples versiones | Único por archivo | Directorio único | Único por archivo |
| **Trazabilidad** | Historial completo (con ruido) | Historial mínimo | Historial Git + timestamps | Timestamps JSON | Naming convention | Git history |
| **Acceso/legalidad** | Local, sin restricciones | Público GitHub | Local, interno | Local, sensible | Local | Verificar licencias audio/sprites |
| **Estabilidad** | Código estable (mypy/ruff/pytest OK) | N/A | Documentos Markdown | JSON simple | PNG/MP4 | Formatos estándar |

---

## 4. Resolución y designación de Fuentes de Verdad

| Dominio | Fuente de Verdad designada | Tipo | Justificación | Acción requerida |
|---------|---------------------------|------|---------------|------------------|
| **Código fuente** | **Repositorio local `main`** (commit `f3fe239`) | **Maestro** | Contiene todo el trabajo actual, tests pasan, lint/types limpios. Remotos están obsoletos. | 1. Crear bundle de respaldo (`git bundle create backup.bundle main`). 2. Publicar en `origin` tras validación (push, no force-push). 3. Decidir si `upstream` es relevante (fork original). |
| **Documentación usuario** | `README.md` (raíz) + `docs/` (nuevo) | **Maestro** | `README.md` es entrada pública. `AGENTS.md` es para agentes/colaboradores. Crear `docs/` para arquitectura, operaciones, gobernanza. | Mover/centralizar docs dispersos a `docs/`. `AGENTS.md` queda en raíz como reglas operativas. |
| **Decisiones de arquitectura** | **Nuevo: `docs/architecture/ADR/`** | **Maestro** | No existe ADR formal. Los 30 planes en `.kilo/plans/` contienen decisiones implícitas. | Extraer decisiones clave de planes → ADRs. Archivar planes supersedidos. |
| **Planes y actividades** | **`.kilo/plans/` (con índice maestro)** | **Referencia histórica** | 30 archivos trackeados, algunos vigentes, muchos obsoletos/solapados. No son "maestros" de ejecución. | Crear `docs/project/backlog.md` o usar GitHub Issues como maestro de tareas. Indexar planes con estado (vigente/supersedido/archivado). |
| **Activos visuales** | `sprites/` + `assets/` (imágenes) | **Maestro** | Directorio canónico del proyecto. | Verificar licencias. Considerar Git LFS si crecen. |
| **Activos de audio** | `assets/music/`, `assets/sfx/` | **Maestro** | 84 MiB de música. Críticos para juego. | Verificar licencias/copyright. Documentar atribución. |
| **Datos de usuario** | Archivos JSON en raíz (`progreso.json`, `ajustes.json`, `high_scores.json`, `logros.json`) + `error_log.txt` | **Datos operacionales (no código)** | Ignorados por Git correctamente. Son estado de jugador, no fuente de verdad del producto. | **No versionar.** Definir política de backup externo (cloud/local). Rotación de `error_log.txt`. |
| **Capturas / grabaciones** | `capturas/screenshots/`, `capturas/recordings/` | **Artefactos generados** | Vacías actualmente. Generadas por usuario (F5/F6). | Añadir `capturas/` a `.gitignore`. Definir retención y almacenamiento externo. |
| **Build / empaquetado** | `space-invaders-neo.spec`, `requirements*.txt`, `.github/workflows/ci.yml` | **Maestro** | Definen cómo se construye y prueba. | Mantener en repo. Validar en CI. |
| **Configuración Kilo** | `.kilo/` (excluyendo `plans/`) | **Configuración de herramienta** | Específico del entorno de desarrollo asistido. | No versionar `node_modules/`, `package-lock.json`. Mantener `kilo.jsonc`, `command/`, `agent/`. |

---

## 5. Decisiones pendientes (requieren validación del propietario)

1. **Publicar `main` local a `origin`**: ¿Hacer `git push origin main` (fast-forward no posible; requiere merge o rebase)? ¿O crear release tag primero?
2. **Relación con `upstream`**: ¿Mantener como referencia histórica? ¿Sincronizar cambios upstream si los hay?
3. **Licencias de assets**: ¿Todos los archivos en `assets/music/` y `sprites/` tienen licencia confirmada para distribución?
4. **Historial Git de 433 MiB**: ¿Limpiar binarios antiguos (`tools/`) con `git filter-repo` / BFG? Requiere backup y coordinación.
5. **Planes `.kilo/plans/`**: ¿Mantener en Git como histórico o mover a `docs/archive/plans/` y usar GitHub Issues/Projects para tareas activas?
6. **Datos de usuario**: ¿Backup automático de JSONs y `error_log.txt` a ubicación externa?
6. **Capturas**: Confirmar `capturas/` en `.gitignore` y política de retención (ej. 30 días, mover a NAS/cloud).

---

## 6. Próximos pasos inmediatos (sin modificar originales)

1. **Respaldo inmutable**: `git bundle create ../space-invaders-neo-20261218.bundle main` (fuera del repo).
2. **Validación funcional en copia**: `git clone --local . ../validation-clone && cd ../validation-clone && pytest && ruff check . && mypy .`
3. **Crear estructura `docs/`** y poblar con ADRs extraídos de planes clave.
4. **Actualizar `.gitignore`** con: `.coverage`, `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `capturas/`.
5. **Registrar decisiones** en este documento (firmar/fecha) y comunicar al equipo/colaboradores.

---

## 7. Registro de cambios

| Fecha | Autor | Cambio |
|-------|-------|--------|
| 2026-12-18 | Consultor | Creación inicial basada en evidencia de `git`, `ls-remote`, historial y estructura de archivos. |

---

**Nota:** Este documento es **descriptivo**, no ejecuta cambios. Cualquier acción sobre los originales (push, rebase, filter-repo, borrado, movimiento) requiere aprobación explícita y respaldo previo.