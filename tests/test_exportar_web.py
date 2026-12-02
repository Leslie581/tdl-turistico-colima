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
             "actions": FIX_CAL / "ejecuciones_actions.json",
             "oferta_hospedaje": FIX_E4 / "manzanillo_oferta_hospedaje.csv",
             "ampliado": FIX_E4 / "ampliado_viajes" / "ecosistema_turistico_ageb.csv",
             "ampliado_procedencia": FIX_E4 / "ampliado_viajes" / "procedencia.json"}
    for k, rel in ew.ENTRADAS.items():
        destino = r / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(sobre.get(k, RAIZ / rel), destino)
    ficha = Path(str(ew.ENTRADAS["base70"]) + ".meta.json")          # la plata verifica el SHA-256 contra su ficha
    shutil.copy(RAIZ / ficha, r / ficha)
    shutil.copy(FIX_CAL / "bitacora_capturas.jsonl", r / "calidad" / "bitacora_capturas.jsonl")
    (r / "data" / "bronce" / "denue" / "2026-11-30").mkdir(parents=True)
    dia = r / "data" / "bronce" / "denue" / "2026-12-01"
    dia.mkdir(parents=True)
    filas, _, _ = _bronce_sintetico(FIX_E4 / "manzanillo_oferta_hospedaje.csv")
    (dia / "20261201T000000Z_02_BuscarAreaAct.json").write_text(json.dumps(filas), encoding="utf-8")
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
    assert m["esquema_version"] == "1.4.0" and "2024-12" in json.dumps(m["corte"])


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


def test_ecosistema_del_piloto_publica_solo_totales_que_no_revelan_celdas(salidas):
    e = _j(salidas, "ecosistema.json")
    assert e["disponible"] is True and e["piloto"] is True and e["procedencia"]["github_run_id"] == "46936903729"
    c = {x["scian"]: x for x in e["clases"]}
    assert c["561510"]["establecimientos"] == 11 and (c["561510"]["minimo"], c["561510"]["maximo"]) == (9, 18)
    assert c["561520"]["establecimientos"] is None and c["561520"]["motivo_sin_total"]          # un total de 1 con una sola celda la revelaría
    assert c["561590"]["establecimientos"] == 0
    x = e["cruce_hospedaje"]
    assert (x["agebs_con_hospedaje"], x["con_hospedaje_y_servicios"], x["con_servicios_sin_hospedaje"]) == (x["con_hospedaje_y_servicios"] + x["con_hospedaje_sin_servicios"], 9, 0)
    assert e["grupos_capturados"] == ["viajes"] and set(e["grupos_pendientes"]) == {"restaurantes", "recreacion", "transporte", "cultura"}
    assert e["grupos"][0]["establecimientos"] is None and (e["grupos"][0]["minimo"], e["grupos"][0]["maximo"]) == (12, 13)
    assert "clee" not in json.dumps(e).lower() and "latitud" not in json.dumps(e).lower()


def test_ecosistema_sin_piloto_o_con_agregado_alterado(tmp_path, raiz_congelada):
    r = tmp_path / "r"
    shutil.copytree(raiz_congelada, r)
    (r / ew.ENTRADAS["ampliado"]).write_text((r / ew.ENTRADAS["ampliado"]).read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ew.ErrorContrato, match="SHA-256"):
        ew.construir_ecosistema(r)
    (r / ew.ENTRADAS["ampliado"]).unlink()
    assert ew.construir_ecosistema(r)["disponible"] is False


def test_calidad_no_declara_el_sello(salidas):
    q = _j(salidas, "calidad.json")
    assert q["sello_tdl"]["obtenido"] is False and q["disponibilidad"]["estado"] == "no_cumple"
    assert q["disponibilidad"]["ventana_14_dias"]["tasa"] == pytest.approx(0.4375)
    assert {f["tipo"] for f in q["proyeccion"]["filas"]} == {"REAL", "ESCENARIO"}


