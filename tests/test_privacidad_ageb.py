"""RNF-PRI-03 en el agregado por AGEB (contrato 1.1.0, E3) y frescura del mapa (AC-E2-04).

Las pruebas con datos reales requieren geopandas (requirements-lab.txt): sin él se OMITEN; con ``TDL_EXIGIR_PRONOSTICOS=1`` (CI) su ausencia es un ERROR.
Las de frescura no necesitan geopandas.
"""
import json
import os
from pathlib import Path

import pandas as pd
import pytest

from pipeline import frescura as fr

RAIZ = Path(__file__).resolve().parents[1]

try:
    import geopandas  # noqa: F401
    import shapefile  # noqa: F401
    HAY_GEO = True
except ImportError:  # pragma: no cover
    if os.environ.get("TDL_EXIGIR_PRONOSTICOS") == "1":
        raise ImportError("faltan geopandas/pyshp y TDL_EXIGIR_PRONOSTICOS=1 exige ejecutar las pruebas del agregado AGEB")
    HAY_GEO = False
requiere_geo = pytest.mark.skipif(not HAY_GEO, reason="sin geopandas (requirements-lab.txt)")


def _alcanzables(intervalos):
    """Sumas posibles de celdas con rangos enteros [lo, hi] (programación dinámica; independiente de la implementación)."""
    sumas = {0}
    for lo, hi in intervalos:
        sumas = {s + v for s in sumas for v in range(lo, min(hi, 200) + 1)}
    return sumas


def _recuperables(n_real: pd.Series, rango: pd.Series, publicado_n: pd.Series) -> list:
    """AGEB ocultas con n < 3 cuyo valor exacto se deduce conociendo el TOTAL real: las que solo admiten un valor."""
    from pipeline import oro as o
    ocultas = [i for i in n_real.index if pd.isna(publicado_n[i]) and n_real[i] > 0]
    cotas = {i: o._limites(rango[i]) for i in ocultas}
    malas = []
    suma_oculta = int(n_real[ocultas].sum())
    for i in (j for j in ocultas if n_real[j] < 3):
        otras = _alcanzables([cotas[j] for j in ocultas if j != i])
        if len([v for v in (1, 2) if suma_oculta - v in otras]) < 2:
            malas.append(i)
    return malas


@requiere_geo
def test_el_agregado_real_no_permite_recuperar_ninguna_ageb_de_1_o_2():
    from pipeline import geoespacial as geo
    from pipeline.calidad.cuarentena import Cuarentena
    from pipeline.plata_denue import procesar_capturas
    ficha = json.loads((RAIZ / "data/oro/manzanillo_oferta_ageb.meta.json").read_text(encoding="utf-8"))
    bronce = RAIZ / "data" / "bronce" / "denue"
    if not bronce.is_dir():
        pytest.skip("sin bronce")
    plata = procesar_capturas(bronce, Cuarentena("2026-11-30T00:00:00+00:00"))
    ref = geo.referencia(plata, ficha["fecha_referencia"])
    ageb = geo.cargar_ageb()
    unido = geo.unir_espacial(ref, ageb)
    n_real = unido.dropna(subset=["cvegeo"]).groupby("cvegeo").size().reindex(ageb["cvegeo"]).fillna(0).astype(int)
    pub = pd.read_csv(RAIZ / "data/oro/manzanillo_oferta_ageb.csv", dtype={"cvegeo": str}).set_index("cvegeo").reindex(n_real.index)
    assert not _recuperables(n_real, pub["rango"], pub["n_establecimientos"])
    assert int(n_real.sum()) == ficha["establecimientos_con_ageb"]
    assert not ((pub["n_establecimientos"] > 0) & (pub["n_establecimientos"] < 3)).any()
    # suma contra la oferta municipal de la misma captura, por captura y por clase: los límites publicados contienen el total y los totales por clase reales
    ofe = pd.read_csv(RAIZ / "data/oro/manzanillo_oferta_hospedaje.csv", dtype={"scian_clase": str})
    o_ref = ofe[ofe["fecha_captura_local"] == ficha["fecha_referencia"]]
    from pipeline import oro as o

    def limites(df):
        lo = df["establecimientos"].fillna(df["rango_establecimientos"].map(lambda r: o._limites(r)[0] if isinstance(r, str) else 0)).sum()
        hi = df["establecimientos"].fillna(df["rango_establecimientos"].map(lambda r: min(o._limites(r)[1], 10 ** 6) if isinstance(r, str) else 0)).sum()
        return lo, hi
    lo, hi = limites(o_ref)
    assert lo <= len(ref) <= hi and len(ref) == int(n_real.sum())
    for clase, g in o_ref.groupby("scian_clase"):
        lo, hi = limites(g)
        assert lo <= int((ref["scian_clase"].astype(str) == clase).sum()) <= hi, clase


