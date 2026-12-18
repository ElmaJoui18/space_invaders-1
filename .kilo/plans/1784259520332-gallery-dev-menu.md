# Plan: Sistema de Galería en menú de desarrollador

## Objetivo
Agregar una sección "Galería" al menú de desarrollador, accesible después de introducir la contraseña, con submenús navegables para enemigos (por facción), eventos y nave principal. Incluir scroll con rueda del mouse y visualización de sprites.

## Estado actual
- `menu.py` tiene `MenuDesarrollador` con 3 estados: `INPUT_PASSWORD`, `SELECT_LEVEL`, `DEV_MENU`.
- Después de contraseña correcta va directo a `SELECT_LEVEL`.
- No existe ningún componente de lista con scroll en el código base.

## Estructura nueva

### 1. Nuevo archivo `galeria.py`
Contiene todas las clases de la galería.

#### Clases

**`MenuGaleria`** - Submenú principal de galería
- Opciones: `ENEMIGOS`, `EVENTOS`, `NAVE`, `VOLVER`
- Devuelve códigos: `"GALERIA_ENEMIGOS"`, `"GALERIA_EVENTOS"`, `"GALERIA_NAVE"`, `"BACK"`
- Dibujado: panel central con título "GALERÍA" y lista de opciones con indicador `>>`

**`GaleriaEnemigos`** - Selección de facción
- Opciones: `KLA'ED`, `NAIRAN`, `NAUTOLAN`, `VOLVER`
- Devuelve: `"FACCION:KLAED"`, `"FACCION:NAIRAN"`, `"FACCION:NAUTOLAN"`, `"BACK"`
- Al seleccionar facción, `core/game.py` instancia `GaleriaFaccion` con el nombre de facción.

**`GaleriaFaccion`** - Lista de enemigos de una facción (scroll)
- Datos: lista de tuplas `(nombre_tipo, descripcion, ruta_imagen)`
- Scroll vertical con rueda del mouse (`MOUSEWHEEL`) y teclas UP/DOWN.
- Layout: imagen 80x80 px a la izquierda, texto (nombre + descripción) a la derecha.
- Cada entrada altura fija: 100 px.
- Área de lista: 500 px alto, 700 px ancho dentro del panel central.
- Botón BACK en la parte inferior.

**`GaleriaEventos`** - Lista de eventos (scroll)
- Datos: lista de tuplas `(nombre, descripcion)`
- Mismo comportamiento de scroll que `GaleriaFaccion`.
- Cada entrada altura fija: 80 px.
- Layout: texto únicamente (título en `F_MENU`, descripción en `F_HUD` envuelta).

**`GaleriaNave`** - Información de la nave (scroll)
- Datos: lista de secciones. Cada sección es un dict con `titulo`, `descripcion`, `imagen` (opcional).
- Secciones:
  1. **Nave Principal** - descripción general + imagen de nave sin daño.
  2. **Estados de daño** - 4 estados (salud completa, daño leve, dañada, muy dañada) con imágenes.
  3. **Motores** - 4 tipos (base, burst, pulse, supercharged) con descripción de efecto.
  4. **Armas** - 4 armas (cañón automático, cohetes, zapper, big space gun) con descripción.
  5. **Escudo** - escudo de invencibilidad con descripción.
  6. **Mecánicas** - dash (K_z + dirección), cañones laterales.
- Scroll igual que `GaleriaEventos`.

### 2. Modificaciones a `menu.py`

**Cambios en `MenuDesarrollador`:**
- Agregar nuevo estado `DEV_HOME` (post-contraseña, pre-selector de nivel).
- Opciones en `DEV_HOME`: `("SELECTOR DE NIVEL", "SELECT_LEVEL")`, `("GALERIA", "GALERIA")`.
- Al elegir `SELECT_LEVEL`, transicionar a estado `SELECT_LEVEL` (flujo actual).
- Al elegir `GALERIA`, retornar `"GALERIA"` en `manejar_evento()`.
- Modificar `_manejar_input_password`: después de contraseña correcta, cambiar a `DEV_HOME` en lugar de `SELECT_LEVEL`.

