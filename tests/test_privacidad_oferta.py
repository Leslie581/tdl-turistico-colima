"""RNF-PRI-03 en la oferta municipal (contrato de la oferta 1.1.0, E3): supresión primaria y complementaria, sin recuperación por
diferencia, archivos versionados coherentes y diccionario completo (datos SINTÉTICOS para la lógica; REALES para los versionados)."""
import itertools
import json
import random
from pathlib import Path

import pandas as pd
import pytest

from pipeline import oro as o
from pipeline.calidad.cuarentena import Cuarentena, ErrorPuertaCalidad
from pipeline.config import VERSION_CONTRATO_OFERTA
from pipeline.plata_denue import procesar_capturas
from tests.pipeline_helpers import escribir_denue, registro_denue

RAIZ = Path(__file__).resolve().parents[1]
AHORA = "2026-11-13T00:00:00+00:00"


def _posibles(n: pd.Series, etiquetas: pd.Series) -> dict:
    """Independiente de la implementación: por fuerza bruta, valores que cada celda oculta puede tener dado el TOTAL real y lo publicado."""
    ocultas = [i for i in n.index if etiquetas[i] != ""]
    rangos = {}
    for i in ocultas:
        lo, hi = o._limites(etiquetas[i])
        rangos[i] = range(lo, min(hi, 40) + 1)
    suma = int(n[ocultas].sum())
    validos: dict = {i: set() for i in ocultas}
    for combo in itertools.product(*(rangos[i] for i in ocultas)):
        if sum(combo) == suma:
            for i, v in zip(ocultas, combo):
                validos[i].add(v)
    return validos


def test_celdas_menores_a_3_se_suprimen_con_el_rango_1_2():
    et = o.suprimir_celdas(pd.Series([7, 1, 14, 2, 4, 4, 3, 9]))
    assert et[1] == "1-2" and et[3] == "1-2"


def test_una_sola_celda_menor_a_3_exige_supresion_complementaria():
    """Con el total conocido, una única celda oculta se recuperaría por diferencia: se oculta además al menos otra."""
    n = pd.Series([10, 2, 7, 5])
    et = o.suprimir_celdas(n)
    assert (et != "").sum() >= 3 and et[1] == "1-2"
    assert all(len(v) >= 2 for i, v in _posibles(n, et).items() if n[i] < 3)


def test_ninguna_celda_menor_a_3_es_recuperable_en_casos_aleatorios():
    azar = random.Random(20261130)
    protegidos = 0
    for _ in range(300):
        n = pd.Series([azar.choice([1, 1, 2, 2, 3, 4, 5, 7, 9, 14]) for _ in range(azar.randint(2, 7))])
        if not (n < 3).any():
            assert (o.suprimir_celdas(n) == "").all()
            continue
        try:
            et = o.suprimir_celdas(n)
        except ErrorPuertaCalidad:          # imposible de proteger: se informa y no se publica
            continue
        protegidos += 1
        assert (et[n < 3] == "1-2").all()
        assert all(len(v) >= 2 for i, v in _posibles(n, et).items() if n[i] < 3), (n.tolist(), et.tolist())
    assert protegidos > 100


def test_si_no_hay_forma_de_proteger_la_corrida_falla_en_lugar_de_publicar():
    with pytest.raises(ErrorPuertaCalidad, match="RNF-PRI-03"):
        o.suprimir_celdas(pd.Series([1]))        # un solo establecimiento: con el total (1) se recupera siempre


