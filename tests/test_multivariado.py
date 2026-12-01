"""Laboratorio multivariado de E3 (laboratorio/multivariado/): Mardia, Mahalanobis, PCA, MANOVA, Box's M, permutaciones y orquestador.

Dos grupos: pruebas con datos SIMULADOS (semilla fija; verifican las fórmulas contra referencias independientes: scipy en el caso p = 1, statsmodels
para MANOVA y propiedades del PCA; no son resultados del proyecto) y pruebas con el bronce REAL de Base70 (cifras de la matriz de los 19 centros de playa).

Requieren scipy, statsmodels y matplotlib (requirements-lab.txt). Sin ellas el módulo se omite con un motivo explícito, salvo que
``TDL_EXIGIR_PRONOSTICOS=1`` (lo fija ci.yml), en cuyo caso su ausencia es un error.
"""
import importlib.util
import json
import os

import numpy as np
import pandas as pd
import pytest

_FALTAN = [m for m in ("scipy", "statsmodels", "matplotlib") if importlib.util.find_spec(m) is None]
if _FALTAN:
    _MOTIVO = f"PRUEBAS MULTIVARIADAS NO EJECUTADAS: faltan {', '.join(_FALTAN)} (instalar requirements-lab.txt)"
    if os.environ.get("TDL_EXIGIR_PRONOSTICOS") == "1":
        raise ImportError(_MOTIVO + " y TDL_EXIGIR_PRONOSTICOS=1 exige ejecutarlas")
    pytest.skip(_MOTIVO, allow_module_level=True)

from scipy import stats  # noqa: E402

from laboratorio.multivariado import datos as dt  # noqa: E402
from laboratorio.multivariado import ejecutar as ej  # noqa: E402
from laboratorio.multivariado import estadistica as est  # noqa: E402

from .conftest import BRONCE_BASE70  # noqa: E402

hay_bronce = pytest.mark.skipif(not BRONCE_BASE70.exists(), reason="sin data/bronce de Base70")


def _normal(n=400, p=4, semilla=1):
    rng = np.random.default_rng(semilla)
    A = rng.normal(size=(p, p))
    return rng.normal(size=(n, p)) @ A + rng.normal(size=p)


# ---------------------------------------------------------------- Mardia y Mahalanobis (simulados)
def test_mardia_con_una_variable_es_la_asimetria_al_cuadrado_y_la_curtosis_de_scipy():
    x = np.random.default_rng(3).gamma(2.0, size=300)
    m = est.mardia(x[:, None])
    assert m["b1p"] == pytest.approx(stats.skew(x, bias=True) ** 2, rel=1e-10)
    assert m["b2p"] == pytest.approx(stats.kurtosis(x, fisher=False, bias=True), rel=1e-10)
    assert m["gl_asimetria"] == 1 and m["rechaza_normalidad_5pct"] is True   # una gamma sesgada se rechaza


def test_mardia_es_invariante_a_transformaciones_afines_y_no_rechaza_una_normal_simulada():
    X = _normal()
    A = np.array([[2.0, 0.3, 0, 1], [0, 1.5, 0.2, 0], [0.5, 0, 3.0, 0], [0, 0.1, 0, 0.7]])
    a, b = est.mardia(X), est.mardia(X @ A + 10)
    assert a["b1p"] == pytest.approx(b["b1p"], rel=1e-8) and a["b2p"] == pytest.approx(b["b2p"], rel=1e-8)
    assert a["p_asimetria"] > 0.01 and a["p_curtosis"] > 0.01 and a["gl_asimetria"] == 20 and a["curtosis_esperada"] == 24


def test_mardia_detecta_colas_pesadas_y_la_correccion_de_muestra_pequena_solo_agranda_a():
    rng = np.random.default_rng(5)
    X = rng.standard_t(df=3, size=(250, 3))
    m = est.mardia(X)
    assert m["rechaza_normalidad_5pct"] is True and m["z_curtosis"] > 3
    assert m["A_corregida_muestra_pequena"] > m["A"]


