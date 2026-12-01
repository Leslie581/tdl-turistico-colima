"""Pruebas de los indicadores comparativos y del exportador web (E4).

No dependen de la bitácora viva ni del número de capturas: la oferta por AGEB, la proyección de calidad, la bitácora y las
ejecuciones de Actions salen de copias congeladas en ``tests/fixtures`` (corte 2026-11-30). El Base70 del bronce, el oro mensual de
Manzanillo y los resultados del laboratorio son archivos versionados que no cambian con las capturas.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline import exportar_web as ew
from pipeline import indicadores as ind

RAIZ = Path(__file__).resolve().parent.parent
FIX = RAIZ / "tests" / "fixtures"
FIX_E4 = FIX / "e4"
FIX_CAL = FIX / "proyeccion_corte_2026-11-30"
pytestmark = pytest.mark.datos


@pytest.fixture(scope="module")
def raiz_congelada(tmp_path_factory) -> Path:
    r = tmp_path_factory.mktemp("raiz_e4")
    sobre = {"oferta_ageb": FIX_E4 / "manzanillo_oferta_ageb.csv", "oferta_ageb_meta": FIX_E4 / "manzanillo_oferta_ageb.meta.json",
             "poligonos": FIX_E4 / "poligonos_sinteticos.geojson", "proyeccion_calidad": FIX_E4 / "proyeccion_recuperacion.json",
             "actions": FIX_CAL / "ejecuciones_actions.json"}
    for k, rel in ew.ENTRADAS.items():
        destino = r / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(sobre.get(k, RAIZ / rel), destino)
    ficha = Path(str(ew.ENTRADAS["base70"]) + ".meta.json")          # la plata verifica el SHA-256 contra su ficha
    shutil.copy(RAIZ / ficha, r / ficha)
    shutil.copy(FIX_CAL / "bitacora_capturas.jsonl", r / "calidad" / "bitacora_capturas.jsonl")
    (r / "data" / "bronce" / "denue" / "2026-11-30").mkdir(parents=True)
    return r


@pytest.fixture(scope="module")
def salidas(raiz_congelada) -> dict:
    return ew.exportar(raiz_congelada, escribir=False)


@pytest.fixture(scope="module")
def plata_y_mensual():
    plata, _ = ew.cargar_plata(RAIZ / "data" / "bronce" / "datatur" / "Base70centros.csv")
    return plata, ind.agregar_mensual(plata)


def _j(salidas, nombre):
    return json.loads(salidas[nombre])


# ---------------------------------------------------------------- indicadores sintéticos
def _plata_sintetica(filas):
    cols = ["periodo", "centro", "tipo_centro", "subtipo_centro", "categoria", "cuartos_disponibles", "cuartos_ocupados_residentes",
            "cuartos_ocupados_no_residentes", "llegada_turistas_residentes", "llegada_turistas_no_residentes", "turistas_noche_residentes",
            "turistas_noche_no_residentes", "faltante_turistas_noche"]
    df = pd.DataFrame(filas, columns=cols)
    for c in cols[5:12]:
        df[c] = df[c].astype("Int64")
    return df


def _fila(periodo, cat, disp, ocu, noches=10, falta=False, centro="A"):
    return [periodo, centro, "Centros de Playa", "Tradicionales", cat, disp, ocu, 0, 5, 0, noches if not falta else pd.NA, 0, falta]


def test_ocupacion_es_cociente_de_sumas_no_promedio_de_porcentajes():
    # 2 estrellas: 100 cuartos al 100 %; 5 estrellas: 900 cuartos al 0 %. Promedio de porcentajes = 50 %; ponderada = 10 %.
    m = ind.agregar_mensual(_plata_sintetica([_fila("2020-01", "2 estrellas", 100, 100), _fila("2020-01", "5 estrellas", 900, 0)]))
    assert m.ocupacion_pct.iloc[0] == pytest.approx(10.0)


def test_excluye_una_estrella_y_sin_categoria():
    m = ind.agregar_mensual(_plata_sintetica([_fila("2016-01", "1 estrella", 500, 500), _fila("2016-01", "Sin categoría", 500, 500),
                                              _fila("2016-01", "3 estrellas", 100, 50)]))
    assert m.cuartos_disponibles.iloc[0] == 100 and m.ocupacion_pct.iloc[0] == pytest.approx(50.0)


@pytest.mark.parametrize("disp", [0, pd.NA])
def test_denominador_cero_o_nulo_se_rechaza(disp):
    with pytest.raises(ValueError, match="cuartos_disponibles"):
        ind.agregar_mensual(_plata_sintetica([_fila("2020-01", "3 estrellas", disp, 0)]))


def test_categorias_duplicadas_se_rechazan():
    with pytest.raises(ValueError, match="duplicadas"):
        ind.agregar_mensual(_plata_sintetica([_fila("2020-01", "3 estrellas", 10, 5), _fila("2020-01", "3 estrellas", 10, 5)]))


def test_turistas_noche_faltante_anula_estadia_pero_no_ocupacion():
    m = ind.agregar_mensual(_plata_sintetica([_fila("2020-03", "3 estrellas", 100, 50, falta=True), _fila("2020-03", "4 estrellas", 100, 50, noches=7)]))
    assert pd.isna(m.estadia_promedio.iloc[0]) and pd.isna(m.turistas_noche.iloc[0])
    assert m.ocupacion_pct.iloc[0] == pytest.approx(50.0) and m.bandera.iloc[0] == ind.BANDERA_NOCHES_FALTANTE


def _anual_sintetico(valores: dict):
    """valores: {centro: {anio: (ocupados, disponibles, meses)}}"""
    f = []
    for c, d in valores.items():
        for y, (o, di, n) in d.items():
            f.append({"centro": c, "anio": y, "cuartos_ocupados": o, "cuartos_disponibles": di, "cuartos_ocupados_no_residentes": 0,
                      "llegadas_turistas": 1, "meses_con_dato": n, "completo": n == 12, "ocupacion_pct": 100 * o / di, "pct_no_residentes": 0.0})
    return pd.DataFrame(f)


def test_ranking_solo_entre_destinos_con_12_meses_y_empates_comparten_lugar():
    an = _anual_sintetico({"A": {2024: (80, 100, 12)}, "B": {2024: (60, 100, 12)}, "C": {2024: (60, 100, 12)}, "D": {2024: (99, 100, 11)}})
    tipo = pd.DataFrame({"centro": list("ABCD"), "tipo_centro": ["Centros de Playa", "Centros de Playa", "Ciudades", "Ciudades"]})
    rk = ind.ranking_anual(an, tipo).set_index("centro")
    assert "D" not in rk.index                                  # 11 meses: no entra, aunque tenga la mayor ocupación
    assert rk.loc["A", "ranking"] == 1 and rk.loc["B", "ranking"] == 2 and rk.loc["C", "ranking"] == 2
    assert (rk.n_ranking == 3).all() and rk.loc["A", "percentil"] == 100.0
    assert rk.loc["B", "n_ranking_playa"] == 2 and rk.loc["B", "ranking_playa"] == 2


def test_meses_a_recuperar_y_no_recuperado():
    def mensual(valor_por_anio):
        f = []
        for p in pd.period_range("2018-01", "2024-12", freq="M"):
            o = valor_por_anio(p)
            f.append({"periodo": str(p), "anio": p.year, "mes": p.month, "cuartos_disponibles": 100, "cuartos_ocupados": o})
        return pd.DataFrame(f)
    sube = mensual(lambda p: 50 if p.year <= 2019 else (20 if p < pd.Period("2021-03", "M") else 60))
    anual = ind.agregar_anual(sube.assign(centro="X", cuartos_ocupados_no_residentes=0, llegadas_turistas=1))
    r = ind.meses_a_recuperar(sube.assign(centro="X"), anual, "X")
    assert r["recuperado"] is True and r["meses"] > 12
    baja = mensual(lambda p: 50 if p.year <= 2019 else 20)
    anual2 = ind.agregar_anual(baja.assign(centro="X", cuartos_ocupados_no_residentes=0, llegadas_turistas=1))
    assert ind.meses_a_recuperar(baja.assign(centro="X"), anual2, "X") == {"meses": None, "recuperado": False}


# ---------------------------------------------------------------- datos reales de DataTur (bronce versionado)
def test_manzanillo_coincide_con_el_oro(plata_y_mensual):
    _, m = plata_y_mensual
    oro = pd.read_csv(RAIZ / "data" / "oro" / "manzanillo_ocupacion_mensual.csv")
    mm = m[m.centro == "Manzanillo"].reset_index(drop=True)
    assert mm.periodo.tolist() == oro.periodo.tolist()
    for c in ("cuartos_disponibles", "cuartos_ocupados", "cuartos_ocupados_residentes", "cuartos_ocupados_no_residentes", "llegadas_turistas", "turistas_noche"):
        assert (mm[c].astype("int64").to_numpy() == oro[c].to_numpy()).all(), c
    for c, co in (("ocupacion_pct", "ocupacion_pct"), ("pct_no_residentes", "pct_cuartos_no_residentes"), ("estadia_promedio", "estadia_promedio")):
        assert np.abs(mm[c].to_numpy() - oro[co].to_numpy()).max() < 1e-5, c


def test_series_exportadas_de_manzanillo_coinciden_con_el_oro(salidas):
    oro = pd.read_csv(RAIZ / "data" / "oro" / "manzanillo_ocupacion_mensual.csv")
    s = _j(salidas, "series_destinos.json")["series"]["manzanillo"]
    assert np.abs(np.array(s["ocupacion_pct"]) - oro.ocupacion_pct.to_numpy()).max() < 0.006     # redondeo a 2 decimales
    assert s["cuartos_disponibles"] == oro.cuartos_disponibles.tolist()


def test_faltantes_explicitos_sin_imputar(salidas):
    d = _j(salidas, "series_destinos.json")
    mexi = d["series"]["mexicali"]
    j = d["periodos"].index("2020-03")
    assert mexi["bandera"][j] == 2 and mexi["estadia_promedio"][j] is None and mexi["ocupacion_pct"][j] is not None
    assert sum(b == 2 for s in d["series"].values() for b in s["bandera"]) == 1          # un solo valor faltante conocido
    fuerte = d["series"]["el-fuerte"]
    assert sum(b == 1 for b in fuerte["bandera"]) == 108 - 95
    for k, v in fuerte.items():
        if k != "bandera":
            assert all(x is None for x, b in zip(v, fuerte["bandera"]) if b == 1), k


def test_ranking_excluye_anios_incompletos_del_destino_con_meses_faltantes(salidas):
    c = _j(salidas, "comparador.json")["destinos"]
    fuerte = c["el-fuerte"]
    for j, n in enumerate(fuerte["meses_con_dato"]):
        if n != 12:
            assert fuerte["ranking"][j] is None and fuerte["ocupacion_pct"][j] is None
    assert max(n for n in c["manzanillo"]["n_ranking"]) == 64 and 63 in c["manzanillo"]["n_ranking"]


def test_cifras_clave_validadas_de_manzanillo(salidas):
    c = _j(salidas, "comparador.json")
    m = c["destinos"]["manzanillo"]
    assert m["ocupacion_pct"][-1] == pytest.approx(54.72, abs=0.006)
    assert (m["ranking"][-1], m["n_ranking"][-1]) == (30, 63)
    assert (m["ranking_playa"][-1], m["n_ranking_playa"][-1]) == (11, 19)
    assert m["cambio_2019_2024_pp"] == pytest.approx(8.27, abs=0.006)
    assert c["resumen_nacional"]["mediana_cambio_2019_2024_pp"] == pytest.approx(1.23, abs=0.006)
    assert m["crecimiento_cuartos_pct_2016_2024"] == pytest.approx(27.84, abs=0.006)
    assert m["pct_no_residentes_2024"] == pytest.approx(6.95, abs=0.006)


# ---------------------------------------------------------------- determinismo y contrato
def test_exportacion_es_determinista_byte_a_byte(raiz_congelada, salidas, tmp_path):
    otra = ew.exportar(raiz_congelada, tmp_path / "s1")
    otra2 = ew.exportar(raiz_congelada, tmp_path / "s2")
    assert set(otra) == set(ew.ARCHIVOS) == set(salidas)
    for n in ew.ARCHIVOS:
        assert otra[n] == otra2[n] == salidas[n], n
        assert (tmp_path / "s1" / n).read_bytes() == (tmp_path / "s2" / n).read_bytes() == salidas[n], n


def test_meta_usa_la_fecha_de_corte_no_la_hora_actual(salidas):
    m = _j(salidas, "meta.json")
    assert m["generado_utc"] == "2026-11-30T00:00:00Z"
    assert m["esquema_version"] == "1.0.0" and "2024-12" in json.dumps(m["corte"])


def test_tamanos_menores_a_1_mb(salidas):
    grandes = {n: len(b) for n, b in salidas.items() if len(b) >= ew.LIMITE_BYTES}
    assert not grandes, f"exceden 1 MB (documentar en meta.json): {grandes}"
    assert _j(salidas, "meta.json")["tamanos"]["excede_1mb"] == []


def test_pronostico_historico_rotulado_y_separado_del_observado(salidas):
    p = _j(salidas, "pronostico_manzanillo.json")
    assert "histórico" in p["aviso"] and "no es una predicción" in p["aviso"].lower().replace("No es", "no es")
    assert p["observado"]["periodos"][-1] == "2024-12" and p["proyeccion_2025_2027"]["periodos"][0] == "2025-01"
    assert p["proyeccion_2025_2027"]["tipo"] == "pronostico_historico"
    assert [e["especificacion"] for e in p["errores_modelos_2024"] if e["elegido"]] == ["SARIMA(1,1,1)(0,1,1)12 + d_covid"]


def test_ecosistema_no_disponible_y_calidad_no_declara_el_sello(salidas):
    assert _j(salidas, "ecosistema.json")["disponible"] is False
    q = _j(salidas, "calidad.json")
    assert q["sello_tdl"]["obtenido"] is False and q["disponibilidad"]["estado"] == "no_cumple"
    assert q["disponibilidad"]["ventana_14_dias"]["tasa"] == pytest.approx(0.4375)
    assert {f["tipo"] for f in q["proyeccion"]["filas"]} == {"REAL", "ESCENARIO"}


def test_resultados_identicos_con_una_captura_extra_en_la_bitacora(raiz_congelada, salidas, tmp_path):
    """Una captura exitosa posterior al corte no puede cambiar ni romper la exportación."""
    r = tmp_path / "raiz"
    shutil.copytree(raiz_congelada, r)
    bit = r / "calidad" / "bitacora_capturas.jsonl"
    extra = {"disparador": "schedule", "ejecucion": "20261202T150000Z", "fuente": "denue", "github_run_id": "99999999999", "inicio_utc": "2026-12-02T15:00:00+00:00",
             "fin_utc": "2026-12-02T15:00:30+00:00", "fecha_local": "2026-12-02", "resultado": "exito"}
    bit.write_text(bit.read_text(encoding="utf-8") + json.dumps(extra) + "\n", encoding="utf-8")
    assert ew.exportar(r, escribir=False) == salidas


# ---------------------------------------------------------------- privacidad
def test_ningun_archivo_contiene_coordenadas_clee_ni_nombres(salidas):
    for n, b in salidas.items():
        t = b.decode("utf-8").lower()
        for p in ew.PALABRAS_PROHIBIDAS:
            assert p not in t, f"{n} contiene «{p}»"


def test_celdas_suprimidas_no_revelan_conteo_densidad_ni_personal(salidas):
    geo = _j(salidas, "oferta_ageb.geojson")
    supr = [f["properties"] for f in geo["features"] if f["properties"]["suprimida"]]
    assert len(supr) == 22
    for p in supr:
        assert p["n_establecimientos"] is None and p["establecimientos_por_km2"] is None and p["rango"] == "1-2"
    for f in geo["features"]:
        p = f["properties"]
        assert set(p) == {"cvegeo", "tipo_ageb", "area_km2", "rango", "n_establecimientos", "establecimientos_por_km2", "suprimida"}
        if not p["suprimida"]:
            assert p["n_establecimientos"] in (0, *range(3, 10 ** 4))        # nunca 1 ni 2 en una celda visible


def test_fuerza_bruta_las_celdas_suprimidas_no_se_recuperan(salidas):
    geo = _j(salidas, "oferta_ageb.geojson")
    res = _j(salidas, "oferta_resumen.json")
    celdas = [f["properties"] for f in geo["features"]]
    posibles = ew.valores_factibles(celdas, res["total_establecimientos"])
    assert len(posibles) == 22
    for cve, v in posibles.items():
        assert v == [1, 2], (cve, v)          # ambos valores siguen siendo compatibles con todo lo publicado


def test_la_fuerza_bruta_detecta_una_supresion_recuperable():
    celdas = [{"cvegeo": "a", "n_establecimientos": 5, "rango": "3-5"}, {"cvegeo": "b", "n_establecimientos": None, "rango": "1-2"}]
    assert ew.valores_factibles(celdas, 6) == {"b": [1]}                # total 6 con una sola oculta: se recuperaría
    assert ew.valores_factibles(celdas, None) == {"b": [1, 2]}


def test_el_total_se_retira_si_permitiera_recuperar_una_celda(raiz_congelada, tmp_path):
    r = tmp_path / "raiz"
    shutil.copytree(raiz_congelada, r)
    csv = r / ew.ENTRADAS["oferta_ageb"]
    df = pd.read_csv(csv, dtype=str, keep_default_na=False)
    oculta = df.index[df.n_establecimientos == ""]
    df = df.drop(oculta[1:])                                # queda una sola celda suprimida: el total la delataría
    df.to_csv(csv, index=False)
    pol = r / ew.ENTRADAS["poligonos"]
    g = json.loads(pol.read_text(encoding="utf-8"))
    g["features"] = [f for f in g["features"] if f["properties"]["cvegeo"] in set(df.cvegeo)]
    pol.write_text(json.dumps(g), encoding="utf-8")
    meta = json.loads((r / ew.ENTRADAS["oferta_ageb_meta"]).read_text(encoding="utf-8"))
    meta["establecimientos_con_ageb"] = 106 + 1
    (r / ew.ENTRADAS["oferta_ageb_meta"]).write_text(json.dumps(meta), encoding="utf-8")
    s = ew.exportar(r, escribir=False)
    assert json.loads(s["oferta_resumen.json"])["total_establecimientos"] is None
    assert json.loads(s["oferta_resumen.json"])["concentracion"]["establecimientos_en_celdas_suprimidas"] is None


def test_concentracion_solo_con_celdas_no_suprimidas(salidas):
    c = _j(salidas, "oferta_resumen.json")["concentracion"]
    assert c["n_agebs_base"] == 19 and c["establecimientos_base"] == 106 and "aviso" in c
    assert 0 < c["gini"] < 1 and 0 < c["hhi"] <= 10000


def test_gini_y_hhi_valores_conocidos():
    assert ew.gini([5, 5, 5, 5]) == pytest.approx(0.0)
    assert ew.gini([0, 0, 0, 10]) == pytest.approx(0.75)


# ---------------------------------------------------------------- validadores
def test_los_validadores_rechazan_incumplimientos(salidas):
    d = _j(salidas, "destinos.json")
    d["destinos"].pop()
    with pytest.raises(ew.ErrorContrato):
        ew.validar_destinos(d)
    s = _j(salidas, "series_destinos.json")
    s["series"]["manzanillo"]["cuartos_disponibles"][3] = 0
    with pytest.raises(ew.ErrorContrato, match="denominador"):
        ew.validar_series(s, set(s["series"]))
    p = _j(salidas, "pronostico_manzanillo.json")
    p["aviso"] = "pronóstico"
    with pytest.raises(ew.ErrorContrato):
        ew.validar_pronostico(p)
    geo = _j(salidas, "oferta_ageb.geojson")
    res = _j(salidas, "oferta_resumen.json")
    for f in geo["features"]:
        if f["properties"]["suprimida"]:
            f["properties"]["n_establecimientos"] = 1
            break
    with pytest.raises(ew.ErrorContrato, match="revela"):
        ew.validar_oferta(geo, res)
    with pytest.raises(ew.ErrorContrato):
        ew.validar_ecosistema({"disponible": True})
    with pytest.raises(ew.ErrorContrato, match="privacidad|RNF"):
        ew.validar_privacidad('{"x": "Latitud"}'.encode(), "x.json")


def test_cli_escribe_los_archivos_y_devuelve_cero(raiz_congelada, tmp_path):
    assert ew.main(["--raiz", str(raiz_congelada), "--salida", str(tmp_path / "out")]) == 0
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == sorted(ew.ARCHIVOS)


def test_los_archivos_versionados_en_web_cumplen_el_contrato():
    """Los archivos ya publicados en web/public/data pasan los validadores (sin recalcular; independiente de capturas)."""
    d = RAIZ / "web" / "public" / "data"
    if not d.is_dir():
        pytest.skip("web/public/data no existe")
    destinos = json.loads((d / "destinos.json").read_text(encoding="utf-8"))
    ids = {x["id"] for x in destinos["destinos"]}
    ew.validar_destinos(destinos)
    ew.validar_series(json.loads((d / "series_destinos.json").read_text(encoding="utf-8")), ids)
    ew.validar_comparador(json.loads((d / "comparador.json").read_text(encoding="utf-8")), ids)
    ew.validar_pronostico(json.loads((d / "pronostico_manzanillo.json").read_text(encoding="utf-8")))
    ew.validar_oferta(json.loads((d / "oferta_ageb.geojson").read_text(encoding="utf-8")), json.loads((d / "oferta_resumen.json").read_text(encoding="utf-8")))
    ew.validar_calidad(json.loads((d / "calidad.json").read_text(encoding="utf-8")))
    for p in d.iterdir():
        ew.validar_privacidad(p.read_bytes(), p.name)
        assert p.stat().st_size < ew.LIMITE_BYTES
