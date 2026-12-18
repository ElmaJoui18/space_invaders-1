import math


class MenuAnimations:
    """Maneja animaciones para elementos de menú usando solo matemáticas."""

    @staticmethod
    def calcular_offset_flotacion(tiempo: float, amplitud: int = 3, velocidad: float = 2.0) -> int:
        """Calcula offset Y para efecto de flotación con sin().

        Args:
            tiempo: acumulador de segundos
            amplitud: píxeles de desplazamiento máximo
            velocidad: velocidad de oscilación (radianes/segundo normalizados)
        """
        return int(math.sin(tiempo * velocidad) * amplitud)

    @staticmethod
    def calcular_alpha_parpadeo(
        tiempo: float, velocidad: float = 4.0, min_alpha: int = 120, max_alpha: int = 255
    ) -> int:
        """Calcula alpha para efecto de parpadeo/blink.

        Args:
            tiempo: acumulador de segundos
            velocidad: velocidad de parpadeo
            min_alpha: alpha mínimo (0-255)
            max_alpha: alpha máximo (0-255)
        """
        t = (math.sin(tiempo * velocidad) + 1) / 2.0
        return int(min_alpha + (max_alpha - min_alpha) * t)

    @staticmethod
    def calcular_escala_pulso(
        tiempo: float, velocidad: float = 3.0, min_scale: float = 1.0, max_scale: float = 1.04
    ) -> float:
        """Calcula escala para efecto de pulso en texto seleccionado.

        Args:
            tiempo: acumulador de segundos
            velocidad: velocidad de pulso
            min_scale: escala mínima
            max_scale: escala máxima
        """
        t = (math.sin(tiempo * velocidad) + 1) / 2.0
        return min_scale + (max_scale - min_scale) * t

    @staticmethod
    def calcular_offset_flotacion_fase(
        tiempo: float, amplitud: int = 3, velocidad: float = 2.0, fase: float = 0.0
    ) -> int:
        """Calcula offset Y con fase para desincronizar animaciones."""
        return int(math.sin(tiempo * velocidad + fase) * amplitud)