def test_las_distancias_de_mahalanobis_suman_n_por_p_y_el_qq_esta_ordenado():
    X = _normal(n=120, p=3)
    d2 = est.mahalanobis2(X)
    assert d2.sum() == pytest.approx(120 * 3, rel=1e-10) and (d2 >= 0).all()
    qq = est.qq_mahalanobis(X)
    assert len(qq) == 120 and qq["cuantil_chi2"].is_monotonic_increasing and qq["d2_ordenada"].is_monotonic_increasing
    assert np.corrcoef(qq["cuantil_chi2"], qq["d2_ordenada"])[0, 1] > 0.97     # normal simulada: casi una recta


def test_covarianza_y_correlacion_son_simetricas_y_consistentes():
    X = _normal(n=60, p=3)
    S, R = est.covarianza_correlacion(X)
    assert np.allclose(S, S.T) and np.allclose(np.diag(R), 1)
    assert R[0, 1] == pytest.approx(S[0, 1] / np.sqrt(S[0, 0] * S[1, 1]))


# ---------------------------------------------------------------- PCA (simulado)
def test_pca_estandarizado_cumple_sus_identidades():
    X = _normal(n=150, p=5, semilla=9) * np.array([1, 10, 100, 0.1, 5])           # escalas muy distintas: estandarizar es imprescindible
    r = est.pca_estandarizado(X)
    assert r["valores"].sum() == pytest.approx(5) and r["varianza_explicada"].sum() == pytest.approx(1)
    assert np.allclose(r["vectores"].T @ r["vectores"], np.eye(5), atol=1e-10)
    assert np.allclose(r["puntajes"].var(axis=0, ddof=1), r["valores"], atol=1e-9)           # varianza del puntaje = valor propio
    corr = [np.corrcoef(X[:, i], r["puntajes"][:, j])[0, 1] for i in range(5) for j in range(5)]
    assert np.allclose(np.array(corr).reshape(5, 5), r["cargas"], atol=1e-9)               # carga = correlación variable-componente
    assert (np.diff(r["valores"]) <= 1e-12).all()
    assert all(r["vectores"][np.argmax(np.abs(r["vectores"][:, j])), j] > 0 for j in range(5))
    r2 = est.pca_estandarizado(X * 1000 + 7)                                                     # invariante a escala y posición
    assert np.allclose(r["valores"], r2["valores"]) and np.allclose(np.abs(r["cargas"]), np.abs(r2["cargas"]))


def test_el_bootstrap_de_centros_es_determinista_y_acota_la_varianza_explicada():
    rng = np.random.default_rng(11)
    X = _normal(n=60, p=4, semilla=2)
    centros = np.repeat(np.arange(12), 5)
    a = est.pca_bootstrap_centros(X, centros, B=60)
    b = est.pca_bootstrap_centros(X, centros, B=60)
    assert all(np.array_equal(a[k], b[k]) for k in ("var_inf", "var_sup", "carga_inf", "carga_sup"))
    assert (a["var_inf"] <= a["var_sup"]).all() and a["carga_inf"].shape == (3, 4) and rng is not None
    assert (a["carga_inf"] <= a["carga_sup"]).all()


# ---------------------------------------------------------------- MANOVA (simulado) frente a statsmodels
def _grupos(semilla=4, n=(8, 10, 12), efecto=0.8):
    rng = np.random.default_rng(semilla)
    Y = np.vstack([rng.normal(size=(k, 3)) @ np.array([[1, .4, 0], [0, 1, .3], [0, 0, 1]]) + i * efecto for i, k in enumerate(n)])
    return Y, np.repeat(["a", "b", "c"], n)


def test_manova_coincide_con_statsmodels_en_wilks_pillai_f_y_p():
    from statsmodels.multivariate.manova import MANOVA

    Y, g = _grupos()
    mio = est.manova(Y, g)
    df = pd.DataFrame(Y, columns=["y1", "y2", "y3"]).assign(g=g)
    ref = MANOVA.from_formula("y1 + y2 + y3 ~ g", data=df).mv_test().results["g"]["stat"]
    w, p = ref.loc["Wilks' lambda"], ref.loc["Pillai's trace"]
    assert mio["wilks"] == pytest.approx(w["Value"], rel=1e-9) and mio["F_wilks"] == pytest.approx(w["F Value"], rel=1e-9)
    assert mio["p_wilks"] == pytest.approx(w["Pr > F"], rel=1e-7) and mio["gl1_wilks"] == w["Num DF"] and mio["gl2_wilks"] == pytest.approx(w["Den DF"])
    assert mio["pillai"] == pytest.approx(p["Value"], rel=1e-9) and mio["F_pillai"] == pytest.approx(p["F Value"], rel=1e-9)
    assert mio["p_pillai"] == pytest.approx(p["Pr > F"], rel=1e-7)
    assert mio["hotelling_lawley"] >= mio["roy"] > 0 and len(mio["valores_propios"]) == 3


