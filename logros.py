# logros.py
# Sistema de logros desbloqueables para el juego

import json
import os
from typing import Any, Callable

from game_state import state
from utilidades import get_user_data_path


class SistemaLogros:
    """Sistema para gestionar logros desbloqueables."""

    def __init__(self) -> None:
        self.logros: dict[str, dict[str, Any]] = {
            "primera_victoria": {
                "nombre": "Primera Victoria",
                "descripcion": "Completa tu primer nivel",
                "desbloqueado": False,
                "condicion": self._check_primera_victoria,
            },
            "combo_master": {
                "nombre": "Combo Master",
                "descripcion": "Alcanza un combo de 10 kills",
                "desbloqueado": False,
                "condicion": self._check_combo_master,
            },
            "jefe_cazador": {
                "nombre": "Jefe Cazador",
                "descripcion": "Derrota a un jefe",
                "desbloqueado": False,
                "condicion": self._check_jefe_cazador,
            },
            "superviviente": {
                "nombre": "Superviviente",
                "descripcion": "Alcanza el nivel 10",
                "desbloqueado": False,
                "condicion": self._check_superviviente,
            },
            "puntaje_alto": {
                "nombre": "Puntaje Alto",
                "descripcion": "Consigue 10000 puntos en una partida",
                "desbloqueado": False,
                "condicion": self._check_puntaje_alto,
            },
            "escudo_maestro": {
                "nombre": "Escudo Maestro",
                "descripcion": "Usa el powerup de escudo 5 veces",
                "desbloqueado": False,
                "condicion": self._check_escudo_maestro,
            },
        }

        # Contadores para logros progresivos
        self.escudos_usados: int = 0
        self.max_combo: int = 0

        # Cargar logros guardados
        self.cargar()

    def _check_primera_victoria(self) -> bool:
        return state.nivel > 1

    def _check_combo_master(self) -> bool:
        return self.max_combo >= 10

    def _check_jefe_cazador(self) -> bool:
        return state.jefe_derrotado_nivel

    def _check_superviviente(self) -> bool:
        return state.nivel >= 10

    def _check_puntaje_alto(self) -> bool:
        return state.puntos >= 10000

    def _check_escudo_maestro(self) -> bool:
        return self.escudos_usados >= 5

    def verificar_logros(self) -> list[str]:
        """Verifica si algún logro se ha desbloqueado."""
        logros_desbloqueados: list[str] = []

        for logro_id, logro_data in self.logros.items():
            if not logro_data["desbloqueado"]:
                condicion: Callable[[], bool] = logro_data["condicion"]
                if condicion():
                    logro_data["desbloqueado"] = True
                    logros_desbloqueados.append(logro_data["nombre"])

        if logros_desbloqueados:
            self.guardar()

        return logros_desbloqueados

    def actualizar_combo(self, combo_count: int) -> None:
        """Actualiza el contador de combo máximo."""
        if combo_count > self.max_combo:
            self.max_combo = combo_count

    def registrar_escudo(self) -> None:
        """Registra el uso de un escudo."""
        self.escudos_usados += 1

    def resetear_contadores_partida(self) -> None:
        """Resetea los contadores de la partida actual."""
        self.escudos_usados = 0
        self.max_combo = 0

    def guardar(self) -> None:
        """Guarda el estado de los logros en un archivo JSON."""
        datos: dict[str, Any] = {
            "logros": {k: v["desbloqueado"] for k, v in self.logros.items()},
            "escudos_usados": self.escudos_usados,
            "max_combo": self.max_combo,
        }

        try:
            with open(get_user_data_path("logros.json"), "w") as f:
                json.dump(datos, f)
        except Exception as e:
            print(f"Error guardando logros: {e}")

    def cargar(self) -> None:
        """Carga el estado de los logros desde un archivo JSON."""
        if not os.path.exists(get_user_data_path("logros.json")):
            return

        try:
            with open(get_user_data_path("logros.json"), "r") as f:
                datos = json.load(f)

            # Cargar estado de logros
            for logro_id, desbloqueado in datos.get("logros", {}).items():
                if logro_id in self.logros:
                    self.logros[logro_id]["desbloqueado"] = desbloqueado

            # Cargar contadores
            self.escudos_usados = datos.get("escudos_usados", 0)
            self.max_combo = datos.get("max_combo", 0)
        except Exception as e:
            print(f"Error cargando logros: {e}")

    def obtener_logros_desbloqueados(self) -> list[dict[str, Any]]:
        """Retorna una lista de logros desbloqueados."""
        return [logro for logro in self.logros.values() if logro["desbloqueado"]]

    def obtener_logros_pendientes(self) -> list[dict[str, Any]]:
        """Retorna una lista de logros pendientes."""
        return [logro for logro in self.logros.values() if not logro["desbloqueado"]]