**Cambios en dibujado:**
- Agregar `_dibujar_dev_home()` para renderizar las 2 opciones con estilo consistente (panel central, indicador `>>`).

### 3. Modificaciones a `core/game.py`

**Event handling (`_manejar_evento_general`, línea ~270):**
- Agregar manejo de `state.estado == "GALERIA"`:
  - Instanciar `MenuGaleria` si no existe.
  - Llamar `manejar_evento(ev)`.
  - Si retorna `"BACK"` -> `state.estado = "MENU_DEV"`.
  - Si retorna `"GALERIA_ENEMIGOS"` -> instanciar `GaleriaEnemigos`, `state.estado = "GALERIA_ENEMIGOS"`.
  - Si retorna `"GALERIA_EVENTOS"` -> instanciar `GaleriaEventos`, `state.estado = "GALERIA_EVENTOS"`.
  - Si retorna `"GALERIA_NAVE"` -> instanciar `GaleriaNave`, `state.estado = "GALERIA_NAVE"`.

**Event handling para submenús de galería:**
- `GALERIA_ENEMIGOS`: manejar eventos de `GaleriaEnemigos`. Si retorna `"FACCION:..."` -> instanciar `GaleriaFaccion` con esa facción, `state.estado = "GALERIA_FACCION"`. Si `"BACK"` -> `state.estado = "GALERIA"`.
- `GALERIA_FACCION`: manejar eventos de `GaleriaFaccion`. Si `"BACK"` -> `state.estado = "GALERIA_ENEMIGOS"`. Manejar `MOUSEWHEEL` para scroll.
- `GALERIA_EVENTOS`: manejar eventos de `GaleriaEventos`. Si `"BACK"` -> `state.estado = "GALERIA"`. Manejar `MOUSEWHEEL`.
- `GALERIA_NAVE`: manejar eventos de `GaleriaNave`. Si `"BACK"` -> `state.estado = "GALERIA"`. Manejar `MOUSEWHEEL`.

**Keydown handling (`_manejar_keydown`, línea ~322):**
- Agregar bloques para `GALERIA`, `GALERIA_ENEMIGOS`, `GALERIA_FACCION`, `GALERIA_EVENTOS`, `GALERIA_NAVE`.
- En cada bloque: delegar al objeto de galería correspondiente.
- ESC o BACKSPACE como retroceder.

**Renderizado (`_render`, línea ~801):**
- Agregar bloques para los estados de galería:
  - `GALERIA` -> `self.menu_galeria.dibujar(self.pantalla)`
  - `GALERIA_ENEMIGOS` -> `self.galeria_enemigos.dibujar(self.pantalla)`
  - `GALERIA_FACCION` -> `self.galeria_faccion.dibujar(self.pantalla)`
  - `GALERIA_EVENTOS` -> `self.galeria_eventos.dibujar(self.pantalla)`
  - `GALERIA_NAVE` -> `self.galeria_nave.dibujar(self.pantalla)`

### 4. Datos de contenido (en `galeria.py`)

