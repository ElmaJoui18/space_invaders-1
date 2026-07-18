import pygame
import os
import constantes as c
import utilidades as u
from utilidades import get_asset_path


_IMAGE_CACHE = {}


def _cargar_imagen(ruta, tam):
    ruta = get_asset_path(ruta)
    if not os.path.exists(ruta):
        return None
    clave = (ruta, tam)
    if clave in _IMAGE_CACHE:
        return _IMAGE_CACHE[clave]
    try:
        img = pygame.image.load(ruta).convert_alpha()
        img = pygame.transform.smoothscale(img, (tam, tam))
        _IMAGE_CACHE[clave] = img
        return img
    except Exception:
        return None


class MenuGaleria:
    def __init__(self):
        self.opciones = [
            ("ENEMIGOS", "GALERIA_ENEMIGOS"),
            ("EVENTOS", "GALERIA_EVENTOS"),
            ("NAVE", "GALERIA_NAVE"),
            ("VOLVER", "BACK"),
        ]
        self.seleccion = 0

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            self.seleccion = (self.seleccion + 1) % len(self.opciones)
        elif evento.key == pygame.K_UP:
            self.seleccion = (self.seleccion - 1) % len(self.opciones)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.opciones[self.seleccion][1]
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_VERDE, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))
        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_der, 2)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 70
        for linea in u.F_TITULO.wrap("GALERIA", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_CIAN)
            y += u.F_TITULO.alto(linea) + 6
        y += 30

        alto_opcion = int(u.F_MENU.alto("X") * 2.2)
        for indice, (texto, _) in enumerate(self.opciones):
            yy = y + indice * alto_opcion
            if indice == self.seleccion:
                indicador = ">>"
                u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, yy, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.NEON_VERDE)
            else:
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO)

        u.F_HUD.blit_c(pantalla, "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR   |   ESC : VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 14, c.UI_TEXTO_ATENUADO)


class GaleriaEnemigos:
    def __init__(self):
        self.opciones = [
            ("KLA'ED", "FACCION:KLAED"),
            ("NAIRAN", "FACCION:NAIRAN"),
            ("NAUTOLAN", "FACCION:NAUTOLAN"),
            ("VOLVER", "BACK"),
        ]
        self.seleccion = 0

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            self.seleccion = (self.seleccion + 1) % len(self.opciones)
        elif evento.key == pygame.K_UP:
            self.seleccion = (self.seleccion - 1) % len(self.opciones)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.opciones[self.seleccion][1]
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_VERDE, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))
        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_der, 2)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 70
        for linea in u.F_TITULO.wrap("SELECCIONA FACCION", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_CIAN)
            y += u.F_TITULO.alto(linea) + 6
        y += 30

        alto_opcion = int(u.F_MENU.alto("X") * 2.2)
        for indice, (texto, _) in enumerate(self.opciones):
            yy = y + indice * alto_opcion
            if indice == self.seleccion:
                indicador = ">>"
                u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, yy, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.NEON_VERDE)
            else:
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO)

        u.F_HUD.blit_c(pantalla, "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR   |   ESC : VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 14, c.UI_TEXTO_ATENUADO)


class GaleriaFaccion:
    def __init__(self, faccion):
        self.faccion = faccion
        self.scroll_y = 0
        self.item_alto = 150
        self.imagen_tam = 90
        self._cargar_datos()

    def _cargar_datos(self):
        datos = {
            "KLAED": [
                ("Fighter", "Caza basico. Movimiento estandar y disparo unico. Primer enemigo encontrado en niveles 1-35.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Fighter - Base.png"),
                ("Frigate", "Buque de apoyo. Dispara proyectiles dirigidos. Aparece desde nivel 3.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Frigate - Base.png"),
                ("Scout", "Explorador rapido. Bajo HP pero alta velocidad. Detecta posiciones del jugador.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Scout - Base.png"),
                ("Bomber", "Bombardero. Lanza proyectiles explosivos con area de efecto. Letal en formaciones.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Bomber - Base.png"),
                ("Dreadnought", "Acorazado. HP masivo y disparos multiples. Jefe de nivel menor.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Dreadnought - Base.png"),
                ("Battlecruiser", "Crucero de batalla. Armas pesadas y resistencia alta. Aparece en niveles avanzados.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Battlecruiser - Base.png"),
                ("Torpedo Ship", "Lanza torpedos lentos pero de alto daño. Predecible pero peligroso.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Torpedo Ship - Base.png"),
                ("Support Ship", "Nave de apoyo. Repara o buffa a enemigos cercanos. Priorizar eliminacion.", "sprites/enemigos_nivel_1-35/Kla'ed/Base/PNGs/Kla'ed - Support ship - Base.png"),
            ],
            "NAIRAN": [
                ("Fighter", "Caza Nairan. Movimiento agil y disparo rapido. Base de la flota.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Fighter - Base.png"),
                ("Frigate", "Fragata Nairan. Proyectiles con seguimiento parcial. Amenaza media.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Frigate - Base.png"),
                ("Scout", "Explorador Nairan. Velocidad aumentada, HP reducido. Senala posicion al jugador.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Scout - Base.png"),
                ("Bomber", "Bombardero Nairan. Explosivos de radio amplio. Destructivo en grupo.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Bomber - Base.png"),
                ("Dreadnought", "Acorazado Nairan. Tanque de la flota. Dispara andanadas. HP muy alto.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Dreadnought - Base.png"),
                ("Battlecruiser", "Crucero Nairan. Armas de energia continua. Resistente y preciso.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Battlecruiser - Base.png"),
                ("Torpedo Ship", "Torpedero Nairan. Proyectiles lentos, daño critico. Esquivar es esencial.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Torpedo Ship - Base.png"),
                ("Support Ship", "Soporte Nairan. Genera escudos enemigos y repara unidades aliadas.", "sprites/enemigos_nivel_36-65/Nairan/Designs - Base/PNGs/Nairan - Support Ship - Base.png"),
            ],
            "NAUTOLAN": [
                ("Fighter", "Caza Nautolan. Movimiento erratico. Disparos con patrones impredecibles.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Fighter - Base.png"),
                ("Frigate", "Fragata Nautolan. Dispara rafagas concentradas. Daño por sostenido.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Frigate - Base.png"),
                ("Scout", "Explorador Nautolan. Aparece en grupos. Rodea al jugador constantemente.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Scout - Base.png"),
                ("Bomber", "Bombardero Nautolan. Minas de proximidad. Dejan zonas peligrosas.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Bomber - Base.png"),
                ("Dreadnought", "Acorazado Nautolan. HP extremo. Dispara oleadas de proyectiles.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Dreadnought - Base.png"),
                ("Battlecruiser", "Crucero Nautolan. Armas de plasma. Penetran escudos basicos.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Battlecruiser - Base.png"),
                ("Torpedo Ship", "Torpedero Nautolan. Misiles teledirigidos. Rastreo persistente.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Torpedo Ship.png"),
                ("Support Ship", "Soporte Nautolan. Invoca enemigos menores y aplica buffs de velocidad.", "sprites/enemigos_nivel_66-100/Nautolan/Designs - Base/PNGs/Nautolan Ship - Support - Base.png"),
            ],
        }
        self.items = datos.get(self.faccion, [])

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, self.scroll_y + self.item_alto * evento.y)
            return None
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            max_scroll = max(0, len(self.items) * self.item_alto - self._area_alto())
            self.scroll_y = min(max_scroll, self.scroll_y + self.item_alto)
        elif evento.key == pygame.K_UP:
            self.scroll_y = max(0, self.scroll_y - self.item_alto)
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def _area_alto(self):
        titulo_alto = u.F_TITULO.alto("X") * 4 + 90
        pie_alto = u.F_HUD.alto("X") + 24
        return c.ALTO - titulo_alto - pie_alto

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_VERDE, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))
        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_der, 2)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 60
        for linea in u.F_TITULO.wrap(f"FACCION : {self.faccion}", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 20

        margen_inf = u.F_HUD.alto("X") + 18
        area_alto = c.ALTO - y - margen_inf
        area_rect = pygame.Rect(
            int(c.ANCHO * 0.15) + 20,
            y,
            int(c.ANCHO * 0.70) - 40,
            area_alto,
        )

        max_scroll = max(0, len(self.items) * self.item_alto - area_alto)
        self.scroll_y = min(self.scroll_y, max_scroll)

        for indice, (nombre, descripcion, ruta) in enumerate(self.items):
            iy = indice * self.item_alto - self.scroll_y + area_rect.y
            if iy + self.item_alto < area_rect.y or iy > area_rect.bottom:
                continue

            pygame.draw.rect(pantalla, (20, 20, 30), (area_rect.x, iy, area_rect.width, self.item_alto - 4), border_radius=4)
            pygame.draw.rect(pantalla, c.UI_PANEL_BORDE, (area_rect.x, iy, area_rect.width, self.item_alto - 4), 1, border_radius=4)

            img = _cargar_imagen(ruta, self.imagen_tam)
            img_x = area_rect.x + 10
            img_y = iy + (self.item_alto - 4 - self.imagen_tam) // 2
            if img:
                pantalla.blit(img, (img_x, img_y))
            else:
                pygame.draw.rect(pantalla, (40, 40, 50), (img_x, img_y, self.imagen_tam, self.imagen_tam))
                u.F_HUD.blit_c(pantalla, "?", img_x + self.imagen_tam // 2, img_y + self.imagen_tam // 2, c.UI_TEXTO_SECUNDARIO)

            texto_x = img_x + self.imagen_tam + 14
            texto_y = iy + 8
            u.F_MENU.blit(pantalla, nombre, texto_x, texto_y, c.NEON_VERDE)
            texto_y += u.F_MENU.alto(nombre) + 4
            max_w = area_rect.right - texto_x - 10
            for ln in u.F_HUD.wrap(descripcion, max_w):
                u.F_HUD.blit(pantalla, ln, texto_x, texto_y, c.UI_TEXTO_SECUNDARIO)
                texto_y += u.F_HUD.alto(ln) + 2

        if max_scroll > 0:
            scroll_bar_alto = max(40, int(area_alto * (area_alto / (len(self.items) * self.item_alto))))
            scroll_bar_y = area_rect.y + int((self.scroll_y / max_scroll) * (area_alto - scroll_bar_alto))
            scroll_bar_rect = pygame.Rect(area_rect.right - 8, scroll_bar_y, 6, scroll_bar_alto)
            pygame.draw.rect(pantalla, c.NEON_CIAN, scroll_bar_rect, border_radius=3)

        u.F_HUD.blit_c(pantalla, "RUEDA / ARRIBA / ABAJO : SCROLL   |   ESC : VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 14, c.UI_TEXTO_ATENUADO)


class GaleriaEventos:
    def __init__(self):
        self.scroll_y = 0
        self.item_alto = 180

    def _eventos(self):
        return [
            ("Refuerzo", "Activado cuando el 50% de enemigos han muerto. Aparecen 5-8 enemigos en formacion de linea con 1.3x HP. Aumenta la presion en oleadas avanzadas."),
            ("Alarma", "Se activa en la primera muerte del nivel. Incrementa la velocidad de movimiento de todos los enemigos activos en un 40%. Reduce el tiempo de reaccion del jugador."),
            ("Clima", "Trigger por temporizador (30s). Cambia el entorno por 20-40 segundos. Puede activar niebla (reduce visibilidad), meteoritos (caen del cielo) o asteroides (rocas grandes que se fragmentan)."),
            ("Ultimo Empeno", "Disparado cuando quedan menos del 20% de enemigos. Invoca 4-5 kamikazes por lateral. Requiere posicionamiento defensivo y gestion de espacio."),
        ]

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, self.scroll_y + self.item_alto * evento.y)
            return None
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            max_scroll = max(0, len(self._eventos()) * self.item_alto - self._area_alto())
            self.scroll_y = min(max_scroll, self.scroll_y + self.item_alto)
        elif evento.key == pygame.K_UP:
            self.scroll_y = max(0, self.scroll_y - self.item_alto)
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def _area_alto(self):
        titulo_alto = u.F_TITULO.alto("X") * 4 + 90
        pie_alto = u.F_HUD.alto("X") + 24
        return c.ALTO - titulo_alto - pie_alto

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_VERDE, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))
        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_der, 2)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 60
        for linea in u.F_TITULO.wrap("EVENTOS", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 20

        margen_inf = u.F_HUD.alto("X") + 18
        area_alto = c.ALTO - y - margen_inf
        area_rect = pygame.Rect(
            int(c.ANCHO * 0.15) + 20,
            y,
            int(c.ANCHO * 0.70) - 40,
            area_alto,
        )

        eventos = self._eventos()
        max_scroll = max(0, len(eventos) * self.item_alto - area_alto)
        self.scroll_y = min(self.scroll_y, max_scroll)

        for indice, (nombre, descripcion) in enumerate(eventos):
            iy = indice * self.item_alto - self.scroll_y + area_rect.y
            if iy + self.item_alto < area_rect.y or iy > area_rect.bottom:
                continue

            pygame.draw.rect(pantalla, (20, 20, 30), (area_rect.x, iy, area_rect.width, self.item_alto - 4), border_radius=4)
            pygame.draw.rect(pantalla, c.UI_PANEL_BORDE, (area_rect.x, iy, area_rect.width, self.item_alto - 4), 1, border_radius=4)

            u.F_MENU.blit(pantalla, nombre, area_rect.x + 12, iy + 10, c.NEON_AMARILLO)
            dy = iy + 10 + u.F_MENU.alto(nombre) + 8
            max_w = area_rect.width - 24
            for ln in u.F_HUD.wrap(descripcion, max_w):
                u.F_HUD.blit(pantalla, ln, area_rect.x + 12, dy, c.UI_TEXTO_SECUNDARIO)
                dy += u.F_HUD.alto(ln) + 4

        if max_scroll > 0:
            scroll_bar_alto = max(40, int(area_alto * (area_alto / (len(eventos) * self.item_alto))))
            scroll_bar_y = area_rect.y + int((self.scroll_y / max_scroll) * (area_alto - scroll_bar_alto))
            scroll_bar_rect = pygame.Rect(area_rect.right - 8, scroll_bar_y, 6, scroll_bar_alto)
            pygame.draw.rect(pantalla, c.NEON_CIAN, scroll_bar_rect, border_radius=3)

        u.F_HUD.blit_c(pantalla, "RUEDA / ARRIBA / ABAJO : SCROLL   |   ESC : VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 14, c.UI_TEXTO_ATENUADO)


class GaleriaNave:
    def __init__(self):
        self.scroll_y = 0
        self.item_alto = 260
        self._text_heights = {}

    def _secciones(self):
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

    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, self.scroll_y + self.item_alto * evento.y)
            return None
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            max_scroll = max(0, len(self._secciones()) * self.item_alto - self._area_alto())
            self.scroll_y = min(max_scroll, self.scroll_y + self.item_alto)
        elif evento.key == pygame.K_UP:
            self.scroll_y = max(0, self.scroll_y - self.item_alto)
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return "BACK"
        return None

    def _area_alto(self):
        titulo_alto = u.F_TITULO.alto("X") * 4 + 90
        pie_alto = u.F_HUD.alto("X") + 24
        return c.ALTO - titulo_alto - pie_alto

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_VERDE, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))
        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_VERDE, borde_der, 2)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 60
        for linea in u.F_TITULO.wrap("NAVE PRINCIPAL", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 20

        margen_inf = u.F_HUD.alto("X") + 18
        area_alto = c.ALTO - y - margen_inf
        area_rect = pygame.Rect(
            int(c.ANCHO * 0.15) + 20,
            y,
            int(c.ANCHO * 0.70) - 40,
            area_alto,
        )

        secciones = self._secciones()
        max_scroll = max(0, len(secciones) * self.item_alto - area_alto)
        self.scroll_y = min(self.scroll_y, max_scroll)

        img_tam = 70
        img_padding = 8
        for indice, sec in enumerate(secciones):
            iy = indice * self.item_alto - self.scroll_y + area_rect.y
            if iy + self.item_alto < area_rect.y or iy > area_rect.bottom:
                continue

            pygame.draw.rect(pantalla, (20, 20, 30), (area_rect.x, iy, area_rect.width, self.item_alto - 4), border_radius=4)
            pygame.draw.rect(pantalla, c.UI_PANEL_BORDE, (area_rect.x, iy, area_rect.width, self.item_alto - 4), 1, border_radius=4)

            texto_x = area_rect.x + 14
            texto_y = iy + 10
            max_w = area_rect.width - 28
            u.F_MENU.blit(pantalla, sec["titulo"], texto_x, texto_y, c.NEON_AMARILLO)
            texto_y += u.F_MENU.alto(sec["titulo"]) + 10
            for ln in u.F_HUD.wrap(sec["descripcion"], max_w):
                u.F_HUD.blit(pantalla, ln, texto_x, texto_y, c.UI_TEXTO_SECUNDARIO)
                texto_y += u.F_HUD.alto(ln) + 4

            img_area_y = texto_y + 8
            img_area_h = iy + self.item_alto - 4 - img_area_y
            if img_area_h < img_tam:
                img_area_h = img_tam
            if sec.get("imagen"):
                img = _cargar_imagen(sec["imagen"], img_tam)
                if img:
                    pantalla.blit(img, (area_rect.x + area_rect.width - img_tam - 12, img_area_y + (img_area_h - img_tam) // 2))
            elif sec.get("imagenes"):
                total_w = len(sec["imagenes"]) * (img_tam + img_padding) - img_padding
                sx = area_rect.right - total_w - 12
                sy = img_area_y + (img_area_h - img_tam) // 2
                for ruta in sec["imagenes"]:
                    img = _cargar_imagen(ruta, img_tam)
                    if img:
                        pantalla.blit(img, (sx, sy))
                    else:
                        pygame.draw.rect(pantalla, (40, 40, 50), (sx, sy, img_tam, img_tam))
                    sx += img_tam + img_padding

        if max_scroll > 0:
            scroll_bar_alto = max(40, int(area_alto * (area_alto / (len(secciones) * self.item_alto))))
            scroll_bar_y = area_rect.y + int((self.scroll_y / max_scroll) * (area_alto - scroll_bar_alto))
            scroll_bar_rect = pygame.Rect(area_rect.right - 8, scroll_bar_y, 6, scroll_bar_alto)
            pygame.draw.rect(pantalla, c.NEON_CIAN, scroll_bar_rect, border_radius=3)

        u.F_HUD.blit_c(pantalla, "RUEDA / ARRIBA / ABAJO : SCROLL   |   ESC : VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 14, c.UI_TEXTO_ATENUADO)
