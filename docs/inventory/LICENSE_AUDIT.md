# Auditoría de Licencias — Assets de Audio

**Fecha:** 2026-12-18
**Estado:** **CRÍTICO** — Sin licencia confirmada en ningún archivo
**Riesgo:** Distribución ilegal si se publica/compila; exposición legal
**Clasificación:** A-S (Alta criticidad, uso semanal) → Requiere resolución antes de release

---

## 1. Inventario de audio (14 archivos, 84 MiB)

### 1.1 Música (11 archivos, ~83 MiB)

| ID | Archivo | Tamaño | Uso en juego | Licencia confirmada | Fuente conocida | Acción |
|----|---------|--------|--------------|---------------------|-----------------|--------|
| AUD-M-01 | `assets/music/psychronic10.mp3` | 11.0 MiB | Nivel/menú | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-02 | `assets/music/esquiva1.mp3` | 8.7 MiB | Modo Esquiva | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-03 | `assets/music/psychronic1.mp3` | 7.9 MiB | Música principal | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-04 | `assets/music/jefe10.mp3` | 7.3 MiB | Jefe (NÚCLEO NODRIZA) | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-05 | `assets/music/esquiva2.mp3` | 7.1 MiB | Modo Esquiva alt | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-06 | `assets/music/psychronic3.mp3` | 6.6 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-07 | `assets/music/psychronic7.mp3` | 6.0 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-08 | `assets/music/psychronic2.mp3` | 6.0 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-09 | `assets/music/psychronic8.mp3` | 6.0 MiB | Nivel | ❓ NO | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-10 | `assets/music/psychronic4.mp3` | 5.5 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-11 | `assets/music/psychronic9.mp3` | 5.0 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-12 | `assets/music/psychronic5.mp3` | 3.1 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-13 | `assets/music/psychronic6.mp3` | 5.4 MiB | Nivel | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-14 | `assets/music/menu.mp3` | 0.9 MiB | Menú principal | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |
| AUD-M-15 | `assets/music/game over.mp3` | 0.6 MiB | Game Over | ❌ **NO** | Desconocida | 🔴 Reemplazar/licenciar |

> **Nota:** Nombres "psychronic*" sugieren posible origen en bibliotecas royalty-free o compositor específico (Psychronic). Sin documentación, **no se asume licencia**.

### 1.2 Efectos de sonido / SFX (11 archivos, ~1 MiB total)

| ID | Archivo | Tamaño | Uso | Licencia confirmada | Acción |
|----|---------|--------|-----|---------------------|--------|
| AUD-S-01 | `assets/sfx/boss_appear.wav` | 79 KiB | Aparición jefe | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-02 | `assets/sfx/explosion.wav` | 31 KiB | Explosiones | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-03 | `assets/sfx/levelup.wav` | 35 KiB | Subida nivel | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-04 | `assets/sfx/asteroide_explosion.wav` | 27 KiB | Asteroides | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-05 | `assets/sfx/hit.wav` | 16 KiB | Impacto | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-06 | `assets/sfx/dash.wav` | 22 KiB | Dash nave | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-07 | `assets/sfx/shoot.wav` | 11 KiB | Disparo | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-08 | `assets/sfx/coin.wav` | 13 KiB | Powerup/coin | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-09 | `assets/sfx/timer_beep.wav` | 9 KiB | Timer | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-10 | `assets/sfx/click.wav` | 6 KiB | UI click | ❌ NO | 🔴 Reemplazar/licenciar |
| AUD-S-11 | `assets/sfx/asteroide_rozar.wav` | 7 KiB | Roce asteroide | ❌ NO | 🔴 Reemplazar/licenciar |

---

## 2. Análisis de riesgo

| Factor | Evaluación |
|--------|------------|
| **Exposición actual** | Repo local + GitHub (origin) — si se hace push, distribución pública |
| **Distribución binaria** | PyInstaller `.spec` incluye assets → `.exe`/.`deb` contendrían audio sin licencia |
| **Costo de sustitución** | Alto (14 archivos música, 11 SFX) pero factible con bibliotecas CC0/royalty-free |
| **Impacto en gameplay** | Ninguno si se sustituyen por equivalentes de misma duración/estilo |
| **Plazo recomendado** | **Antes de cualquier release público o push a origin** |

---

## 3. Opciones de resolución por archivo

| Opción | Descripción | Costo | Tiempo | Recomendación |
|--------|-------------|-------|--------|---------------|
| **A. Licenciar original** | Contactar autor/comprar licencia | $$$ | Semanas | Solo si archivo es insustituible y autor localizado |
| **B. Sustituir por CC0 / royalty-free** | Buscar en OpenGameArt, Freesound, Incompetech, etc. | $ / Gratis | Días | **Recomendada para todos** |
| **C. Crear propio** | Grabar/sintetizar SFX; componer música | $$ | Semanas | Solo SFX simples; música requiere skill |
| **D. Eliminar feature** | Quitar música/SFX del juego | $0 | Inmediato | **No recomendado** — degrada UX crítico |
| **E. Marción "placeholder"** | Mantener pero no distribuir (solo dev local) | $0 | Inmediato | **Temporal** — bloquear release |

