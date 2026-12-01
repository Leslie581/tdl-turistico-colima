"""Optimización de E3: analizador rápido con respaldo y estadística del script de medición. No dependen del hardware ni de tiempos."""
import json
import zipfile
from pathlib import Path

import pytest

from laboratorio.optimizacion import medir as m
from pipeline import plata_denue as pdn
from pipeline.calidad.cuarentena import Cuarentena, csv_bytes
from tests.pipeline_helpers import escribir_denue, registro_denue

BOM = b"\xef\xbb\xbf"
CASOS_VALIDOS = [
    b'[{"a": "x", "b": 1, "c": [1.5, null, true]}]', b"[]", b'[{"\xc3\xa1": "\xc3\xb1"}]', BOM + b'[{"k": "v"}]',
    b'[{"k": 1e3, "z": -0.25}]', b'[{"k": "\\u00e1\\n"}]',
]
# orjson los rechaza o los trata distinto; la biblioteca estándar es la que decide
CASOS_SOLO_ESTANDAR = [b'[{"k": NaN}]', b'[{"k": "\\ud800"}]']
CASOS_INVALIDOS = [b"", b"{", b"[1,]", b"\xff\xfe[]", b"no es json"]


@pytest.mark.parametrize("contenido", CASOS_VALIDOS + CASOS_SOLO_ESTANDAR)
def test_analizador_rapido_da_lo_mismo_que_la_biblioteca_estandar(contenido):
    a, b = pdn.analizar_rapido(contenido), pdn.analizar_json(contenido)
    assert repr(a) == repr(b)                      # repr: NaN != NaN, y así también se distingue int de float


@pytest.mark.parametrize("contenido", CASOS_INVALIDOS)
def test_entrada_invalida_lanza_valueerror_como_antes(contenido):
    with pytest.raises(ValueError):
        pdn.analizar_json(contenido)
    with pytest.raises(ValueError):
        pdn.analizar_rapido(contenido)


def test_sin_orjson_el_pipeline_sigue_funcionando(monkeypatch):
    monkeypatch.setattr(pdn, "_orjson", None)
    assert pdn.analizar_rapido(BOM + b'[{"k": "v"}]') == [{"k": "v"}]
    with pytest.raises(ValueError):
        pdn.analizar_rapido(b"[1,")


def test_la_plata_es_identica_con_y_sin_orjson(tmp_path, monkeypatch):
    regs = [registro_denue(i) for i in range(1, 8)] + [registro_denue(9, Latitud="40.0")]   # 1 a cuarentena (R-E04)
    escribir_denue(tmp_path, "2026-11-10", "2026-11-10T20:00:00+00:00", regs)
    escribir_denue(tmp_path, "2026-11-11", "2026-11-11T20:00:00+00:00", regs)
    raiz = tmp_path / "data" / "bronce" / "denue"
    salidas = []
    for usar in (True, False):
        if not usar:
            monkeypatch.setattr(pdn, "_orjson", None)
        c = Cuarentena("2026-11-30T00:00:00+00:00")
        salidas.append((csv_bytes(pdn.procesar_capturas(raiz, c)), c.resumen()["fuentes"]))
    assert salidas[0][0] == salidas[1][0] and salidas[0][1] == salidas[1][1]
    assert salidas[0][1]["denue_establecimientos"]["rechazados"] == 2 and len(salidas[0][0]) > 0


def test_json_invalido_sigue_siendo_r_e01(tmp_path):
    ruta = escribir_denue(tmp_path, "2026-11-10", "2026-11-10T20:00:00+00:00", [registro_denue(1)])
    raiz = tmp_path / "data" / "bronce" / "denue"
    # el contenido ya no coincide con la ficha: la integridad se evalúa primero y sigue deteniendo el lote
    ruta.write_bytes(b"[{")
    with pytest.raises(Exception) as e:
        pdn.procesar_una_captura(ruta, raiz, Cuarentena("x"))
    assert getattr(e.value, "regla", None) == "INTEGRIDAD"