def test_una_captura_extra_solo_actualiza_el_seguimiento_del_sello(raiz_congelada, salidas, tmp_path):
    """Una captura exitosa posterior al corte no puede cambiar ni romper la exportación."""
    r = tmp_path / "raiz"
    shutil.copytree(raiz_congelada, r)
    bit = r / "calidad" / "bitacora_capturas.jsonl"
    extra = {"disparador": "schedule", "ejecucion": "20261202T150000Z", "fuente": "denue", "github_run_id": "99999999999", "inicio_utc": "2026-12-02T15:00:00+00:00",
             "fin_utc": "2026-12-02T15:00:30+00:00", "fecha_local": "2026-12-02", "resultado": "exito"}
    bit.write_text(bit.read_text(encoding="utf-8") + json.dumps(extra) + "\n", encoding="utf-8")
    otra = ew.exportar(r, escribir=False)
    # Todo lo histórico queda igual; solo el seguimiento del Sello (y el meta que lo resume) se recalcula con la captura nueva
    fijos = [n for n in salidas if n not in ("calidad.json", "meta.json")]
    assert {n: otra[n] for n in fijos} == {n: salidas[n] for n in fijos}
    viejo, nuevo = json.loads(salidas["calidad.json"]), json.loads(otra["calidad.json"])
    assert nuevo["disponibilidad"] == viejo["disponibilidad"]
    assert nuevo["seguimiento_sello"]["corte"] == "2026-12-02" and viejo["seguimiento_sello"]["corte"] == "2026-11-30"
    assert nuevo["seguimiento_sello"]["ultima_captura_exitosa_utc"] == "2026-12-02T15:00:00+00:00"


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
    (r / ew.ENTRADAS["ampliado"]).unlink()                  # el piloto se cruza con todas las AGEB; aquí se quitaron AGEB a propósito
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
    ew.validar_categorias(json.loads((d / "categorias_hotel.json").read_text(encoding="utf-8")))
    ew.validar_descomposicion(json.loads((d / "descomposicion.json").read_text(encoding="utf-8")))
    ew.validar_oferta_perfil(json.loads((d / "oferta_perfil.json").read_text(encoding="utf-8")))
    ew.validar_playa_ciudades(json.loads((d / "playa_ciudades.json").read_text(encoding="utf-8")))
    eco = json.loads((d / "ecosistema.json").read_text(encoding="utf-8"))
    mun = json.loads((d / "municipios_colima.json").read_text(encoding="utf-8"))
    ew.validar_ecosistema(eco)
    ew.validar_municipios(mun)
    ew.validar_cruce_privacidad(mun, eco)
    for p in d.iterdir():
        ew.validar_privacidad(p.read_bytes(), p.name)
        assert p.stat().st_size < ew.LIMITE_BYTES


# ---------------------------------------------------------------- E4: categoría, perfil de oferta, playa frente a ciudades
def test_categorias_recomponen_la_ocupacion_total_y_dejan_vacios_los_anios_incompletos(salidas, plata_y_mensual):
    plata, mensual = plata_y_mensual
    cat = _j(salidas, "categorias_hotel.json")
    anual = ind.agregar_anual(mensual).set_index(["centro", "anio"])
    d = ind.solo_categorias(plata)
    for centro, clave in (("Manzanillo", "manzanillo"), ("Colima", "colima")):
        dest = cat["destinos"][clave]
        for i, y in enumerate(ind.ANIOS):
            if bool(anual.loc[(centro, y), "completo"]):
                assert dest["ocupacion_total_pct"][i] == pytest.approx(anual.loc[(centro, y), "ocupacion_pct"], abs=0.006)
            for c in ind.CATEGORIAS:
                g = d[(d.centro == centro) & (d.categoria == c) & (d.periodo.str[:4] == str(y))]
                v = dest["categorias"][c]["ocupacion_pct"][i]
                if g.periodo.nunique() == 12:
                    esperado = 100 * (g.cuartos_ocupados_residentes + g.cuartos_ocupados_no_residentes).astype(float).sum() / g.cuartos_disponibles.astype(float).sum()
                    assert v == pytest.approx(esperado, abs=0.006)
                else:
                    assert v is None, (centro, c, y)
    # Colima: 5 estrellas solo reporta los primeros meses; nunca se publica un año incompleto
    assert cat["destinos"]["colima"]["categorias"]["5 estrellas"]["ocupacion_pct"][1:] == [None] * 8


