"""Pruebas de los hallazgos de E4: determinismo, coincidencia con los indicadores validados y coherencia con la evidencia versionada."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from laboratorio.hallazgos import calcular as hc

RAIZ = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.datos


@pytest.fixture(scope="module")
def r():
    return hc.calcular(RAIZ)


def test_es_determinista(r):
    assert hc.calcular(RAIZ) == r


def test_cifras_validadas_coinciden_con_los_indicadores(r):
    h1, h2, h3 = r["h1_posicion"], r["h2_recuperacion"], r["h3_estacionalidad"]
    assert h1["ocupacion_pct"] == pytest.approx(54.7178, abs=1e-4) and (h1["lugar"], h1["de"]) == (30, 63) and (h1["lugar_playa"], h1["de_playa"]) == (11, 19)
    assert h2["cambio_pp"] == pytest.approx(8.2653, abs=1e-4) and h2["mediana_cambio_pp"] == pytest.approx(1.2335, abs=1e-4)
    assert h3["mes_valle"] == 9 and h3["septiembre_pct"] == pytest.approx(43.34, abs=0.01)


def test_los_intervalos_contienen_la_estimacion_puntual(r):
    h1, h2 = r["h1_posicion"], r["h2_recuperacion"]
    assert h1["ic95_lugar_remuestreo_meses"][0] <= h1["lugar"] <= h1["ic95_lugar_remuestreo_meses"][1]
    assert h1["ic95_ocupacion_remuestreo_meses"][0] < h1["ocupacion_pct"] < h1["ic95_ocupacion_remuestreo_meses"][1]
    assert h2["ic95_cambio_remuestreo_meses_pp"][0] < h2["cambio_pp"] < h2["ic95_cambio_remuestreo_meses_pp"][1]
    assert h2["ic95_mediana_bootstrap_destinos"][0] < h2["mediana_cambio_pp"] < h2["ic95_mediana_bootstrap_destinos"][1]


def test_descomposicion_oferta_demanda_es_coherente(r):
    h2 = r["h2_recuperacion"]
    # la ocupación 2024 con la oferta de 2019 más los puntos atribuibles a la menor oferta reproduce la ocupación 2024
    assert h2["ocupacion_2024_con_oferta_2019_pct"] + h2["pp_atribuibles_a_menos_cuartos"] == pytest.approx(h2["ocupacion_2024_pct"], abs=1e-9)
    assert h2["cuartos_disponibles_2024"] < h2["cuartos_disponibles_2019"] and h2["cuartos_ocupados_2024"] > h2["cuartos_ocupados_2019"]


def test_evidencia_versionada_coincide_con_el_calculo(r):
    guardado = json.loads((RAIZ / "laboratorio" / "hallazgos" / "resultados" / "hallazgos.json").read_text(encoding="utf-8"))
    assert guardado == json.loads(json.dumps(r))


def test_el_documento_cita_las_cifras_calculadas(r):
    doc = RAIZ / "docs" / "E4" / "hallazgos.md"
    if not doc.is_file():
        pytest.skip("docs/E4/hallazgos.md aún no existe")
    t = doc.read_text(encoding="utf-8")
    h1, h2, h3 = r["h1_posicion"], r["h2_recuperacion"], r["h3_estacionalidad"]
    for cifra in (f"{h1['ocupacion_pct']:.1f}", f"{h2['cambio_pp']:.1f}", f"{h2['mediana_cambio_pp']:.1f}", f"{h3['septiembre_pct']:.1f}",
                  f"{h2['pp_atribuibles_a_menos_cuartos']:.1f}"):
        assert cifra in t, cifra
    assert "pronóstico histórico" in t.lower() and "Sello" in t