def test_la_oferta_construida_oculta_conteo_y_personal_de_las_celdas_suprimidas(tmp_path):
    escribir_denue(tmp_path, "2026-11-10", "2026-11-10T15:00:00+00:00",
                   [registro_denue(i, Estrato="0 a 5 personas") for i in range(3)] + [registro_denue(5), registro_denue(6)])
    plata = procesar_capturas(tmp_path / "data" / "bronce" / "denue", Cuarentena(AHORA))
    oferta = o.construir_oferta_hospedaje(plata)
    assert list(oferta.columns) == o.COLUMNAS_OFERTA
    assert not ({"clee", "id", "latitud", "longitud", "ageb", "manzana"} & set(oferta.columns))
    assert (oferta.establecimientos.dropna() >= 3).all()
    seis = oferta[oferta.estrato == "6 a 10 personas"].iloc[0]
    assert pd.isna(seis.establecimientos) and pd.isna(seis.personal_min_total) and seis.rango_establecimientos == "1-2"
    # el personal mínimo del estrato (6 por establecimiento) revelaría el conteo: tampoco se publica
    assert oferta.loc[oferta.rango_establecimientos != "", "personal_min_total"].isna().all()


def test_la_puerta_de_privacidad_rechaza_un_conteo_menor_a_3_publicado():
    base = pd.DataFrame({"establecimientos": pd.array([2, 5], dtype="Int64"), "rango_establecimientos": ["", ""],
                         "personal_min_total": pd.array([12, 30], dtype="Int64")})
    with pytest.raises(ErrorPuertaCalidad, match="RNF-PRI-03"):
        o.validar_oferta(base)
    inconsistente = pd.DataFrame({"establecimientos": pd.array([None, 5], dtype="Int64"), "rango_establecimientos": ["1-2", ""],
                                  "personal_min_total": pd.array([12, 30], dtype="Int64")})   # personal visible en celda suprimida
    with pytest.raises(ErrorPuertaCalidad, match="RNF-PRI-03"):
        o.validar_oferta(inconsistente)


# ---------------------------------------------------------------- archivos versionados
def test_la_oferta_versionada_no_publica_celdas_menores_a_3_y_su_ficha_declara_la_regla():
    df = pd.read_csv(RAIZ / "data/oro/manzanillo_oferta_hospedaje.csv")
    assert list(df.columns) == o.COLUMNAS_OFERTA
    assert not (df.establecimientos < 3).any()
    oculta = df.rango_establecimientos.notna()
    assert oculta.any() and df.establecimientos[oculta].isna().all() and df.personal_min_total[oculta].isna().all()
    assert df.establecimientos[~oculta].notna().all() and df.personal_min_total[~oculta].notna().all()
    ficha = json.loads((RAIZ / "data/oro/manzanillo_oferta_hospedaje.meta.json").read_text(encoding="utf-8"))
    assert ficha["version_contrato_oferta"] == VERSION_CONTRATO_OFERTA == "1.1.0" and ficha["version_contrato"] == "1.0.0"
    assert ficha["privacidad"]["requisito"] == "RNF-PRI-03" and ficha["privacidad"]["celdas_con_conteo_exacto_menor_a_3"] == 0
    assert ficha["privacidad"]["celdas_suprimidas"] == int(oculta.sum()) and ficha["filas"] == len(df)
    assert "bronce publicado conserva" in ficha["privacidad"]["limitacion"]


# ---------------------------------------------------------------- diccionario (AC-E2-03)
def test_el_diccionario_cubre_todas_las_columnas_de_los_tres_productos_del_oro():
    d = o.diccionario_df()
    for nombre in ("manzanillo_ocupacion_mensual", "manzanillo_oferta_hospedaje", "manzanillo_oferta_ageb"):
        real = list(pd.read_csv(RAIZ / "data" / "oro" / f"{nombre}.csv", nrows=0).columns)
        assert set(real) == set(d[d.dataset == nombre].columna), nombre
        assert len(real) == len(d[d.dataset == nombre])      # sin duplicados
    assert len(d[d.dataset == "manzanillo_oferta_ageb"]) == 12 == len(o.COLUMNAS_AGEB)
    assert (d.definicion.str.len() > 10).all() and not d.isna().any().any()


def test_el_diccionario_versionado_es_el_que_genera_el_pipeline():
    versionado = pd.read_csv(RAIZ / "data/oro/diccionario_datos.csv", dtype=str, keep_default_na=False)
    generado = o.diccionario_df().astype(str).replace({"<NA>": ""})
    pd.testing.assert_frame_equal(versionado.reset_index(drop=True), generado.reset_index(drop=True))
