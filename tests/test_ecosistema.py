"""Piloto DENUE ampliado (agencias de viajes y tours): privacidad, supresión RNF-PRI-03, puerta frente a Cuantificar y aislamiento
de la captura hotelera. TODO con datos SINTÉTICOS y sin red; no dependen de la bitácora viva ni de datos que cambian con cada captura."""
import itertools
import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from extractores import captura_denue_ampliado as ca
from extractores import denue
from extractores.base import Respuesta
from pipeline import ecosistema as eco
from pipeline import oro as o
from pipeline.calidad.cuarentena import ErrorPuertaCalidad

RAIZ = Path(__file__).resolve().parents[1]
TOKEN = "11111111-2222-3333-4444-555555555555"      # SINTÉTICO
SENSIBLES = ["NOMBRE-SINTETICO", "RAZON-SINTETICA", "5555-0100", "correo@sintetico.test", "sintetico.test", "CALLE-SINTETICA",
             "19.0501", "-104.3201", "CLEE-SINT", "COLONIA-SINTETICA", "2020-05"]


def _reg(i, clase="561510", ageb="0012", loc="Manzanillo", clee=None):
    """Registro SINTÉTICO con la forma de BuscarAreaAct y todos los campos sensibles rellenos."""
    return {"CLEE": clee or f"CLEE-SINT{clase}{i:04d}", "Id": str(9000 + i), "Nombre": "NOMBRE-SINTETICO", "Razon_social": "RAZON-SINTETICA",
            "Clase_actividad": "Agencias de viajes", "CLASE_ACTIVIDAD_ID": clase, "Estrato": "0 a 5 personas",
            "Tipo_vialidad": "CALLE", "Calle": "CALLE-SINTETICA", "Num_Exterior": "12", "Num_Interior": "", "Colonia": "COLONIA-SINTETICA",
            "CP": "28200", "Ubicacion": f"{loc}, MANZANILLO, COLIMA", "Telefono": "5555-0100", "Correo_e": "correo@sintetico.test",
            "Sitio_internet": "sintetico.test", "Tipo": "Fijo", "Longitud": "-104.3201", "Latitud": "19.0501", "AGEB": ageb,
            "Manzana": "045", "Fecha_Alta": "2020-05", "numero_local": "3"}


class ExtractorFalso:
    """Sustituye a ExtractorEtico: responde con JSON SINTÉTICO y registra las URL pedidas."""

    def __init__(self, cuantificar, por_clase):
        self.cuantificar, self.por_clase, self.urls = cuantificar, por_clase, []

    def get(self, url):
        self.urls.append(url)
        if "/Cuantificar/" in url:
            cuerpo = self.cuantificar
        else:
            clase = re.search(r"/(\d{6})/0/1/1000/0/", url).group(1)
            cuerpo = self.por_clase[clase]
        b = json.dumps(cuerpo).encode()
        return Respuesta(url, 200, b, "application/json", "sha-" + str(len(self.urls)), 0.0, {})


def _cuant(**totales):
    return [{"AE": a, "AG": "06007", "Total": str(t)} for a, t in totales.items()]


def _ejecutar(tmp_path, cuantificar, por_clase):
    ex = ExtractorFalso(cuantificar, por_clase)
    fila = ca.ejecutar(salida=tmp_path / "ampliado", bitacora=tmp_path / "bit.jsonl", bitacora_http=tmp_path / "http.jsonl", ex=ex, token=TOKEN)
    return fila, ex


def _escenario():
    a = [_reg(i, "561510", ageb="0012") for i in range(5)] + [_reg(10 + i, "561510", ageb="0034") for i in range(4)] + [_reg(20, "561510", ageb="0056")]
    b = [_reg(i, "561520", ageb="0012") for i in range(3)]
    return _cuant(**{"561510": len(a), "561520": len(b), "561590": 7}), {"561510": a, "561520": b}


# ------------------------------------------------------------------ privacidad
def test_la_salida_no_contiene_columnas_ni_valores_sensibles(tmp_path):
    cuant, datos = _escenario()
    fila, _ = _ejecutar(tmp_path, cuant, datos)
    assert fila["resultado"] == "exito", fila
    csv = tmp_path / "ampliado" / ca.ARCHIVO_AGREGADO
    df = pd.read_csv(csv, dtype=str, keep_default_na=False)
    assert list(df.columns) == eco.COLUMNAS_ECOSISTEMA
    assert not ({c.lower() for c in df.columns} & eco.PROHIBIDAS)
    for archivo in (tmp_path / "ampliado").rglob("*"):
        if archivo.is_file():
            texto = archivo.read_text(encoding="utf-8")
            assert not [s for s in SENSIBLES if s in texto], archivo.name
    assert not [s for s in SENSIBLES if s in (tmp_path / "bit.jsonl").read_text(encoding="utf-8")]


