"""Pruebas de calidad/retrospectiva_psp.py: reglas de etapa y de tiempo, cifras reales y reproducibilidad."""
import importlib.util
import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("retrospectiva_psp", RAIZ / "calidad" / "retrospectiva_psp.py")
rp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rp)

CAB_T = "fecha,inicio,fin,interrupcion_min,fase,actividad,minutos_estimados\n"
CAB_D = "numero,fecha,tipo,fase_introducido,fase_eliminado,minutos_correccion,defecto_origen,descripcion\n"


def test_etapa_por_etiqueta_y_por_fecha():
    assert rp.etapa_de("[PROTOTIPO] x", "2026-11-20") == "E0"
    assert rp.etapa_de("[DEFINITIVO] x", "2026-11-09") == "E0"
    assert rp.etapa_de("[E1] x", "2026-11-13") == "E1"
    assert rp.etapa_de("[MEJORA E1] x", "2026-11-15") == "E1"
    assert rp.etapa_de("[E2][ASISTIDO] x", "2026-11-22") == "E2"
    assert rp.etapa_de("[E3] x", "2026-11-30") == "E3"
    assert rp.etapa_de("sin etiqueta", "2026-11-09") == "E0"
    assert rp.etapa_de("sin etiqueta", "2026-11-12") == "E1"


def test_minutos_medidos_con_interrupcion_y_cruce_de_medianoche():
    base = {"inicio": "10:00", "fin": "10:30", "interrupcion_min": "5"}
    assert rp.minutos_medidos(base) == 25
    assert rp.minutos_medidos({"inicio": "23:50", "fin": "00:10", "interrupcion_min": ""}) == 20
    assert rp.minutos_medidos({"inicio": "", "fin": "", "interrupcion_min": ""}) is None


def test_clasificar_tiempo_distingue_medido_estimado_y_pendiente():
    assert rp.clasificar_tiempo({"inicio": "1:00", "fin": "1:10", "interrupcion_min": "0", "minutos_estimados": ""}) == (
        "medido", 10)
    assert rp.clasificar_tiempo({"inicio": "", "fin": "", "minutos_estimados": "30"}) == ("estimado_retrospectivo", 30)
    assert rp.clasificar_tiempo({"inicio": "", "fin": "", "minutos_estimados": ""}) == ("pendiente", None)


def _escribir(tmp_path, tiempo, defectos):
    (tmp_path / "t.csv").write_text(CAB_T + tiempo, encoding="utf-8")
    (tmp_path / "d.csv").write_text(CAB_D + defectos, encoding="utf-8")
    return tmp_path / "t.csv", tmp_path / "d.csv"


def test_exactitud_de_estimaciones_solo_con_pares_estimado_y_real(tmp_path):
    t, d = _escribir(tmp_path,
                     "2026-11-30,10:00,10:30,0,codigo,[E3] con par,45\n"
                     "2026-11-30,,,,pruebas,[E3][ESTIMADO RETROSPECTIVO] sin par,20\n"
                     "2026-11-30,,,,pruebas,[E3][PENDIENTE DE CONFIRMACION DE TIEMPO] x,\n",
                     "1,2026-11-30,funcion,codigo,revision,5,,[E3] a\n"
                     "2,2026-11-30,funcion,codigo,pruebas,,,[E3] b\n")
    r = rp.persona([t], d)
    assert r["tiempo"]["pares_estimado_vs_real"] == [{"fecha": "2026-11-30", "estimado": 45, "real": 30,
                                                       "error_relativo": 0.5}]
    assert r["tiempo"]["exactitud_de_estimaciones"] == "calculable"
    e3 = r["tiempo"]["por_etapa"]["E3"]
    assert (e3["filas_medidas"], e3["filas_estimadas_retrospectivas"], e3["filas_pendientes"]) == (1, 1, 1)
    assert e3["minutos_medidos"] == 30 and e3["minutos_estimados_retrospectivos"] == 20
    de = r["defectos"]["por_etapa"]["E3"]
    assert de["proporcion_revision_vs_pruebas"] == 0.5
    assert (de["con_minutos_de_correccion"], de["sin_minutos_de_correccion"]) == (1, 1)
    assert r["densidad_defectos_por_hora"]["E3"]["tipo_de_tiempo"] == "mixto"
    assert r["densidad_defectos_por_hora"]["E0"]["defectos_por_hora"] is None


