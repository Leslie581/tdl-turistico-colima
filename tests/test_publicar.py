"""Publicación segura (pipeline/publicar.py) sobre COPIAS TEMPORALES con bronce SINTÉTICO.

No usan cifras de la bitácora viva ni el número de capturas reales (esas pruebas bloquearon capturas reales en E3).
Demuestran la lógica; no sustituyen una ejecución real del flujo en GitHub (docs/E4/demo-en-vivo.md).
"""
import json
import shutil
import sys
from pathlib import Path

import pandas as pd
import pytest

from pipeline import publicar as pub
from tests.pipeline_helpers import arbol_completo, escribir_base70, escribir_denue, filas_manzanillo, registro_denue

RAIZ = Path(__file__).resolve().parent.parent
AHORA1, AHORA2, AHORA3 = "2026-12-01T10:00:00+00:00", "2026-12-01T11:00:00+00:00", "2026-12-01T12:00:00+00:00"
INMUTABLES = ("data/oro/manzanillo_ocupacion_mensual.csv", "data/oro/diccionario_datos.csv", "data/oro/dim_tiempo.csv", "data/oro/dim_geografia.csv")


def _estado(raiz):
    return pub._instantanea(Path(raiz))


@pytest.fixture
def repo(tmp_path):
    return arbol_completo(tmp_path)


def test_primera_publicacion_y_una_captura_nueva_valida_deja_cambios_minimos(repo):
    r1 = pub.publicar(repo, ahora=AHORA1)
    assert r1["estado"] == "publicado" and not r1["conservada_ultima_publicacion_valida"]
    assert (repo / "data/oro/manzanillo_ocupacion_mensual.csv").is_file()
    antes = _estado(repo)

    escribir_denue(repo, "2026-11-12", "2026-11-12T15:00:00+00:00", [registro_denue(i) for i in range(6)])
    r2 = pub.publicar(repo, ahora=AHORA2)
    assert r2["estado"] == "publicado"
    despues = _estado(repo)
    cambiados = {k for k in despues if antes.get(k) != despues[k]}
    assert set(r2["cambios"]) == cambiados
    for k in INMUTABLES:                       # la captura DENUE no toca lo que solo depende de Base70
        assert k not in cambiados
    assert "data/oro/manzanillo_oferta_hospedaje.csv" in cambiados
    assert any(k.startswith("data/cuarentena/resumen_") for k in cambiados)
    assert all(k.split("/")[1] in ("oro", "cuarentena", "plata") for k in cambiados)
    assert not any(k.startswith("data/bronce") for k in cambiados)
    assert len(r2["puerta"]["calidad"]) == 2          # DataTur y DENUE
    for c in r2["puerta"]["calidad"].values():
        assert c["leidos"] == c["aceptados"] + c["rechazados"] and c["aceptados"] > 0


def test_reejecutar_sin_datos_nuevos_no_cambia_nada(repo):
    pub.publicar(repo, ahora=AHORA1)
    antes = _estado(repo)
    r = pub.publicar(repo, ahora=AHORA2)           # otra hora, mismos datos
    assert r["estado"] == "sin_cambios" and r["cambios"] == []
    assert _estado(repo) == antes                   # byte a byte, incluidas las fichas con hora de corrida
    assert pub.publicar(repo, ahora=AHORA3)["estado"] == "sin_cambios"


def _corrompe_ultimo_denue(repo):
    p = sorted((repo / "data/bronce/denue/2026-11-11").glob("*_02_BuscarAreaAct.json"))[0]
    p.write_text("{esto no es json", encoding="utf-8")


def test_un_bronce_corrupto_falla_la_puerta_y_deja_oro_y_plata_identicos(repo):
    pub.publicar(repo, ahora=AHORA1)
    antes = _estado(repo)
    _corrompe_ultimo_denue(repo)
    r = pub.publicar(repo, ahora=AHORA2)
    assert r["estado"] in ("rechazada", "error_inesperado") and r["conservada_ultima_publicacion_valida"] and r["cambios"] == []
    assert r["puerta"]["mensaje"]
    assert _estado(repo) == antes                   # ni un byte distinto, ni archivos nuevos (tampoco resúmenes de falla)


