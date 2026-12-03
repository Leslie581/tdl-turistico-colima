"""Regresiones de la revisión final (3-dic): mismas cifras del Sello en la web y en Streamlit, caché de Streamlit ligada a los datos y
exportación reproducible en Windows y en Linux. Con copias congeladas; no dependen de la bitácora viva."""
from __future__ import annotations

import ast
import json
import shutil
from pathlib import Path

import pytest

from pipeline import exportar_web as ew
from pipeline import sello
from tablero import cargador as cg

RAIZ = Path(__file__).resolve().parent.parent
FIX = RAIZ / "tests" / "fixtures" / "captura_corte_2026-11-30"


def _calidad(tmp_path) -> Path:
    (tmp_path / "calidad").mkdir(parents=True, exist_ok=True)
    for n in ("bitacora_capturas.jsonl", "ejecuciones_actions.json"):
        shutil.copy(FIX / n, tmp_path / "calidad" / n)
    return tmp_path


def test_la_web_y_streamlit_dan_las_mismas_cifras_del_sello(tmp_path):
    r = _calidad(tmp_path)
    filas = [json.loads(x) for x in (r / "calidad" / "bitacora_capturas.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    from pipeline.conciliacion_actions import cargar_actions
    web = ew.construir_seguimiento(r, filas, cargar_actions(r / "calidad" / "ejecuciones_actions.json"))
    st = cg.cargar_calidad_captura(r)
    pr = cg.cargar_proyeccion_recuperacion(r)
    assert (web["ventana_14_dias"]["exitos"], web["ventana_14_dias"]["validas"]) == (st["ventana"]["exitos"], st["ventana"]["validas"])
    assert web["ventana_14_dias"]["fecha_fin"] == st["ventana"]["hasta"]
    assert {k: web["posterior_a_la_reparacion"][k] for k in ("exitos", "validas", "fallos", "desde")} == \
           {k: st["posterior_a_la_reparacion"][k] for k in ("exitos", "validas", "fallos", "desde")}
    assert (web["acumulada"]["exitos"], web["acumulada"]["validas"]) == (st["acumulada"]["exitos"], st["acumulada"]["validas"])
    assert web["escenario"]["fecha_estimada_95"] == pr["fecha_cumplimiento_escenario"]
    assert cg.REPARACION_UTC == sello.REPARACION_UTC


def test_posterior_a_la_reparacion_incluye_los_fallos_despues_de_la_reparacion():
    """No se cuenta desde el último fallo (daría una cifra más favorable): un fallo posterior a la reparación sí cuenta."""
    def f(i, inicio, res):
        return {"resultado": res, "github_run_id": str(i), "inicio_utc": inicio, "fin_utc": inicio, "fecha_local": inicio[:10], "disparador": "schedule"}
    filas = [f(1, "2026-11-29T13:17:00+00:00", "fallo"), f(2, "2026-12-01T13:17:00+00:00", "exito"), f(3, "2026-12-02T13:17:00+00:00", "fallo"),
             f(4, "2026-12-03T13:17:00+00:00", "exito")]
    ind = sello.indicadores(filas, [])
    post = ind["posterior_a_la_reparacion"]
    assert (post["exitos"], post["validas"], post["fallos"]) == (2, 3, 1) and post["desde"] == sello.REPARACION_UTC


def test_todas_las_funciones_en_cache_del_tablero_dependen_de_la_huella_de_los_datos():
    arbol = ast.parse((RAIZ / "tablero" / "streamlit_app.py").read_text(encoding="utf-8"))
    cacheadas = [n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef)
                 and any("cache_data" in ast.unparse(dec) for dec in n.decorator_list)]
    assert cacheadas, "no se encontraron funciones en caché"
    for fn in cacheadas:
        assert "huella" in [a.arg for a in fn.args.args], f"{fn.name} no recibe la huella de los datos: su caché no se renovaría"


def test_la_huella_cambia_con_los_datos_y_no_con_el_fin_de_linea(tmp_path):
    (tmp_path / "data" / "oro").mkdir(parents=True)
    (tmp_path / "calidad").mkdir()
    f = tmp_path / "calidad" / "bitacora_capturas.jsonl"
    f.write_bytes(b'{"a": 1}\n')
    h1 = cg.huella_datos(tmp_path)
    f.write_bytes(b'{"a": 1}\r\n')
    assert cg.huella_datos(tmp_path) == h1                       # mismo contenido con CRLF (Windows)
    f.write_bytes(b'{"a": 1}\n{"a": 2}\n')
    assert cg.huella_datos(tmp_path) != h1                       # una captura nueva renueva la caché


def test_la_exportacion_es_identica_con_entradas_en_crlf_o_lf(tmp_path):
    from tests.test_web_workflow import _copia
    r = _copia(tmp_path / "r")
    lf = ew.exportar(r, escribir=False)
    for rel in (ew.ENTRADAS["descomposicion"], ew.ENTRADAS["pron_resumen"], ew.ENTRADAS["anuario_hospedaje_meta"]):
        ruta = r / rel
        ruta.write_bytes(ruta.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert ew.exportar(r, escribir=False) == lf


@pytest.mark.parametrize("rel", ["laboratorio/descomposicion/calcular.py", "laboratorio/hallazgos/calcular.py", "pipeline/proyeccion_recuperacion.py"])
def test_los_resultados_del_laboratorio_se_escriben_con_lf(rel):
    texto = (RAIZ / rel).read_text(encoding="utf-8")
    assert all('newline="\\n"' in linea for linea in texto.splitlines() if ".write_text(json.dumps" in linea), rel
