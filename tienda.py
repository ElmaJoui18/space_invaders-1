from typing import Any

import pygame

import constantes as c
import utilidades as u
from game_state import state


class TiendaMejoras:
    ITEMS: list[dict[str, Any]] = [
        {"nombre": "Escudo Extra", "precio": 500, "tipo": "escudo"},
        {"nombre": "Misil +1", "precio": 300, "tipo": "misil"},
        {"nombre": "Speed Boost", "precio": 400, "tipo": "speed"},
        {"nombre": "Disparo Triple", "precio": 600, "tipo": "triple"},
        {"nombre": "Homing", "precio": 700, "tipo": "homing"},
        {"nombre": "Daño +20%", "precio": 1000, "tipo": "daño"},
        {"nombre": "Velocidad Bala", "precio": 800, "tipo": "vel_bala"},
    ]

    def __init__(self) -> None:
        self.opcion: int = 0
        self.comprado: list[bool] = [False] * len(self.ITEMS)
        self.mejoras_activas: dict[str, bool] = {}

    def abrir(self) -> None:
        self.opcion = 0
        self.comprado = [False] * len(self.ITEMS)
        self.mejoras_activas.clear()

    def manejar_evento(self, ev: pygame.event.Event) -> str | None:
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_UP:
                self.opcion = (self.opcion - 1) % (len(self.ITEMS) + 1)
            elif ev.key == pygame.K_DOWN:
                self.opcion = (self.opcion + 1) % (len(self.ITEMS) + 1)
            elif ev.key == pygame.K_RETURN:
                if self.opcion < len(self.ITEMS):
                    item = self.ITEMS[self.opcion]
                    if not self.comprado[self.opcion] and state.puntos >= item["precio"]:
                        state.puntos -= item["precio"]
                        self.comprado[self.opcion] = True
                        self.mejoras_activas[item["tipo"]] = True
                else:
                    return "siguiente"
            elif ev.key in (pygame.K_ESCAPE,):
                return "siguiente"
        return None

    def aplicar_mejoras(self) -> None:
        ta = pygame.time.get_ticks()
        if self.mejoras_activas.get("escudo"):
            state.escudo_activo = True
            state.escudo_timer_fin = ta + c.escudo_duracion * 2
        if self.mejoras_activas.get("misil"):
            state.municion_misil += 2
        if self.mejoras_activas.get("speed"):
            state.speed_boost_activo = True
            state.speed_boost_timer_fin = int(ta + c.speed_boost_duracion * 1.5)
        if self.mejoras_activas.get("triple"):
            state.triple_shot_activo = True
            state.triple_shot_timer_fin = int(ta + c.triple_shot_duracion * 1.5)
        if self.mejoras_activas.get("homing"):
            state.timer_homing_fin = ta + 8000
        if self.mejoras_activas.get("daño"):
            state.nave_daño *= 1.2
        if self.mejoras_activas.get("vel_bala"):
            pass

    def dibujar(self, pantalla: pygame.Surface) -> None:
        overlay = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        overlay.fill((*c.FONDO_SIGUIENTE, 120))
        pantalla.blit(overlay, (0, 0))

        panel = pygame.Rect(c.ANCHO * 0.1, 40, c.ANCHO * 0.8, c.ALTO - 80)
        u.draw_panel(pantalla, panel, alpha=200, border_color=c.UI_PANEL_BORDE)

        y = 60
        for linea in u.F_TITULO.wrap("TIENDA DE MEJORAS", int(panel.width * 0.9)):
            u.F_TITULO.blit_c(pantalla, linea, c.ANCHO // 2, y, c.NEON_AMARILLO)
            y += u.F_TITULO.alto(linea) + 6
        y += 16
        u.F_MENU.blit_c(pantalla, f"PUNTOS : {state.puntos}", c.ANCHO // 2, y, c.NEON_BLANCO)
        y_tope = y + u.F_MENU.alto("X") + 24

        txt_pie = "FLECHAS : NAVEGAR   |   ENTER : COMPRAR / CONTINUAR   |   ESC : SALTAR"
        y_pie = c.ALTO - u.F_HUD.alto(txt_pie) - 14
        u.F_HUD.blit_c(pantalla, txt_pie, c.ANCHO // 2, y_pie, c.UI_TEXTO_ATENUADO)

        n_items = len(self.ITEMS) + 1
        paso = int((y_pie - y_tope - 20) / n_items)
        paso = max(paso, int(u.F_MENU.alto("X") * 1.8))
        x_nombre = panel.x + 60

        for i, item in enumerate(self.ITEMS):
            yy = y_tope + i * paso
            precio = item["precio"]
            puede = state.puntos >= precio

            if self.comprado[i]:
                color_nombre = c.NEON_VERDE
                color_precio = c.NEON_VERDE
                estado = "COMPRADO"
            elif puede:
                color_nombre = c.NEON_BLANCO
                color_precio = c.NEON_AMARILLO
                estado = f"{precio} PTS"
            else:
                color_nombre = c.UI_TEXTO_ATENUADO
                color_precio = c.UI_BLOQUEO_TEXTO
                estado = f"{precio} PTS"

            if self.opcion == i:
                indicador = ">>"
                label_w = u.F_MENU.ancho(item["nombre"])
                u.F_MENU.blit(
                    pantalla, indicador, x_nombre - 50 - label_w // 2, yy, c.NEON_AMARILLO
                )

            u.F_MENU.blit(pantalla, item["nombre"], x_nombre, yy, color_nombre)
            u.F_MENU.blit(
                pantalla, estado, panel.right - 60 - u.F_MENU.ancho(estado), yy, color_precio
            )

            if self.comprado[i]:
                u.F_HUD.blit_c(pantalla, "✓", panel.right - 60, yy, c.NEON_VERDE)
            elif not puede:
                pygame.draw.line(
                    pantalla,
                    c.UI_BLOQUEO_TEXTO,
                    (x_nombre, yy + u.F_MENU.alto("X") + 2),
                    (panel.right - 60, yy + u.F_MENU.alto("X") + 2),
                    2,
                )

        y_sig = y_tope + len(self.ITEMS) * paso
        color_sig = c.NEON_VERDE if self.opcion == len(self.ITEMS) else c.UI_TEXTO_SECUNDARIO

        if self.opcion == len(self.ITEMS):
            indicador = ">>"
            label_w = u.F_MENU.ancho("[ CONTINUAR AL SIGUIENTE NIVEL ]")
            u.F_MENU.blit(
                pantalla, indicador, c.ANCHO // 2 - label_w // 2 - 50, y_sig, c.NEON_AMARILLO
            )
        u.F_MENU.blit_c(
            pantalla, "[ CONTINUAR AL SIGUIENTE NIVEL ]", c.ANCHO // 2, y_sig, color_sig
        )