---

## 4. Plan de acción inmediato (esta semana)

### 4.1 Bloqueo de release
- [ ] Añadir check en CI: `fail` si existe audio sin `LICENSE_AUDIO.md` confirmado
- [ ] Documentar en `README.md`: "⚠️ Audio sin licencia — no distribuir"

### 4.2 Sustitución por lotes (prioridad)
| Lote | Archivos | Fuente sugerida | Estimación |
|------|----------|-----------------|------------|
| **Música menú/niveles** (5-6 tracks) | `menu.mp3`, `game over.mp3`, 3-4 `psychronic*.mp3` | Incompetech (Kevin MacLeod, CC-BY), OpenGameArt, Freesound (CC0) | 1-2 días |
| **Música jefe/esquiva** (2-3 tracks) | `jefe10.mp3`, `esquiva1.mp3`, `esquiva2.mp3` | Buscar "boss battle", "dodge game" en CC0 | 1 día |
| **SFX core** (11 archivos) | Todos en `assets/sfx/` | Freesound (CC0), Kenney.nl (CC0), OpenGameArt | 0.5 día |

### 4.3 Proceso por archivo
1. **Identificar** duración, BPM, estilo, loop points del original
2. **Buscar** reemplazo CC0/royalty-free con specs similares
3. **Descargar** y normalizar (44.1kHz, 16-bit, MP3 128-192kbps / WAV para SFX)
4. **Renombrar** con convención: `music_menu_loop.mp3`, `sfx_explosion.wav`
5. **Registrar** en `docs/inventory/LICENSE_AUDIO.md` con: archivo nuevo, fuente, licencia, autor, URL
5. **Probar** en juego (volumen, loop, sincronía)
6. **Commit** con mensaje: `chore(audio): replace unlicensed <original> with CC0 <new> from <source>`

### 4.4 Documentación obligatoria
Crear `docs/inventory/LICENSE_AUDIO.md` con tabla:

| Archivo en juego | Archivo origen | Licencia | Autor | URL fuente | Fecha | Hash SHA256 |
|------------------|----------------|----------|-------|------------|-------|-------------|
| `assets/music/menu.mp3` | `menu_loop_kevin_macLeod.mp3` | CC-BY 4.0 | Kevin MacLeod | https://incompetech.filmmusic.io/... | 2026-12-XX | abc123... |

---

## 5. Recursos de audio CC0 / Royalty-free recomendados

| Fuente | Tipo | Licencia | Notas |
|--------|------|----------|-------|
| **Freesound.org** | SFX, loops | CC0 / CC-BY | Filtrar por licencia; requiere cuenta |
| **OpenGameArt.org** | Música, SFX | CC0 / CC-BY / GPL | Especializado en juegos |
| **Incompetech (Kevin MacLeod)** | Música | CC-BY 4.0 | Atribución requerida; gran catálogo |
| **Kenney.nl** | SFX, UI, música | CC0 | Packs temáticos (space, sci-fi, UI) |
| **Pixabay Music** | Música | Pixabay License (gratis comercial) | Verificar términos actuales |
| **YouTube Audio Library** | Música, SFX | Varía (algunos CC-BY) | Requiere cuenta YouTube |
| **Musopen** | Clásica | Dominio público / CC | Para estilo orquestal |

---

## 6. Checklist de cumplimiento (Definition of Done para audio)

- [ ] **100% archivos** en `assets/music/` y `assets/sfx/` tienen entrada en `LICENSE_AUDIO.md`
- [ ] **Licencia confirmada** como CC0, CC-BY (con atribución en `CREDITS.md`), o propietaria documentada
- [ ] **Atribución** incluida en `CREDITS.md` y/o pantalla de créditos del juego (si CC-BY)
- [ ] **CI gate** pasa: script verifica existencia de `LICENSE_AUDIO.md` y licencias válidas
- [ ] **Build** (PyInstaller) incluye solo audio licenciado
- [ ] **Push a origin** permitido solo tras check verde

---

## 7. Decisión del propietario requerida

| Decisión | Opciones | Recomendación |
|----------|----------|---------------|
| **Estrategia global** | Sustituir todo por CC0 / Mezcla licenciar + sustituir / Mantener como dev-only | **Sustituir todo por CC0** — menor riesgo, coste controlado |
| **Atribución CC-BY** | Incluir en `CREDITS.md` + pantalla créditos / Solo `CREDITS.md` | Ambos (buena práctica) |
| **Plazo** | 1 semana / 2 semanas / 1 mes | **1 semana** (bloquea release) |
| **Responsable** | Propietario / Colaborador / Automatizado | Propietario (decisión) + asistente (búsqueda/sustitución) |

---

## 8. Registro de cambios

| Fecha | Autor | Cambio |
|-------|-------|--------|
| 2026-12-18 | Consultor | Auditoría inicial: 25 archivos sin licencia confirmada. Riesgo CRÍTICO. |

---

**Próximo paso:** ¿Procedo con la búsqueda y sustitución del Lote 1 (música menú/niveles) usando fuentes CC0, generando `LICENSE_AUDIO.md` y `CREDITS.md`?