# ------------------------------------------------------------------ estadística del script de medición
def test_percentiles_y_resumen():
    v = [1.0, 2.0, 3.0, 4.0, 10.0]
    assert m.percentil(v, 50) == 3.0 and m.percentil(v, 0) == 1.0 and m.percentil(v, 100) == 10.0
    assert m.percentil(v, 90) == pytest.approx(7.6)
    r = m.resumen_tiempos(v)
    assert r["n"] == 5 and r["mediana_s"] == 3.0 and r["min_s"] == 1.0 and r["max_s"] == 10.0 and r["media_s"] == 4.0
    with pytest.raises(ValueError):
        m.percentil([], 50)


def test_permutacion_exacta_con_valores_conocidos():
    # 4 diferencias positivas: solo 2 de 16 combinaciones de signo alcanzan |suma| = 10 -> p = 2/16
    assert m.permutacion_signos([1, 2, 3, 4])["p"] == pytest.approx(2 / 16)
    assert m.permutacion_signos([1, -1])["p"] == 1.0
    assert "exacta" in m.permutacion_signos([1, 2])["metodo"]


def test_permutacion_monte_carlo_es_reproducible():
    d = [0.5] * 20
    a, b = m.permutacion_signos(d, remuestras=2000), m.permutacion_signos(d, remuestras=2000)
    assert a == b and "Monte Carlo" in a["metodo"] and a["p"] < 0.01


def test_contraste_sin_mejora_y_con_mejora():
    antes = [10.0, 10.2, 9.9, 10.1, 10.0, 10.3, 9.8, 10.1, 10.0, 10.2]
    igual = m.contraste(antes, antes)
    assert igual["mejora_mediana_pct"] == 0 and igual["p_permutacion_bilateral"] == 1.0 and igual["dz_cohen"] is None
    mejor = m.contraste(antes, [x * 0.5 for x in antes])
    assert mejor["mejora_mediana_pct"] == pytest.approx(50.0) and mejor["pares_donde_despues_es_mas_rapido"] == 10
    assert mejor["p_permutacion_bilateral"] < 0.01 and mejor["ic95_mediana_dif_s"][0] > 0
    with pytest.raises(ValueError):
        m.contraste([1.0], [1.0, 2.0])


def test_orden_alternado_reparte_la_deriva():
    o = m.orden_alternado(4)
    assert [x[1] for x in o] == ["antes", "despues", "antes", "despues"]
    assert all({x[1], x[2]} == {"antes", "despues"} for x in o)


def test_comparar_salidas_detecta_diferencias():
    ok = lambda ver, h: {"version": ver, "estado": "ok", "hashes": {"a": h}}  # noqa: E731
    igual = m.comparar_salidas([ok("antes", "1"), ok("antes", "1"), ok("despues", "1")])
    assert igual["identicas_antes_y_despues"] is True
    distinta = m.comparar_salidas([ok("antes", "1"), ok("despues", "2")])
    assert distinta["identicas_antes_y_despues"] is False
    inestable = m.comparar_salidas([ok("antes", "1"), ok("antes", "2"), ok("despues", "1")])
    assert inestable["identicas_antes_y_despues"] is False and inestable["salidas_distintas_antes"] == 2


def test_extraer_base_y_trabajador_miden_sin_tocar_el_repositorio(tmp_path):
    """Extrae el código del commit actual con git archive y ejecuta el trabajador sobre datos sintéticos (sin comparar tiempos)."""
    base = m._git("rev-parse", "HEAD")
    if not base:
        pytest.skip("sin git")
    arbol = m.extraer_base(base, tmp_path)
    assert (arbol / "pipeline" / "plata_denue.py").is_file() and (arbol / "extractores").is_dir()
    regs = [registro_denue(i) for i in range(1, 6)]
    for dia in ("2026-11-10", "2026-11-11"):
        escribir_denue(tmp_path / "datos_repo", dia, f"{dia}T20:00:00+00:00", regs)
    datos = tmp_path / "datos_repo" / "data"
    r = m._trabajador(Path(arbol), "tramo_carga16", datos)
    assert r["estado"] == "ok" and r["calidad"]["lotes_rechazados"] == 0 and r["calidad"]["capturas"] == 2 * m.COPIAS_CARGA
    assert r["calidad"]["filas_validas"] == 5 * 2 * m.COPIAS_CARGA and len(r["hashes"]["plata_tramo_csv"]) == 64
    assert json.loads(json.dumps(r))["tiempo_s"] >= 0


