import pygame
import constantes as c
import utilidades as u


class MenuPrincipal:
    def __init__(self):
        self.opciones = [
            ("JUGAR", "JUGAR"),
            ("MODOS ESPECIALES", "MODOS_ESPECIALES"),
            ("TUTORIAL", "TUTORIAL"),
            ("ARBOL DE HABILIDADES", "MENU_HABILIDADES"),
            ("AJUSTES", "AJUSTES"),
            ("DESARROLLADOR", "MENU_DEV"),
            ("SALIR", "SALIR"),
        ]
        self.seleccion = 0
        self.titulo = "SPACE INVADERS"
        self.subtitulo = "NEO VERSION"

    def mover_abajo(self):
        self.seleccion = (self.seleccion + 1) % len(self.opciones)

    def mover_arriba(self):
        self.seleccion = (self.seleccion - 1) % len(self.opciones)

    def confirmar(self):
        return self.opciones[self.seleccion][1]

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            self.mover_abajo()
        elif evento.key == pygame.K_UP:
            self.mover_arriba()
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.confirmar()
        return None

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        self._dibujar_lados(pantalla)
        self._dibujar_centro(pantalla)

    def _dibujar_lados(self, pantalla):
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

    def _dibujar_centro(self, pantalla):
        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        # Titulo (con wrap si es muy ancho) y subtitulo, ambos centrados arriba.
        margen_sup = 70
        y = margen_sup
        for linea in u.F_TITULO.wrap(self.titulo, int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_CIAN)
            y += u.F_TITULO.alto(linea) + 6
        y += 14
        u.F_MENU.blit_c(pantalla, self.subtitulo, c.ANCHO // 2, y, c.NEON_ROSA)
        y_tope_opciones = y + u.F_MENU.alto(self.subtitulo) + 30

        # Pie de ayuda (fijo abajo, con margen inferior dinamico).
        pie1 = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR"
        pie2 = "TIP : VISITA EL TUTORIAL PARA APRENDER CONTROLES Y HABILIDADES"
        alto_pie2 = u.F_HUD.alto(pie2)
        y_pie2 = c.ALTO - alto_pie2 - 12
        y_pie1 = y_pie2 - u.F_HUD.alto(pie1) - 6

        # Opciones centradas verticalmente en el espacio libre.
        alto_opcion = int(u.F_MENU.alto("X") * 2.0)
        total = len(self.opciones) * alto_opcion
        y_inicio = max(y_tope_opciones, (y_tope_opciones + y_pie1 - total) // 2)
        for indice, (texto, _) in enumerate(self.opciones):
            y_op = y_inicio + indice * alto_opcion
            if indice == self.seleccion:
                indicador = ">>"
                u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, y_op, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, y_op, c.NEON_VERDE)
            else:
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, y_op, c.UI_TEXTO_SECUNDARIO)

        u.F_HUD.blit_c(pantalla, pie1, c.ANCHO // 2, y_pie1, c.UI_TEXTO_ATENUADO)
        u.F_HUD.blit_c(pantalla, pie2, c.ANCHO // 2, y_pie2, c.UI_TEXTO_ATENUADO)


class SettingsMenu:
    def __init__(self, settings):
        self.items = [
            ["MUSICA VOLUMEN", "music_volume", settings.get("music_volume", 0.4)],
            ["SFX VOLUMEN", "sfx_volume", settings.get("sfx_volume", 0.7)],
            ["DESACTIVAR PARPADEOS", "disable_flashes", settings.get("disable_flashes", False)],
            ["INTENSIDAD EFECTOS", "efectos_intensidad", settings.get("efectos_intensidad", 1.0)],
            ["CALIDAD RENDER", "render_scale", settings.get("render_scale", 0.7)],
            ["TAMAÑO FUENTE", "font_scale", settings.get("font_scale", 3)],
            ["VOLVER", "back", None],
        ]
        self.sel = 0
        self._efectos_niveles = [0.0, 0.6, 1.0]
        self._efectos_labels = {0.0: "OFF", 0.6: "BAJO", 1.0: "ALTO"}
        self._render_niveles = [1.0, 0.7, 0.55]
        self._render_labels = {1.0: "ALTA", 0.7: "MEDIA", 0.55: "BAJA"}

    def manejar_evento(self, ev):
        if ev.type != pygame.KEYDOWN:
            return None
        if ev.key == pygame.K_DOWN:
            self.sel = (self.sel + 1) % len(self.items)
        elif ev.key == pygame.K_UP:
            self.sel = (self.sel - 1) % len(self.items)
        elif ev.key == pygame.K_LEFT:
            key = self.items[self.sel][1]
            if key == "music_volume":
                self.items[self.sel][2] = max(0.0, round(self.items[self.sel][2] - 0.05, 2))
            elif key == "sfx_volume":
                self.items[self.sel][2] = max(0.0, round(self.items[self.sel][2] - 0.05, 2))
            elif key == "font_scale":
                self.items[self.sel][2] = max(1, self.items[self.sel][2] - 1)
            elif key == "disable_flashes":
                self.items[self.sel][2] = bool(self.items[self.sel][2])
            elif key == "efectos_intensidad":
                self.items[self.sel][2] = self._ciclar_efectos(self.items[self.sel][2], -1)
            elif key == "render_scale":
                self.items[self.sel][2] = self._ciclar_render(self.items[self.sel][2], -1)
        elif ev.key == pygame.K_RIGHT:
            key = self.items[self.sel][1]
            if key == "music_volume":
                self.items[self.sel][2] = min(1.0, round(self.items[self.sel][2] + 0.05, 2))
            elif key == "sfx_volume":
                self.items[self.sel][2] = min(1.0, round(self.items[self.sel][2] + 0.05, 2))
            elif key == "font_scale":
                self.items[self.sel][2] = min(6, self.items[self.sel][2] + 1)
            elif key == "disable_flashes":
                self.items[self.sel][2] = not bool(self.items[self.sel][2])
            elif key == "efectos_intensidad":
                self.items[self.sel][2] = self._ciclar_efectos(self.items[self.sel][2], 1)
            elif key == "render_scale":
                self.items[self.sel][2] = self._ciclar_render(self.items[self.sel][2], 1)
        elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.items[self.sel][1] == "back":
                return "BACK"
        return None

    def get_settings(self):
        return {it[1]: it[2] for it in self.items if it[1] not in ("back",)}

    def _ciclar_efectos(self, valor, direccion):
        niveles = self._efectos_niveles
        idx = min(range(len(niveles)), key=lambda i: abs(niveles[i] - valor))
        idx = max(0, min(len(niveles) - 1, idx + direccion))
        return niveles[idx]

    def _ciclar_render(self, valor, direccion):
        niveles = self._render_niveles
        idx = min(range(len(niveles)), key=lambda i: abs(niveles[i] - valor))
        idx = max(0, min(len(niveles) - 1, idx + direccion))
        return niveles[idx]

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        self._dibujar_lados(pantalla)
        self._dibujar_centro(pantalla)

    def _dibujar_lados(self, pantalla):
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

    def _dibujar_centro(self, pantalla):
        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 60
        for linea in u.F_TITULO.wrap("AJUSTES", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_CIAN)
            y += u.F_TITULO.alto(linea) + 6
        y += 24

        paso = int(u.F_MENU.alto("X") * 2.2)
        for idx, it in enumerate(self.items):
            yy = y + idx * paso
            name, key, val = it
            if idx == self.sel:
                indicador = ">>"
                label_width = u.F_MENU.ancho(name)
                u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - label_width // 2 - 50, yy, c.NEON_VERDE)

            if key == "back":
                display = name
                color = c.NEON_VERDE if idx == self.sel else c.UI_TEXTO_SECUNDARIO
            elif key == "efectos_intensidad":
                etiqueta = self._efectos_labels.get(val, str(val))
                display = f"{name} : {etiqueta}"
                color = c.NEON_VERDE if idx == self.sel else c.NEON_BLANCO
            elif key == "render_scale":
                etiqueta = self._render_labels.get(val, str(val))
                display = f"{name} : {etiqueta}"
                color = c.NEON_VERDE if idx == self.sel else c.NEON_BLANCO
            else:
                display = f"{name} : {val}"
                color = c.NEON_VERDE if idx == self.sel else c.NEON_BLANCO

            u.F_MENU.blit_c(pantalla, display, c.ANCHO // 2, yy, color)

        txt_pie = "USAR ← / → PARA AJUSTAR   |   ENTER PARA VOLVER"
        u.F_HUD.blit_c(pantalla, txt_pie, c.ANCHO // 2, c.ALTO - u.F_HUD.alto(txt_pie) - 12, c.UI_TEXTO_ATENUADO)


class SpecialModesMenu:
    def __init__(self, nivel_maximo):
        self.nivel_maximo = nivel_maximo
        self.niveles_desbloqueo = {
            "ENDLESS": 1,
            "ESQUIVA": 1,
            "BOSS_RUSH": 40,
            "TIME_ATTACK": 74,
            "CHALLENGE": 80,
        }

        self.opciones = [
            ("MODO ENDLESS", "ENDLESS", "Nivel 1"),
            ("MODO ESQUIVA", "ESQUIVA", "Nivel 1"),
            ("BOSS RUSH", "BOSS_RUSH", "Nivel 40"),
            ("TIME ATTACK", "TIME_ATTACK", "Nivel 74"),
            ("CHALLENGE MODE", "CHALLENGE", "Nivel 80"),
            ("VOLVER", "BACK", None),
        ]
        self.seleccion = 0

    def mover_abajo(self):
        self.seleccion = (self.seleccion + 1) % len(self.opciones)

    def mover_arriba(self):
        self.seleccion = (self.seleccion - 1) % len(self.opciones)

    def confirmar(self):
        return self.opciones[self.seleccion][1]

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            self.mover_abajo()
        elif evento.key == pygame.K_UP:
            self.mover_arriba()
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            accion = self.confirmar()
            if accion == "BACK":
                return "BACK"
            else:
                nivel_requerido = self.niveles_desbloqueo.get(accion, 999)
                if self.nivel_maximo >= nivel_requerido:
                    return accion
        return None

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)
        self._dibujar_lados(pantalla)
        self._dibujar_centro(pantalla)

    def _dibujar_lados(self, pantalla):
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_PURPURA, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))

        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_PURPURA, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_PURPURA, borde_der, 2)

    def _dibujar_centro(self, pantalla):
        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_CIAN)

        y = 60
        for linea in u.F_TITULO.wrap("MODOS ESPECIALES", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_PURPURA)
            y += u.F_TITULO.alto(linea) + 6
        y += 14
        u.F_UI.blit_c(pantalla, f"NIVEL MAXIMO ALCANZADO : {self.nivel_maximo}", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_UI.alto("X") + 26

        paso = int(u.F_MENU.alto("X") * 3.0)
        sub_off = u.F_MENU.alto("X") + 6
        for indice, (texto, accion, requisito) in enumerate(self.opciones):
            yy = y + indice * paso
            nivel_requerido = self.niveles_desbloqueo.get(accion, 999)
            desbloqueado = self.nivel_maximo >= nivel_requerido

            if accion == "BACK":
                color = c.NEON_VERDE if indice == self.seleccion else c.UI_TEXTO_SECUNDARIO
                if indice == self.seleccion:
                    indicador = ">>"
                    u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, yy, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, color)
            else:
                if desbloqueado:
                    color = c.NEON_VERDE if indice == self.seleccion else c.NEON_BLANCO
                    if indice == self.seleccion:
                        indicador = ">>"
                        u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, yy, c.NEON_VERDE)
                    u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, color)
                    u.F_UI.blit_c(pantalla, requisito, c.ANCHO // 2, yy + sub_off, c.UI_TEXTO_SECUNDARIO)
                else:
                    color = c.UI_TEXTO_ATENUADO if indice == self.seleccion else (60, 65, 75)
                    if indice == self.seleccion:
                        indicador = ">>"
                        u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, yy, (80, 85, 95))
                    u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, color)
                    u.F_HUD.blit_c(pantalla, f"BLOQUEADO - NIVEL {nivel_requerido}", c.ANCHO // 2, yy + sub_off, (120, 50, 50))

        txt_pie = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR"
        u.F_HUD.blit_c(pantalla, txt_pie, c.ANCHO // 2, c.ALTO - u.F_HUD.alto(txt_pie) - 12, c.UI_TEXTO_ATENUADO)


class MenuDesarrollador:
    CONTRASENA = "urabe10"

    def __init__(self):
        self.estado = "INPUT_PASSWORD"
        self.input_password = ""
        self.mensaje_error = ""
        self.timer_error = 0
        self.nivel_seleccionado = 1
        self.mensaje_confirmacion = ""
        self.timer_confirmacion = 0
        self.opcion_seleccionada = 0
        self.opciones_dev = [
            "INMORTALIDAD : APAGADO",
            "MAXIMIZAR HABILIDADES",
            "DAR 1000 PUNTOS",
            "MODO : NORMAL",
            "INICIAR JUEGO",
            "VOLVER",
        ]
        self.inmortalidad_activada = False
        self.modo_seleccionado = "NORMAL"
        self.puntos_extra = 0
        self.habilidades_max = False

    def resetear(self):
        self.estado = "INPUT_PASSWORD"
        self.input_password = ""
        self.mensaje_error = ""
        self.timer_error = 0
        self.nivel_seleccionado = 1
        self.mensaje_confirmacion = ""
        self.timer_confirmacion = 0
        self.opcion_seleccionada = 0
        self.inmortalidad_activada = False
        self.modo_seleccionado = "NORMAL"
        self.puntos_extra = 0
        self.habilidades_max = False
        self.opciones_dev = [
            "INMORTALIDAD : APAGADO",
            "MAXIMIZAR HABILIDADES",
            "DAR 1000 PUNTOS",
            "MODO : NORMAL",
            "INICIAR JUEGO",
            "VOLVER",
        ]
        self.opciones_home = [
            ("SELECTOR DE NIVEL", "SELECT_LEVEL"),
            ("GALERIA", "GALERIA"),
        ]
        self.seleccion_home = 0

    def manejar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None

        if self.estado == "INPUT_PASSWORD":
            return self._manejar_input_password(evento)
        elif self.estado == "DEV_HOME":
            return self._manejar_dev_home(evento)
        elif self.estado == "SELECT_LEVEL":
            return self._manejar_select_level(evento)
        elif self.estado == "DEV_MENU":
            return self._manejar_dev_menu(evento)

        return None

    def _manejar_input_password(self, evento):
        if evento.key == pygame.K_RETURN:
            if self.input_password == self.CONTRASENA:
                self.estado = "DEV_HOME"
                self.input_password = ""
                self.mensaje_error = ""
            else:
                self.mensaje_error = "CONTRASENA INCORRECTA"
                self.timer_error = pygame.time.get_ticks() + 2000
                self.input_password = ""
        elif evento.key == pygame.K_BACKSPACE:
            self.input_password = self.input_password[:-1]
        elif evento.key == pygame.K_ESCAPE:
            return "BACK"
        else:
            if evento.unicode and evento.unicode.isprintable():
                if len(self.input_password) < 20:
                    self.input_password += evento.unicode
        return None

    def _manejar_dev_home(self, evento):
        if evento.key == pygame.K_DOWN:
            self.seleccion_home = (self.seleccion_home + 1) % len(self.opciones_home)
        elif evento.key == pygame.K_UP:
            self.seleccion_home = (self.seleccion_home - 1) % len(self.opciones_home)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            _, accion = self.opciones_home[self.seleccion_home]
            if accion == "SELECT_LEVEL":
                self.estado = "SELECT_LEVEL"
            elif accion == "GALERIA":
                return "GALERIA"
        elif evento.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.resetear()
            return "BACK"
        return None

    def _manejar_select_level(self, evento):
        if evento.key == pygame.K_UP:
            self.nivel_seleccionado = min(100, self.nivel_seleccionado + 1)
        elif evento.key == pygame.K_DOWN:
            self.nivel_seleccionado = max(1, self.nivel_seleccionado - 1)
        elif evento.key == pygame.K_LEFT:
            self.nivel_seleccionado = max(1, self.nivel_seleccionado - 10)
        elif evento.key == pygame.K_RIGHT:
            self.nivel_seleccionado = min(100, self.nivel_seleccionado + 10)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.estado = "DEV_MENU"
            return None
        elif evento.key == pygame.K_ESCAPE:
            self.resetear()
            return "BACK"
        return None

    def _manejar_dev_menu(self, evento):
        if evento.key == pygame.K_UP:
            self.opcion_seleccionada = (self.opcion_seleccionada - 1) % len(self.opciones_dev)
        elif evento.key == pygame.K_DOWN:
            self.opcion_seleccionada = (self.opcion_seleccionada + 1) % len(self.opciones_dev)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self._ejecutar_opcion_dev()
        elif evento.key == pygame.K_ESCAPE:
            self.estado = "SELECT_LEVEL"
            return None
        return None

    def _ejecutar_opcion_dev(self):
        opcion = self.opciones_dev[self.opcion_seleccionada]

        if opcion == "INMORTALIDAD : APAGADO" or opcion == "INMORTALIDAD : ENCENDIDO":
            self.inmortalidad_activada = not self.inmortalidad_activada
            self.opciones_dev[0] = f"INMORTALIDAD : {'ENCENDIDO' if self.inmortalidad_activada else 'APAGADO'}"
            return None
        elif opcion == "MAXIMIZAR HABILIDADES":
            self.habilidades_max = True
            self.mensaje_confirmacion = "HABILIDADES MAXIMIZADAS"
            self.timer_confirmacion = pygame.time.get_ticks() + 2000
            return None
        elif opcion == "DAR 1000 PUNTOS":
            self.puntos_extra += 1000
            self.mensaje_confirmacion = "+1000 PUNTOS LISTOS"
            self.timer_confirmacion = pygame.time.get_ticks() + 2000
            return None
        elif opcion.startswith("MODO :"):
            modos = ["NORMAL", "ESQUIVA", "ENDLESS", "BOSS_RUSH", "TIME_ATTACK", "CHALLENGE"]
            idx_actual = modos.index(self.opciones_dev[3].replace("MODO : ", ""))
            idx_nuevo = (idx_actual + 1) % len(modos)
            self.modo_seleccionado = modos[idx_nuevo]
            self.opciones_dev[3] = f"MODO : {modos[idx_nuevo]}"
            return None
        elif opcion == "INICIAR JUEGO":
            modo = self.modo_seleccionado.lower()
            return f"JUGAR_DEV:{self.nivel_seleccionado}:{modo}"
        elif opcion == "VOLVER":
            self.estado = "SELECT_LEVEL"
            return None

        return None

    def obtener_modo(self):
        return self.modo_seleccionado.lower()

    def actualizar(self):
        ta = pygame.time.get_ticks()
        if self.mensaje_error and ta > self.timer_error:
            self.mensaje_error = ""
        if self.mensaje_confirmacion and ta > self.timer_confirmacion:
            self.mensaje_confirmacion = ""

    def dibujar(self, pantalla):
        pantalla.fill(c.FONDO_MENU)

        if self.estado == "INPUT_PASSWORD":
            self._dibujar_password(pantalla)
        elif self.estado == "DEV_HOME":
            self._dibujar_dev_home(pantalla)
        elif self.estado == "SELECT_LEVEL":
            self._dibujar_select_level(pantalla)
        elif self.estado == "DEV_MENU":
            self._dibujar_dev_menu(pantalla)

    def _dibujar_lados_rojos(self, pantalla):
        ancho_lado = int(c.ANCHO * 0.15)
        for x in range(0, ancho_lado, 8):
            alpha = max(15, 100 - x // 2)
            overlay = pygame.Surface((8, c.ALTO), pygame.SRCALPHA)
            overlay.fill((*c.NEON_ROJO, alpha))
            pantalla.blit(overlay, (x, 0))
            pantalla.blit(overlay, (c.ANCHO - x - 8, 0))

        borde_izq = pygame.Rect(0, 0, ancho_lado, c.ALTO)
        borde_der = pygame.Rect(c.ANCHO - ancho_lado, 0, ancho_lado, c.ALTO)
        pygame.draw.rect(pantalla, c.NEON_ROJO, borde_izq, 2)
        pygame.draw.rect(pantalla, c.NEON_ROJO, borde_der, 2)

    def _dibujar_password(self, pantalla):
        self._dibujar_lados_rojos(pantalla)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_ROJO)

        y = 90
        for linea in u.F_TITULO.wrap("ACCESO DESARROLLADOR", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 30
        u.F_MENU.blit_c(pantalla, "INGRESA LA CONTRASENA", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_MENU.alto("X") + 30

        password_mostrar = "*" * len(self.input_password) if self.input_password else ""
        u.F_MENU.blit_c(pantalla, f">> {password_mostrar} <<", c.ANCHO // 2, y, c.NEON_VERDE)
        y += u.F_MENU.alto("X") + 24

        if self.mensaje_error:
            u.F_MENU.blit_c(pantalla, self.mensaje_error, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_MENU.alto("X") + 24

        u.F_HUD.blit_c(pantalla, "ESCRIBE LA CONTRASENA Y PRESIONA ENTER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 28, c.UI_TEXTO_ATENUADO)
        u.F_HUD.blit_c(pantalla, "ESC PARA VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 10, c.UI_TEXTO_ATENUADO)

    def _dibujar_dev_home(self, pantalla):
        self._dibujar_lados_rojos(pantalla)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_ROJO)

        y = 80
        for linea in u.F_TITULO.wrap("MODO DESARROLLADOR", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 30

        alto_opcion = int(u.F_MENU.alto("X") * 2.2)
        for indice, (texto, _) in enumerate(self.opciones_home):
            yy = y + indice * alto_opcion
            if indice == self.seleccion_home:
                indicador = ">>"
                u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(texto) // 2 - 50, yy, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.NEON_VERDE)
            else:
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO)

        u.F_HUD.blit_c(pantalla, "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR   |   ESC : VOLVER", c.ANCHO // 2, c.ALTO - u.F_HUD.alto("X") - 14, c.UI_TEXTO_ATENUADO)

    def _dibujar_select_level(self, pantalla):
        self._dibujar_lados_rojos(pantalla)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_ROJO)

        y = 80
        for linea in u.F_TITULO.wrap("MODO DESARROLLADOR", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 26
        u.F_MENU.blit_c(pantalla, "SELECCIONA UN NIVEL", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_MENU.alto("X") + 24

        nivel_texto = f"NIVEL {self.nivel_seleccionado:03d}"
        u.F_TITULO.blit_c(pantalla, nivel_texto, c.ANCHO // 2, y, c.NEON_VERDE)
        y += u.F_TITULO.alto(nivel_texto) + 24

        barra_ancho = min(400, int(c.ANCHO * 0.5))
        barra_alto = 18
        barra_x = c.ANCHO // 2 - barra_ancho // 2
        barra_y = y
        u.draw_bar(pantalla, pygame.Rect(barra_x, barra_y, barra_ancho, barra_alto),
                   self.nivel_seleccionado, 100, fondo_color=(30, 30, 40), borde_color=c.UI_PANEL_BORDE,
                   relleno_color=c.NEON_ROJO, glow_color=c.NEON_BLANCO)

        y_help = c.ALTO - u.F_HUD.alto("X") * 2 - 18
        if self.mensaje_confirmacion:
            u.F_MENU.blit_c(pantalla, self.mensaje_confirmacion, c.ANCHO // 2, y_help - u.F_MENU.alto("X") - 10, c.NEON_VERDE)
        u.F_HUD.blit_c(pantalla, "ARRIBA / ABAJO : +-1   IZQ / DER : +-10", c.ANCHO // 2, y_help, c.UI_TEXTO_ATENUADO)
        u.F_HUD.blit_c(pantalla, "ENTER : CONFIGURAR OPCIONES   ESC : VOLVER", c.ANCHO // 2, y_help + u.F_HUD.alto("X") + 4, c.UI_TEXTO_ATENUADO)

    def _dibujar_dev_menu(self, pantalla):
        self._dibujar_lados_rojos(pantalla)

        area_centro = pygame.Rect(
            int(c.ANCHO * 0.15),
            0,
            int(c.ANCHO * 0.70),
            c.ALTO,
        )
        u.draw_panel(pantalla, area_centro, alpha=200, border_color=c.NEON_ROJO)

        y = 60
        for linea in u.F_TITULO.wrap("MENU DESARROLLADOR", int(c.ANCHO * 0.6)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_TITULO.alto(linea) + 6
        y += 16
        u.F_UI.blit_c(pantalla, "OPCIONES AVANZADAS", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_UI.alto("X") + 12
        u.F_MENU.blit_c(pantalla, f"NIVEL A JUGAR : {self.nivel_seleccionado:03d}", c.ANCHO // 2, y, c.NEON_VERDE)
        y += u.F_MENU.alto("X") + 24

        paso = int(u.F_MENU.alto("X") * 2.0)
        for indice, opcion in enumerate(self.opciones_dev):
            yy = y + indice * paso

            if indice == self.opcion_seleccionada:
                indicador = ">>"
                u.F_MENU.blit(pantalla, indicador, c.ANCHO // 2 - u.F_MENU.ancho(opcion) // 2 - 50, yy, c.NEON_VERDE)

            if "INMORTALIDAD" in opcion:
                color = c.NEON_ROJO if "ENCENDIDO" in opcion else c.NEON_BLANCO
            else:
                color = c.NEON_VERDE if indice == self.opcion_seleccionada else c.NEON_BLANCO

            u.F_MENU.blit_c(pantalla, opcion, c.ANCHO // 2, yy, color)

        y_help = c.ALTO - u.F_HUD.alto("X") * 2 - 14
        u.F_HUD.blit_c(pantalla, "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR", c.ANCHO // 2, y_help, c.UI_TEXTO_ATENUADO)
        u.F_HUD.blit_c(pantalla, "ESC : VOLVER A SELECCION DE NIVEL", c.ANCHO // 2, y_help + u.F_HUD.alto("X") + 4, c.UI_TEXTO_ATENUADO)