def _bronce_sintetico(csv_oferta: Path) -> tuple:
    """Bronce DENUE sintético coherente con la tabla del oro congelada: cada celda suprimida toma un valor verdadero (1 o 2)."""
    df = pd.read_csv(csv_oferta, dtype={"scian_clase": str, "rango_establecimientos": str})
    verdaderos = iter([2, 2, 2, 2, 1, 1, 1])
    filas, verdad = [], []
    for r in df.itertuples():
        n = int(r.establecimientos) if not pd.isna(r.establecimientos) else next(verdaderos)
        verdad.append(n)
        filas += [{"Clase_actividad": r.clase_actividad, "Estrato": r.estrato} for _ in range(n)]
    anios = [("2010-06", 70), ("2012-03", 13), ("2016-05", 15), ("2021-01", 5), ("2024-02", 29), ("2026-04", 2)]
    fechas = [f for f, k in anios for _ in range(k)]
    assert len(fechas) == len(filas) == 134
    for i, (f, fe) in enumerate(zip(filas, fechas)):
        f["CLEE"], f["Fecha_Alta"] = f"SINT{i:05d}", fe
    return filas, verdad, df


def test_perfil_de_oferta_no_expone_celdas_de_1_o_2_ni_permite_reconstruirlas(raiz_congelada, salidas):
    o = _j(salidas, "oferta_perfil.json")
    filas, verdad, df = _bronce_sintetico(FIX_E4 / "manzanillo_oferta_hospedaje.csv")
    assert o["total_establecimientos"] == 134
    cruce = o["cruce_clase_estrato"]
    assert len(cruce) == len(df)
    for c in cruce:
        assert c["establecimientos"] is None or c["establecimientos"] >= ew.UMBRAL_CELDA          # nunca 1 o 2
        assert (c["establecimientos"] is None) == (c["rango"] is not None)
    # Fuerza bruta: con el total publicado, cada celda suprimida admite al menos 2 valores
    sonda = [{"cvegeo": str(i), "n_establecimientos": None if pd.isna(r.establecimientos) else int(r.establecimientos), "rango": str(r.rango_establecimientos)}
             for i, r in enumerate(df.itertuples())]
    assert all(len(v) >= 2 for v in ew.valores_factibles(sonda, o["total_establecimientos"]).values())
    # Los intervalos por estrato y por clase contienen el valor verdadero
    real_e, real_c = {}, {}
    for r, v in zip(df.itertuples(), verdad):
        real_e[r.estrato] = real_e.get(r.estrato, 0) + v
        real_c[r.clase_actividad] = real_c.get(r.clase_actividad, 0) + v
    for f in o["por_estrato"]:
        assert f["minimo"] <= real_e[f["estrato"]] <= f["maximo"]
    for f in o["por_clase"]:
        assert f["minimo"] <= real_c[f["clase"]] <= f["maximo"]
    assert "clee" not in json.dumps(o).lower() and "latitud" not in json.dumps(o).lower()


def test_incorporacion_al_directorio_fusiona_periodos_pequenos_y_no_se_llama_apertura(salidas):
    inc = _j(salidas, "oferta_perfil.json")["incorporacion_al_directorio"]
    per = {p["periodo"]: p["establecimientos"] for p in inc["periodos"]}
    assert sum(per.values()) == 134 and all(n >= ew.UMBRAL_CELDA for n in per.values())
    assert per["hasta 2010"] == 70 and per["2023 a 2026"] == 31          # los 2 registros de 2025-2026 se fusionan con el periodo anterior
    assert inc["anio_con_mas_altas"] == {"anio": 2010, "establecimientos": 70, "pct": 52.2}
    assert "no su fecha de apertura" in inc["significado"] and any("supervivencia" in x for x in inc["limitaciones"])


