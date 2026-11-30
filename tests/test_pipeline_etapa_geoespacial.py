"""Etapa geoespacial dentro de pipeline.ejecutar (AC-E2-04): la captura diaria NO necesita geopandas.

Las pruebas del contrato de omisión simulan la ausencia de las librerías y corren siempre. Las que ejecutan la etapa real requieren
geopandas (requirements-lab.txt): sin ellas se OMITEN; con ``TDL_EXIGIR_PRONOSTICOS=1`` (CI) su ausencia es un ERROR.
"""
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

from pipeline import ejecutar as ej

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture
def sin_geopandas(monkeypatch):
    monkeypatch.setitem(sys.modules, "pipeline.geoespacial", None)      # import falla con ImportError, como sin las librerías


def test_modo_auto_omite_con_aviso_si_faltan_las_librerias(sin_geopandas, tmp_path):
    r = ej.etapa_geoespacial(tmp_path, None, "auto")
    assert r["estado"] == "omitida" and "requirements-lab.txt" in r["motivo"]


def test_modo_no_no_intenta_la_etapa(tmp_path):
    assert ej.etapa_geoespacial(tmp_path, None, "no")["estado"] == "omitida"


def test_modo_si_sin_librerias_es_no_disponible(sin_geopandas, tmp_path):
    assert ej.etapa_geoespacial(tmp_path, None, "si")["estado"] == "no_disponible"


def _fingir(monkeypatch, geo):
    monkeypatch.setattr(ej, "ejecutar", lambda **kw: {"estado": "ok", "geoespacial": geo})


def test_codigos_de_salida_de_la_etapa(monkeypatch, capsys):
    _fingir(monkeypatch, {"estado": "ok"})
    assert ej.main(["--geoespacial", "auto"]) == 0
    _fingir(monkeypatch, {"estado": "omitida", "motivo": "faltan librerías"})
    assert ej.main([]) == 0 and "AVISO: etapa geoespacial omitida" in capsys.readouterr().err
    _fingir(monkeypatch, {"estado": "no_disponible", "motivo": "faltan"})
    assert ej.main(["--geoespacial", "si"]) == 3
    _fingir(monkeypatch, {"estado": "error", "mensaje": "x"})
    assert ej.main(["--geoespacial", "si"]) == 3
    monkeypatch.setattr(ej, "ejecutar", lambda **kw: {"estado": "error_controlado"})
    assert ej.main([]) == 2


def test_la_captura_diaria_no_instala_geopandas():
    reqs = (RAIZ / "requirements.txt").read_text(encoding="utf-8").lower()
    assert not any(p in reqs for p in ("geopandas", "pyshp", "shapely", "pyproj", "pyogrio"))


def test_la_corrida_completa_funciona_sin_geopandas(sin_geopandas, tmp_path):
    from tests.pipeline_helpers import arbol_completo
    arbol_completo(tmp_path)
    res = ej.ejecutar(tmp_path, ahora="2026-11-13T00:00:00+00:00")
    assert res["estado"] == "ok" and res["geoespacial"]["estado"] == "omitida"
    assert (tmp_path / "data/oro/manzanillo_oferta_hospedaje.csv").is_file()
    assert not (tmp_path / "data/oro/manzanillo_oferta_ageb.csv").exists()


# ---------------------------------------------------------------- con las librerías (CI y entorno de laboratorio)
try:
    import geopandas  # noqa: F401
    import shapefile  # noqa: F401
    HAY_GEO = True
except ImportError:  # pragma: no cover
    if os.environ.get("TDL_EXIGIR_PRONOSTICOS") == "1":
        raise ImportError("faltan geopandas/pyshp y TDL_EXIGIR_PRONOSTICOS=1 exige ejecutar la etapa geoespacial")
    HAY_GEO = False

requiere_geo = pytest.mark.skipif(not HAY_GEO, reason="sin geopandas (requirements-lab.txt)")


@requiere_geo
def test_la_etapa_real_regenera_el_agregado_versionado_byte_a_byte(tmp_path):
    ficha = json.loads((RAIZ / "data/oro/manzanillo_oferta_ageb.meta.json").read_text(encoding="utf-8"))
    bronce = RAIZ / "data" / "bronce"
    if not (bronce / "denue").is_dir():
        pytest.skip("sin bronce")
    shutil.copytree(bronce, tmp_path / "data" / "bronce")
    for nombre in ("manzanillo_ageb_poligonos.geojson", "manzanillo_ageb_poligonos.geojson.meta.json"):
        (tmp_path / "data" / "oro").mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / "data" / "oro" / nombre, tmp_path / "data" / "oro" / nombre)
    res = ej.ejecutar(tmp_path, ahora="2026-11-13T00:00:00+00:00", geoespacial="si", fecha_geo=ficha["fecha_referencia"])
    assert res["estado"] == "ok" and res["geoespacial"]["estado"] == "ok", res["geoespacial"]
    assert (tmp_path / "data/oro/manzanillo_oferta_ageb.csv").read_bytes() == (RAIZ / "data/oro/manzanillo_oferta_ageb.csv").read_bytes()
    assert res["geoespacial"]["sha256_csv"] == ficha["sha256_csv"]


@requiere_geo
def test_modo_auto_sin_poligonos_se_omite_y_modo_si_es_no_disponible(tmp_path):
    assert ej.etapa_geoespacial(tmp_path, None, "auto")["estado"] == "omitida"
    assert ej.etapa_geoespacial(tmp_path, None, "si")["estado"] == "no_disponible"
