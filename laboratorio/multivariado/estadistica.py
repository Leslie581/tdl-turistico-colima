"""Estadística multivariada de E3 con numpy/scipy: covarianzas, Mardia, Mahalanobis, PCA, MANOVA, Box's M y permutaciones.

Todo es determinista (las remuestras usan ``numpy.random.default_rng`` con semilla fija). Las implementaciones se verifican en
``tests/test_multivariado.py`` contra referencias independientes: el caso p = 1 de Mardia (asimetría y curtosis de scipy),
la invarianza afín, ``statsmodels`` MANOVA (Wilks y Pillai con sus F) y propiedades del PCA.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from scipy.linalg import eigh

SEMILLA = 20261130


# ------------------------------------------------------------------ matrices y distancias
def covarianza_correlacion(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    X = np.asarray(X, dtype=float)
    return np.cov(X, rowvar=False, ddof=1), np.corrcoef(X, rowvar=False)


def mahalanobis2(X: np.ndarray) -> np.ndarray:
    """Distancias de Mahalanobis al cuadrado respecto de la media, con la covarianza de máxima verosimilitud (divisor n)."""
    X = np.asarray(X, dtype=float)
    Xc = X - X.mean(axis=0)
    S = Xc.T @ Xc / len(X)
    return np.einsum("ij,jk,ik->i", Xc, np.linalg.inv(S), Xc)


def mardia(X: np.ndarray) -> dict:
    """Prueba de Mardia (1970): asimetría b1p y curtosis b2p multivariadas.

    b1p = (1/n^2) sum_ij m_ij^3 ; A = n b1p / 6 ~ chi2 con p(p+1)(p+2)/6 gl bajo normalidad.
    b2p = (1/n) sum_i m_ii^2 ; z = (b2p - p(p+2)) / sqrt(8p(p+2)/n) ~ N(0,1).
    Con n < 20 se informa además la asimetría con la corrección de muestra pequeña de Mardia (A corregida).
    """
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    Xc = X - X.mean(axis=0)
    S = Xc.T @ Xc / n
    M = Xc @ np.linalg.inv(S) @ Xc.T
    b1 = float((M**3).sum() / n**2)
    b2 = float((np.diag(M) ** 2).sum() / n)
    gl = p * (p + 1) * (p + 2) / 6
    A = n * b1 / 6
    z = (b2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    k = (p + 1) * (n + 1) * (n + 3) / (n * ((n + 1) * (p + 1) - 6))
    A_corr = n * b1 * k / 6
    return {"n": n, "p": p, "b1p": b1, "b2p": b2, "gl_asimetria": gl, "A": float(A), "p_asimetria": float(stats.chi2.sf(A, gl)),
            "A_corregida_muestra_pequena": float(A_corr), "p_asimetria_corregida": float(stats.chi2.sf(A_corr, gl)),
            "curtosis_esperada": float(p * (p + 2)), "z_curtosis": float(z), "p_curtosis": float(2 * stats.norm.sf(abs(z))),
            "rechaza_normalidad_5pct": bool(stats.chi2.sf(A, gl) < 0.05 or 2 * stats.norm.sf(abs(z)) < 0.05)}


def qq_mahalanobis(X: np.ndarray) -> pd.DataFrame:
    """Cuantiles teóricos chi2(p) frente a d^2 ordenadas (posiciones de trazado (i - 0.5)/n)."""
    d2 = np.sort(mahalanobis2(X))
    n, p = len(d2), np.asarray(X).shape[1]
    q = stats.chi2.ppf((np.arange(1, n + 1) - 0.5) / n, p)
    return pd.DataFrame({"cuantil_chi2": q, "d2_ordenada": d2})


# ------------------------------------------------------------------ PCA
def pca_estandarizado(X: np.ndarray) -> dict:
    """PCA de la matriz de correlaciones (variables estandarizadas, media 0 y desviación 1 con ddof = 1).

    Signo: se fija de modo que la mayor carga absoluta de cada componente sea positiva (la elección del signo es arbitraria).
    ``cargas`` = vectores propios x sqrt(valor propio) = correlación de cada variable con el componente.
    """
    X = np.asarray(X, dtype=float)
    mu, sd = X.mean(axis=0), X.std(axis=0, ddof=1)
    Z = (X - mu) / sd
    R = np.corrcoef(X, rowvar=False)
    val, vec = np.linalg.eigh(R)
    orden = np.argsort(val)[::-1]
    val, vec = val[orden], vec[:, orden]
    for j in range(vec.shape[1]):
        if vec[np.argmax(np.abs(vec[:, j])), j] < 0:
            vec[:, j] = -vec[:, j]
    return {"media": mu, "desv": sd, "valores": val, "vectores": vec, "cargas": vec * np.sqrt(val), "puntajes": Z @ vec,
            "varianza_explicada": val / val.sum()}


def pca_bootstrap_centros(X: np.ndarray, centros: np.ndarray, B: int = 1000, semilla: int = SEMILLA, k: int = 3) -> dict:
    """Incertidumbre del PCA: remuestreo de CENTROS completos (con todos sus años), porque los años de un centro no son independientes.

    Alinea cada componente remuestreado con el original (mayor |producto punto| entre vectores propios y signo común).
    Devuelve intervalos percentiles 2.5-97.5 de la varianza explicada y de las cargas de los primeros k componentes.
    """
    X, centros = np.asarray(X, dtype=float), np.asarray(centros)
    base = pca_estandarizado(X)
    ids = np.unique(centros)
    filas = {c: np.where(centros == c)[0] for c in ids}
    rng = np.random.default_rng(semilla)
    var = np.empty((B, k))
    cargas = np.empty((B, k, X.shape[1]))
    for b in range(B):
        sel = rng.choice(ids, size=len(ids), replace=True)
        Xb = X[np.concatenate([filas[c] for c in sel])]
        r = pca_estandarizado(Xb)
        for j in range(k):
            prod = base["vectores"][:, j] @ r["vectores"]
            m = int(np.argmax(np.abs(prod)))
            s = np.sign(prod[m])
            var[b, j] = r["varianza_explicada"][m]
            cargas[b, j] = s * r["cargas"][:, m]
    return {"var_inf": np.percentile(var, 2.5, axis=0), "var_sup": np.percentile(var, 97.5, axis=0),
            "carga_inf": np.percentile(cargas, 2.5, axis=0), "carga_sup": np.percentile(cargas, 97.5, axis=0), "B": B}


# ------------------------------------------------------------------ MANOVA de un factor
def _sscp(Y: np.ndarray, g: np.ndarray) -> tuple[np.ndarray, np.ndarray, int, int, int]:
    Y = np.asarray(Y, dtype=float)
    niveles = np.unique(g)
    gm = Y.mean(axis=0)
    H = np.zeros((Y.shape[1],) * 2)
    E = np.zeros_like(H)
    for nv in niveles:
        Yi = Y[g == nv]
        m = Yi.mean(axis=0)
        H += len(Yi) * np.outer(m - gm, m - gm)
        E += (Yi - m).T @ (Yi - m)
    return H, E, len(Y), len(niveles), Y.shape[1]


# Umbral relativo para aceptar que un valor propio de E^-1 H que el álgebra obliga a ser 0 lo es numéricamente. El ruido de
# punto flotante observado es ~1e-17 (4.8e-17 en Linux y 1.2e-17 en Windows sobre el mismo dato, con lam_max ~ 1); 1e-8 deja
# varios órdenes de margen y queda muy por debajo de cualquier efecto que se interprete. Si se supera, no se anula: se falla.
TOL_RANGO = 1e-8


def _estadisticos(H: np.ndarray, E: np.ndarray, s: int | None = None) -> np.ndarray:
    """Valores propios de E^-1 H (positivos, ordenados de mayor a menor).

    rango(H) <= s = min(p, grupos - 1), así que los valores propios a partir del s-ésimo son 0 por construcción. Se fijan en 0.0
    exacto porque su valor calculado (~1e-17) es ruido que cambia entre plataformas y BLAS; si alguno no es despreciable
    frente al mayor (TOL_RANGO), se lanza un error en lugar de ocultarlo.
    """
    lam = np.clip(np.sort(eigh(H, E, eigvals_only=True))[::-1], 0, None)
    if s is not None and s < len(lam):
        escala = max(float(lam[0]), 1.0)
        if np.any(lam[s:] > TOL_RANGO * escala):
            raise ArithmeticError(f"valores propios que deberían ser 0 no lo son: {lam[s:].tolist()} (escala {escala})")
        lam[s:] = 0.0
    return lam


def manova(Y: np.ndarray, g: np.ndarray) -> dict:
    """MANOVA de un factor: lambda de Wilks (F de Rao) y traza de Pillai (F aproximada); incluye además Hotelling-Lawley y Roy."""
    H, E, N, a, p = _sscp(Y, g)
    lam = _estadisticos(H, E, min(p, a - 1))
    q, v = a - 1, N - a
    wilks = float(np.prod(1 / (1 + lam)))
    pillai = float(np.sum(lam / (1 + lam)))
    # Wilks: aproximación F de Rao
    t = np.sqrt((p**2 * q**2 - 4) / (p**2 + q**2 - 5)) if p**2 + q**2 - 5 > 0 else 1.0
    w = v - (p - q + 1) / 2
    df1, df2 = p * q, w * t - (p * q - 2) / 2
    wt = wilks ** (1 / t)
    Fw = (1 - wt) / wt * df2 / df1
    # Pillai: aproximación F
    s = min(p, q)
    m_, n_ = (abs(p - q) - 1) / 2, (v - p - 1) / 2
    d1p, d2p = s * (2 * m_ + s + 1), s * (2 * n_ + s + 1)
    Fp = (2 * n_ + s + 1) / (2 * m_ + s + 1) * pillai / (s - pillai)
    return {"N": N, "grupos": a, "p": p, "wilks": wilks, "F_wilks": float(Fw), "gl1_wilks": float(df1), "gl2_wilks": float(df2),
            "p_wilks": float(stats.f.sf(Fw, df1, df2)), "pillai": pillai, "F_pillai": float(Fp), "gl1_pillai": float(d1p),
            "gl2_pillai": float(d2p), "p_pillai": float(stats.f.sf(Fp, d1p, d2p)), "hotelling_lawley": float(lam.sum()),
            "roy": float(lam[0]), "valores_propios": lam.tolist()}


def anova_univariados(Y: np.ndarray, g: np.ndarray, nombres: list[str]) -> pd.DataFrame:
    """Un ANOVA de un factor por respuesta (lo que se haría sin MANOVA), con p ajustada de Bonferroni."""
    filas = []
    niveles = np.unique(g)
    for j, nom in enumerate(nombres):
        F, pv = stats.f_oneway(*[np.asarray(Y)[g == nv, j] for nv in niveles])
        filas.append({"respuesta": nom, "F": float(F), "p": float(pv)})
    df = pd.DataFrame(filas)
    df["p_bonferroni"] = (df["p"] * len(df)).clip(upper=1.0)
    return df


def prueba_permutacion_centros(Ymedias: np.ndarray, grupos_centro: np.ndarray, B: int = 9999, semilla: int = SEMILLA) -> dict:
    """Traza de Pillai sobre las medias por centro (n = 19, una observación independiente por centro) con p por permutación.

    Se permutan las etiquetas de grupo entre los centros (tamaños 5/7/7 intactos). No exige normalidad; sí intercambiabilidad de los
    centros bajo la hipótesis nula. Valor p = (1 + #{T* >= T}) / (B + 1).
    """
    Y = np.asarray(Ymedias, dtype=float)
    g0 = np.asarray(grupos_centro)
    gm = Y.mean(axis=0)
    Yc = Y - gm
    T = Yc.T @ Yc
    niveles = np.unique(g0)

    def pillai(g: np.ndarray) -> float:
        H = np.zeros_like(T)
        for nv in niveles:
            m = Yc[g == nv].mean(axis=0)
            H += (g == nv).sum() * np.outer(m, m)
        lam = _estadisticos(H, T - H)
        return float(np.sum(lam / (1 + lam)))

    obs = pillai(g0)
    rng = np.random.default_rng(semilla)
    mayores = sum(pillai(rng.permutation(g0)) >= obs - 1e-12 for _ in range(B))
    return {"pillai_observado": obs, "B": B, "p_permutacion": float((1 + mayores) / (B + 1))}


def prueba_permutacion_observaciones_por_centro(Y: np.ndarray, centros: np.ndarray, grupo_obs: np.ndarray,
                                                B: int = 9999, semilla: int = SEMILLA) -> dict:
    """Pillai sobre las 171 observaciones centro-año, con la distribución nula obtenida permutando las etiquetas ENTRE CENTROS.

    Es válida aunque los años de un centro estén correlacionados: lo que se intercambia es el centro completo.
    """
    Y = np.asarray(Y, dtype=float)
    centros, grupo_obs = np.asarray(centros), np.asarray(grupo_obs)
    ids = np.unique(centros)
    g_centro = np.array([grupo_obs[centros == c][0] for c in ids])
    idx = {c: np.where(centros == c)[0] for c in ids}
    gm = Y.mean(axis=0)
    Yc = Y - gm
    T = Yc.T @ Yc
    n_c = np.array([len(idx[c]) for c in ids], dtype=float)
    m_c = np.array([Y[idx[c]].mean(axis=0) - gm for c in ids])
    niveles = np.unique(g_centro)

    def pillai(g: np.ndarray) -> float:
        H = np.zeros_like(T)
        for nv in niveles:
            s = g == nv
            m = (m_c[s] * n_c[s, None]).sum(axis=0) / n_c[s].sum()
            H += n_c[s].sum() * np.outer(m, m)
        lam = _estadisticos(H, T - H)
        return float(np.sum(lam / (1 + lam)))

    obs = pillai(g_centro)
    rng = np.random.default_rng(semilla)
    mayores = sum(pillai(rng.permutation(g_centro)) >= obs - 1e-12 for _ in range(B))
    return {"pillai_observado": obs, "B": B, "p_permutacion": float((1 + mayores) / (B + 1))}


# ------------------------------------------------------------------ homogeneidad de covarianzas
def box_m(Y: np.ndarray, g: np.ndarray) -> dict:
    """M de Box (aproximación chi2). Es sensible a la no normalidad.

    ``tamano_suficiente`` solo comprueba que cada grupo tenga n_i - 1 > p (matriz de covarianzas de rango completo). No dice que
    la prueba sea válida: no considera la dependencia entre observaciones ni la falta de normalidad (ver ``nota``).
    """
    Y = np.asarray(Y, dtype=float)
    niveles = np.unique(g)
    p, a, N = Y.shape[1], len(niveles), len(Y)
    ni = np.array([(g == nv).sum() for nv in niveles])
    S = [np.cov(Y[g == nv], rowvar=False, ddof=1) for nv in niveles]
    Sp = sum((n - 1) * s for n, s in zip(ni, S, strict=True)) / (N - a)
    ld = lambda M: np.linalg.slogdet(M)[1]  # noqa: E731
    M = (N - a) * ld(Sp) - sum((n - 1) * ld(s) for n, s in zip(ni, S, strict=True))
    c = (np.sum(1 / (ni - 1)) - 1 / (N - a)) * (2 * p**2 + 3 * p - 1) / (6 * (p + 1) * (a - 1))
    gl = p * (p + 1) * (a - 1) / 2
    chi = M * (1 - c)
    return {"M": float(M), "chi2": float(chi), "gl": float(gl), "p": float(stats.chi2.sf(chi, gl)),
            "n_por_grupo": ni.tolist(), "tamano_suficiente": bool((ni - 1 > p).all()),
            "nota": "tamano_suficiente solo verifica n_i - 1 > p; no implica validez (no considera dependencia ni normalidad)"}
