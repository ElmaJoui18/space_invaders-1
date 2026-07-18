# Plan: Auditoría, Arquitectura y Escalado — Space Invaders Neo v3.0

**Objetivo**: Transformar el proyecto en una base profesional, escalable y robusta manteniendo Pygame.

**Hallazgos críticos del código actual**:
- `main.py` (908 líneas): loop monolítico con globals y lógica de mini-jefe embebida.
- `alien.py` (1319 líneas): spawn, formaciones, sprites y combate mezclados.
- **Bug funcional activo**: `alien.py` lee `getattr(c, 'difficulty_multiplier', 1.0)` pero `constantes.py` no define ese atributo; existe en `game_state.state.difficulty_multiplier`. El escalado de velocidad enemiga por dificultad está completamente roto (siempre 1.0).
- `constantes.py` mezcla constantes puras, configuración mutable y caches (`sprite_cache`, `indice_sprites`).
- `utilidades.py` tiene circular import implícito: `apply_settings` hace `import main as _main` en runtime.
- Errores en `error_log.txt` son de versiones anteriores; los bugs documentados ya están corregidos en el código actual.

---

## Fase 0 — Estabilización (sin mover carpetas)

### 0.1 Corregir bug de difficulty_multiplier
- En `alien.py`, reemplazar todos los `getattr(c, 'difficulty_multiplier', 1.0)` por `getattr(state, 'difficulty_multiplier', 1.0)`.
- Archivos afectados: `alien.py` líneas 673, 722, 745, 751, 1055, 1147.
- Verificar que `main.py:493` sigue actualizando `state.difficulty_multiplier` correctamente.

### 0.2 Dependencias y tooling
- Crear `requirements.txt` con `pygame>=2.5` y `pytest`.
- Crear `pyproject.toml` con metadata básica y config de `ruff`/`black`.
- Actualizar `.gitignore`: `__pycache__/`, `*.pyc`, `.venv/`, `error_log.txt`, `*.log`, `.kilo/plans/`.

### 0.3 Punto de entrada
- Mantener `main.py` en la raíz como launcher delgado.
- Cuando se migre a `src/`, `main.py` hará `from src.core.game import Game; Game().run()`.

---

## Fase 1 — Refactorización y Arquitectura

### 1.1 Estructura de carpetas (incremental)
```
src/
  core/           # Game, EventBus, ObjectPool
  entities/       # Player, Enemy, Bullet, Boss, MiniBoss
  systems/        # Spawner, Formation, Scaling, Collision, Render
  data/           # Config, enemy_stats, scaling tables
  ui/             # HUD, Menus, Notifications
tests/
```
- Mover módulos de a uno, actualizando imports.
- `main.py` permanece en raíz como thin launcher.

### 1.2 Descomponer `main.py`
- Crear `src/core/game.py` con clase `Game`.
- Crear managers: `EnemyManager`, `BulletManager`, `PowerUpManager`, `ParticleManager`, `UIManager`.
- Eliminar uso de `globals()` para superficies; pasar por contexto de `Game`.

### 1.3 Refactorizar `alien.py`
- Extraer:
  - `src/systems/spawner.py`: `EnemySpawner`
  - `src/systems/formation.py`: `FormationBuilder`
  - `src/entities/enemy.py`: dataclass `Enemy` + subclases por tipo
  - `src/data/sprite_manager.py`: carga y cache de sprites
- Objetivo: `alien.py` queda como orquestación (<400 líneas).

### 1.4 Centralizar estado
- Mover variables globales de `main.py` a `GameState` o managers.
- `state` es la única fuente de verdad para estado mutable.

### 1.5 EventBus
- Implementar `EventBus` simple para comunicación entre managers.
- Eventos: `ENEMY_KILLED`, `PLAYER_HIT`, `WAVE_CLEAR`, `BOSS_PHASE_CHANGE`, `POWERUP_COLLECTED`.

---

## Fase 2 — Optimización de Rendimiento

### 2.1 Perfilado base
- `python3 -m cProfile -s cumtime main.py` en nivel 30.
- Medir frame time con 20 enemigos + jefe + 50 balas.

### 2.2 Object Pooling
- `src/core/pool.py`: `ObjectPool` genérico.
- Aplicar a: balas, partículas, enemigos, números de daño.

### 2.3 Spatial Partitioning
- Grid espacial para colisiones bala-enemigo.
- Reducir de O(N*M) a O(N + M).

### 2.4 Render optimizations
- Batch sprites por imagen.
- Dirty rectangles para HUD.
- LOD: enemigos a >400px usan representación simplificada.
- Verificar cache de texto en `utilidades.PFont` (ya existe).

### 2.5 Carga de assets
- Cargar sprites en `AssetLoader` al inicio con `convert_alpha()`.
- Eliminar `os.walk`/`os.path.exists` del loop de juego.