def test_manova_sin_efecto_no_es_significativo_y_con_efecto_si():
    Y0, g = _grupos(efecto=0.0, n=(30, 30, 30))
    Y1, _ = _grupos(efecto=1.5, n=(30, 30, 30))
    assert est.manova(Y0, g)["p_pillai"] > 0.05 and est.manova(Y1, g)["p_pillai"] < 1e-6


def test_varios_anova_no_son_una_manova_y_ajustan_por_bonferroni():
    """Dos respuestas muy correlacionadas con un efecto pequeño y opuesto a la correlación: cada ANOVA es débil, la MANOVA lo ve junto."""
    rng = np.random.default_rng(21)
    n = 40
    z = rng.normal(size=(2 * n, 1))
    z[:n] -= z[:n].mean()
    z[n:] -= z[n:].mean()           # sin diferencia de grupo en la parte común: solo queda el efecto en la diferencia y1 - y2
    ruido = rng.normal(size=(2 * n, 2)) * 0.15
    Y = np.hstack([z, z]) + ruido
    g = np.repeat(["a", "b"], n)
    Y[g == "b", 0] += 0.2
    Y[g == "b", 1] -= 0.2
    anova = est.anova_univariados(Y, g, ["y1", "y2"])
    assert (anova["p"] > 0.05).all() and (anova["p_bonferroni"] >= anova["p"]).all()
    assert est.manova(Y, g)["p_pillai"] < 1e-6


def test_box_m_es_cero_con_covarianzas_iguales_y_grande_con_covarianzas_distintas():
    rng = np.random.default_rng(8)
    B = rng.normal(size=(30, 3))
    Y = np.vstack([B, B + 5, B - 2])                                     # misma dispersión en los tres grupos
    g = np.repeat(["a", "b", "c"], 30)
    r = est.box_m(Y, g)
    assert abs(r["M"]) < 1e-8 and r["p"] > 0.99 and r["tamano_suficiente"] is True and r["gl"] == 12
    Y2 = np.vstack([B, B * 3, B * 0.3])
    assert est.box_m(Y2, g)["p"] < 1e-6
    assert est.box_m(B[:12], np.repeat(["a", "b", "c"], 4))["tamano_suficiente"] is False  # n_i - 1 <= p: tamaño insuficiente


def test_las_permutaciones_son_deterministas_y_la_p_tiene_el_piso_1_sobre_B_mas_1():
    Y, g = _grupos(efecto=2.0, n=(6, 6, 6))
    a = est.prueba_permutacion_centros(Y, g, B=199)
    b = est.prueba_permutacion_centros(Y, g, B=199)
    assert a == b and a["p_permutacion"] >= 1 / 200 and a["p_permutacion"] < 0.05
    Y0, g0 = _grupos(efecto=0.0, n=(6, 6, 6))
    assert est.prueba_permutacion_centros(Y0, g0, B=199)["p_permutacion"] > 0.05


def test_la_permutacion_por_centro_conserva_a_cada_centro_con_todos_sus_anios():
    rng = np.random.default_rng(13)
    centros = np.repeat(np.arange(12), 4)
    efecto_centro = rng.normal(size=(12, 3)) * 2                         # los años de un centro se parecen entre sí (dependencia)
    Y = efecto_centro[centros] + rng.normal(size=(48, 3)) * 0.3
    grupo = np.repeat(np.array(["a", "b", "c"] * 4), 4)
    a = est.prueba_permutacion_observaciones_por_centro(Y, centros, grupo, B=199)
    assert a == est.prueba_permutacion_observaciones_por_centro(Y, centros, grupo, B=199)
    assert a["p_permutacion"] > 0.05                                     # sin efecto de grupo la dependencia NO produce falsos positivos
    assert est.manova(Y, grupo)["p_pillai"] < 1  # la prueba ingenua se calcula, pero no es la que se reporta


