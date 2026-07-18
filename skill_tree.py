import pygame
import math
import time
import guardado
import constantes as c
import utilidades as u


class SkillTree:
    def __init__(self, mejoras, habilidades, screen):
        self.mejoras = mejoras
        self.habilidades = habilidades
        self.screen = screen

        self.zoom = 0.8
        self.offset_x = 0
        self.offset_y = 0

        self.dragging = False
        self.last_mouse_pos = (0, 0)
        self.confirmar_reset = False

        self.nodo_seleccionado = "daño_I"

        self.font_titulo = u.F_TITULO
        self.font_normal = u.F_MENU
        self.font_pequena = u.F_HUD

        self.NODOS = {
            "daño_I": {"x": 200, "y": 150, "tipo": "daño", "nivel": 1, "req": None,
                       "nombre": "Daño I", "desc": "Nivel 1: daño 1.5."},
            "daño_II": {"x": 400, "y": 150, "tipo": "daño", "nivel": 2, "req": "daño_I",
                        "nombre": "Daño II", "desc": "Nivel 2: daño 2."},
            "daño_III": {"x": 600, "y": 150, "tipo": "daño", "nivel": 3, "req": "daño_II",
                         "nombre": "Daño III", "desc": "Nivel 3: daño 2.5."},

            "fuego_concentrado_I": {"x": 800, "y": 150, "tipo": "fuego_concentrado", "nivel": 1, "req": "daño_III",
                                    "nombre": "Fuego Concentrado",
                                    "desc": "Mantén arriba para acumular balas; al soltar, ráfaga directa. "
                                            "Más de 5 s explota (-1 vida). Enfriamiento: 5 s."},

            "velocidad_I": {"x": 200, "y": 320, "tipo": "velocidad", "nivel": 1, "req": None,
                            "nombre": "Velocidad I", "desc": "Nivel 1: +4% velocidad de la nave."},
            "velocidad_II": {"x": 400, "y": 320, "tipo": "velocidad", "nivel": 2, "req": "velocidad_I",
                             "nombre": "Velocidad II", "desc": "Nivel 2: +10% velocidad de la nave."},
            "velocidad_III": {"x": 600, "y": 320, "tipo": "velocidad", "nivel": 3, "req": "velocidad_II",
                              "nombre": "Velocidad III", "desc": "Nivel 3: +18% velocidad de la nave."},

            "dash_I": {"x": 800, "y": 320, "tipo": "dash", "nivel": 1, "req": "velocidad_III",
                       "nombre": "Dash",
                       "desc": "Cada 3 s, pulsa dos veces la tecla de dirección para hacer un dash."},

            "esquivar_I": {"x": 1000, "y": 320, "tipo": "esquivar", "nivel": 1, "req": "dash_I",
                           "nombre": "Maniobras I", "desc": "Nivel 1: 5% de esquivar una bala enemiga."},
            "esquivar_II": {"x": 1200, "y": 320, "tipo": "esquivar", "nivel": 2, "req": "esquivar_I",
                            "nombre": "Maniobras II", "desc": "Nivel 2: 10% de esquivar una bala enemiga."},
            "esquivar_III": {"x": 1400, "y": 320, "tipo": "esquivar", "nivel": 3, "req": "esquivar_II",
                             "nombre": "Maniobras III", "desc": "Nivel 3: 15% de esquivar una bala enemiga."},
            "esquivar_IV": {"x": 1600, "y": 320, "tipo": "esquivar", "nivel": 4, "req": "esquivar_III",
                            "nombre": "Maniobras IV", "desc": "Nivel 4: 20% de esquivar una bala enemiga."},
            "esquivar_V": {"x": 1800, "y": 320, "tipo": "esquivar", "nivel": 5, "req": "esquivar_IV",
                           "nombre": "Maniobras V", "desc": "Nivel 5: 25% de esquivar una bala enemiga."},

            "vidas_iniciales_I": {"x": 200, "y": 500, "tipo": "vidas_iniciales", "nivel": 1, "req": None,
                                  "nombre": "Vidas Inicio I", "desc": "Nivel 1: inicia con 3 vidas."},
            "vidas_iniciales_II": {"x": 400, "y": 500, "tipo": "vidas_iniciales", "nivel": 2, "req": "vidas_iniciales_I",
                                   "nombre": "Vidas Inicio II", "desc": "Nivel 2: inicia con 4 vidas."},
            "vidas_iniciales_III": {"x": 600, "y": 500, "tipo": "vidas_iniciales", "nivel": 3, "req": "vidas_iniciales_II",
                                    "nombre": "Vidas Inicio III", "desc": "Nivel 3: inicia con 5 vidas."},

            "vidas_max_I": {"x": 800, "y": 500, "tipo": "vidas_max", "nivel": 1, "req": "vidas_iniciales_III",
                            "nombre": "Vidas Máx I", "desc": "Nivel 1: máximo de 5 vidas."},
            "vidas_max_II": {"x": 1000, "y": 500, "tipo": "vidas_max", "nivel": 2, "req": "vidas_max_I",
                             "nombre": "Vidas Máx II", "desc": "Nivel 2: máximo de 6 vidas."},
            "vidas_max_III": {"x": 1200, "y": 500, "tipo": "vidas_max", "nivel": 3, "req": "vidas_max_II",
                              "nombre": "Vidas Máx III", "desc": "Nivel 3: máximo de 7 vidas."},
            "vidas_max_IV": {"x": 1400, "y": 500, "tipo": "vidas_max", "nivel": 4, "req": "vidas_max_III",
                             "nombre": "Vidas Máx IV", "desc": "Nivel 4: máximo de 8 vidas."},
            "vidas_max_V": {"x": 1600, "y": 500, "tipo": "vidas_max", "nivel": 5, "req": "vidas_max_IV",
                            "nombre": "Vidas Máx V", "desc": "Nivel 5: máximo de 9 vidas."},
            "vidas_max_VI": {"x": 1800, "y": 500, "tipo": "vidas_max", "nivel": 6, "req": "vidas_max_V",
                             "nombre": "Vidas Máx VI", "desc": "Nivel 6: máximo de 10 vidas."},

            "canones_extra_I": {"x": 200, "y": 680, "tipo": "canones_extra", "nivel": 1, "req": None,
                                "nombre": "Cañones I",
                                "desc": "1 cañón lateral. Dispara un mini-misil cada 7 s."},
            "canones_extra_II": {"x": 400, "y": 680, "tipo": "canones_extra", "nivel": 2, "req": "canones_extra_I",
                                 "nombre": "Cañones II",
                                 "desc": "Añade el segundo cañón (izq. y der.). Mini-misiles escalonados cada 7 s."},

            "fuego_amigo_I": {"x": 600, "y": 680, "tipo": "fuego_amigo", "nivel": 1, "req": "canones_extra_II",
                              "nombre": "Fuego Amigo",
                              "desc": "Acelera los cañones: disparan cada ~4 s en lugar de 7 s."},

            "batallon_I": {"x": 800, "y": 680, "tipo": "batallon", "nivel": 1, "req": "fuego_amigo_I",
                           "nombre": "Batallón de Fusilamiento",
                           "desc": "3 naves aliadas aparecen abajo y disparan 3 s en línea recta. "
                                   "Enfriamiento: 15 s. Costo por activación: 2000 pts."},

            "barrido_cosmico_I": {"x": 200, "y": 850, "tipo": "barrido_cosmico", "nivel": 1, "req": "daño_III",
                                  "nombre": "Barrido Cósmico",
                                  "desc": "Onda expansiva que destruye todos los proyectiles enemigos y daña a todos los enemigos en pantalla. "
                                          "Costo: 60000 pts. Carga: 100% barra. CD: 30s."},

            "escudo_absoluto_I": {"x": 600, "y": 850, "tipo": "escudo_absoluto", "nivel": 1, "req": "vidas_max_VI",
                                  "nombre": "Escudo Absoluto",
                                  "desc": "Escudo temporal invulnerable durante 5 segundos. "
                                          "Costo: 55000 pts. Carga: 100% barra. CD: 30s."},

            "tormenta_misiles_I": {"x": 1000, "y": 850, "tipo": "tormenta_misiles", "nivel": 1, "req": "esquivar_V",
                                   "nombre": "Tormenta de Misiles",
                                   "desc": "Lluvia de misiles homing que persiguen a todos los enemigos durante 3 segundos. "
                                           "Costo: 65000 pts. Carga: 100% barra. CD: 30s."},

            "arma_auto_cannon_I": {"x": 200, "y": 1020, "tipo": "arma_auto_cannon", "nivel": 1, "req": "fuego_amigo_I",
                                   "nombre": "Cañón Automático",
                                   "desc": "Desbloquea el Cañón Automático [3]. Proyectiles rápidos con sprite dedicado. "
                                           "Costo: 80000 pts."},
            "arma_rockets_I": {"x": 400, "y": 1020, "tipo": "arma_rockets", "nivel": 1, "req": "arma_auto_cannon_I",
                               "nombre": "Lanzacohetes",
                               "desc": "Desbloquea el Lanzacohetes [4]. Proyectiles con splash pequeño. "
                                       "Costo: 80000 pts."},
            "arma_zapper_I": {"x": 600, "y": 1020, "tipo": "arma_zapper", "nivel": 1, "req": "arma_rockets_I",
                              "nombre": "Zapper",
                              "desc": "Desbloquea el Zapper [5]. Proyectiles homing automáticos. "
                                      "Costo: 80000 pts."},
            "arma_big_space_gun_I": {"x": 800, "y": 1020, "tipo": "arma_big_space_gun", "nivel": 1, "req": "arma_zapper_I",
                                     "nombre": "Big Space Gun",
                                     "desc": "Desbloquea el Big Space Gun [6]. Proyectiles masivos con splash grande (consume misiles). "
                                             "Costo: 80000 pts."},
        }

        self._centrar_camara()

    def _centrar_camara(self):
        ancho, alto = self.screen.get_size()
        ancho_izq = int(ancho * 0.4)
        centro_x = ancho_izq + (ancho - ancho_izq) // 2
        centro_y = alto // 2

        nodo = self.NODOS[self.nodo_seleccionado]
        self.offset_x = centro_x - int(nodo["x"] * self.zoom)
        self.offset_y = centro_y - int(nodo["y"] * self.zoom)

    def _is_comprado(self, nodo_id):
        nodo = self.NODOS[nodo_id]
        tipo = nodo["tipo"]
        nivel = nodo["nivel"]

        if hasattr(self.mejoras, tipo):
            val = getattr(self.mejoras, tipo)
            if isinstance(val, int):
                return val >= nivel

        if hasattr(self.habilidades, tipo):
            val = getattr(self.habilidades, tipo)
            if isinstance(val, bool):
                return val

        return False

    def is_nodo_disponible(self, nodo_id):
        req = self.NODOS[nodo_id]["req"]
        if req is None:
            return True
        return self._is_comprado(req)

    def _get_costo(self, nodo_id):
        nodo = self.NODOS[nodo_id]
        tipo = nodo["tipo"]
        nivel = nodo["nivel"]

        if hasattr(self.mejoras, "COSTOS_HABILIDADES") and tipo in self.mejoras.COSTOS_HABILIDADES:
            return self.mejoras.COSTOS_HABILIDADES[tipo]

        if hasattr(self.mejoras, "COSTOS") and tipo in self.mejoras.COSTOS:
            idx = nivel - 1
            if idx < len(self.mejoras.COSTOS[tipo]):
                return self.mejoras.COSTOS[tipo][idx]

        return None

    def _wrap_text(self, texto, font, max_ancho):
        palabras = texto.split()
        lineas = []
        actual = ""
        for palabra in palabras:
            prueba = (actual + " " + palabra).strip()
            if font.size(prueba)[0] <= max_ancho or not actual:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        if actual:
            lineas.append(actual)
        return lineas

    def _comprar_nodo(self, nodo_id):
        if not self.is_nodo_disponible(nodo_id) or self._is_comprado(nodo_id):
            return False

        costo = self._get_costo(nodo_id)
        if costo is None or self.mejoras.puntos < costo:
            return False

        tipo = self.NODOS[nodo_id]["tipo"]
        exito = False

        if tipo in self.mejoras.COSTOS_HABILIDADES:
            self.mejoras.puntos -= costo
            setattr(self.habilidades, tipo, True)
            exito = True
        elif hasattr(self.mejoras, "comprar") and tipo in self.mejoras.COSTOS:
            exito = self.mejoras.comprar(tipo)

        if exito:
            guardado.guardar(self.mejoras, self.habilidades)
        return exito

    def handle_input(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.dragging = True
                self.last_mouse_pos = event.pos

                for nid, nodo in self.NODOS.items():
                    nx = int(nodo["x"] * self.zoom) + self.offset_x
                    ny = int(nodo["y"] * self.zoom) + self.offset_y
                    if math.hypot(event.pos[0] - nx, event.pos[1] - ny) <= int(25 * self.zoom):
                        self.nodo_seleccionado = nid
                        break
            elif event.button == 4:
                self.zoom = min(2.0, self.zoom + 0.05)
                self._centrar_camara()
            elif event.button == 5:
                self.zoom = max(0.4, self.zoom - 0.05)
                self._centrar_camara()

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False

        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                dx = event.pos[0] - self.last_mouse_pos[0]
                dy = event.pos[1] - self.last_mouse_pos[1]
                self.offset_x += dx
                self.offset_y += dy
                self.last_mouse_pos = event.pos

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.confirmar_reset:
                    self.confirmar_reset = False
                else:
                    guardado.guardar(self.mejoras, self.habilidades)
                    return True

            elif self.confirmar_reset:
                if event.key in (pygame.K_RETURN, pygame.K_y):
                    guardado.restablecer(self.mejoras, self.habilidades)
                    self.confirmar_reset = False
                elif event.key == pygame.K_n:
                    self.confirmar_reset = False

            elif event.key == pygame.K_r:
                self.confirmar_reset = True

            elif event.key == pygame.K_n:
                self.zoom = max(0.4, self.zoom - 0.1)
                self._centrar_camara()

            elif event.key == pygame.K_m:
                self.zoom = min(2.0, self.zoom + 0.1)
                self._centrar_camara()

            elif event.key == pygame.K_RETURN:
                self._comprar_nodo(self.nodo_seleccionado)

            elif event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                nodo_actual = self.NODOS[self.nodo_seleccionado]
                mejor_distancia = float('inf')
                candidato = self.nodo_seleccionado

                for nid, nodo in self.NODOS.items():
                    if nid == self.nodo_seleccionado:
                        continue

                    dx = nodo["x"] - nodo_actual["x"]
                    dy = nodo["y"] - nodo_actual["y"]
                    valido = False

                    if event.key == pygame.K_UP and dy < -10 and abs(dy) > abs(dx) * 0.4:
                        valido = True
                    elif event.key == pygame.K_DOWN and dy > 10 and abs(dy) > abs(dx) * 0.4:
                        valido = True
                    elif event.key == pygame.K_LEFT and dx < -10 and abs(dx) > abs(dy) * 0.4:
                        valido = True
                    elif event.key == pygame.K_RIGHT and dx > 10 and abs(dx) > abs(dy) * 0.4:
                        valido = True

                    if valido:
                        dist = math.hypot(dx, dy)
                        if dist < mejor_distancia:
                            mejor_distancia = dist
                            candidato = nid

                self.nodo_seleccionado = candidato
                self._centrar_camara()

        return False

    def dibujar(self):
        ancho, alto = self.screen.get_size()
        ancho_izq = int(ancho * 0.4)
        margen = 25
        max_texto = ancho_izq - margen * 2

        u.draw_panel(self.screen, pygame.Rect(ancho_izq, 0, ancho - ancho_izq, alto), alpha=200, border_color=c.UI_PANEL_BORDE)

        for nid, nodo in self.NODOS.items():
            req = nodo["req"]
            if req and req in self.NODOS:
                n_req = self.NODOS[req]
                x1 = int(n_req["x"] * self.zoom) + self.offset_x
                y1 = int(n_req["y"] * self.zoom) + self.offset_y
                x2 = int(nodo["x"] * self.zoom) + self.offset_x
                y2 = int(nodo["y"] * self.zoom) + self.offset_y
                color_linea = (20, 180, 100) if self._is_comprado(req) else (80, 90, 110)
                pygame.draw.line(self.screen, color_linea, (x1, y1), (x2, y2), max(2, int(3 * self.zoom)))

        t = time.time()
        pulso = int((math.sin(t * 7) + 1) * 90) + 75
        radio_base = int(22 * self.zoom)

        colores = {
            "comprado": (20, 180, 100),
            "disponible": (220, 220, 240),
            "bloqueado": (45, 45, 55),
        }
        bordes = {
            "comprado": (10, 120, 60),
            "disponible": (80, 90, 110),
            "bloqueado": (30, 30, 35),
        }

        for nid, nodo in self.NODOS.items():
            nx = int(nodo["x"] * self.zoom) + self.offset_x
            ny = int(nodo["y"] * self.zoom) + self.offset_y

            comprado = self._is_comprado(nid)
            disponible = self.is_nodo_disponible(nid)

            if comprado:
                estado = "comprado"
            elif disponible:
                estado = "disponible"
            else:
                estado = "bloqueado"

            color_nodo = colores[estado]
            color_borde = bordes[estado]

            pygame.draw.circle(self.screen, color_nodo, (nx, ny), radio_base)
            pygame.draw.circle(self.screen, color_borde, (nx, ny), radio_base, max(1, int(2 * self.zoom)))

            if nid == self.nodo_seleccionado:
                pygame.draw.circle(self.screen, (255, pulso, 0), (nx, ny), radio_base + int(6 * self.zoom), int(3 * self.zoom))

        u.draw_panel(self.screen, pygame.Rect(0, 0, ancho_izq, alto), alpha=200, border_color=c.UI_PANEL_BORDE)

        nodo_sel = self.NODOS[self.nodo_seleccionado]
        costo_sel = self._get_costo(self.nodo_seleccionado)

        if self._is_comprado(self.nodo_seleccionado):
            estado = "DESBLOQUEADO"
            color_estado = (0, 255, 100)
        elif not self.is_nodo_disponible(self.nodo_seleccionado):
            estado = "BLOQUEADO"
            color_estado = (255, 70, 70)
        else:
            estado = "DISPONIBLE"
            color_estado = (255, 255, 255)

        encabezados = [
            ("SISTEMA DE MEJORAS", c.NEON_CIAN, self.font_titulo),
            (f"Puntos: {self.mejoras.puntos}", c.NEON_BLANCO, self.font_normal),
            (f"Componente: {nodo_sel['nombre']}", c.NEON_AMARILLO, self.font_normal),
            (f"Costo: {costo_sel if costo_sel is not None else '—'} pts", c.NEON_BLANCO, self.font_normal),
            (f"Estado: {estado}", color_estado, self.font_normal),
            ("Especificacion:", c.UI_TEXTO_SECUNDARIO, self.font_pequena),
        ]

        pos_y = 35
        for txt, color, font in encabezados:
            for linea in self._wrap_text(txt, font, max_texto):
                superficie = font._surf(linea, color)
                self.screen.blit(superficie, (margen, pos_y))
                pos_y += font.alto(linea) + 4

        pos_y += 4
        for linea in self._wrap_text(nodo_sel["desc"], self.font_pequena, max_texto):
            superficie = self.font_pequena._surf(linea, c.UI_TEXTO_SECUNDARIO)
            self.screen.blit(superficie, (margen, pos_y))
            pos_y += self.font_pequena.alto(linea) + 2

        if self.confirmar_reset:
            overlay = pygame.Surface((ancho_izq, alto), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            aviso = [
                ("¿RESTABLECER TODO?", c.NEON_ROJO, self.font_normal),
                ("Se borran mejoras, habilidades y puntos.", (255, 200, 200), self.font_pequena),
                ("[Enter / Y] Confirmar    [N / Esc] Cancelar", c.NEON_BLANCO, self.font_pequena),
            ]
            ay = alto // 2 - 50
            for txt, color, font in aviso:
                sup = font._surf(txt, color)
                self.screen.blit(sup, (margen, ay))
                ay += font.alto(txt) + 10

        pygame.draw.rect(self.screen, c.UI_PANEL, (ancho_izq, alto - 46, ancho - ancho_izq, 46))
        lineas_controles = [
            "[Enter] Adquirir   [R] Restablecer   [Esc] Volver",
            "[Flechas / Raton] Navegar   [Rueda / N,M] Zoom",
        ]
        cx_der = ancho_izq + (ancho - ancho_izq) // 2
        ly = alto - 38
        for lc in lineas_controles:
            sup_c = self.font_pequena._surf(lc, c.UI_TEXTO_ATENUADO)
            self.screen.blit(sup_c, (cx_der - sup_c.get_width() // 2, ly))
            ly += self.font_pequena.alto(lc) + 2
