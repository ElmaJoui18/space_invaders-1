import os
from typing import Any

import pygame

import constantes as c
import utilidades as u
from ui.menu_base import MenuBase
from utilidades import get_asset_path

_IMAGE_CACHE: dict[tuple[str, int], pygame.Surface] = {}


def _cargar_imagen(ruta: str, tam: int) -> pygame.Surface | None:
    ruta = get_asset_path(ruta)
    if not os.path.exists(ruta):
        return None
    clave: tuple[str, int] = (ruta, tam)
    if clave in _IMAGE_CACHE:
        return _IMAGE_CACHE[clave]
    try:
        img: pygame.Surface = pygame.image.load(ruta).convert_alpha()
        img = pygame.transform.smoothscale(img, (tam, tam))
        _IMAGE_CACHE[clave] = img
        return img
    except Exception:
        return None


class MenuGaleria(MenuBase):
    def __init__(self) -> None:
        super().__init__()
        self.opciones: list[tuple[str, str]] = [
            ("ENEMIGOS", "GALERIA_ENEMIGOS"),
            ("EVENTOS", "GALERIA_EVENTOS"),
            ("NAVE", "GALERIA_NAVE"),
            ("VOLVER", "BACK"),
        ]
        self.seleccion: int = 0

    def manejar_evento(self, evento: pygame.event.Event) -> Any:
        return self.manejar_evento_lista(evento)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 70
        self.dibujar_titulo(pantalla, "GALERIA", c.NEON_CIAN, y=y)
        y += 30

        self.dibujar_opciones_simple(pantalla, self.opciones, self.seleccion, y)

        txt_pie: str = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR   |   ESC : VOLVER"
        self.dibujar_pie(pantalla, txt_pie)


class GaleriaEnemigos(MenuBase):
    def __init__(self) -> None:
        super().__init__()
        self.opciones: list[tuple[str, str]] = [
            ("KLA'ED", "FACCION:KLAED"),
            ("NAIRAN", "FACCION:NAIRAN"),
            ("NAUTOLAN", "FACCION:NAUTOLAN"),
            ("VOLVER", "BACK"),
        ]
        self.seleccion: int = 0

    def manejar_evento(self, evento: pygame.event.Event) -> Any:
        return self.manejar_evento_lista(evento)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 70
        self.dibujar_titulo(pantalla, "SELECCIONA FACCION", c.NEON_CIAN, y=y)
        y += 30

        self.dibujar_opciones_simple(pantalla, self.opciones, self.seleccion, y)

        txt_pie: str = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR   |   ESC : VOLVER"
        self.dibujar_pie(pantalla, txt_pie)


