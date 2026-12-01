"""Agregado por AGEB dentro de la publicación segura (E4) sobre COPIAS TEMPORALES con bronce SINTÉTICO y polígonos reales versionados.

Necesitan geopandas, shapely, pyproj y pyshp (requirements-lab.txt): sin ellos se OMITEN; con TDL_EXIGIR_PRONOSTICOS=1 (CI) su ausencia es un error.
"""
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

try:
    import geopandas  # noqa: F401
    import pyproj  # noqa: F401
    import shapefile  # noqa: F401
    import shapely  # noqa: F401
except ImportError as e:  # pragma: no cover
    if os.environ.get("TDL_EXIGIR_PRONOSTICOS") == "1":
        raise ImportError(f"falta {e.name} y TDL_EXIGIR_PRONOSTICOS=1 exige ejecutar las pruebas geoespaciales") from e
    pytest.skip(f"sin {e.name} (requirements-lab.txt)", allow_module_level=True)

from pipeline import publicar as pub  # noqa: E402
from pipeline.frescura import frescura_agregado  # noqa: E402
from tests.pipeline_helpers import arbol_completo, escribir_denue, registro_denue  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
AGEB = ("data/oro/manzanillo_oferta_ageb.csv", "data/oro/manzanillo_oferta_ageb.meta.json")
POLIGONOS = ("data/oro/manzanillo_ageb_poligonos.geojson", "data/oro/manzanillo_ageb_poligonos.geojson.meta.json")


def _reg(i):
    """Registro sintético dentro de una AGEB urbana real (punto interior); sin esto todo el agregado sería 0."""
    return registro_denue(i, Longitud="-104.35839", Latitud="19.11899")


@pytest.fixture
def repo(tmp_path):
    arbol_completo(tmp_path)
    for c in ("2026-11-10", "2026-11-11"):          # las capturas de arbol_completo, con puntos dentro de una AGEB
        shutil.rmtree(tmp_path / "data/bronce/denue" / c)
        escribir_denue(tmp_path, c, f"{c}T15:00:00+00:00", [_reg(i) for i in range(5)])
    for rel in POLIGONOS:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / rel, tmp_path / rel)
    return tmp_path


def test_regeneracion_valida_idempotente_y_el_tablero_lee_la_referencia_nueva(repo):
    sys.path.insert(0, str(RAIZ / "tablero"))
    import cargador as cg
    r1 = pub.publicar(repo, geoespacial="si", ahora="2026-12-01T10:00:00+00:00")
    assert r1["estado"] == "publicado" and all(a in r1["cambios"] for a in AGEB)
    assert frescura_agregado(repo)["vigente"] is True
    antes = pub._instantanea(repo)
    r2 = pub.publicar(repo, geoespacial="si", ahora="2026-12-01T11:00:00+00:00")        # idempotencia
    assert r2["estado"] == "sin_cambios" and pub._instantanea(repo) == antes

    escribir_denue(repo, "2026-11-25", "2026-11-25T15:00:00+00:00", [_reg(i) for i in range(6)])
    assert pub.publicar(repo, geoespacial="no", ahora="2026-12-01T12:00:00+00:00")["estado"] == "publicado"
    f = frescura_agregado(repo)
    assert f["vigente"] is False and f["dias_de_atraso"] == 14                           # el aviso de frescura aparece
    assert cg.cargar_mapa_oferta(repo)["ficha"]["fecha_referencia"] == "2026-11-11"
    r3 = pub.publicar(repo, geoespacial="si", ahora="2026-12-01T13:00:00+00:00")
    assert r3["estado"] == "publicado" and set(r3["cambios"]) >= set(AGEB)
    assert not any(c.endswith("manzanillo_ocupacion_mensual.csv") for c in r3["cambios"])
    assert frescura_agregado(repo)["vigente"] is True                                    # el aviso desaparece
    mapa = cg.cargar_mapa_oferta(repo)
    assert mapa["ficha"]["fecha_referencia"] == "2026-11-25" and set(mapa["agebs"]["fecha_referencia"]) == {"2026-11-25"}
    assert json.loads((repo / AGEB[1]).read_text(encoding="utf-8"))["fecha_referencia"] == "2026-11-25"


def test_si_la_etapa_geoespacial_falla_el_oro_queda_identico(repo):
    assert pub.publicar(repo, geoespacial="si", ahora="2026-12-01T10:00:00+00:00")["estado"] == "publicado"
    antes = pub._instantanea(repo)
    escribir_denue(repo, "2026-11-25", "2026-11-25T15:00:00+00:00", [_reg(i) for i in range(6)])
    (repo / POLIGONOS[0]).unlink()                      # la etapa exigida (`si`) no puede ejecutarse
    r = pub.publicar(repo, geoespacial="si", ahora="2026-12-01T12:00:00+00:00")
    assert r["estado"] == "rechazada" and r["conservada_ultima_publicacion_valida"] and r["cambios"] == []
    restos = {k: v for k, v in pub._instantanea(repo).items() if k != POLIGONOS[0]}
    assert restos == {k: v for k, v in antes.items() if k != POLIGONOS[0]}               # ni un byte distinto en oro, plata ni cuarentena
