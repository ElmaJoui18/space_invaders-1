# guardado.py — persistencia de progreso entre sesiones

import json
from pathlib import Path
from typing import Any, cast

from game_state import state
from utilidades import get_user_data_path

ARCHIVO = Path(get_user_data_path("progreso.json"))

CLAVES_MEJORAS = (
    "vidas_iniciales",
    "vidas_max",
    "esquivar",
    "velocidad",
    "daño",
    "canones_extra",
    "puntos",
)
CLAVES_HABILIDADES = (
    "dash",
    "batallon",
    "fuego_amigo",
    "fuego_concentrado",
    "barrido_cosmico",
    "escudo_absoluto",
    "tormenta_misiles",
)


def _leer_datos() -> dict[str, Any]:
    if not ARCHIVO.exists():
        return {}
    try:
        return cast(dict[str, Any], json.loads(ARCHIVO.read_text(encoding="utf-8")))
    except (json.JSONDecodeError, OSError):
        return {}


from typing import Any


def guardar(mejoras: Any, habilidades: Any) -> None:
    datos = _leer_datos()
    datos["mejoras"] = {k: getattr(mejoras, k) for k in CLAVES_MEJORAS}
    datos["habilidades"] = {k: getattr(habilidades, k) for k in CLAVES_HABILIDADES}
    if "progreso" not in datos or not isinstance(datos["progreso"], dict):
        datos["progreso"] = {}
    # Guardar nivel máximo alcanzado
    datos["progreso"]["nivel_maximo"] = max(datos["progreso"].get("nivel_maximo", 1), state.nivel)
    if state.modo_actual == "time_attack":
        mejor = datos["progreso"].get("time_attack_mejor")
        if mejor is None or state.time_attack_tiempo_restante > mejor:
            datos["progreso"]["time_attack_mejor"] = state.time_attack_tiempo_restante
    ARCHIVO.write_text(json.dumps(datos, indent=2), encoding="utf-8")


def cargar(mejoras: Any, habilidades: Any) -> dict:
    datos = _leer_datos()

    mejoras_guardadas = datos.get("mejoras", {})
    # Migración: la antigua mejora "refuerzos" pasa a "canones_extra".
    if "canones_extra" not in mejoras_guardadas and "refuerzos" in mejoras_guardadas:
        mejoras_guardadas = dict(mejoras_guardadas)
        mejoras_guardadas["canones_extra"] = mejoras_guardadas.get("refuerzos", 0)

    for k, v in mejoras_guardadas.items():
        if k in CLAVES_MEJORAS and isinstance(v, int):
            setattr(mejoras, k, v)

    for k, v in datos.get("habilidades", {}).items():
        if k in CLAVES_HABILIDADES and isinstance(v, bool):
            setattr(habilidades, k, v)

    progreso = datos.get("progreso", {})
    # Nivel máximo alcanzado se cargará después de importar constantes
    if not isinstance(progreso, dict):
        progreso = {}
    # Sanitizar campos numéricos para no heredar valores corruptos de disco.
    for _k in ("veces_esquiva", "nivel_maximo", "time_attack_mejor"):
        _v = progreso.get(_k)
        if isinstance(_v, (int, float)) and not isinstance(_v, bool):
            progreso[_k] = max(0, int(_v))
        else:
            progreso.pop(_k, None)
    return progreso


def cargar_settings() -> dict[str, Any]:
    datos = _leer_datos()
    settings = datos.get("settings", {})
    if not isinstance(settings, dict):
        settings = {}
    return settings


def guardar_settings(settings: dict) -> None:
    datos = _leer_datos()
    datos["settings"] = settings
    # ensure other sections exist
    if "mejoras" not in datos or not isinstance(datos["mejoras"], dict):
        datos["mejoras"] = {}
    if "habilidades" not in datos or not isinstance(datos["habilidades"], dict):
        datos["habilidades"] = {}
    if "progreso" not in datos or not isinstance(datos["progreso"], dict):
        datos["progreso"] = {}
    ARCHIVO.write_text(json.dumps(datos, indent=2), encoding="utf-8")


def guardar_progreso(clave: str, valor: Any) -> None:
    datos = _leer_datos()
    progreso = datos.get("progreso", {})
    if not isinstance(progreso, dict):
        progreso = {}
    progreso[clave] = valor
    datos["progreso"] = progreso
    if "mejoras" not in datos or not isinstance(datos["mejoras"], dict):
        datos["mejoras"] = {}
    if "habilidades" not in datos or not isinstance(datos["habilidades"], dict):
        datos["habilidades"] = {}
    ARCHIVO.write_text(json.dumps(datos, indent=2), encoding="utf-8")


def restablecer(mejoras: Any, habilidades: Any) -> None:
    mejoras.restablecer()
    habilidades.restablecer()
    guardar(mejoras, habilidades)
