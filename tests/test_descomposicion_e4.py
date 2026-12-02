"""Descomposición STL y meses anómalos (E4): identidad de la suma, coincidencia con E1, reproducibilidad y definiciones."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("statsmodels")
from laboratorio.descomposicion import calcular as dc  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "laboratorio" / "descomposicion" / "resultados" / "descomposicion.json"
pytestmark = pytest.mark.datos


@pytest.fixture(scope="module")
def r():
    return json.loads(RESULTADOS.read_text(encoding="utf-8"))


def test_la_serie_es_la_suma_exacta_de_sus_componentes(r):
    for d in r["destinos"].values():
        y, t, s, e = (np.array(d[k]) for k in ("observado", "tendencia", "estacional", "residuo"))
        assert np.abs(y - (t + s + e)).max() < 0.002 and len(y) == 108


def test_manzanillo_coincide_con_la_descomposicion_versionada_de_e1(r):
    e1 = pd.read_csv(RAIZ / "laboratorio" / "pronosticos" / "resultados" / "descomposicion_componentes.csv")
    m = r["destinos"]["manzanillo"]
    assert np.abs(e1.residuo_stl.to_numpy() - np.array(m["residuo"])).max() < 0.002
    assert [a["periodo"] for a in m["anomalias"]] == ["2017-04", "2019-08", "2020-03", "2020-04", "2020-05", "2020-06", "2020-07"]


def test_los_resultados_versionados_se_reproducen():
    assert dc.calcular(RAIZ)["destinos"] == json.loads(RESULTADOS.read_text(encoding="utf-8"))["destinos"]


def test_la_fuerza_no_es_un_porcentaje_de_varianza_y_esta_entre_0_y_1(r):
    for d in r["destinos"].values():
        assert 0 <= d["fuerza_tendencia"] <= 1 and 0 <= d["fuerza_estacional"] <= 1
    # Definición: 1 - Var(R)/Var(S+R); con residuo nulo valdría 1 y con residuo dominante, 0
    s = np.sin(np.arange(60) * 2 * np.pi / 12)
    assert dc.fuerza(np.zeros(60) + 1e-9 * np.arange(60), s) > 0.999
    assert dc.fuerza(10 * s, 0.01 * s) < 0.01


def test_las_anomalias_son_marcas_sin_causa_y_cumplen_el_umbral(r):
    for d in r["destinos"].values():
        for a in d["anomalias"]:
            assert abs(a["z_robusto"]) > r["umbral_z_robusto"] and set(a) >= {"en_ventana_covid", "sentido"}
            assert "causa" not in a and "evento" not in a


def test_exige_108_meses_sin_faltantes():
    y = pd.Series([50.0] * 107, index=pd.period_range("2016-01", periods=107, freq="M").astype(str))
    with pytest.raises(ValueError):
        dc.descomponer_destino(y)