# ---------------------------------------------------------------- datos reales (bronce de Base70)
@pytest.fixture(scope="module")
def matriz():
    return dt.cargar_matriz()


@pytest.mark.datos
@hay_bronce
def test_la_matriz_tiene_los_grupos_de_e0_y_171_observaciones(matriz):
    assert matriz.shape == (171, 10) and matriz.isna().sum().sum() == 0
    assert matriz.groupby("grupo")["centro"].nunique().to_dict() == {"Integralmente Planeados": 5, "Otros": 7, "Tradicionales": 7}
    assert matriz.groupby("grupo").size().to_dict() == {"Integralmente Planeados": 45, "Otros": 63, "Tradicionales": 63}
    assert matriz["anio"].min() == 2016 and matriz["anio"].max() == 2024 and not matriz.duplicated(["centro", "anio"]).any()
    assert len(dt.VARIABLES) >= 5 and set(dt.RESPUESTAS_MANOVA) <= set(dt.VARIABLES)
    assert matriz["ocupacion_pct"].between(0, 100).all() and matriz["pct_no_residentes"].between(0, 100).all()
    assert (matriz["estadia_noches"] > 0).all() and (matriz["densidad_ocupacion"] > 0).all()


@pytest.mark.datos
@hay_bronce
def test_una_fila_de_la_matriz_se_recalcula_a_mano_desde_el_bronce(matriz):
    crudo = pd.read_csv(BRONCE_BASE70, sep="\t", encoding="utf-8-sig", dtype={"mes": str})
    c = crudo[(crudo["centro"] == "Manzanillo") & (crudo["anio"] == 2019)]
    assert len(c) > 12                                                    # varias categorías por mes
    ocupados = (c["cuartos_ocupados_residentes"] + c["cuartos_ocupados_no_residentes"]).sum()
    f = matriz[(matriz["centro"] == "Manzanillo") & (matriz["anio"] == 2019)].iloc[0]
    assert f["ocupacion_pct"] == pytest.approx(100 * ocupados / c["cuartos_disponibles"].sum())
    assert f["estadia_noches"] == pytest.approx((c["turistas_noche_residentes"] + c["turistas_noche_no_residentes"]).sum()
                                                / (c["llegada_turistas_residentes"] + c["llegada_turistas_no_residentes"]).sum())
    assert f["pct_no_residentes"] == pytest.approx(100 * c["cuartos_ocupados_no_residentes"].sum() / ocupados)
    assert f["grupo"] == "Tradicionales" and f["log10_cuartos_disponibles"] == pytest.approx(np.log10(c["cuartos_disponibles"].sum()))


@pytest.mark.datos
@hay_bronce
def test_las_medias_por_centro_son_19_y_sin_covid_excluye_dos_anios(matriz):
    cm = dt.medias_por_centro(matriz)
    assert len(cm) == 19 and cm.groupby("grupo")["centro"].count().to_dict() == {"Integralmente Planeados": 5, "Otros": 7, "Tradicionales": 7}
    sin = dt.medias_por_centro(matriz, excluir_covid=True)
    c0 = matriz[(matriz["centro"] == "Acapulco") & ~matriz["anio"].isin(dt.COVID)]["ocupacion_pct"].mean()
    assert sin.set_index("centro").loc["Acapulco", "ocupacion_pct"] == pytest.approx(c0)


@pytest.mark.datos
@hay_bronce
def test_los_nombres_de_los_componentes_se_sostienen_en_las_cargas_reales(matriz):
    r = est.pca_estandarizado(matriz[list(dt.VARIABLES)].to_numpy(float))
    cargas = pd.DataFrame(r["cargas"], index=list(dt.VARIABLES), columns=[f"PC{i + 1}" for i in range(len(dt.VARIABLES))])
    for pc, info in ej.COMPONENTES.items():
        for var, signo in info["sostienen"].items():
            assert signo * cargas.loc[var, pc] >= ej.UMBRAL_CARGA - 0.05, (pc, var, cargas.loc[var, pc])
    assert (r["valores"] > 1).sum() == 3 and r["varianza_explicada"][:2].sum() == pytest.approx(0.681, abs=0.002)


