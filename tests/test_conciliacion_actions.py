"""Conciliación de la bitácora con las ejecuciones reales de GitHub Actions (incidente de la captura, nov-2026)."""
import json
import os
import subprocess
import sys
from pathlib import Path

from pipeline import conciliacion_actions as c
from pipeline import verificar_e0 as v

RAIZ = Path(__file__).resolve().parents[1]


def _b(i, res="exito", dia=1):
    return {"resultado": res, "github_run_id": str(i), "inicio_utc": f"2026-11-{dia:02d}T13:17:00+00:00", "fin_utc": f"2026-11-{dia:02d}T13:18:00+00:00",
            "fecha_local": f"2026-11-{dia:02d}"}


def _r(i, n, conclusion="failure", dia=3, status="completed", event="schedule"):
    return {"id": i, "run_number": n, "event": event, "status": status, "conclusion": conclusion,
            "run_started_at": f"2026-11-{dia:02d}T00:48:00Z", "updated_at": f"2026-11-{dia:02d}T00:49:00Z", "created_at": f"2026-11-{dia:02d}T00:48:00Z"}


def test_un_fallo_sin_linea_en_la_bitacora_cuenta_como_fallo_y_no_se_modifica_la_entrada():
    filas = [_b(1, dia=1), _b(2, dia=2)]
    copia = json.loads(json.dumps(filas))
    todas, res = c.conciliar(filas, [_r(1, 1, "success", 1), _r(2, 2, "success", 2), _r(3, 3, "failure", 3)])
    assert filas == copia and len(todas) == 3
    nueva = todas[-1]
    assert nueva["resultado"] == "fallo" and nueva["origen"] == c.ORIGEN and nueva["github_run_id"] == "3"
    assert nueva["fecha_local"] == "2026-11-02"                      # 00:48 UTC es el día anterior en UTC-6
    assert res["fallos_sin_registro"] == 1 and res["fallos_sin_registro_run_number"] == [3]


def test_exito_sin_linea_no_se_cuenta_como_exito_y_cancelada_o_en_curso_no_cuentan():
    todas, res = c.conciliar([_b(1)], [_r(1, 1, "success", 1), _r(2, 2, "success", 2), _r(3, 3, None, 3, "in_progress"), _r(4, 4, "cancelled", 3)])
    assert len(todas) == 1
    assert [e["run_number"] for e in res["exitosas_sin_registro"]] == [2] and len(res["otras_sin_registro"]) == 2


def test_solo_cuentan_schedule_y_workflow_dispatch():
    _, res = c.conciliar([], [_r(9, 1, "failure", 3, event="push")])
    assert res["ejecuciones_actions"] == 0 and res["fallos_sin_registro"] == 0


def test_una_ejecucion_registrada_no_se_duplica():
    todas, res = c.conciliar([_b(1, "fallo")], [_r(1, 1, "failure", 1)])
    assert len(todas) == 1 and res["fallos_sin_registro"] == 0


def test_disponibilidad_conciliada_baja_la_tasa():
    d = c.disponibilidad_conciliada([_b(i, dia=i) for i in range(1, 11)], [_r(100 + i, 20 + i, "failure", 11 + i) for i in range(2)])
    assert d["ejecuciones"] == 12 and d["exitosas"] == 10 and d["tasa_exito"] == round(10 / 12, 4) and d["objetivo_cumplido"] is False


# Los datos reales se leen de una COPIA CONGELADA (tests/fixtures/captura_corte_2026-11-30): cada captura diaria agrega una línea a la bitácora viva, y
# una prueba fijada a ella hacía fallar «Pruebas sin red» y bloqueaba la siguiente captura (ejecuciones 31 y 32 de Actions).
FIX = RAIZ / "tests" / "fixtures" / "captura_corte_2026-11-30"


