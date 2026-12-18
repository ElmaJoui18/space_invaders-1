from typing import Any

import pygame

import constantes as c
import utilidades as u


class SistemaNotificaciones:
    MAX_VISIBLES = 4

    def __init__(self) -> None:
        self.notificaciones: list[dict[str, Any]] = []

    def agregar(
        self,
        mensaje: str,
        color: tuple[int, int, int] = c.NEON_AMARILLO,
        duracion: int = 2000,
    ) -> None:
        self.notificaciones.append(
            {
                "mensaje": mensaje,
                "color": color,
                "inicio": pygame.time.get_ticks(),
                "duracion": duracion,
            }
        )
        if len(self.notificaciones) > self.MAX_VISIBLES:
            self.notificaciones = self.notificaciones[-self.MAX_VISIBLES :]

    def actualizar(self) -> None:
        ta = pygame.time.get_ticks()
        self.notificaciones = [
            n for n in self.notificaciones if ta - n["inicio"] < n["duracion"]
        ]

    def dibujar(self, pantalla: pygame.Surface) -> None:
        y = 70
        for n in self.notificaciones[-self.MAX_VISIBLES :]:
            ta = pygame.time.get_ticks()
            alpha = 255
            tiempo_restante = n["duracion"] - (ta - n["inicio"])
            if tiempo_restante < 400:
                alpha = int(255 * (tiempo_restante / 400))
            elif ta - n["inicio"] < 150:
                alpha = int(255 * (ta - n["inicio"]) / 150)

            texto = u.F_UI._surf(n["mensaje"], n["color"])
            texto.set_alpha(alpha)
            panel_w = texto.get_width() + 24
            panel_h = texto.get_height() + 12
            panel_x = c.ANCHO // 2 - panel_w // 2
            panel_y = y

            panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
            panel.fill((*c.UI_PANEL, max(0, min(255, alpha))))
            pygame.draw.line(
                panel, (*n["color"], max(0, min(255, alpha))), (4, 4), (4, panel_h - 4), 3
            )
            pantalla.blit(panel, (panel_x, panel_y))
            pantalla.blit(texto, (panel_x + 16, panel_y + 6))

            y += panel_h + 10


_sistema_notificaciones: SistemaNotificaciones | None = None


def obtener_notificaciones() -> SistemaNotificaciones:
    global _sistema_notificaciones
    if _sistema_notificaciones is None:
        _sistema_notificaciones = SistemaNotificaciones()
    return _sistema_notificaciones