#### Datos de enemigos por facción
```python
ENEMIGOS_POR_FACCION = {
    "KLAED": [
        (
            "Fighter",
            "Caza básico. Movimiento estándar y disparo único. Primer enemigo encontrado en niveles 1-35.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Fighter - Base.png",
        ),
        (
            "Frigate",
            "Buque de apoyo. Dispara proyectiles dirigidos. Aparece desde nivel 3.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Frigate - Base.png",
        ),
        (
            "Scout",
            "Explorador rápido. Bajo HP pero alta velocidad. Detecta posiciones del jugador.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Scout - Base.png",
        ),
        (
            "Bomber",
            "Bombardero. Lanza proyectiles explosivos con área de efecto. Letal en formaciones.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Bomber - Base.png",
        ),
        (
            "Dreadnought",
            "Acorazado. HP masivo y disparos múltiples. Jefe de nivel menor.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Dreadnought - Base.png",
        ),
        (
            "Battlecruiser",
            "Crucero de batalla. Armas pesadas y resistencia alta. Aparece en niveles avanzados.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Battlecruiser - Base.png",
        ),
        (
            "Torpedo Ship",
            "Lanza torpedos lentos pero de alto daño. Predecible pero peligroso.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Torpedo Ship - Base.png",
        ),
        (
            "Support Ship",
            "Nave de apoyo. Repara o buffa a enemigos cercanos. Priorizar eliminación.",
            "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Support ship - Base.png",
        ),
    ],
    "NAIRAN": [
        (
            "Fighter",
            "Caza Nairan. Movimiento ágil y disparo rápido. Base de la flota.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Fighter - Base.png",
        ),
        (
            "Frigate",
            "Fragata Nairan. Proyectiles con seguimiento parcial. Amenaza media.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Frigate - Base.png",
        ),
        (
            "Scout",
            "Explorador Nairan. Velocidad aumentada, HP reducido. Señala posición al jugador.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Scout - Base.png",
        ),
        (
            "Bomber",
            "Bombardero Nairan. Explosivos de radio amplio. Destructivo en grupo.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Bomber - Base.png",
        ),
        (
            "Dreadnought",
            "Acorazado Nairan. Tanque de la flota. Dispara andanadas. HP muy alto.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Dreadnought - Base.png",
        ),
        (
            "Battlecruiser",
            "Crucero Nairan. Armas de energía continua. Resistente y preciso.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Battlecruiser - Base.png",
        ),
        (
            "Torpedo Ship",
            "Torpedero Nairan. Proyectiles lentos, daño crítico. Esquivar es esencial.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Torpedo Ship - Base.png",
        ),
        (
            "Support Ship",
            "Soporte Nairan. Genera escudos enemigos y repara unidades aliadas.",
            "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Support Ship - Base.png",
        ),
    ],
    "NAUTOLAN": [
        (
            "Fighter",
            "Caza Nautolan. Movimiento errático. Disparos con patrones impredecibles.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Fighter - Base.png",
        ),
        (
            "Frigate",
            "Fragata Nautolan. Dispara ráfagas concentradas. Daño por sostenido.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Frigate - Base.png",
        ),
        (
            "Scout",
            "Explorador Nautolan. Aparece en grupos. Rodea al jugador constantemente.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Scout - Base.png",
        ),
        (
            "Bomber",
            "Bombardero Nautolan. Minas de proximidad. Dejan zonas peligrosas.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Bomber - Base.png",
        ),
        (
            "Dreadnought",
            "Acorazado Nautolan. HP extremo. Dispara oleadas de proyectiles.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Dreadnought - Base.png",
        ),
        (
            "Battlecruiser",
            "Crucero Nautolan. Armas de plasma. Penetran escudos básicos.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Battlecruiser - Base.png",
        ),
        (
            "Torpedo Ship",
            "Torpedero Nautolan. Misiles teledirigidos. Rastreo persistente.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Torpedo Ship.png",
        ),
        (
            "Support Ship",
            "Soporte Nautolan. Invoca enemigos menores y aplica buffs de velocidad.",
            "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Support - Base.png",
        ),
    ],
}
```

#### Datos de eventos
```python
EVENTOS = [
    (
        "Refuerzo",
        "Activado cuando el 50% de enemigos han muerto. Aparecen 5-8 enemigos en formación de línea con 1.3x HP. Aumenta la presión en oleadas avanzadas.",
    ),
    (
        "Alarma",
        "Se activa en la primera muerte del nivel. Incrementa la velocidad de movimiento de todos los enemigos activos en un 40%. Reduce el tiempo de reacción del jugador.",
    ),
    (
        "Clima",
        "Trigger por temporizador (30s). Cambia el entorno por 20-40 segundos. Puede activar niebla (reduce visibilidad), meteoritos (caen del cielo) o asteroides (rocas grandes que se fragmentan).",
    ),
    (
        "Último Empeño",
        "Disparado cuando quedan menos del 20% de enemigos. Invoca 4-5 kamikazes por lateral. Requiere posicionamiento defensivo y gestión de espacio.",
    ),
]
```