def test_instantanea_real_siete_fallos_del_23_al_29_de_noviembre():
    bit = [json.loads(x) for x in (FIX / "bitacora_capturas.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    runs = c.cargar_actions(FIX / "ejecuciones_actions.json")
    d = c.disponibilidad_conciliada(bit, runs)
    sin = d["conciliacion"]
    assert sin["fallos_sin_registro_run_number"] == [21, 22, 23, 24, 25, 26, 27]
    fallos = [r for r in runs if r["run_number"] in range(21, 28)]
    assert {r["conclusion"] for r in fallos} == {"failure"} and {r["head_sha"][:7] for r in fallos} == {"49da2f5"}
    assert min(r["run_started_at"] for r in fallos).startswith("2026-11-24") and max(r["run_started_at"] for r in fallos).startswith("2026-11-29")
    assert [x["fecha_local"] for x in c.conciliar(bit, runs)[0] if x.get("origen") == c.ORIGEN] == [f"2026-11-{d}" for d in range(23, 30)]   # siete días locales consecutivos
    assert sin["exitosas_sin_registro"] == [] and len(runs) == 26
    assert [x["run_number"] for x in sin["validaciones_previas_excluidas"]] == [29]          # solo_validar: no es un intento de captura
    assert (d["ejecuciones"], d["exitosas"]) == (24, 16) and d["tasa_exito"] == 0.6667 and d["objetivo_cumplido"] is False   # 17 de la bitácora (16 éxitos) + 7 fallos sin línea
    assert d["ventanas_7_dias"]["peor_ventana"]["tasa"] < 0.95


def test_verificador_con_actions_distingue_la_tasa_de_la_bitacora_sola():
    r = v.disponibilidad(FIX / "bitacora_capturas.jsonl", actions=FIX / "ejecuciones_actions.json")
    assert r["tasa_exito_solo_bitacora"] == 0.9412 and r["tasa_exito"] == 0.6667 and r["ok"] is False
    assert v.disponibilidad(FIX / "bitacora_capturas.jsonl")["tasa_exito"] == 0.9412   # sin actions, sin cambios


def test_ventanas_coinciden_con_las_de_medicion_iso_sobre_la_bitacora_sola():
    import pytest
    pytest.importorskip("geopandas")
    from pipeline.medicion_iso import _o1_por_ventanas
    bit = [json.loads(x) for x in (RAIZ / "calidad" / "bitacora_capturas.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    o = _o1_por_ventanas(bit)
    n = c.ventanas_7_dias(bit)
    assert (n["ventanas_evaluadas"], n["ventanas_por_debajo_del_objetivo"], n["peor_ventana"]) == (o["ventanas_evaluadas"], o["ventanas_por_debajo_del_objetivo"], o["peor_ventana"])


def test_la_captura_diaria_no_se_bloquea_sin_las_librerias_geoespaciales():
    """Regresión del incidente del 23 al 29-nov-2026: sin geopandas (el flujo solo instala requirements.txt) la colección debe OMITIR, no fallar."""
    codigo = ("import sys; sys.modules['geopandas'] = None; import pytest; "
              "sys.exit(pytest.main(['-q', '-p', 'no:cacheprovider', 'tests/test_geoespacial.py', 'tests/test_medicion_iso.py']))")
    env = {k: x for k, x in os.environ.items() if k != "TDL_EXIGIR_PRONOSTICOS"}
    # código 5 = «no se recolectó ninguna prueba» (ambos módulos se omiten); un error de colección daría 2
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, env=env, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode in (0, 5) and "error" not in r.stdout.lower() and "skipped" in r.stdout, r.stdout[-800:]
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, env={**env, "TDL_EXIGIR_PRONOSTICOS": "1"}, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode != 0                                          # con la exigencia del CI, la falta SÍ es un error


def test_cli_concilia_cuando_la_ejecucion_falla_antes_de_escribir_la_bitacora(tmp_path, capsys):
    """Extremo a extremo: la bitácora no tiene la línea de la ejecución fallida (falló en «Pruebas sin red»); el verificador la cuenta igual."""
    bit = tmp_path / "bitacora.jsonl"
    bit.write_text("\n".join(json.dumps(_b(i, dia=i)) for i in range(1, 11)) + "\n", encoding="utf-8")
    act = tmp_path / "actions.json"
    act.write_text(json.dumps({"workflow_runs": [_r(i, i, "success", i) for i in range(1, 11)] + [_r(99, 11, "failure", 11)]}), encoding="utf-8")
    assert v.main(["--solo", "disponibilidad", "--informativo", "--bitacora", str(bit), "--actions", str(act)]) == 0
    r = json.loads(capsys.readouterr().out)["disponibilidad"]
    assert (r["ejecuciones"], r["exitosas"], r["tasa_exito_solo_bitacora"], r["tasa_exito"]) == (11, 10, 1.0, round(10 / 11, 4))
    assert r["conciliacion_con_actions"]["fallos_sin_registro_run_number"] == [11]


def test_el_flujo_tiene_alerta_automatica_con_permiso_minimo():
    import yaml
    wf = yaml.safe_load((RAIZ / ".github" / "workflows" / "captura-diaria.yml").read_text(encoding="utf-8"))
    a = wf["jobs"]["alerta"]
    assert a["needs"] == "capturar" and a["permissions"] == {"issues": "write"} and "failure" not in str(wf["permissions"])
    assert "needs.capturar.result != 'success'" in a["if"] and wf["permissions"] == {"contents": "read", "actions": "read"}


def test_una_validacion_previa_fallida_no_cuenta_como_intento_de_captura():
    runs = [_r(1, 1, "success", 1), {**_r(2, 2, "failure", 2), "solo_validar": True}]
    todas, res = c.conciliar([_b(1, dia=1)], runs)
    assert len(todas) == 1 and res["fallos_sin_registro"] == 0 and res["validaciones_previas_excluidas"][0]["run_number"] == 2