@requiere_geo
def test_una_sola_ageb_de_1_o_2_obliga_a_ocultar_una_complementaria():
    from pipeline import geoespacial as geo
    n = pd.Series([10, 1, 7, 5, 0, 0], index=[f"06007000{i}" for i in range(1, 7)])
    ageb = pd.DataFrame({"cvegeo": list(n.index), "cve_loc": None, "cve_ageb": ["000A", "000B", "000C", "000D", "000E", "000F"], "tipo_ageb": "urbana", "area_km2": 1.0, "geometry": None})
    unido = pd.DataFrame({"cvegeo": [k for k, v in n.items() for _ in range(v)]})
    r = geo.agregar_por_ageb(unido, ageb, "2026-11-21", "a" * 64, "b" * 64).set_index("cvegeo")
    assert r.loc["060070002", "rango"] == "1-2" and pd.isna(r.loc["060070002", "n_establecimientos"])
    complementarias = r[r["n_establecimientos"].isna() & (r["rango"] != "1-2")]
    assert len(complementarias) >= 1 and complementarias["establecimientos_por_km2"].isna().all()
    assert (r.loc[["060070005", "060070006"], "rango"] == "0").all() and (r.loc[["060070005", "060070006"], "n_establecimientos"] == 0).all()
    geo.ESQUEMA_AGREGADO.validate(r.reset_index()[geo.COLUMNAS_AGREGADO].astype({"n_establecimientos": "Int64"}))


@requiere_geo
def test_el_esquema_rechaza_un_conteo_menor_a_3_o_una_densidad_que_delata_la_celda():
    from pipeline import geoespacial as geo
    base = {"fecha_referencia": "2026-11-21", "cvegeo": "060070001009A", "cve_loc": "0001", "cve_ageb": "009A", "tipo_ageb": "urbana", "area_km2": 1.0,
            "sha256_bronce": "a" * 64, "sha256_poligonos": "b" * 64, "ejecucion": "geo-aaaaaaaaaaaa-bbbbbbbbbbbb-v2"}
    ok = pd.DataFrame([{**base, "n_establecimientos": pd.NA, "rango": "3-5", "establecimientos_por_km2": float("nan")}])[geo.COLUMNAS_AGREGADO].astype({"n_establecimientos": "Int64"})
    geo.ESQUEMA_AGREGADO.validate(ok)
    for malo in ({"n_establecimientos": 2, "rango": "1-2", "establecimientos_por_km2": float("nan")},
                 {"n_establecimientos": pd.NA, "rango": "3-5", "establecimientos_por_km2": 4.0}):
        with pytest.raises(Exception):
            geo.ESQUEMA_AGREGADO.validate(pd.DataFrame([{**base, **malo}])[geo.COLUMNAS_AGREGADO].astype({"n_establecimientos": "Int64"}))


def test_la_ficha_del_agregado_declara_su_version_de_contrato():
    ficha = json.loads((RAIZ / "data/oro/manzanillo_oferta_ageb.meta.json").read_text(encoding="utf-8"))
    assert ficha["version_contrato_agregado"] == "1.1.0" and "agebs_suprimidas_complementarias" in ficha
    ag = pd.read_csv(RAIZ / "data/oro/manzanillo_oferta_ageb.csv", dtype=str)
    assert ag["ejecucion"].str.endswith("-v2").all()


# ---------------------------------------------------------------- frescura (AC-E2-04)
def _arbol(tmp_path, referencia, capturas):
    (tmp_path / "data/oro").mkdir(parents=True)
    (tmp_path / "data/oro/manzanillo_oferta_ageb.meta.json").write_text(json.dumps({"fecha_referencia": referencia}), encoding="utf-8")
    for c in capturas:
        (tmp_path / "data/bronce/denue" / c).mkdir(parents=True)


def test_el_mapa_vigente_dentro_del_limite(tmp_path):
    _arbol(tmp_path, "2026-11-21", ["2026-11-21", "2026-11-28"])
    r = fr.frescura_agregado(tmp_path)
    assert r["vigente"] is True and r["dias_de_atraso"] == 7 and r["limite_dias"] == fr.DIAS_MAX_ANTIGUEDAD == 7 and r["mensaje"] == ""


def test_el_mapa_desactualizado_avisa_con_el_motivo(tmp_path):
    _arbol(tmp_path, "2026-11-21", ["2026-11-21", "2026-11-29"])
    r = fr.frescura_agregado(tmp_path)
    assert r["vigente"] is False and r["dias_de_atraso"] == 8 and "2026-11-21" in r["mensaje"] and "--geoespacial si" in r["mensaje"]


def test_sin_agregado_o_sin_capturas_no_se_afirma_nada(tmp_path):
    assert fr.frescura_agregado(tmp_path)["vigente"] is None


def test_codigo_de_salida_de_la_comprobacion(tmp_path, monkeypatch):
    _arbol(tmp_path, "2026-11-01", ["2026-11-21"])
    monkeypatch.setattr(fr, "RAIZ", tmp_path)
    monkeypatch.setattr(fr, "frescura_agregado", lambda max_dias=7: {"vigente": False})
    assert fr.main([]) == 4
    monkeypatch.setattr(fr, "frescura_agregado", lambda max_dias=7: {"vigente": True})
    assert fr.main([]) == 0


def test_el_agregado_versionado_esta_vigente_o_el_aviso_es_explicito():
    r = fr.frescura_agregado(RAIZ)
    assert r["vigente"] is True or (r["vigente"] is False and r["mensaje"])


def test_el_tablero_trae_la_frescura_y_la_captura_diaria_no_importa_geopandas():
    from tablero import cargador as cg
    mp = cg.cargar_mapa_oferta(RAIZ)
    assert "frescura" in mp and "vigente" in mp["frescura"]
    codigo = (RAIZ / "pipeline" / "frescura.py").read_text(encoding="utf-8")
    assert "import geopandas" not in codigo and "import geoespacial" not in codigo and "from .geoespacial" not in codigo