---

## Fase 3 — Sistema de Escalado Dinámico

### 3.1 Motor de escalado
`src/data/scaling.py`:
```python
class ScalingEngine:
    @staticmethod
    def get_hp(tipo, nivel, difficulty=1.0): ...
    @staticmethod
    def get_damage(tipo, nivel, difficulty=1.0): ...
    @staticmethod
    def get_speed(tipo, nivel, difficulty=1.0): ...
```

### 3.2 Tabla de estadísticas base
`src/data/enemy_stats.py`: tabla con HP, daño, velocidad, fire_rate por tipo.

### 3.3 Fórmulas
- HP: `max(1, int(base * (1 + 0.15 * (nivel - 1)) * diff))`
- Daño: `base * (1 + 0.08 * (nivel - 1)) * diff`
- Velocidad: `base * (1 + 0.05 * (nivel - 1)) * diff`
- Fire rate: `max(200, base * (1 - 0.03 * (nivel - 1)) / diff)`

### 3.4 Integración
- Reemplazar fórmulas ad-hoc en `alien.py` por `ScalingEngine`.
- Mini-jefe: HP = `80 + nivel * 15`, Daño = `5 + nivel * 1`.
- Selector de dificultad en menú: `facil (0.75x)`, `normal (1.0x)`, `dificil (1.5x)`, `infierno (2.5x)`.

---

## Fase 4 — Assets y Mecánicas de Enemigos

### 4.1 Sprites
- Validar naming convention: `{Faccion} - {TipoNave} - {Estado}.png`.
- Sistema de estado de daño visual: `full_health` → `slight_damage` → `damaged` → `very_damaged`.
- Fallback a color geométrico si falta sprite.

### 4.2 Mecánicas por tipo
Implementar en `src/entities/enemy.py` con `update()` polimórfico:
- comun: serpentina sinusoidal
- torreta: rotación + disparo predictivo
- zigzag: dash cada 3s
- tanque: escudo frontal 3 impactos
- destroyer: salva 3 en abanico
- sniper: disparo penetrante
- shielder: escudo para aliados (radio 120px, -40% daño)
- assassin: teletransportación 80px hacia jugador
- swarm: divide en 2 al morir si HP < 3
- kamikaze: acelera + explota al contacto (splash 60px)
- laser: rayo continuo 2s cada 5s
- fantasma: parpadeo cada 2s
- comandante: buff area (vel+25%, fire rate-15%)
- protector: barrera de daño reducido para enemigos detrás
- francotirador_apoyo: marca jugador 3s

### 4.3 Mini-jefe profesional
- Extraer lógica de `main.py:643-651` a `MiniBossManager`.
- Spawn determinístico en niveles `% 5 == 0` y `% 10 != 0` al iniciar nivel.
- Stats con `ScalingEngine`, sprite propio, barra de vida, fase furia a 50% HP.

---

## Fase 5 — Testing y Calidad

### 5.1 Unit tests
- `test_scaling.py`: fórmulas en niveles 1, 50, 100.
- `test_spawner.py`: cantidad correcta de enemigos por oleada.
- `test_formations.py`: posiciones en cada formación.
- `test_pool.py`: acquire/release.

### 5.2 Smoke test
- Nivel 1 → victoria → nivel 2.
- Nivel 10 → jefe → victoria.
- Nivel 25 → mini-jefe → victoria.
- Modo esquiva 30s.
- Verificar reseteo de `state` entre sesiones.

### 5.3 Benchmark
- Objetivo: 60 FPS estables en hardware integrado.
- Frame time < 16.6ms en nivel 30 con 20 enemigos.

---

## Riesgos y Mitigaciones

| Riesgo | Mitigación |
|--------|-----------|
| difficulty_multiplier roto | Corregir en Fase 0 antes de escalado |
| Refactor rompe gameplay | Smoke tests después de cada fase |
| Rendimiento empeora | Benchmark antes/después |
| Sprites nuevos no encajan | Fallback geométrico automático |
| Complejidad excesiva | Polimorfismo solo para tipos con mecánica única |

---

## Orden de Implementación

1. Fase 0: estabilización (bug difficulty_multiplier, deps, gitignore).
2. Fase 3: scaling engine (entrega valor rápido, bajo riesgo).
3. Fase 1: refactor arquitectónico sobre scaling limpio.
4. Fase 2: optimizaciones de rendimiento.
5. Fase 4: assets y mecánicas.
6. Fase 5: testing y validación final.

**Hitos**:
- [ ] `alien.py` usa `state.difficulty_multiplier` (no `c.difficulty_multiplier`).
- [ ] `pytest` pasa (≥80% coverage en scaling y spawner).
- [ ] `ruff check src/` sin errores.
- [ ] Juego inicia con `python3 main.py` desde raíz.
- [ ] 60 FPS estables con 20 enemigos.