class GaleriaFaccion(MenuBase):
    def __init__(self, faccion: str) -> None:
        super().__init__()
        self.faccion: str = faccion
        self.scroll_y: int = 0
        self.imagen_tam: int = 90
        self._cargar_datos()

    def _cargar_datos(self) -> None:
        datos: dict[str, list[tuple[str, str, str]]] = {
            "KLAED": [
                (
                    "Fighter",
                    "Caza basico. Movimiento estandar y disparo unico. Primer enemigo encontrado en niveles 1-35.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Fighter - Base.png",
                ),
                (
                    "Frigate",
                    "Buque de apoyo. Dispara proyectiles dirigidos. Aparece desde nivel 3.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Frigate - Base.png",
                ),
                (
                    "Scout",
                    "Explorador rapido. Bajo HP pero alta velocidad. Detecta posiciones del jugador.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Scout - Base.png",
                ),
                (
                    "Bomber",
                    "Bombardero. Lanza proyectiles explosivos con area de efecto. Letal en formaciones.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Bomber - Base.png",
                ),
                (
                    "Dreadnought",
                    "Acorazado. HP masivo y disparos multiples. Jefe de nivel menor.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Dreadnought - Base.png",
                ),
                (
                    "Battlecruiser",
                    "Crucero de batalla. Armas pesadas y resistencia alta. Aparece en niveles avanzados.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Battlecruiser - Base.png",
                ),
                (
                    "Torpedo Ship",
                    "Lanza torpedos lentos pero de alto daño. Predecible pero peligroso.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Torpedo Ship - Base.png",
                ),
                (
                    "Support Ship",
                    "Nave de apoyo. Repara o buffa a enemigos cercanos. Priorizar eliminacion.",
                    "sprites/enemigos_nivel_1-35/Kla_ed/Base/PNGs/Kla_ed - Support ship - Base.png",
                ),
            ],
            "NAIRAN": [
                (
                    "Fighter",
                    "Caza Nairan. Movimiento agil y disparo rapido. Base de la flota.",
                    "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Fighter - Base.png",
                ),
                (
                    "Frigate",
                    "Fragata Nairan. Proyectiles con seguimiento parcial. Amenaza media.",
                    "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Frigate - Base.png",
                ),
                (
                    "Scout",
                    "Explorador Nairan. Velocidad aumentada, HP reducido. Senala posicion al jugador.",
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
                    "Crucero Nairan. Armas de energia continua. Resistente y preciso.",
                    "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Battlecruiser - Base.png",
                ),
                (
                    "Torpedo Ship",
                    "Torpedero Nairan. Proyectiles lentos, daño critico. Esquivar es esencial.",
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
                    "Caza Nautolan. Movimiento erratico. Disparos con patrones impredecibles.",
                    "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Fighter - Base.png",
                ),
                (
                    "Frigate",
                    "Fragata Nautolan. Dispara rafagas concentradas. Daño por sostenido.",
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
                    "Crucero Nautolan. Armas de plasma. Penetran escudos basicos.",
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
        self.items: list[tuple[str, str, str]] = datos.get(self.faccion, [])

    def _item_alto(self, nombre: str, descripcion: str, max_w: int) -> int:
        lineas_desc: list[str] = u.F_HUD.wrap(descripcion, max_w)
        texto_h: int = u.F_MENU.alto(nombre) + 6 + len(lineas_desc) * (u.F_HUD.alto("X") + 3)
        return max(self.imagen_tam + 12, texto_h)

    def manejar_evento(self, evento: pygame.event.Event) -> str | None:
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(
                0,
                self.scroll_y
                + (self._scroll_step if hasattr(self, "_scroll_step") else 150) * evento.y,
            )
            return None
        if evento.type != pygame.KEYDOWN:
            return None
        paso: int = self._scroll_step if hasattr(self, "_scroll_step") else 150
        if evento.key == pygame.K_DOWN:
            max_scroll: int = max(0, len(self.items) * paso - self._area_alto())
            self.scroll_y = min(max_scroll, self.scroll_y + paso)
        elif evento.key == pygame.K_UP:
            self.scroll_y = max(0, self.scroll_y - paso)
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def _area_alto(self) -> int:
        return super()._area_alto()

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 60
        self.dibujar_titulo(pantalla, f"FACCION : {self.faccion}", c.NEON_ROJO, y=y)
        y += 20

        margen_inf: int = u.F_HUD.alto("X") + 18
        area_alto: int = c.ALTO - y - margen_inf
        area_rect: pygame.Rect = pygame.Rect(
            int(c.ANCHO * 0.15) + 20,
            y,
            int(c.ANCHO * 0.70) - 40,
            area_alto,
        )

        max_w: int = area_rect.width - self.imagen_tam - 30
        alturas: list[int] = [
            self._item_alto(nombre, desc, max_w) for nombre, desc, _ in self.items
        ]
        posiciones: list[int] = []
        cy: int = 0
        for h in alturas:
            posiciones.append(cy)
            cy += h + 6
        total_alto: int = cy
        max_scroll: int = max(0, total_alto - area_alto)
        self.scroll_y = min(self.scroll_y, max_scroll)
        self._scroll_step: int = max(10, min(150, sum(alturas) // max(1, len(alturas))))

        for indice, (nombre, descripcion, ruta) in enumerate(self.items):
            iy: int = posiciones[indice] - self.scroll_y + area_rect.y
            alto: int = alturas[indice]
            if iy + alto < area_rect.y or iy > area_rect.bottom:
                continue

            pygame.draw.rect(
                pantalla,
                c.UI_PANEL_FONDO,
                (area_rect.x, iy, area_rect.width, alto - 4),
                border_radius=4,
            )
            pygame.draw.rect(
                pantalla,
                c.UI_PANEL_BORDE,
                (area_rect.x, iy, area_rect.width, alto - 4),
                1,
                border_radius=4,
            )

            img: pygame.Surface | None = _cargar_imagen(ruta, self.imagen_tam)
            img_x: int = area_rect.x + 10
            img_y: int = iy + (alto - 4 - self.imagen_tam) // 2
            if img:
                pantalla.blit(img, (img_x, img_y))
            else:
                pygame.draw.rect(
                    pantalla,
                    c.UI_ITEM_FONDO,
                    (img_x, img_y, self.imagen_tam, self.imagen_tam),
                )
                u.F_HUD.blit_c(
                    pantalla,
                    "?",
                    img_x + self.imagen_tam // 2,
                    img_y + self.imagen_tam // 2,
                    c.UI_TEXTO_SECUNDARIO,
                )

            texto_x: int = img_x + self.imagen_tam + 14
            texto_y: int = iy + 8
            u.F_MENU.blit(pantalla, nombre, texto_x, texto_y, c.NEON_VERDE)
            texto_y += u.F_MENU.alto(nombre) + 4
            max_w_txt: int = area_rect.right - texto_x - 10
            for ln in u.F_HUD.wrap(descripcion, max_w_txt):
                u.F_HUD.blit(pantalla, ln, texto_x, texto_y, c.UI_TEXTO_SECUNDARIO)
                texto_y += u.F_HUD.alto(ln) + 2

        if max_scroll > 0:
            scroll_bar_alto: int = max(40, int(area_alto * (area_alto / max(1, total_alto))))
            scroll_bar_y: int = area_rect.y + int(
                (self.scroll_y / max(1, max_scroll)) * (area_alto - scroll_bar_alto)
            )
            scroll_bar_rect: pygame.Rect = pygame.Rect(
                area_rect.right - 8, scroll_bar_y, 6, scroll_bar_alto
            )
            pygame.draw.rect(pantalla, c.NEON_CIAN, scroll_bar_rect, border_radius=3)

        txt_pie: str = "RUEDA / ARRIBA / ABAJO : SCROLL   |   ESC : VOLVER"
        self.dibujar_pie(pantalla, txt_pie)


class GaleriaEventos(MenuBase):
    def __init__(self) -> None:
        super().__init__()
        self.scroll_y: int = 0

    def _eventos(self) -> list[tuple[str, str]]:
        return [
            (
                "Refuerzo",
                "Activado cuando el 50% de enemigos han muerto. Aparecen 5-8 enemigos en formacion de linea con 1.3x HP. Aumenta la presion en oleadas avanzadas.",
            ),
            (
                "Alarma",
                "Se activa en la primera muerte del nivel. Incrementa la velocidad de movimiento de todos los enemigos activos en un 40%. Reduce el tiempo de reaccion del jugador.",
            ),
            (
                "Clima",
                "Trigger por temporizador (30s). Cambia el entorno por 20-40 segundos. Puede activar niebla (reduce visibilidad), meteoritos (caen del cielo) o asteroides (rocas grandes que se fragmentan).",
            ),
            (
                "Ultimo Empeno",
                "Disparado cuando quedan menos del 20% de enemigos. Invoca 4-5 kamikazes por lateral. Requiere posicionamiento defensivo y gestion de espacio.",
            ),
        ]

    def manejar_evento(self, evento: pygame.event.Event) -> str | None:
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, self.scroll_y + 120 * evento.y)
            return None
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            paso: int = 120
            max_scroll: int = max(0, len(self._eventos()) * paso - self._area_alto())
            self.scroll_y = min(max_scroll, self.scroll_y + paso)
        elif evento.key == pygame.K_UP:
            self.scroll_y = max(0, self.scroll_y - 120)
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def _area_alto(self) -> int:
        return super()._area_alto()

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 60
        self.dibujar_titulo(pantalla, "EVENTOS", c.NEON_ROJO, y=y)
        y += 20

        margen_inf: int = u.F_HUD.alto("X") + 18
        area_alto: int = c.ALTO - y - margen_inf
        area_rect: pygame.Rect = pygame.Rect(
            int(c.ANCHO * 0.15) + 20,
            y,
            int(c.ANCHO * 0.70) - 40,
            area_alto,
        )

        eventos: list[tuple[str, str]] = self._eventos()
        max_w: int = area_rect.width - 24
        alturas: list[int] = []
        for nombre, desc in eventos:
            h: int = (
                u.F_MENU.alto(nombre)
                + 8
                + len(u.F_HUD.wrap(desc, max_w)) * (u.F_HUD.alto("X") + 4)
                + 12
            )
            alturas.append(h)
        posiciones: list[int] = []
        cy: int = 0
        for h in alturas:
            posiciones.append(cy)
            cy += h + 6
        total_alto: int = cy
        max_scroll: int = max(0, total_alto - area_alto)
        self.scroll_y = min(self.scroll_y, max_scroll)

        for indice, (nombre, descripcion) in enumerate(eventos):
            iy: int = posiciones[indice] - self.scroll_y + area_rect.y
            alto: int = alturas[indice]
            if iy + alto < area_rect.y or iy > area_rect.bottom:
                continue

            pygame.draw.rect(
                pantalla,
                c.UI_PANEL_FONDO,
                (area_rect.x, iy, area_rect.width, alto - 4),
                border_radius=4,
            )
            pygame.draw.rect(
                pantalla,
                c.UI_PANEL_BORDE,
                (area_rect.x, iy, area_rect.width, alto - 4),
                1,
                border_radius=4,
            )

            texto_x: int = area_rect.x + 12
            texto_y: int = iy + 10
            u.F_MENU.blit(pantalla, nombre, texto_x, texto_y, c.NEON_AMARILLO)
            texto_y += u.F_MENU.alto(nombre) + 8
            max_w_txt: int = area_rect.width - 24
            for ln in u.F_HUD.wrap(descripcion, max_w_txt):
                u.F_HUD.blit(pantalla, ln, texto_x, texto_y, c.UI_TEXTO_SECUNDARIO)
                texto_y += u.F_HUD.alto(ln) + 4

        if max_scroll > 0:
            scroll_bar_alto: int = max(40, int(area_alto * (area_alto / max(1, total_alto))))
            scroll_bar_y: int = area_rect.y + int(
                (self.scroll_y / max(1, max_scroll)) * (area_alto - scroll_bar_alto)
            )
            scroll_bar_rect: pygame.Rect = pygame.Rect(
                area_rect.right - 8, scroll_bar_y, 6, scroll_bar_alto
            )
            pygame.draw.rect(pantalla, c.NEON_CIAN, scroll_bar_rect, border_radius=3)

        txt_pie: str = "RUEDA / ARRIBA / ABAJO : SCROLL   |   ESC : VOLVER"
        self.dibujar_pie(pantalla, txt_pie)


class GaleriaNave(MenuBase):
    def __init__(self) -> None:
        super().__init__()
        self.scroll_y: int = 0
        self._text_heights: dict[str, int] = {}

    def _secciones(self) -> list[dict[str, Any]]:
        return [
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
                "descripcion": "Dash: invulnerabilidad breve desplazándose lateralmente (K_z + izquierda/derecha). Cooldown gestionado por mejoras. Cañones laterales: dos mini-misiles que disparan automáticamente cuando el arma principal es el cañón automático.",
            },
        ]

    def manejar_evento(self, evento: pygame.event.Event) -> str | None:
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, self.scroll_y + 140 * evento.y)
            return None
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            paso: int = 140
            max_scroll: int = max(0, len(self._secciones()) * paso - self._area_alto())
            self.scroll_y = min(max_scroll, self.scroll_y + paso)
        elif evento.key == pygame.K_UP:
            self.scroll_y = max(0, self.scroll_y - 140)
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def _area_alto(self) -> int:
        return super()._area_alto()

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 60
        self.dibujar_titulo(pantalla, "NAVE PRINCIPAL", c.NEON_ROJO, y=y)
        y += 20

        margen_inf: int = u.F_HUD.alto("X") + 18
        area_alto: int = c.ALTO - y - margen_inf
        area_rect: pygame.Rect = pygame.Rect(
            int(c.ANCHO * 0.15) + 20,
            y,
            int(c.ANCHO * 0.70) - 40,
            area_alto,
        )

        secciones: list[dict[str, Any]] = self._secciones()
        img_tam: int = 70
        img_padding: int = 8
        alturas: list[int] = []
        for sec in secciones:
            texto_h: int = (
                u.F_MENU.alto(sec["titulo"])
                + 10
                + len(u.F_HUD.wrap(sec["descripcion"], area_rect.width - 28))
                * (u.F_HUD.alto("X") + 4)
            )
            img_h: int = img_tam if sec.get("imagen") or sec.get("imagenes") else 0
            alturas.append(max(110, texto_h + img_h + 20))
        posiciones: list[int] = []
        cy: int = 0
        for h in alturas:
            posiciones.append(cy)
            cy += h + 6
        total_alto: int = cy
        max_scroll: int = max(0, total_alto - area_alto)
        self.scroll_y = min(self.scroll_y, max_scroll)

        for indice, sec in enumerate(secciones):
            iy: int = posiciones[indice] - self.scroll_y + area_rect.y
            alto: int = alturas[indice]
            if iy + alto < area_rect.y or iy > area_rect.bottom:
                continue

            pygame.draw.rect(
                pantalla,
                c.UI_PANEL_FONDO,
                (area_rect.x, iy, area_rect.width, alto - 4),
                border_radius=4,
            )
            pygame.draw.rect(
                pantalla,
                c.UI_PANEL_BORDE,
                (area_rect.x, iy, area_rect.width, alto - 4),
                1,
                border_radius=4,
            )

            texto_x: int = area_rect.x + 14
            texto_y: int = iy + 10
            max_w: int = area_rect.width - 28
            u.F_MENU.blit(pantalla, sec["titulo"], texto_x, texto_y, c.NEON_AMARILLO)
            texto_y += u.F_MENU.alto(sec["titulo"]) + 10
            for ln in u.F_HUD.wrap(sec["descripcion"], max_w):
                u.F_HUD.blit(pantalla, ln, texto_x, texto_y, c.UI_TEXTO_SECUNDARIO)
                texto_y += u.F_HUD.alto(ln) + 4

            img_area_y: int = texto_y + 8
            img_area_h: int = iy + alto - 4 - img_area_y
            if img_area_h < img_tam:
                img_area_h = img_tam
            if sec.get("imagen"):
                img: pygame.Surface | None = _cargar_imagen(sec["imagen"], img_tam)
                if img:
                    pantalla.blit(
                        img,
                        (
                            area_rect.x + area_rect.width - img_tam - 12,
                            img_area_y + (img_area_h - img_tam) // 2,
                        ),
                    )
            elif sec.get("imagenes"):
                total_w: int = len(sec["imagenes"]) * (img_tam + img_padding) - img_padding
                sx: int = area_rect.right - total_w - 12
                sy: int = img_area_y + (img_area_h - img_tam) // 2
                for ruta in sec["imagenes"]:
                    img = _cargar_imagen(ruta, img_tam)
                    if img:
                        pantalla.blit(img, (sx, sy))
                    else:
                        pygame.draw.rect(
                            pantalla,
                            c.UI_ITEM_FONDO,
                            (sx, sy, img_tam, img_tam),
                        )
                    sx += img_tam + img_padding

        if max_scroll > 0:
            scroll_bar_alto: int = max(40, int(area_alto * (area_alto / max(1, total_alto))))
            scroll_bar_y: int = area_rect.y + int(
                (self.scroll_y / max(1, max_scroll)) * (area_alto - scroll_bar_alto)
            )
            scroll_bar_rect: pygame.Rect = pygame.Rect(
                area_rect.right - 8, scroll_bar_y, 6, scroll_bar_alto
            )
            pygame.draw.rect(pantalla, c.NEON_CIAN, scroll_bar_rect, border_radius=3)

        txt_pie: str = "RUEDA / ARRIBA / ABAJO : SCROLL   |   ESC : VOLVER"
        self.dibujar_pie(pantalla, txt_pie)
