"""Arranque real del tablero (E3): la aplicación se EJECUTA con Streamlit (``streamlit.testing.v1.AppTest``) y se comprueba que no lance excepciones,
que muestre sus ocho pestañas y lo esencial de cada una, y que no dependa por accidente de las librerías del laboratorio (statsmodels, geopandas,
scipy...), que Streamlit Community Cloud NO instala (``tablero/requirements.txt``).

Sin cifras fijas: la bitácora de la captura cambia con cada ejecución, así que aquí solo se comprueba estructura y ausencia de errores.
Sin streamlit/altair se omite (con ``TDL_EXIGIR_TABLERO=1`` su ausencia es un error, como en test_tablero_app.py).
"""
import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

try:
    from streamlit.testing.v1 import AppTest
except ImportError as error:
    if os.environ.get("TDL_EXIGIR_TABLERO") == "1":
        raise ImportError(f"falta una dependencia del tablero ({error.name}) y TDL_EXIGIR_TABLERO=1 exige ejecutar sus pruebas") from error
    pytest.skip("sin streamlit (tablero/requirements.txt)", allow_module_level=True)

RAIZ = Path(__file__).resolve().parent.parent
TABLERO = RAIZ / "tablero"
PESTANAS = ["Resumen", "Pronóstico 2024", "Comparación de modelos", "Proyección 2025–2027", "Mapa de oferta", "Mapa multivariado", "Cómo leerlo",
            "Fuentes y datos"]
# Librerías del laboratorio / captura que la nube NO instala para el tablero.
PROHIBIDAS = {"statsmodels", "geopandas", "shapely", "scipy", "sklearn", "matplotlib", "pyproj", "fiona", "requests", "seaborn"}


@pytest.fixture(scope="module")
def app():
    at = AppTest.from_file(str(TABLERO / "streamlit_app.py"), default_timeout=180)
    at.run()
    return at


def test_el_arranque_en_frio_no_lanza_excepciones(app):
    assert not app.exception, [e.value for e in app.exception]
    assert not app.error, [e.value for e in app.error]


def test_una_segunda_ejecucion_con_la_cache_tampoco_falla(app):
    app.run()
    assert not app.exception, [e.value for e in app.exception]


def test_estan_las_ocho_pestanas_y_ninguna_esta_vacia(app):
    assert [t.label for t in app.tabs] == PESTANAS
    for t in app.tabs:
        contenido = len(t.markdown) + len(t.metric) + len(t.dataframe) + len(t.info) + len(t.warning) + len(t.caption)
        assert contenido > 0, f"la pestaña «{t.label}» no muestra nada"


def test_las_graficas_se_dibujan(app):
    # resumen, pronóstico, comparación (varias), proyección, mapa de oferta y mapa multivariado: al menos una gráfica por cada bloque principal
    assert len(app.get("arrow_vega_lite_chart")) + len(app.get("vega_lite_chart")) >= 6


def test_el_mapa_de_oferta_muestra_metricas_y_aviso_de_frescura_cuando_corresponde(app):
    t = {x.label: x for x in app.tabs}["Mapa de oferta"]
    assert len(t.metric) == 3
    textos = " ".join(str(m.value) for m in list(t.warning) + list(t.info) + list(t.markdown) + list(t.caption))
    assert "oferta registrada" in textos.lower() or "Qué muestra" in textos
    # el aviso de frescura aparece si y solo si el agregado está atrasado respecto de la última captura (se contrasta con su fuente)
    sys.path.insert(0, str(TABLERO))
    try:
        from cargador import cargar_mapa_oferta
        vigente = cargar_mapa_oferta()["frescura"].get("vigente")
    finally:
        sys.path.remove(str(TABLERO))
    assert (len(t.warning) > 0) == (vigente is False)


def test_el_mapa_multivariado_explica_los_ejes_y_la_incertidumbre(app):
    t = {x.label: x for x in app.tabs}["Mapa multivariado"]
    textos = " ".join(str(m.value) for m in list(t.markdown) + list(t.caption) + list(t.info))
    assert "Cómo leer los ejes" in textos and "con qué cautela" in textos


def test_la_pestana_de_fuentes_trae_el_bloque_de_calidad_de_la_captura(app):
    t = {x.label: x for x in app.tabs}["Fuentes y datos"]
    textos = " ".join(str(m.value) for m in t.markdown)
    assert "Calidad de la captura" in textos and "Disponibilidad conciliada" in textos