def test_no_se_escribe_bronce_ni_ningun_archivo_por_establecimiento(tmp_path):
    cuant, datos = _escenario()
    _ejecutar(tmp_path, cuant, datos)
    archivos = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    assert archivos == {"ampliado/" + ca.ARCHIVO_AGREGADO, "ampliado/" + ca.ARCHIVO_AGREGADO + ".meta.json", "bit.jsonl", "http.jsonl"} or \
        archivos == {"ampliado/" + ca.ARCHIVO_AGREGADO, "ampliado/" + ca.ARCHIVO_AGREGADO + ".meta.json", "bit.jsonl"}
    assert not (tmp_path / "data").exists()


def test_el_cliente_no_conserva_el_cuerpo_de_las_respuestas():
    ex = ExtractorFalso([], {"561510": [_reg(1)]})
    cli = ca.ClienteAmpliado(ex, token=TOKEN)
    assert cli.buscar_clase("561510")[0]["Nombre"] == "NOMBRE-SINTETICO"     # en memoria, para proyectar y descartar
    assert all(r["contenido"] == b"" for r in cli.respuestas)
    assert TOKEN not in json.dumps(cli.respuestas, default=str)


def test_proyectar_deja_solo_clase_localidad_y_ageb_y_quita_duplicados():
    regs = [_reg(1), _reg(2), _reg(2), _reg(3, clase="561520")]
    df, info = ca.proyectar(regs, "561510")
    assert list(df.columns) == ["scian", "localidad", "ageb"] and len(df) == 2
    assert info == {"recibidos": 4, "unicos": 2, "duplicados": 1, "clase_inconsistente": 1}
    assert set(df.localidad) == {"Manzanillo"}
    assert not [s for s in SENSIBLES if s in df.to_csv()]


def test_la_url_de_la_clase_y_de_cuantificar_son_las_documentadas(tmp_path):
    cuant, datos = _escenario()
    _, ex = _ejecutar(tmp_path, cuant, datos)
    base = denue.BASE_API
    assert ex.urls[0] == f"{base}Cuantificar/561510,561520,561590/06007/0/{TOKEN}"
    assert ex.urls[1] == f"{base}BuscarAreaAct/06/007/0/0/0/56/561/5615/561510/0/1/1000/0/{TOKEN}"
    assert ex.urls[2] == f"{base}BuscarAreaAct/06/007/0/0/0/56/561/5615/561520/0/1/1000/0/{TOKEN}"
    assert len(ex.urls) == 3                         # 561590 solo se cuenta; nunca se descarga


# ------------------------------------------------------------------ puerta frente a Cuantificar
def test_la_puerta_acepta_la_tolerancia_del_hospedaje_y_rechaza_lo_demas():
    assert ca.puerta_cuantificar({"561510": 100}, {"561510": 100})["ok"]
    assert ca.puerta_cuantificar({"561510": 98}, {"561510": 100})["ok"]
    assert not ca.puerta_cuantificar({"561510": 97}, {"561510": 100})["ok"]
    assert ca.puerta_cuantificar({"561510": 0}, {"561510": 0})["ok"]
    assert not ca.puerta_cuantificar({"561510": 1}, {"561510": 0})["ok"]
    assert not ca.puerta_cuantificar({"561510": 5}, None)["ok"]
    assert not ca.puerta_cuantificar({"561510": 5}, {"561520": 5})["ok"]
    assert not ca.puerta_cuantificar({}, {})["ok"]


def test_si_lo_recibido_no_coincide_con_cuantificar_no_se_escribe_el_agregado(tmp_path):
    cuant, datos = _escenario()
    cuant = _cuant(**{"561510": 20, "561520": 3, "561590": 7})
    fila, _ = _ejecutar(tmp_path, cuant, datos)
    assert fila["resultado"] == "fallo" and "puerta" in fila["error"]
    assert not (tmp_path / "ampliado").exists()
    assert json.loads((tmp_path / "bit.jsonl").read_text(encoding="utf-8").splitlines()[-1])["resultado"] == "fallo"


def test_cuantificar_sin_actividad_detiene_la_captura_sin_descargar(tmp_path):
    _, ex = _ejecutar(tmp_path, [{"Total": "9"}], {})
    assert len(ex.urls) == 1


