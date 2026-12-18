from typing import Any

import pygame

import constantes as c
import utilidades as u
from ui.menu_animations import MenuAnimations
from ui.menu_base import MenuBase


class MenuPrincipal(MenuBase):
    def __init__(self) -> None:
        super().__init__()
        self.opciones: list[tuple[str, str]] = [
            ("JUGAR", "JUGAR"),
            ("MODOS ESPECIALES", "MODOS_ESPECIALES"),
            ("TUTORIAL", "TUTORIAL"),
            ("ARBOL DE HABILIDADES", "MENU_HABILIDADES"),
            ("AJUSTES", "AJUSTES"),
            ("DESARROLLADOR", "MENU_DEV"),
            ("SALIR", "SALIR"),
        ]
        self.seleccion: int = 0
        self.titulo: str = "SPACE INVADERS"
        self.subtitulo: str = "NEO VERSION"

    def manejar_evento(self, evento: pygame.event.Event) -> Any:
        return self.manejar_evento_lista(evento)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = self.dibujar_titulo(pantalla, self.titulo, c.NEON_CIAN, y=70, animar=True)
        y += 14

        offset_sub: int = MenuAnimations.calcular_offset_flotacion_fase(
            self.tiempo_animacion, amplitud=2, velocidad=2.5, fase=1.0
        )
        u.F_MENU.blit_c(pantalla, self.subtitulo, c.ANCHO // 2, y + offset_sub, c.NEON_ROSA)
        y_tope_opciones: int = y + u.F_MENU.alto(self.subtitulo) + 30

        pie1: str = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR"
        pie2: str = "TIP : VISITA EL TUTORIAL PARA APRENDER CONTROLES Y HABILIDADES"
        alto_pie2: int = u.F_HUD.alto(pie2)
        y_pie2: int = c.ALTO - alto_pie2 - 12
        y_pie1: int = y_pie2 - u.F_HUD.alto(pie1) - 6

        alto_opcion: int = int(u.F_MENU.alto("X") * 2.0)
        total: int = len(self.opciones) * alto_opcion
        y_inicio: int = max(y_tope_opciones, (y_tope_opciones + y_pie1 - total) // 2)
        self.dibujar_opciones_simple(pantalla, self.opciones, self.seleccion, y_inicio, animar=True)

        self.dibujar_pie(pantalla, pie1, y_pie1, animar=True)
        self.dibujar_pie(pantalla, pie2, y_pie2, animar=True)


class SettingsMenu(MenuBase):
    def __init__(self, settings: dict[str, Any]) -> None:
        super().__init__()
        self.items: list[list[Any]] = [
            ["MUSICA VOLUMEN", "music_volume", settings.get("music_volume", 0.4)],
            ["SFX VOLUMEN", "sfx_volume", settings.get("sfx_volume", 0.7)],
            ["DESACTIVAR PARPADEOS", "disable_flashes", settings.get("disable_flashes", False)],
            ["INTENSIDAD EFECTOS", "efectos_intensidad", settings.get("efectos_intensidad", 1.0)],
            ["CALIDAD RENDER", "render_scale", settings.get("render_scale", 0.7)],
            ["TAMAÑO FUENTE", "font_scale", settings.get("font_scale", 3)],
            ["VOLVER", "back", None],
        ]
        self.sel: int = 0
        self._efectos_niveles: list[float] = [0.0, 0.6, 1.0]
        self._efectos_labels: dict[float, str] = {0.0: "OFF", 0.6: "BAJO", 1.0: "ALTO"}
        self._render_niveles: list[float] = [1.0, 0.7, 0.55]
        self._render_labels: dict[float, str] = {1.0: "ALTA", 0.7: "MEDIA", 0.55: "BAJA"}

    def manejar_evento(self, ev: pygame.event.Event) -> str | None:
        if ev.type != pygame.KEYDOWN:
            return None
        if ev.key == pygame.K_DOWN:
            self.sel = (self.sel + 1) % len(self.items)
        elif ev.key == pygame.K_UP:
            self.sel = (self.sel - 1) % len(self.items)
        elif ev.key == pygame.K_LEFT:
            key: str = self.items[self.sel][1]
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
            key_r: str = self.items[self.sel][1]
            if key_r == "music_volume":
                self.items[self.sel][2] = min(1.0, round(self.items[self.sel][2] + 0.05, 2))
            elif key_r == "sfx_volume":
                self.items[self.sel][2] = min(1.0, round(self.items[self.sel][2] + 0.05, 2))
            elif key_r == "font_scale":
                self.items[self.sel][2] = min(6, self.items[self.sel][2] + 1)
            elif key_r == "disable_flashes":
                self.items[self.sel][2] = not bool(self.items[self.sel][2])
            elif key_r == "efectos_intensidad":
                self.items[self.sel][2] = self._ciclar_efectos(self.items[self.sel][2], 1)
            elif key_r == "render_scale":
                self.items[self.sel][2] = self._ciclar_render(self.items[self.sel][2], 1)
        elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.items[self.sel][1] == "back":
                return "BACK"
        return None

    def get_settings(self) -> dict[str, Any]:
        return {it[1]: it[2] for it in self.items if it[1] not in ("back",)}

    def _ciclar_efectos(self, valor: float, direccion: int) -> float:
        niveles: list[float] = self._efectos_niveles
        idx: int = min(range(len(niveles)), key=lambda i: abs(niveles[i] - valor))
        idx = max(0, min(len(niveles) - 1, idx + direccion))
        return niveles[idx]

    def _ciclar_render(self, valor: float, direccion: int) -> float:
        niveles: list[float] = self._render_niveles
        idx: int = min(range(len(niveles)), key=lambda i: abs(niveles[i] - valor))
        idx = max(0, min(len(niveles) - 1, idx + direccion))
        return niveles[idx]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_VERDE)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 60
        self.dibujar_titulo(pantalla, "AJUSTES", c.NEON_CIAN, y=y)
        y += 24

        paso: int = int(u.F_MENU.alto("X") * 2.2)
        for idx, it in enumerate(self.items):
            yy: int = y + idx * paso
            name: str = it[0]
            key: str = it[1]
            val: Any = it[2]
            if idx == self.sel:
                self.dibujar_indicador(pantalla, name, yy, c.NEON_VERDE)

            if key == "back":
                display: str = name
                color: tuple[int, int, int] = c.NEON_VERDE if idx == self.sel else c.UI_TEXTO_SECUNDARIO
            elif key == "efectos_intensidad":
                etiqueta: str = self._efectos_labels.get(val, str(val))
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

        txt_pie: str = "USAR ← / → PARA AJUSTAR   |   ENTER PARA VOLVER"
        self.dibujar_pie(pantalla, txt_pie)


class SpecialModesMenu(MenuBase):
    def __init__(self, nivel_maximo: int) -> None:
        super().__init__()
        self.nivel_maximo: int = nivel_maximo
        self.niveles_desbloqueo: dict[str, int] = {
            "ENDLESS": 1,
            "ESQUIVA": 1,
            "BOSS_RUSH": 40,
            "TIME_ATTACK": 74,
            "CHALLENGE": 80,
        }

        self.opciones: list[tuple[str, str, str | None]] = [
            ("MODO ENDLESS", "ENDLESS", "Nivel 1"),
            ("MODO ESQUIVA", "ESQUIVA", "Nivel 1"),
            ("BOSS RUSH", "BOSS_RUSH", "Nivel 40"),
            ("TIME ATTACK", "TIME_ATTACK", "Nivel 74"),
            ("CHALLENGE MODE", "CHALLENGE", "Nivel 80"),
            ("VOLVER", "BACK", None),
        ]
        self.seleccion: int = 0

    def manejar_evento(self, evento: pygame.event.Event) -> str | None:
        if evento.type != pygame.KEYDOWN:
            return None
        if evento.key == pygame.K_DOWN:
            self.mover_abajo()
        elif evento.key == pygame.K_UP:
            self.mover_arriba()
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            accion: str = self.confirmar()
            if accion == "BACK":
                return "BACK"
            else:
                nivel_requerido: int = self.niveles_desbloqueo.get(accion, 999)
                if self.nivel_maximo >= nivel_requerido:
                    return accion
        return None

    def confirmar(self) -> str:
        return self.opciones[self.seleccion][1]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)
        self.dibujar_lados(pantalla, c.NEON_PURPURA)
        self._dibujar_centro(pantalla)

    def _dibujar_centro(self, pantalla: pygame.Surface) -> None:
        self.dibujar_centro(pantalla, c.NEON_CIAN)

        y: int = 60
        self.dibujar_titulo(pantalla, "MODOS ESPECIALES", c.NEON_PURPURA, y=y)
        y += 14
        u.F_UI.blit_c(
            pantalla,
            f"NIVEL MAXIMO ALCANZADO : {self.nivel_maximo}",
            c.ANCHO // 2,
            y,
            c.UI_TEXTO_SECUNDARIO,
        )
        y += u.F_UI.alto("X") + 26

        paso: int = int(u.F_MENU.alto("X") * 3.0)
        sub_off: int = u.F_MENU.alto("X") + 6
        for indice, (texto, accion, requisito) in enumerate(self.opciones):
            yy: int = y + indice * paso
            nivel_requerido: int = self.niveles_desbloqueo.get(accion, 999)
            desbloqueado: bool = self.nivel_maximo >= nivel_requerido

            if accion == "BACK":
                color: tuple[int, int, int] = c.NEON_VERDE if indice == self.seleccion else c.UI_TEXTO_SECUNDARIO
                if indice == self.seleccion:
                    self.dibujar_indicador(pantalla, texto, yy, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, color)
            else:
                if desbloqueado:
                    color = c.NEON_VERDE if indice == self.seleccion else c.NEON_BLANCO
                    if indice == self.seleccion:
                        self.dibujar_indicador(pantalla, texto, yy, c.NEON_VERDE)
                    u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, color)
                    u.F_UI.blit_c(
                        pantalla, requisito or "", c.ANCHO // 2, yy + sub_off, c.UI_TEXTO_SECUNDARIO
                    )
                else:
                    color = c.UI_TEXTO_ATENUADO if indice == self.seleccion else c.UI_ITEM_BLOQUEADO
                    if indice == self.seleccion:
                        self.dibujar_indicador(pantalla, texto, yy, c.UI_ITEM_BLOQUEADO_INDICADOR)
                    u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, color)
                    u.F_HUD.blit_c(
                        pantalla,
                        f"BLOQUEADO - NIVEL {nivel_requerido}",
                        c.ANCHO // 2,
                        yy + sub_off,
                        c.UI_BLOQUEO_TEXTO,
                    )

        txt_pie: str = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR"
        self.dibujar_pie(pantalla, txt_pie)