def test_agrupar_altas_fusiona_con_el_vecino_y_con_el_anterior_si_es_el_ultimo():
    g = ew._agrupar_altas([2010] * 5 + [2012] * 4 + [2026] * 2)
    assert all(x[3] == 0 or x[3] >= ew.UMBRAL_CELDA for x in g) and sum(x[3] for x in g) == 11
    with pytest.raises(ew.ErrorContrato):
        ew._agrupar_altas([2010, 2030])


def test_bronce_con_total_que_revela_una_celda_se_rechaza(tmp_path, raiz_congelada):
    r = tmp_path / "r"
    shutil.copytree(raiz_congelada, r)
    arch = next((r / "data" / "bronce" / "denue" / "2026-12-01").glob("*_BuscarAreaAct.json"))
    filas = json.loads(arch.read_text(encoding="utf-8"))
    arch.write_text(json.dumps(filas[:-4]), encoding="utf-8")         # el total ya no es compatible con 2 valores por celda suprimida
    with pytest.raises(ew.ErrorContrato):
        ew.construir_oferta_perfil(r)


def test_playa_ciudades_usa_solo_destinos_completos_y_pesa_playa(salidas, plata_y_mensual):
    _, mensual = plata_y_mensual
    anual = ind.agregar_anual(mensual)
    cov = ind.cobertura(mensual)
    p = _j(salidas, "playa_ciudades.json")
    a = anual[(anual.anio == 2024) & anual.completo].merge(cov[["centro", "tipo_centro"]], on="centro")
    playa, ciu = a[a.tipo_centro == "Centros de Playa"], a[a.tipo_centro == "Ciudades"]
    assert p["grupos"]["Centros de Playa"]["n_destinos"][8] == len(playa) and p["grupos"]["Ciudades"]["n_destinos"][8] == len(ciu)
    esperado = 100 * playa.cuartos_disponibles.sum() / (playa.cuartos_disponibles.sum() + ciu.cuartos_disponibles.sum())
    assert p["peso_playa_pct"]["cuartos_disponibles"][8] == pytest.approx(esperado, abs=0.006)


def test_parecidos_a_manzanillo_son_deterministas_y_no_incluyen_a_manzanillo(salidas):
    m = _j(salidas, "multivariado.json")
    par = m["parecidos_a_manzanillo"]
    assert len(par) == 5 and all(x["centro"] != "Manzanillo" for x in par)
    assert [x["distancia"] for x in par] == sorted(x["distancia"] for x in par)


def test_escenario_de_estres_es_analogia_rotulada_y_reproducible(salidas, plata_y_mensual):
    _, mensual = plata_y_mensual
    e = _j(salidas, "escenario_estres.json")
    assert e["tipo"] == "ESCENARIO"
    g = mensual[mensual.centro == "Manzanillo"].set_index("periodo")
    t = e["destinos"]["manzanillo"]["trayectoria"]
    assert [x["analogo"] for x in t][0] == "2020-03" and len(t) == 16
    abril = t[1]                                                         # 2020-04 frente a 2019-04, aplicado a 2024-04
    esperado = g.loc["2024-04", "ocupacion_pct"] * g.loc["2020-04", "ocupacion_pct"] / g.loc["2019-04", "ocupacion_pct"]
    assert abril["escenario_pct"] == pytest.approx(esperado, abs=0.006)
    assert e["destinos"]["manzanillo"]["minimo_pct"] == min(x["escenario_pct"] for x in t)


def test_comparacion_municipal_sin_datos_declara_su_motivo_y_con_datos_no_expone_celdas(salidas, tmp_path, raiz_congelada):
    assert _j(salidas, "municipios_colima.json")["disponible"] is False
    r = tmp_path / "r"
    shutil.copytree(raiz_congelada, r)
    base = r / "data" / "ampliado"
    filas = ["fecha_referencia,municipio_clave,municipio,grupo,n_establecimientos,rango"]
    for i in range(1, 11):
        filas += [f"2026-12-02,06{i:03d},M{i},hospedaje,{5 + i},", f"2026-12-02,06{i:03d},M{i},viajes,,1-2"]
    (base / "comparacion_municipios.csv").write_text("\n".join(filas) + "\n", encoding="utf-8", newline="\n")
    sha = ew.sha256_bytes((base / "comparacion_municipios.csv").read_bytes())
    (base / "procedencia_municipios.json").write_text(json.dumps({"fecha_referencia": "2026-12-02", "github_run_id": "1", "ejecucion": "x", "sha256_csv": sha}), encoding="utf-8")
    m = ew.construir_municipios(r)
    ew.validar_municipios(m)
    assert m["disponible"] is True and len(m["municipios"]) == 10 and m["municipios"][6]["es_manzanillo"]
    assert all(v["establecimientos"] is None for x in m["municipios"] for k, v in x["grupos"].items() if k == "viajes")


