"""Pruebas de la proyección de recuperación de la disponibilidad (escenario, no resultado).

Los datos reales salen de la COPIA CONGELADA tests/fixtures/proyeccion_corte_2026-11-30 (estado del 30-nov hora local, ya con los fallos n.º 31 y 32): la bitácora viva recibe una línea con cada captura y no debe
fijar cifras en estas pruebas (causa de las ejecuciones n.º 31 y 32). Los casos sintéticos no tocan archivos del repositorio.
"""
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from pipeline import proyeccion_recuperacion as pr

RAIZ = Path(__file__).resolve().parent.parent
FIX = RAIZ / "tests" / "fixtures" / "proyeccion_corte_2026-11-30"   # copia del estado conciliado con las ejecuciones n.º 31 y 32
BIT, ACT = FIX / "bitacora_capturas.jsonl", FIX / "ejecuciones_actions.json"
D = date(2026, 12, 1)


def _e(dia, res="exito", disp="schedule"):
    return {"dia": dia, "resultado": res, "disparador": disp}


# ------------------------------------------------------------------ aritmética sintética
def test_con_14_ejecuciones_diarias_el_95_exige_cero_fallos():
    """13/14 = 92.86 % no cumple; 14/14 sí (a mano)."""
    fin = date(2026, 3, 14)
    trece = [_e(fin - timedelta(days=i)) for i in range(1, 14)] + [_e(fin, "fallo")]
    assert pr.ventana(trece, fin)["tasa"] == pytest.approx(13 / 14, abs=1e-4) and 13 / 14 < 0.95
    catorce = [_e(fin - timedelta(days=i)) for i in range(14)]
    assert pr.ventana(catorce, fin) == {"validas": 14, "exitos": 14, "fallos": 0, "tasa": 1.0}


def test_la_ventana_son_14_dias_completos_y_deja_fuera_el_dia_15():
    fin = date(2026, 3, 20)
    ej = [_e(fin - timedelta(days=14), "fallo")] + [_e(fin - timedelta(days=i)) for i in range(14)]
    assert pr.ventana(ej, fin)["fallos"] == 0                      # el fallo de hace 14 días ya salió
    assert pr.ventana(ej, fin - timedelta(days=1))["fallos"] == 1  # un día antes todavía está dentro


def test_sin_ejecuciones_la_tasa_es_none_y_no_cumple():
    assert pr.ventana([], D)["tasa"] is None


def test_un_fallo_el_dia_f_impide_el_cumplimiento_hasta_f_mas_14():
    corte = date(2026, 3, 1)
    reales = [_e(corte - timedelta(days=i)) for i in range(1, 14)]
    assert pr.proyectar(reales + [_e(corte)], corte)["fecha_cumplimiento"] == corte.isoformat()   # ya cumple al corte
    reales.append(_e(corte, "fallo"))                                                           # el fallo del corte
    assert pr.proyectar(reales, corte)["fecha_cumplimiento"] == (corte + timedelta(days=14)).isoformat()
    f = corte + timedelta(days=3)
    r = pr.proyectar(reales, corte, {f: "fallo"})
    assert r["fecha_cumplimiento"] == (f + timedelta(days=14)).isoformat()
    r = pr.proyectar(reales, corte, {f: "fallo_recuperado"})        # el respaldo recupera el día, pero el fallo sigue contando
    assert r["fecha_cumplimiento"] == (f + timedelta(days=14)).isoformat()
    assert [x["tipo"] for x in r["tabla"] if x["fecha"] == f.isoformat()] == ["ESCENARIO"]


def test_las_filas_reales_y_de_escenario_se_marcan_sin_ambiguedad_y_lo_posterior_al_corte_se_ignora():
    corte = date(2026, 3, 1)
    reales = [_e(corte, "fallo"), _e(corte + timedelta(days=5), "fallo")]   # el fallo posterior al corte NO se usa
    r = pr.proyectar(reales, corte)
    assert r["tabla"][0]["tipo"] == "REAL" and all(x["tipo"] == "ESCENARIO" for x in r["tabla"][1:])
    assert r["fecha_cumplimiento"] == (corte + timedelta(days=14)).isoformat()


