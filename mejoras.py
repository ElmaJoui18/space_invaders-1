# mejoras.py
# Escrito por Elma (Dragona de la Facción de la Armonía y Programadora Senior)

import random

MEJORAS_NUMERICAS = (
    "vidas_iniciales",
    "vidas_max",
    "esquivar",
    "velocidad",
    "daño",
    "canones_extra",
)


class SistemaMejoras:
    def __init__(self) -> None:
        # Inicialización de niveles de mejora
        self.vidas_iniciales = 0
        self.vidas_max = 0
        self.esquivar = 0
        self.velocidad = 0
        self.daño = 0
        self.canones_extra = 0

        # Puntos disponibles del jugador (moneda persistente del árbol)
        self.puntos = 0

        # Costos de desbloqueo de habilidades activas
        self.COSTOS_HABILIDADES: dict[str, int] = {
            "dash": 35000,
            "fuego_amigo": 45000,
            "fuego_concentrado": 5000,
            "batallon": 15000,
            "barrido_cosmico": 60000,
            "escudo_absoluto": 55000,
            "tormenta_misiles": 65000,
        }

        # Costos por cada nivel de mejora (el índice es el nivel actual)
        self.COSTOS: dict[str, list[int]] = {
            "vidas_iniciales": [30000, 35000, 40000],
            "vidas_max": [10000, 15000, 20000, 25000, 30000, 35000],
            "esquivar": [25000, 27000, 29000, 31000, 0],
            "velocidad": [10000, 14000, 18000],
            "daño": [5000, 10000, 15000],
            "canones_extra": [50000, 75000],
        }

        # Valores otorgados correspondientes a cada nivel (el índice es nivel - 1)
        self.VALORES: dict[str, list[int | float]] = {
            "vidas_iniciales": [3, 4, 5],
            "vidas_max": [5, 6, 7, 8, 9, 10],
            "esquivar": [0.05, 0.10, 0.15, 0.20, 0.25],
            "velocidad": [1.04, 1.10, 1.18],
            "daño": [1.5, 2.0, 2.5],
            "canones_extra": [1, 2],
        }

    def comprar(self, tipo: str) -> bool:
        # Obtenemos el nivel actual de la mejora solicitada
        nivel_actual = getattr(self, tipo, None)

        if nivel_actual is None:
            return False

        # Verificamos si es posible subir de nivel (si no hemos alcanzado el límite)
        if nivel_actual < len(self.COSTOS[tipo]):
            costo_mejora = self.COSTOS[tipo][nivel_actual]

            # Verificamos si tenemos los puntos suficientes para la transacción
            if self.puntos >= costo_mejora:
                self.puntos -= costo_mejora
                setattr(self, tipo, nivel_actual + 1)
                return True

        return False

    def restablecer(self) -> None:
        for k in MEJORAS_NUMERICAS:
            setattr(self, k, 0)
        self.puntos = 0

    def get_valor(self, tipo: str) -> int | float | None:
        nivel_actual = getattr(self, tipo, 0)

        # Si la mejora está en nivel 0, retornamos los valores base estrictos
        if nivel_actual == 0:
            valores_base: dict[str, int | float] = {
                "vidas_iniciales": 1,
                "vidas_max": 1,
                "esquivar": 0.0,
                "velocidad": 1.0,
                "daño": 1.0,
                "canones_extra": 0,
            }
            return valores_base.get(tipo)

        # Si tiene al menos nivel 1, retornamos el valor correspondiente en el diccionario VALORES
        return self.VALORES[tipo][nivel_actual - 1]

    def puede_esquivar(self) -> bool:
        # random.random() genera un float entre 0.0 y 1.0
        # Comparamos con nuestra probabilidad actual de evasión
        valor = self.get_valor("esquivar")
        if valor is None:
            return False
        return random.random() < valor