def test_una_clase_con_mas_de_una_pagina_se_rechaza_sin_pedirla(tmp_path):
    fila, ex = _ejecutar(tmp_path, _cuant(**{"561510": 1500, "561520": 3, "561590": 1}), {})
    assert fila["resultado"] == "fallo" and "1000" in fila["error"] and len(ex.urls) == 1


def test_clase_con_total_cero_no_se_pide_y_la_puerta_pasa(tmp_path):
    datos = {"561510": [_reg(i) for i in range(4)]}
    fila, ex = _ejecutar(tmp_path, _cuant(**{"561510": 4, "561520": 0, "561590": 2}), datos)
    assert fila["resultado"] == "exito" and len(ex.urls) == 2


def test_el_piloto_no_hace_mas_de_tres_solicitudes():
    cli = ca.ClienteAmpliado(ExtractorFalso([], {"561510": []}), token=TOKEN)
    cli.cuantificar_clases(["561510"])
    cli.buscar_clase("561510")
    cli.buscar_clase("561510")
    with pytest.raises(ca.LimiteDeSolicitudes):
        cli.buscar_clase("561510")


def test_sin_token_falla_de_forma_explicita_y_se_registra(tmp_path, monkeypatch):
    monkeypatch.delenv("INEGI_TOKEN", raising=False)
    fila = ca.ejecutar(salida=tmp_path / "a", bitacora=tmp_path / "b.jsonl", ex=ExtractorFalso([], {}))
    assert fila["resultado"] == "fallo" and fila["error"].startswith("sin_token")


def test_validar_configuracion_sin_red_y_sin_mostrar_el_token():
    assert ca.validar_configuracion({"INEGI_TOKEN": TOKEN, "TDL_CONTACTO": "x@y.test"})["ok"]
    r = ca.validar_configuracion({"INEGI_TOKEN": TOKEN + "\n"})
    assert not r["ok"] and len(r["problemas"]) == 2 and TOKEN not in json.dumps(r)
    assert not ca.validar_configuracion({})["ok"]


# ------------------------------------------------------------------ supresión RNF-PRI-03
def _min(conteos, clase="561510"):
    filas = [{"scian": clase, "localidad": "Manzanillo", "ageb": a} for a, n in conteos.items() for _ in range(n)]
    return pd.DataFrame(filas, columns=["scian", "localidad", "ageb"])


def test_celdas_menores_a_3_salen_como_rango_y_las_demas_con_conteo():
    out = eco.agregar(_min({"A": 7, "B": 1, "C": 14, "D": 2, "E": 4, "F": 4}), "2026-12-02", "06007", ca.CLASES)
    por = out.set_index("cve_ageb")
    assert por.loc["B", "rango"] == "1-2" and por.loc["D", "rango"] == "1-2"
    assert pd.isna(por.loc["B", "n_establecimientos"]) and por.loc["C", "n_establecimientos"] == 14
    assert not (out["n_establecimientos"].dropna() < 3).any()


def _posibles(n, etiquetas):
    """Por fuerza bruta (independiente de la implementación): valores que cada celda oculta puede tener dado el total y lo publicado."""
    ocultas = [i for i in n.index if etiquetas[i] != ""]
    rangos = {i: range(o._limites(etiquetas[i])[0], min(o._limites(etiquetas[i])[1], 40) + 1) for i in ocultas}
    suma = int(n[ocultas].sum())
    validos = {i: set() for i in ocultas}
    for combo in itertools.product(*(rangos[i] for i in ocultas)):
        if sum(combo) == suma:
            for i, v in zip(ocultas, combo):
                validos[i].add(v)
    return validos


def test_ninguna_celda_menor_a_3_del_agregado_es_recuperable_por_diferencia():
    azar = random.Random(20261201)
    protegidos = 0
    for _ in range(200):
        conteos = {f"A{k}": azar.choice([1, 1, 2, 2, 3, 4, 5, 7, 9]) for k in range(azar.randint(2, 6))}
        if not any(v < 3 for v in conteos.values()):
            continue
        out = eco.agregar(_min(conteos), "2026-12-02", "06007", ca.CLASES)
        if (out["nivel"] == "municipio").any():
            continue
        n = pd.Series([conteos[a] for a in out["cve_ageb"]])
        et = out["rango"].fillna("").reset_index(drop=True)
        protegidos += 1
        assert all(len(v) >= 2 for i, v in _posibles(n, et).items() if n[i] < 3), (conteos, et.tolist())
    assert protegidos > 80