def test_el_escenario_sin_fin_se_detiene_en_el_limite():
    corte = date(2026, 3, 1)
    mala = {corte + timedelta(days=i): "fallo" for i in range(1, pr.LIMITE_DIAS + 2)}
    r = pr.proyectar([_e(corte, "fallo")], corte, mala)
    assert r["fecha_cumplimiento"] is None and len(r["tabla"]) == pr.LIMITE_DIAS + 1


def test_el_dia_local_usa_utc_menos_6():
    assert pr.dia_local("2026-12-01T03:04:13+00:00") == date(2026, 11, 30)   # captura n.º 30: noche del 30-nov en Colima
    assert pr.dia_local("2026-11-24T00:48:59Z") == date(2026, 11, 23)        # n.º 21


# ------------------------------------------------------------------ datos reales congelados
def test_la_ventana_real_al_corte_coincide_con_la_conciliacion_del_tablero():
    filas, runs = pr._leer(BIT, ACT)
    reales = pr.ejecuciones_validas(filas, runs, date(2026, 11, 30))
    w = pr.ventana(reales, date(2026, 11, 30))
    assert (w["exitos"], w["validas"]) == (7, 16) and w["tasa"] == pytest.approx(0.4375)
    assert len(reales) == 26 and sum(e["resultado"] == "exito" for e in reales) == 16   # conciliada 16/26 = 61.54 %
    assert max(e["dia"] for e in reales if e["resultado"] == "fallo") == date(2026, 11, 30)   # n.º 31 y 32 (hora local)


def test_la_tabla_real_cumple_el_14_de_diciembre_y_el_dia_anterior_no():
    doc = pr.construir(BIT, ACT, date(2026, 11, 30))
    t = {x["fecha"]: x for x in doc["tabla"]}
    assert doc["fecha_cumplimiento_escenario"] == "2026-12-14" and doc["tabla"][-1]["fecha"] == "2026-12-14"
    assert t["2026-11-30"]["tipo"] == "REAL" and all(x["tipo"] == "ESCENARIO" for f, x in t.items() if f > "2026-11-30")
    assert (t["2026-12-13"]["exitos"], t["2026-12-13"]["fallos"]) == (14, 2) and not t["2026-12-13"]["cumple"]   # 14/16 = 87.5 %
    assert (t["2026-12-14"]["exitos"], t["2026-12-14"]["fallos"], t["2026-12-14"]["tasa"]) == (14, 0, 1.0) and t["2026-12-14"]["cumple"]
    assert [x["fecha"] for x in doc["tabla"]] == [(date(2026, 11, 30) + timedelta(days=i)).isoformat() for i in range(15)]
    assert doc["ultimo_fallo_real"] == "2026-11-30" and "NO UN RESULTADO" in doc["advertencia"]


def test_variantes_de_sensibilidad():
    v = pr.construir(BIT, ACT, date(2026, 11, 30))["variantes"]
    assert v["con_captura_de_respaldo"]["fecha_cumplimiento"] == "2026-12-14"                                  # la respaldo se omite: no suma
    assert v["un_fallo_el_primer_dia_del_escenario"]["fecha_cumplimiento"] == "2026-12-15"                     # cada fallo retrasa
    assert v["un_fallo_el_primer_dia_recuperado_por_el_respaldo"]["fecha_cumplimiento"] == "2026-12-15"
    sm = v["sin_ejecuciones_manuales"]
    assert sm["fecha_cumplimiento"] == "2026-12-14" and (sm["ventana_real_al_corte"]["exitos"], sm["ventana_real_al_corte"]["validas"]) == (6, 14)


def test_el_cli_escribe_el_archivo_y_es_determinista(tmp_path):
    s1, s2 = tmp_path / "a.json", tmp_path / "b.json"
    for s in (s1, s2):
        assert pr.main(["--bitacora", str(BIT), "--actions", str(ACT), "--corte", "2026-11-30", "--salida", str(s)]) == 0
    assert s1.read_bytes() == s2.read_bytes()
    assert json.loads(s1.read_text(encoding="utf-8"))["fecha_cumplimiento_escenario"] == "2026-12-14"


def test_el_archivo_versionado_coincide_con_la_regeneracion_desde_el_corte_congelado():
    """El JSON del repositorio es la proyección AL CORTE del 30-nov; las capturas posteriores no lo cambian porque se ignoran."""
    versionado = json.loads((RAIZ / "calidad" / "proyeccion_recuperacion.json").read_text(encoding="utf-8"))
    assert versionado == pr.construir(BIT, ACT, date(2026, 11, 30))