class MenuDesarrollador(MenuBase):
    CONTRASENA: str = "urabe10"

    def __init__(self) -> None:
        super().__init__()
        self.estado: str = "INPUT_PASSWORD"
        self.input_password: str = ""
        self.mensaje_error: str = ""
        self.timer_error: int = 0
        self.nivel_seleccionado: int = 1
        self.mensaje_confirmacion: str = ""
        self.timer_confirmacion: int = 0
        self.opcion_seleccionada: int = 0
        self.opciones_dev: list[str] = [
            "INMORTALIDAD : APAGADO",
            "MAXIMIZAR HABILIDADES",
            "DAR 1000 PUNTOS",
            "MODO : NORMAL",
            "INICIAR JUEGO",
            "VOLVER",
        ]
        self.inmortalidad_activada: bool = False
        self.modo_seleccionado: str = "NORMAL"
        self.puntos_extra: int = 0
        self.habilidades_max: bool = False
        self.opciones_home: list[tuple[str, str]] = [
            ("SELECTOR DE NIVEL", "SELECT_LEVEL"),
            ("GALERIA", "GALERIA"),
        ]
        self.seleccion_home: int = 0

    def resetear(self) -> None:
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

    def manejar_evento(self, evento: pygame.event.Event) -> str | None:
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

    def _manejar_input_password(self, evento: pygame.event.Event) -> str | None:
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
            return self.manejar_escape()
        else:
            if evento.unicode and evento.unicode.isprintable():
                if len(self.input_password) < 20:
                    self.input_password += evento.unicode
        return None

    def _manejar_dev_home(self, evento: pygame.event.Event) -> str | None:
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
            return self.manejar_escape()
        return None

    def _manejar_select_level(self, evento: pygame.event.Event) -> str | None:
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
            return self.manejar_escape()
        return None

    def _manejar_dev_menu(self, evento: pygame.event.Event) -> str | None:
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

    def _ejecutar_opcion_dev(self) -> str | None:
        opcion: str = self.opciones_dev[self.opcion_seleccionada]

        if opcion == "INMORTALIDAD : APAGADO" or opcion == "INMORTALIDAD : ENCENDIDO":
            self.inmortalidad_activada = not self.inmortalidad_activada
            self.opciones_dev[0] = (
                f"INMORTALIDAD : {'ENCENDIDO' if self.inmortalidad_activada else 'APAGADO'}"
            )
            return None
        elif opcion == "MAXIMIZAR HABILIDADES":
            self.habilidades_max = True
            self.mensaje_confirmacion = "HABILIDADES MAXIMIZADAS"
            self.timer_confirmacion = pygame.time.get_ticks() + 2000
        elif opcion == "DAR 1000 PUNTOS":
            self.puntos_extra += 1000
            self.mensaje_confirmacion = "+1000 PUNTOS"
            self.timer_confirmacion = pygame.time.get_ticks() + 2000
        elif opcion.startswith("MODO :"):
            modos: list[str] = ["NORMAL", "ESQUIVA", "ENDLESS", "BOSS_RUSH", "TIME_ATTACK", "CHALLENGE"]
            idx_actual: int = modos.index(self.opciones_dev[3].replace("MODO : ", ""))
            idx_nuevo: int = (idx_actual + 1) % len(modos)
            self.modo_seleccionado = modos[idx_nuevo]
            self.opciones_dev[3] = f"MODO : {modos[idx_nuevo]}"
            return None
        elif opcion == "INICIAR JUEGO":
            modo: str = self.modo_seleccionado.lower()
            return f"JUGAR_DEV:{self.nivel_seleccionado}:{modo}"
        elif opcion == "VOLVER":
            self.estado = "SELECT_LEVEL"
            return None

        return None

    def obtener_modo(self) -> str:
        return self.modo_seleccionado.lower()

    def actualizar(self) -> None:
        ta: int = pygame.time.get_ticks()
        if self.mensaje_error and ta > self.timer_error:
            self.mensaje_error = ""
        if self.mensaje_confirmacion and ta > self.timer_confirmacion:
            self.mensaje_confirmacion = ""

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self.dibujar_fondo_menu(pantalla)

        if self.estado == "INPUT_PASSWORD":
            self._dibujar_password(pantalla)
        elif self.estado == "DEV_HOME":
            self._dibujar_dev_home(pantalla)
        elif self.estado == "SELECT_LEVEL":
            self._dibujar_select_level(pantalla)
        elif self.estado == "DEV_MENU":
            self._dibujar_dev_menu(pantalla)

    def _dibujar_password(self, pantalla: pygame.Surface) -> None:
        self.dibujar_lados(pantalla, c.NEON_ROJO)
        self.dibujar_centro(pantalla, c.NEON_ROJO)

        y: int = 90
        self.dibujar_titulo(pantalla, "ACCESO DESARROLLADOR", c.NEON_ROJO, y=y)
        y += 30
        u.F_MENU.blit_c(pantalla, "INGRESA LA CONTRASENA", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_MENU.alto("X") + 30

        password_mostrar: str = "*" * len(self.input_password) if self.input_password else ""
        u.F_MENU.blit_c(pantalla, f">> {password_mostrar} <<", c.ANCHO // 2, y, c.NEON_VERDE)
        y += u.F_MENU.alto("X") + 24

        if self.mensaje_error:
            u.F_MENU.blit_c(pantalla, self.mensaje_error, c.ANCHO // 2, y, c.NEON_ROJO)
            y += u.F_MENU.alto("X") + 24

        y += 20
        u.F_HUD.blit_c(
            pantalla, "ESCRIBE LA CONTRASENA Y PRESIONA ENTER", c.ANCHO // 2, y, c.UI_TEXTO_ATENUADO
        )
        y += u.F_HUD.alto("X") + 4
        u.F_HUD.blit_c(pantalla, "ESC PARA VOLVER", c.ANCHO // 2, y, c.UI_TEXTO_ATENUADO)

    def _dibujar_dev_home(self, pantalla: pygame.Surface) -> None:
        self.dibujar_lados(pantalla, c.NEON_ROJO)
        self.dibujar_centro(pantalla, c.NEON_ROJO)

        y: int = 80
        self.dibujar_titulo(pantalla, "MODO DESARROLLADOR", c.NEON_ROJO, y=y)
        y += 30

        alto_opcion: int = int(u.F_MENU.alto("X") * 2.2)
        for indice, (texto, _) in enumerate(self.opciones_home):
            yy: int = y + indice * alto_opcion
            if indice == self.seleccion_home:
                self.dibujar_indicador(pantalla, texto, yy, c.NEON_VERDE)
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.NEON_VERDE)
            else:
                u.F_MENU.blit_c(pantalla, texto, c.ANCHO // 2, yy, c.UI_TEXTO_SECUNDARIO)

        txt_pie: str = "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR   |   ESC : VOLVER"
        self.dibujar_pie(pantalla, txt_pie)

    def _dibujar_select_level(self, pantalla: pygame.Surface) -> None:
        self.dibujar_lados(pantalla, c.NEON_ROJO)
        self.dibujar_centro(pantalla, c.NEON_ROJO)

        y: int = 80
        self.dibujar_titulo(pantalla, "MODO DESARROLLADOR", c.NEON_ROJO, y=y)
        y += 26
        u.F_MENU.blit_c(pantalla, "SELECCIONA UN NIVEL", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_MENU.alto("X") + 24

        nivel_texto: str = f"NIVEL {self.nivel_seleccionado:03d}"
        u.F_TITULO.blit_c(pantalla, nivel_texto, c.ANCHO // 2, y, c.NEON_VERDE)
        y += u.F_TITULO.alto(nivel_texto) + 24

        barra_ancho: int = min(400, int(c.ANCHO * 0.5))
        barra_alto: int = 18
        barra_x: int = c.ANCHO // 2 - barra_ancho // 2
        barra_y: int = y
        u.draw_bar(
            pantalla,
            pygame.Rect(barra_x, barra_y, barra_ancho, barra_alto),
            self.nivel_seleccionado,
            100,
            fondo_color=c.UI_BARRA_FONDO,
            borde_color=c.UI_PANEL_BORDE,
            relleno_color=c.NEON_ROJO,
            glow_color=c.NEON_BLANCO,
        )
        y += barra_alto + 20

        if self.mensaje_confirmacion:
            u.F_MENU.blit_c(pantalla, self.mensaje_confirmacion, c.ANCHO // 2, y, c.NEON_VERDE)
            y += u.F_MENU.alto("X") + 10

        y += 10
        u.F_HUD.blit_c(
            pantalla,
            "ARRIBA / ABAJO : +-1   IZQ / DER : +-10",
            c.ANCHO // 2,
            y,
            c.UI_TEXTO_ATENUADO,
        )
        y += u.F_HUD.alto("X") + 4
        u.F_HUD.blit_c(
            pantalla,
            "ENTER : CONFIGURAR OPCIONES   ESC : VOLVER",
            c.ANCHO // 2,
            y,
            c.UI_TEXTO_ATENUADO,
        )

    def _dibujar_dev_menu(self, pantalla: pygame.Surface) -> None:
        self.dibujar_lados(pantalla, c.NEON_ROJO)
        self.dibujar_centro(pantalla, c.NEON_ROJO)

        y: int = 60
        self.dibujar_titulo(pantalla, "MENU DESARROLLADOR", c.NEON_ROJO, y=y)
        y += 16
        u.F_UI.blit_c(pantalla, "OPCIONES AVANZADAS", c.ANCHO // 2, y, c.UI_TEXTO_SECUNDARIO)
        y += u.F_UI.alto("X") + 12
        u.F_MENU.blit_c(
            pantalla,
            f"NIVEL A JUGAR : {self.nivel_seleccionado:03d}",
            c.ANCHO // 2,
            y,
            c.NEON_VERDE,
        )
        y += u.F_MENU.alto("X") + 24

        paso: int = int(u.F_MENU.alto("X") * 2.0)
        for indice, opcion in enumerate(self.opciones_dev):
            yy: int = y + indice * paso

            if indice == self.opcion_seleccionada:
                self.dibujar_indicador(pantalla, opcion, yy, c.NEON_VERDE)

            if "INMORTALIDAD" in opcion:
                color: tuple[int, int, int] = c.NEON_ROJO if "ENCENDIDO" in opcion else c.NEON_BLANCO
            else:
                color = c.NEON_VERDE if indice == self.opcion_seleccionada else c.NEON_BLANCO

            u.F_MENU.blit_c(pantalla, opcion, c.ANCHO // 2, yy, color)

        y = y + len(self.opciones_dev) * paso + 20
        if y < c.ALTO - 60:
            u.F_HUD.blit_c(
                pantalla,
                "ARRIBA / ABAJO : NAVEGAR   |   ENTER : SELECCIONAR",
                c.ANCHO // 2,
                y,
                c.UI_TEXTO_ATENUADO,
            )
            y += u.F_HUD.alto("X") + 4
            u.F_HUD.blit_c(
                pantalla, "ESC : VOLVER A SELECCION DE NIVEL", c.ANCHO // 2, y, c.UI_TEXTO_ATENUADO
            )