#### Datos de la nave
```python
SECCIONES_NAVE = [
    {
        "titulo": "Nave Principal",
        "descripcion": "Unidad de combate espacial modular. Escalable en daño, velocidad y resistencia según mejoras. Soporta armas especiales, escudos y motores mejorados.",
        "imagen": "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png",
    },
    {
        "titulo": "Estados de Daño",
        "descripcion": "La nave muestra daño visual progresivo: salud completa (>75%), daño leve (50-75%), dañada (25-50%) y muy dañada (<25%). El sprite cambia dinámicamente para dar feedback visual.",
        "imagenes": [
            "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png",
            "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Slight damage.png",
            "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Damaged.png",
            "sprites/nave/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Very damaged.png",
        ],
    },
    {
        "titulo": "Motores",
        "descripcion": "Base: rendimiento estándar. Burst: turbo activable con consumo. Pulse: propulsión rítmica con picos de velocidad. Supercharged: velocidad máxima sostenida con sobrecalentamiento.",
        "imagenes": [
            "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Base Engine.png",
            "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Burst Engine.png",
            "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Big Pulse Engine.png",
            "sprites/nave/Main Ship/Main Ship - Engines/PNGs/Main Ship - Engines - Supercharged Engine.png",
        ],
    },
    {
        "titulo": "Armas",
        "descripcion": "Cañón Automático: disparo rápido con mini-misiles laterales. Cohetes: explosivo con radio de daño. Zapper: rayo eléctrico continuo. Big Space Gun: proyectil masivo de alto daño y área.",
        "imagenes": [
            "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Auto Cannon.png",
            "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Rockets.png",
            "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Zapper.png",
            "sprites/nave/Main Ship/Main Ship - Weapons/PNGs/Main Ship - Weapons - Big Space Gun.png",
        ],
    },
    {
        "titulo": "Escudo",
        "descripcion": "Genera una barrera hexagonal con pulso de alpha. Absorbe todo el daño entrante durante su duración. Visual con brillo NEON_VERDE y overlay hexagonal.",
        "imagen": "sprites/nave/Main Ship/Main Ship - Shields/PNGs/Main Ship - Shields - Invincibility Shield.png",
    },
    {
        "titulo": "Mecánicas",
        "descripcion": "Dash: invulnerabilidad breve desplazándose lateralmente (K_z + ←/→). Cooldown gestionado por mejoras. Cañones laterales: dos mini-misiles que disparan automáticamente cuando el arma principal es el cañón automático.",
    },
]
```

### 5. Utilidades de scroll y carga de imágenes

En `galeria.py`:
- `_cargar_imagen(ruta, tam)`: carga PNG con `convert_alpha()`, escala a `tam`. Cache simple en dict.
- Clases de galería usan atributo `scroll_y` (píxeles).
- `manejar_evento(ev)`:
  - `KEYDOWN` `K_DOWN`: `scroll_y = min(scroll_y + item_height, max_scroll)`
  - `KEYDOWN` `K_UP`: `scroll_y = max(scroll_y - item_height, 0)`
  - `MOUSEWHEEL`: si `ev.y > 0` subir, si `ev.y < 0` bajar. Cambiar por `item_height * ev.y` (pygame normaliza a 1 o -1 por defecto, pero puede ser mayor).