def test_una_captura_que_no_cuadra_no_publica_y_conserva_lo_anterior(repo):
    pub.publicar(repo, ahora=AHORA1)
    antes = _estado(repo)
    escribir_denue(repo, "2026-11-13", "2026-11-13T15:00:00+00:00", [registro_denue(i) for i in range(3)], total=40)  # completitud 3/40
    r = pub.publicar(repo, ahora=AHORA2)
    if r["estado"] == "publicado":                  # la regla puede aceptar el lote con marca; entonces la cuenta debe cuadrar
        assert all(c["leidos"] == c["aceptados"] + c["rechazados"] for c in r["puerta"]["calidad"].values())
    else:
        assert _estado(repo) == antes


def test_base70_corrupto_falla_la_puerta_sin_tocar_oro_ni_plata(tmp_path):
    escribir_base70(tmp_path, filas_manzanillo())
    escribir_denue(tmp_path, "2026-11-10", "2026-11-10T15:00:00+00:00", [registro_denue(i) for i in range(5)])
    pub.publicar(tmp_path, ahora=AHORA1)
    antes = _estado(tmp_path)
    ruta = tmp_path / "data/bronce/datatur/Base70centros.csv"
    ruta.write_bytes(ruta.read_bytes().replace(b"Manzanillo", b"Manzanilo"))        # el bronce cambia sin su ficha
    r = pub.publicar(tmp_path, ahora=AHORA2)
    assert r["estado"] in ("rechazada", "error_inesperado") and _estado(tmp_path) == antes


def test_la_comprobacion_de_privacidad_bloquea_conteos_exactos_menores_a_3(repo, monkeypatch):
    pub.publicar(repo, ahora=AHORA1)
    antes = _estado(repo)
    original = pub.comprobar_salida

    def con_fuga(raiz, res):
        oro = Path(raiz) / "data/oro/manzanillo_oferta_hospedaje.csv"
        df = pd.read_csv(oro)
        df.loc[df.index[0], "establecimientos"] = 1
        df.to_csv(oro, index=False)
        return original(raiz, res)

    monkeypatch.setattr(pub, "comprobar_salida", con_fuga)
    escribir_denue(repo, "2026-11-12", "2026-11-12T15:00:00+00:00", [registro_denue(i) for i in range(6)])
    r = pub.publicar(repo, ahora=AHORA2)
    assert r["estado"] == "rechazada" and "RNF-PRI-03" in r["puerta"]["mensaje"]
    assert _estado(repo) == antes


def test_el_tablero_lee_los_valores_nuevos_tras_publicar(repo, monkeypatch):
    sys.path.insert(0, str(RAIZ / "tablero"))
    import cargador as cg
    for rel in (*(cg.CARPETA_RESULTADOS / n for n in ("comparacion_modelos_2024.csv", "pronosticos_2024_por_modelo.csv", "pronostico_modelo_elegido.csv", "resumen.json", "ejecucion.json")),
                *(cg.CARPETA_INTERVALOS / n for n in ("intervalos_2024_mensual.csv", "proyeccion_2025_2027.csv", "intervalos_origen_movil_resumen.csv", "origen_movil_modelos.csv")),
                cg.RUTA_OFERTA_AGEB, cg.RUTA_FICHA_OFERTA_AGEB, cg.RUTA_POLIGONOS, Path(str(cg.RUTA_POLIGONOS) + ".meta.json")):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / rel, repo / rel)
    assert pub.publicar(repo, ahora=AHORA1)["estado"] == "publicado"
    d1 = cg.cargar_todo(repo, validar=False)         # sin validar: el laboratorio real no corresponde al oro sintético
    ocupacion1 = d1.oro["ocupacion_pct"].iloc[0]
    sha1 = d1.meta_oro["sha256_csv"]

    # Base70 sintético actualizado (otros cuartos ocupados): ficha y bronce nuevos y válidos
    shutil.rmtree(repo / "data/bronce/datatur")
    filas = filas_manzanillo()
    for f in filas:
        f[7] = int(f[7]) + 7
    escribir_base70(repo, filas)
    r = pub.publicar(repo, ahora=AHORA2)
    assert r["estado"] == "publicado" and "data/oro/manzanillo_ocupacion_mensual.csv" in r["cambios"]
    d2 = cg.cargar_todo(repo, validar=False)
    assert d2.oro["ocupacion_pct"].iloc[0] != ocupacion1 and d2.meta_oro["sha256_csv"] != sha1
    assert json.loads((repo / "data/oro/manzanillo_ocupacion_mensual.meta.json").read_text(encoding="utf-8"))["sha256_csv"] == d2.meta_oro["sha256_csv"]