def test_el_tablero_no_importa_librerias_del_laboratorio_ni_modulos_no_declarados():
    """Análisis estático de lo que importan el tablero y los módulos de ``pipeline`` que este carga."""
    archivos = [TABLERO / "cargador.py", TABLERO / "graficas.py", TABLERO / "streamlit_app.py",
                RAIZ / "pipeline" / "frescura.py", RAIZ / "pipeline" / "conciliacion_actions.py", RAIZ / "pipeline" / "config.py"]
    importados = set()
    for a in archivos:
        for n in ast.walk(ast.parse(a.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                importados |= {x.name.split(".")[0] for x in n.names}
            elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
                importados.add(n.module.split(".")[0])
    assert not (importados & PROHIBIDAS), f"el tablero importa librerías que la nube no instala: {sorted(importados & PROHIBIDAS)}"
    permitidas = set(sys.stdlib_module_names) | {"streamlit", "altair", "pandas", "numpy", "cargador", "graficas", "pipeline", "__future__"}
    assert importados <= permitidas, f"importaciones fuera de la biblioteca estándar y de tablero/requirements.txt: {sorted(importados - permitidas)}"


def test_requirements_del_tablero_no_incluyen_librerias_del_laboratorio():
    for nombre in ("requirements.txt", "requirements.lock.txt"):
        paquetes = {ln.split("==")[0].strip().lower().replace("_", "-") for ln in (TABLERO / nombre).read_text(encoding="utf-8").splitlines()
                    if "==" in ln and not ln.lstrip().startswith(("#", "--"))}
        assert not (paquetes & {"statsmodels", "geopandas", "scipy", "shapely", "scikit-learn", "matplotlib"}), (nombre, paquetes)


def test_cargar_todo_funciona_como_en_la_nube_sin_la_raiz_en_sys_path_y_sin_librerias_del_laboratorio():
    """Réplica de Streamlit Community Cloud: SOLO ``tablero/`` en ``sys.path`` (la raíz del repositorio NO está) y otro directorio de trabajo.

    Regresión del ``ModuleNotFoundError: pipeline`` del despliegue público. Además, tras cargar todo no debe haber librerías del laboratorio en memoria.
    """
    codigo = (
        "import sys, os\n"
        "raiz = os.path.normcase(os.path.realpath(sys.argv[1]))\n"
        "sys.path[:] = [p for p in sys.path if os.path.normcase(os.path.realpath(p or '.')) != raiz]\n"
        "sys.path.insert(0, sys.argv[2])\n"
        "import cargador as cg\n"
        "cg.cargar_todo(); cg.cargar_multivariado(); cg.cargar_calidad_captura()\n"
        "malos = sorted({m.split('.')[0] for m in sys.modules} & set(sys.argv[3].split(',')))\n"
        "print('MALOS=' + ','.join(malos))\n"
    )
    pythonpath = os.pathsep.join(p for p in sys.path if p and Path(p).resolve() != RAIZ)
    with tempfile.TemporaryDirectory() as otro:
        r = subprocess.run([sys.executable, "-X", "utf8", "-c", codigo, str(RAIZ), str(TABLERO), ",".join(sorted(PROHIBIDAS))],
                           capture_output=True, text=True, timeout=120, cwd=otro, env={**os.environ, "PYTHONPATH": pythonpath})
    assert r.returncode == 0, r.stderr[-1500:]
    assert r.stdout.strip().endswith("MALOS="), f"se cargaron librerías del laboratorio: {r.stdout.strip()}"


def test_el_mapa_de_oferta_se_convierte_en_grafica_una_sola_vez_por_version_de_datos():
    texto = (TABLERO / "streamlit_app.py").read_text(encoding="utf-8")
    assert "def _grafica_mapa_oferta" in texto and "gr.mapa_oferta_ageb(mp[" not in texto


def test_un_modulo_cargador_obsoleto_en_memoria_no_rompe_la_aplicacion():
    """Regresión del tablero público (2026-12-01): tras un redespliegue en caliente, el SCRIPT de la app era el nuevo pero el módulo ``cargador`` en memoria
    (sys.modules) era el anterior, y fallaba con ModuleNotFoundError en cargar_mapa_oferta. La app debe importar siempre sus módulos hermanos desde el disco."""
    import types

    import streamlit as st

    obsoleto = types.ModuleType("cargador")

    def cargar_todo(*_a, **_k):
        raise ModuleNotFoundError("No module named 'pipeline'")

    obsoleto.cargar_todo = cargar_todo
    obsoleto.ErrorDatos = type("ErrorDatos", (Exception,), {})
    previo = sys.modules.get("cargador")
    sys.modules["cargador"] = obsoleto
    st.cache_data.clear()                       # sin esto, una caché de otra prueba ocultaría la llamada a cargar_todo
    try:
        at = AppTest.from_file(str(TABLERO / "streamlit_app.py"), default_timeout=180)
        at.run()
        assert not at.exception, [e.value for e in at.exception]
        assert [t.label for t in at.tabs] == PESTANAS
    finally:
        if previo is not None:
            sys.modules["cargador"] = previo
        else:
            sys.modules.pop("cargador", None)