- `dibujar(surface)`:
  - Calcular área de lista: panel central menos título y pie.
  - `y_inicio = panel_top + titulo_height + margen`
  - `y_fin = panel_bottom - pie_height - margen`
  - Renderizar items desde `scroll_y` hasta `y_fin`.
  - Si `scroll_y > 0`, dibujar indicador de scroll (pequeño rectángulo NEON_CIAN en el borde derecho del panel).

### 6. Integración en `core/game.py`

**Nuevos atributos en `Game`:**
```python
self.menu_galeria = None
self.galeria_enemigos = None
self.galeria_faccion = None
self.galeria_eventos = None
self.galeria_nave = None
```

**Patrón de inicialización perezosa:**
- En cada bloque de `_manejar_evento_general` y `_manejar_keydown`, verificar si el objeto de galería es `None` y crearlo en ese momento.
- Al salir de un estado de galería, poner el objeto en `None` para liberar memoria (opcional, pero limpio).

**Audio:**
- No se requiere cambio de música. Los menús usan `audio.audio.set_intensidad(1.0)` y `play_music('menu', -1)` en transiciones a `MENU`. Para galería, mantener la música de menú actual.

### 7. Modificaciones a `game_state.py`

No se requieren cambios. `GameState` no necesita variables nuevas para galería; el scroll se maneja dentro de las clases de `galeria.py`.

### 8. Pruebas y validación

1. **Flujo completo:**
   - Menú principal -> DESARROLLADOR -> contraseña correcta -> ver 2 opciones.
   - SELECTOR DE NIVEL -> ver selector de nivel y opciones de dev.
   - GALERIA -> ver submenú con 3 opciones.

2. **Galería Enemigos:**
   - Entrar a cada facción, ver al menos 8 enemigos.
   - Verificar que las imágenes se cargan y escalan correctamente.
   - Scroll con rueda del mouse y teclas UP/DOWN.
   - BACK retorna a selección de facción.

3. **Galería Eventos:**
   - Ver 4 eventos con descripción completa.
   - Scroll funciona.
   - BACK retorna a menú de galería.

4. **Galería Nave:**
   - Ver 6 secciones.
   - Secciones con imágenes muestran sprites escalados.
   - Scroll funciona.
   - BACK retorna a menú de galería.

5. **Navegación:**
   - ESC desde cualquier estado de galería retrocede un nivel.
   - No se pierde el estado al reingresar.

### 9. Archivos modificados/creados

| Archivo | Acción |
|---------|--------|
| `galeria.py` | Crear (nuevo) |
| `menu.py` | Modificar `MenuDesarrollador` |
| `core/game.py` | Modificar event handling y renderizado |

### 10. Riesgos y mitigaciones

- **Imágenes faltantes:** Si una ruta de sprite no existe, mostrar texto de fallback en lugar de crashear. Usar `os.path.exists()` antes de cargar.
- **Rendimiento de carga:** Cachear imágenes cargadas en un dict estático dentro de `galeria.py` para no recargar en cada frame.
- **Scroll en resoluciones variables:** Calcular `item_height` y `max_scroll` en base a `c.ANCHO` y `c.ALTO` en cada `dibujar()` para adaptarse a cambios de resolución.
- **Eventos de mouse:** `pygame.MOUSEWHEEL` está disponible en pygame 2.0+. El proyecto usa `pygame>=2.5`, por lo que es seguro.

### 11. Decisiones tomadas

1. **Nombre del juego:** no requiere cambio; es interno.
2. **Icono:** fuera de alcance para esta fase.
3. **Estructura de galería:** clases separadas en `galeria.py` siguiendo patrón de `menu.py`.
4. **Contenido de texto:** descripciones hardcodeadas como constantes en `galeria.py`. Si el usuario quiere editarlas, solo modifica esas listas.
5. **Imágenes de enemigos:** se usa el PNG de diseño base (`Base/PNGs` o `Designs - Base/PNGs`) según la facción, mapeado por tipo de enemigo.
6. **Scroll:** implementación propia con `scroll_y` en píxeles, sin dependencias externas.