def test_si_el_desglose_no_se_puede_proteger_solo_se_publica_el_total_municipal():
    out = eco.agregar(_min({"A": 1}), "2026-12-02", "06007", ca.CLASES)
    assert len(out) == 1 and out.iloc[0]["nivel"] == "municipio" and out.iloc[0]["rango"] == "1-2" and pd.isna(out.iloc[0]["n_establecimientos"])
    assert out.iloc[0]["cve_ageb"] == ""
    grande = eco.agregar(_min({"A": 5}), "2026-12-02", "06007", ca.CLASES)
    assert grande.iloc[0]["nivel"] == "ageb" and grande.iloc[0]["n_establecimientos"] == 5


def test_la_supresion_se_aplica_por_clase():
    m = pd.concat([_min({"A": 1, "B": 6, "C": 8}, "561510"), _min({"A": 4, "B": 9}, "561520")], ignore_index=True)
    out = eco.agregar(m, "2026-12-02", "06007", ca.CLASES)
    assert (out[out.scian_clase == "561520"]["rango"] == "").all()
    assert (out[out.scian_clase == "561510"]["rango"] != "").sum() >= 2


def test_la_puerta_de_privacidad_rechaza_conteos_menores_a_3_y_columnas_sensibles():
    ok = eco.agregar(_min({"A": 5, "B": 6}), "2026-12-02", "06007", ca.CLASES)
    malo = ok.copy()
    malo["n_establecimientos"] = pd.array([2, 6], dtype="Int64")
    with pytest.raises(ErrorPuertaCalidad, match="RNF-PRI-03"):
        eco.validar_ecosistema(malo)
    with pytest.raises(ErrorPuertaCalidad, match="RNF-PRI-03"):
        eco.validar_ecosistema(ok.assign(latitud=19.0))
    incoherente = ok.copy()
    incoherente["rango"] = ["1-2", ""]            # rango sin nulo en el conteo
    with pytest.raises(ErrorPuertaCalidad, match="RNF-PRI-03"):
        eco.validar_ecosistema(incoherente)


def test_el_agregado_reutiliza_la_regla_del_oro_hotelero():
    assert eco.suprimir_celdas is o.suprimir_celdas and eco.etiqueta_rango is o.etiqueta_rango


# ------------------------------------------------------------------ aislamiento de la captura hotelera
PROTEGIDOS = ["extractores/captura_denue.py", "extractores/denue.py", ".github/workflows/captura-diaria.yml"]


def test_el_piloto_no_referencia_ni_escribe_en_la_captura_hotelera():
    codigo = "\n".join((RAIZ / p).read_text(encoding="utf-8") for p in ("extractores/captura_denue_ampliado.py", "pipeline/ecosistema.py"))
    assert "bitacora_capturas" not in codigo and "captura_denue import" not in codigo
    assert "BRONCE" not in codigo.replace("bronce_individual", "") and "guardar_bronce" not in codigo
    assert 'RAIZ / "calidad" / "bitacora_ampliado.jsonl"' in codigo                                      # bitácora propia


def test_el_flujo_del_piloto_es_manual_de_solo_lectura_y_sin_confirmar_en_main():
    t = (RAIZ / ".github/workflows/piloto-denue-ampliado.yml").read_text(encoding="utf-8")
    assert re.search(r"^on:\n  workflow_dispatch:", t, re.M) and "schedule" not in t and "push:" not in t
    assert "contents: read" in t and "write" not in t.split("permissions:")[1].split("jobs:")[0]
    for prohibido in ("git push", "git commit", "git add", "ssh-key", "CAPTURA_DEPLOY_KEY"):
        assert prohibido not in t
    assert "upload-artifact" in t and "persist-credentials: false" in t
    usos = re.findall(r"uses: (\S+)", t)
    assert usos and all(re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", u) for u in usos)        # acciones fijadas por SHA
    # el token solo en el paso de captura
    pasos = t.split("      - ")
    con_token = [p for p in pasos if "secrets.INEGI_TOKEN" in p]
    assert len(con_token) == 1 and "extractores.captura_denue_ampliado" in con_token[0]
    assert "pip install -r requirements.txt" in t and "requirements-lab" not in t


@pytest.mark.skipif(shutil.which("git") is None, reason="git no disponible")
def test_el_diff_contra_la_rama_base_no_toca_la_captura_hotelera():
    def git(*a):
        return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True)
    if git("rev-parse", "--verify", "-q", "origin/main").returncode != 0 or git("merge-base", "origin/main", "HEAD").returncode != 0:
        pytest.skip("no hay origin/main en este clon (CI superficial)")
    base = git("merge-base", "origin/main", "HEAD").stdout.strip()
    cambiados = git("diff", "--name-only", base, "HEAD").stdout.split()
    assert not [p for p in cambiados if p in PROTEGIDOS or p.startswith("data/bronce/denue") or p == "calidad/bitacora_capturas.jsonl"], cambiados


