import json
import os
import tempfile

import utilidades as u
from high_scores import SistemaHighScores
from guardado import cargar
import mejoras
import habilidades


def _hs_with_temp(path):
    s = SistemaHighScores.__new__(SistemaHighScores)
    s.max_scores = 10
    s.archivo = path
    s.scores = []
    return s


def test_cargar_corrupt_no_es_lista():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "hs.json")
        with open(p, "w") as f:
            json.dump({"puntos": "bad"}, f)
        s = _hs_with_temp(p)
        s.cargar()
        assert s.scores == []


def test_cargar_mezcla_entradas_validas_e_invalidas():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "hs.json")
        data = [
            {"puntos": 100, "nivel": 3, "fecha": "x"},
            "basura",
            {"puntos": -5, "nivel": "z", "fecha": 123},
            {"puntos": 50, "nivel": 1, "fecha": "y"},
        ]
        with open(p, "w") as f:
            json.dump(data, f)
        s = _hs_with_temp(p)
        s.cargar()
        assert len(s.scores) == 2
        assert s.scores[0]["puntos"] == 100
        assert s.scores[1]["puntos"] == 50
        assert all(isinstance(x["puntos"], int) and x["puntos"] >= 0 for x in s.scores)


def test_agregar_score_clampa_valores():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "hs.json")
        s = _hs_with_temp(p)
        s.scores = []
        assert s.agregar_score("999", 2) is not None
        assert s.scores[0]["puntos"] == 999
        assert s.agregar_score(None, None) is None


def test_apply_settings_usa_callback_no_import_main():
    calls = []
    u.set_render_scale_change_callback(lambda: calls.append(1))
    try:
        u.apply_settings({"render_scale": 0.5})
    finally:
        u.set_render_scale_change_callback(None)
    assert calls == [1]
    assert 0.4 <= u.c.RENDER_SCALE <= 1.0


def test_guardado_cargar_clampa_progreso():
    m = mejoras.SistemaMejoras()
    h = habilidades.SistemaHabilidades()
    progreso = cargar(m, h)
    assert isinstance(progreso, dict)
    for k in ("veces_esquiva", "nivel_maximo"):
        if k in progreso:
            assert isinstance(progreso[k], int)