@pytest.mark.datos
@hay_bronce
def test_el_orquestador_es_reproducible_y_los_resultados_versionados_estan_al_dia(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    ej.ejecutar(a)
    ej.ejecutar(b)
    archivos = sorted(p.relative_to(a).as_posix() for p in a.rglob("*") if p.is_file())
    assert "manova.json" in archivos and "figuras/04_biplot_pc1_pc2.png" in archivos and len(archivos) == 18
    for rel in archivos:
        assert (a / rel).read_bytes() == (b / rel).read_bytes(), rel                       # dos corridas: mismos bytes (también los PNG)
    for rel in (x for x in archivos if not x.endswith(".png")):
        nuevo, publicado = (a / rel).read_text(encoding="utf-8"), (ej.SALIDA / rel).read_text(encoding="utf-8")
        if rel == "resumen.json":
            nuevo, publicado = (json.loads(t) for t in (nuevo, publicado))
            nuevo.pop("versiones"), publicado.pop("versiones")
        assert nuevo == publicado, f"{rel} versionado no coincide con una corrida nueva: ejecute python -m laboratorio.multivariado"
    man = json.loads((a / "manova.json").read_text(encoding="utf-8"))
    assert man["ingenuo_171_observaciones_NO_VALIDO"]["p_pillai"] < 1e-6 < 0.05 < man["principal_medias_por_centro_n19"]["p_pillai"]


@pytest.mark.datos
@hay_bronce
def test_la_cli_escribe_en_la_carpeta_pedida(tmp_path, capsys):
    assert ej.main(["--salida", str(tmp_path / "x"), "--permutaciones", "19", "--bootstrap", "10"]) == 0
    assert "171 centro-año, 19 centros" in capsys.readouterr().out and (tmp_path / "x" / "resumen.json").is_file()


def test_valores_propios_fuera_del_rango_de_H_son_cero_exacto_y_no_dependen_del_orden():
    """Regresión: con p = 4 y 3 grupos, rango(H) <= 2; los valores propios 3 y 4 salían ~1e-17 y cambiaban entre plataformas."""
    rng = np.random.default_rng(7)
    Y = rng.normal(size=(19, 4))
    g = np.array(["a"] * 5 + ["b"] * 7 + ["c"] * 7)
    r = est.manova(Y, g)
    assert r["valores_propios"][2:] == [0.0, 0.0] and min(r["valores_propios"][:2]) > 0
    orden = rng.permutation(len(Y))                                  # otro orden de suma en H y E: mismo resultado
    r2 = est.manova(Y[orden], g[orden])
    assert r2["valores_propios"][2:] == [0.0, 0.0]
    assert r2["valores_propios"][:2] == pytest.approx(r["valores_propios"][:2], rel=1e-12)
    assert r2["pillai"] == pytest.approx(r["pillai"], rel=1e-12) and r2["wilks"] == pytest.approx(r["wilks"], rel=1e-12)


def test_un_valor_propio_no_despreciable_fuera_del_rango_esperado_no_se_oculta():
    H = np.diag([1.0, 0.5, 1e-3])                                    # el tercero no es ruido: debe fallar si se pide s = 2
    with pytest.raises(ArithmeticError):
        est._estadisticos(H, np.eye(3), 2)
    assert est._estadisticos(H, np.eye(3), 3).tolist() == pytest.approx([1.0, 0.5, 1e-3])


def test_el_notebook_de_e3_se_ejecuta_y_verifica_contra_los_resultados_versionados():
    """El notebook recalcula Mardia (con implementación independiente), PCA y MANOVA y los compara con los archivos publicados."""
    from pathlib import Path

    nb = json.loads((Path(__file__).resolve().parents[1] / "notebooks" / "multivariado_e3.ipynb").read_text(encoding="utf-8"))
    espacio: dict = {}
    n = 0
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            exec(compile("".join(c["source"]), "multivariado_e3.ipynb", "exec"), espacio)  # noqa: S102 - código propio versionado
            n += 1
    assert n == 6 and len(espacio["M"]) == 171 and espacio["man"]["N"] == 19