def test_la_comparacion_municipal_no_revela_clases_protegidas_del_ecosistema():
    eco = {"disponible": True, "grupos": [{"grupo": "recreacion", "establecimientos": None, "minimo": 4, "maximo": 5},
                                          {"grupo": "restaurantes", "establecimientos": 1680, "minimo": 1680, "maximo": 1680}]}
    mun = {"disponible": True, "municipios": [{"nombre": "Manzanillo", "es_manzanillo": True,
                                               "grupos": {"recreacion": {"establecimientos": 4, "rango": None}, "restaurantes": {"establecimientos": 1680, "rango": None}}}]}
    with pytest.raises(ew.ErrorContrato):
        ew.validar_cruce_privacidad(mun, eco)
    ew.armonizar_municipios(mun, eco)
    g = mun["municipios"][0]["grupos"]
    assert g["recreacion"] == {"establecimientos": None, "rango": "4 a 5"} and g["restaurantes"]["establecimientos"] == 1680
    ew.validar_cruce_privacidad(mun, eco)


def test_capacidad_del_anuario_suma_los_totales_publicados_y_no_promedia_grupos_pequenos(salidas):
    c = _j(salidas, "capacidad_alojamiento.json")
    assert c["fecha_corte"] == "2021-12-31" and c["participacion_manzanillo_pct"] == 58.5
    m = c["ambitos"]["Manzanillo"]
    assert (m["cuartos"], m["establecimientos"]) == (5406, 119)
    for dim in ("tipo", "categoria"):
        assert sum(x["cuartos"] for x in m[dim]) == 5406 and sum(x["establecimientos"] for x in m[dim]) == 119
    camp = next(x for x in m["tipo"] if x["valor"].startswith("Campamentos"))
    assert camp["promedio_cuartos"] is None                     # 0 establecimientos: sin promedio
    assert "no es contemporáneo" in c["aviso_temporal"]


def test_seguimiento_del_sello_se_calcula_con_la_bitacora_y_no_fija_la_fecha(salidas):
    q = _j(salidas, "calidad.json")
    s = q["seguimiento_sello"]
    assert s["corte"] == "2026-11-30" and s["ventana_14_dias"]["tasa"] == pytest.approx(0.4375)
    assert s["escenario"]["fecha_estimada_95"] == s["escenario"]["filas"][-1]["fecha"] and s["escenario"]["filas"][-1]["cumple"]
    assert all(f["tipo"] == "ESCENARIO" for f in s["escenario"]["filas"]) and all(h["tipo"] == "REAL" for h in s["historia"])
    assert s["horarios_programados_utc"] == ["13:17", "19:17"]
    crit = {c["n"]: c["estado"] for c in q["criterios_sello"]}
    assert crit[1] == "no_cumple" and crit[6] == "parcial" and q["sello_tdl"]["obtenido"] is False


def test_un_dia_mas_de_bitacora_mueve_la_fecha_estimada(tmp_path):
    from pipeline.proyeccion_recuperacion import proyectar
    from datetime import date
    base = [{"dia": date(2026, 11, 30), "resultado": "fallo", "disparador": "schedule"}]
    a = proyectar(base, date(2026, 11, 30))["fecha_cumplimiento"]
    b = proyectar(base + [{"dia": date(2026, 12, 1), "resultado": "fallo", "disparador": "schedule"}], date(2026, 12, 1))["fecha_cumplimiento"]
    assert a == "2026-12-14" and b == "2026-12-15"