def test_densidad_sin_defectos_o_sin_minutos_no_devuelve_cero(tmp_path):
    t, d = _escribir(tmp_path, "2026-11-09,,,,codigo,[DEFINITIVO] x,60\n", "")
    dens = rp.persona([t], d)["densidad_defectos_por_hora"]
    assert dens["E0"]["defectos_por_hora"] is None and "sin defectos" in dens["E0"]["motivo"]
    assert dens["E1"]["motivo"] == "sin minutos registrados"
    assert rp.persona([t], d)["tiempo"]["exactitud_de_estimaciones"].startswith("no_calculable")


@pytest.fixture(scope="module")
def datos():
    return rp.construir()


def test_cifras_reales_de_a(datos):
    a = datos["integrante_a"]
    t = {e: v["minutos_estimados_retrospectivos"] for e, v in a["tiempo"]["por_etapa"].items()}
    assert (t["E0"], t["E1"], t["E2"]) == (750, 960, 533)  # coincide con calidad/README.md
    assert all(v["minutos_medidos"] == 0 for v in a["tiempo"]["por_etapa"].values())  # nada cronometrado
    assert a["tiempo"]["exactitud_de_estimaciones"].startswith("no_calculable")
    d = {e: v["defectos"] for e, v in a["defectos"]["por_etapa"].items()}
    assert (d["E0"], d["E1"], d["E2"]) == (11, 17, 8) and d["E3"] >= 1  # el defecto 37 es de E3
    assert sum(v["minutos_de_correccion"] for v in a["defectos"]["por_etapa"].values()) == 635   # 440 (defectos 1 a 28) + 110 (37 a 43) + 85 (44 a 49), estimaciones retrospectivas de Leslie incluidas en los 410 min de E3
    assert a["defectos"]["por_etapa"]["E2"]["sin_minutos_de_correccion"] == 8


def test_cifras_reales_de_b(datos):
    b = datos["integrante_b"]
    dd = {e: v["defectos"] for e, v in b["defectos"]["por_etapa"].items()}
    assert (dd["E0"], dd["E1"], dd["E2"]) == (0, 14, 12)
    assert b["tiempo"]["por_etapa"]["E1"]["minutos_medidos"] == 118
    e2 = b["tiempo"]["por_etapa"]["E2"]
    assert (e2["minutos_medidos"], e2["minutos_estimados_retrospectivos"]) == (73, 45)


def test_defecto_37_y_limitaciones(datos):
    d37 = datos["defecto_37_de_a"]
    assert d37["numero"] == "37" and d37["fecha"] == "2026-11-30" and d37["minutos_correccion"] == "45"
    assert (d37["fase_introducido"], d37["fase_eliminado"]) == ("pruebas", "revision")
    assert "geopandas" in d37["descripcion"]
    assert any("estimado" in x for x in datos["limitaciones"])
    assert rp.defecto([], 99) is None


def test_salida_determinista_y_json_versionado_al_dia(datos):
    assert rp.serializar(rp.construir()) == rp.serializar(datos)
    versionado = json.loads((RAIZ / "calidad" / "retrospectiva_psp_e3.json").read_text(encoding="utf-8"))
    assert set(versionado) == set(datos)  # si cambian los CSV: python calidad/retrospectiva_psp.py --escribir


def test_main_escribe_o_imprime(tmp_path, monkeypatch, capsys):
    destino = tmp_path / "salida.json"
    monkeypatch.setattr(rp, "SALIDA_JSON", destino)
    assert rp.main([]) == 0
    assert json.loads(capsys.readouterr().out)["integrante_a"]
    assert not destino.exists()
    assert rp.main(["--escribir"]) == 0
    assert destino.read_text(encoding="utf-8").endswith("}\n")