# ------------------------------------------------------------------ ampliación: servicios (paginada) y comparación municipal
class ExtractorPaginado(ExtractorFalso):
    def get(self, url):
        self.urls.append(url)
        if "/Cuantificar/" in url:
            cuerpo = self.cuantificar(url) if callable(self.cuantificar) else self.cuantificar
        else:
            clase, ini, fin = re.search(r"/(\d{6})/0/(\d+)/(\d+)/0/", url).groups()
            cuerpo = self.por_clase.get(clase, [])[int(ini) - 1:int(fin)]
        return Respuesta(url, 200, json.dumps(cuerpo).encode(), "application/json", "sha-" + str(len(self.urls)), 0.0, {})


def test_servicios_pagina_las_clases_grandes_y_agrega_por_grupo(tmp_path):
    clases = ca.CONJUNTOS["servicios"]["clases"]
    regs = [_reg(i, "722511", ageb=f"{i % 7:04d}") for i in range(1500)]
    totales = {c: 0 for c in clases} | {"722511": 1500, "561590": 0}
    ex = ExtractorPaginado(_cuant(**totales), {"722511": regs})
    fila = ca.ejecutar(salida=tmp_path / "a", bitacora=tmp_path / "b.jsonl", bitacora_http=tmp_path / "h.jsonl", ex=ex, token=TOKEN, conjunto="servicios")
    assert fila["resultado"] == "exito" and fila["conjunto"] == "servicios"
    assert len([u for u in ex.urls if "BuscarAreaAct" in u]) == 2                 # 1500 registros = 2 páginas
    out = pd.read_csv(tmp_path / "a" / ca.ARCHIVO_AGREGADO, dtype=str)
    assert set(out.scian_clase) == {"722511"}
    ficha = json.loads((tmp_path / "a" / (ca.ARCHIVO_AGREGADO + ".meta.json")).read_text(encoding="utf-8"))
    assert ficha["grupos"]["722511"] == "restaurantes" and ficha["conjunto"] == "servicios"
    texto = (tmp_path / "a" / ca.ARCHIVO_AGREGADO).read_text(encoding="utf-8")
    assert not any(s in texto for s in SENSIBLES)


def test_los_grupos_solo_usan_clases_scian_verificadas():
    verificadas = {"561510", "561520", "561590", "722511", "722512", "722513", "722514", "722515", "722516", "722517", "722518", "722519",
                   "713113", "713114", "713910", "713930", "487110", "487210", "487990", "712111", "712112", "712131", "712132", "712190"}
    assert set(ca.GRUPO_DE_CLASE) <= verificadas


def _cuant_municipal(url):
    acts, area = re.search(r"/Cuantificar/([^/]+)/(\d{5})/0", url).groups()
    n = int(area[-3:])                                                   # valores sintéticos distintos por municipio
    return [{"AE": a, "AG": area, "Total": str((n * 3 + i) % 9)} for i, a in enumerate(acts.split(","))]


def test_comparacion_municipal_suprime_valores_menores_a_3_y_no_publica_totales(tmp_path):
    ex = ExtractorPaginado(_cuant_municipal, {})
    fila = ca.ejecutar_municipios(salida=tmp_path / "a", bitacora=tmp_path / "b.jsonl", bitacora_http=tmp_path / "h.jsonl", ex=ex, token=TOKEN)
    assert fila["resultado"] == "exito" and len(ex.urls) == len(ca.MUNICIPIOS_COLIMA)
    df = pd.read_csv(tmp_path / "a" / ca.ARCHIVO_MUNICIPIOS, dtype=str, keep_default_na=False)
    assert len(df) == len(ca.MUNICIPIOS_COLIMA) * len(ca.ACTIVIDADES_MUNICIPALES)
    n = pd.to_numeric(df.n_establecimientos[df.n_establecimientos != ""])
    assert not ((n > 0) & (n < 3)).any() and set(df.rango) <= {"", "1-2"}
    assert ((df.n_establecimientos == "") == (df.rango == "1-2")).all()
    assert not {"total", "total_municipio"} & set(df.columns)


def test_comparacion_municipal_sin_total_de_una_actividad_no_escribe(tmp_path):
    ex = ExtractorPaginado(lambda url: [{"AE": "721", "AG": "06001", "Total": "5"}], {})
    fila = ca.ejecutar_municipios(salida=tmp_path / "a", bitacora=tmp_path / "b.jsonl", bitacora_http=tmp_path / "h.jsonl", ex=ex, token=TOKEN)
    assert fila["resultado"] == "fallo" and not (tmp_path / "a" / ca.ARCHIVO_MUNICIPIOS).exists()