def test_extraer_base_con_commit_inexistente_falla(tmp_path):
    with pytest.raises(Exception):
        m.extraer_base("0" * 40, tmp_path)
    assert not (tmp_path / "antes").exists() or not any(zipfile.is_zipfile(p) for p in tmp_path.glob("antes/*"))


def test_limite_conocido_entero_de_mas_de_64_bits_sin_comillas():
    """Documenta la única divergencia conocida: orjson lo vuelve float; el contenido real de DENUE son textos."""
    c = b'[{"k": 123456789012345678901234567890}]'
    assert pdn.analizar_json(c)[0]["k"] == 123456789012345678901234567890
    assert isinstance(pdn.analizar_rapido(c)[0]["k"], (int, float))


# ------------------------------------------------------------------ segunda optimización: r_e05_privacidad
def _r_e05_anterior(registros, archivo):
    """Implementación previa (E1/E2), copiada literalmente: normaliza cada aparición de cada clave."""
    from extractores.denue import _normalizar_clave
    from pipeline.calidad.cuarentena import ErrorPuertaCalidad
    from pipeline.calidad.reglas_denue import CAMPOS_PROHIBIDOS
    presentes = sorted({k for r in registros if isinstance(r, dict) for k in r if _normalizar_clave(k) in CAMPOS_PROHIBIDOS})
    if presentes:
        raise ErrorPuertaCalidad("R-E05", f"{archivo} contiene campos excluidos por privacidad {presentes}: "
                                          "incidente de seguridad; no se genera ninguna salida")


def _veredicto(f, lote):
    from pipeline.calidad.cuarentena import ErrorPuertaCalidad
    try:
        f(lote, "x.json")
        return None
    except ErrorPuertaCalidad as e:
        return (e.regla, e.mensaje)


def test_r_e05_nueva_equivale_a_la_anterior_con_datos_aleatorios():
    import random
    from pipeline.calidad.reglas_denue import CAMPOS_PROHIBIDOS, r_e05_privacidad
    rng = random.Random(7)
    base = sorted(CAMPOS_PROHIBIDOS) + ["CLEE", "Id", "Nombre", "NOMBRE", "Razón social", "razon_social", "Teléfono", "Correo_e",
                                        "Calle", "CALLE", "Número_Exterior", "ñandú", "", " Nombre ", "AGEB", "Latitud", "Ünï"]
    con_infractor = sin_infractor = 0
    for _ in range(300):
        lote = [rng.choice([{rng.choice(base): "v" for _ in range(rng.randint(0, 5))}, {}, None, 7, "texto", [1]])
                for _ in range(rng.randint(0, 12))]
        a, b = _veredicto(_r_e05_anterior, lote), _veredicto(r_e05_privacidad, lote)
        assert a == b
        con_infractor += a is not None
        sin_infractor += a is None
    assert con_infractor > 20 and sin_infractor > 20          # el azar ejercita las dos ramas


def test_r_e05_sobre_las_capturas_reales_no_encuentra_infractores_igual_que_antes():
    from pipeline.calidad.reglas_denue import r_e05_privacidad
    capturas = sorted(Path(__file__).resolve().parents[1].glob("data/bronce/denue/*/*_02_BuscarAreaAct.json"))
    if not capturas:
        pytest.skip("sin bronce DENUE")
    for p in capturas:
        lote = pdn.analizar_json(p.read_bytes())
        assert _veredicto(r_e05_privacidad, lote) is None and _veredicto(_r_e05_anterior, lote) is None
