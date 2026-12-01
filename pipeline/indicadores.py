"""Indicadores comparativos de destinos (E4). Funciones puras sobre ``data/plata/datatur_base70.csv`` (DataTur Base70).

Reglas que fijan el significado de toda cifra publicada en el sitio web:

* **Agregación ponderada**: suma de numeradores / suma de denominadores (p. ej. ocupación = 100 x suma(cuartos ocupados) /
  suma(cuartos disponibles)). Nunca se promedia un porcentaje.
* **Categorías 2 a 5 estrellas** (igual que el oro de Manzanillo y el modelo de E1). Se excluye «1 estrella» porque solo
  existe de 2016-01 a 2017-09 en unos pocos destinos (no cubre la serie completa y un cambio de composición se leería como
  cambio de ocupación) y «sin categoría» (28 filas sin clase hotelera, no comparables).
* **Denominadores**: ``cuartos_disponibles`` debe ser > 0 en toda fila agregada; si no, se lanza ``ValueError`` (no se
  devuelve un cociente engañoso).
* **Faltantes explícitos, sin imputar**: un mes sin registro del destino queda ausente (bandera 1); un valor faltante de
  turistas-noche deja nula la estadía de ese mes (bandera 2), pero no la ocupación. Los destinos con 96 a 108 meses no se
  rellenan.
* **Comparabilidad entre destinos**: el ranking de un año solo incluye destinos con los 12 meses de ese año. Se señalan los
  años afectados por el cambio de marco de 2017 (2017-06) y por el COVID (2020-03 a 2021-06): comparar 2016 con años
  posteriores, o 2020-2021 con otros años, mezcla efectos de medición y de pandemia.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

CATEGORIAS = ("2 estrellas", "3 estrellas", "4 estrellas", "5 estrellas")
MESES = list(range(1, 13))
ANIOS = list(range(2016, 2025))
COVID_INICIO, COVID_FIN, MARCO_2017 = "2020-03", "2021-06", "2017-06"
ANIOS_COVID = (2020, 2021)
PERFIL_ANIOS = (2022, 2023, 2024)
BANDERA_COMPLETO, BANDERA_SIN_REGISTRO, BANDERA_NOCHES_FALTANTE = 0, 1, 2
NUM = ["cuartos_disponibles", "cuartos_ocupados_residentes", "cuartos_ocupados_no_residentes",
       "llegada_turistas_residentes", "llegada_turistas_no_residentes"]
NOCHES = ["turistas_noche_residentes", "turistas_noche_no_residentes"]


def solo_categorias(plata: pd.DataFrame) -> pd.DataFrame:
    """Filas de 2 a 5 estrellas. Excluye «1 estrella» y «sin categoría» (ver el docstring del módulo)."""
    return plata[plata.categoria.isin(CATEGORIAS)].copy()


def validar_denominadores(df: pd.DataFrame, col: str = "cuartos_disponibles") -> None:
    """Todo denominador debe ser un entero > 0; si no, el cociente no tiene sentido."""
    if df[col].isna().any() or (df[col] <= 0).any():
        n = int((df[col].isna() | (df[col] <= 0)).sum())
        raise ValueError(f"{n} fila(s) con {col} nulo o <= 0: no se puede ponderar")


def agregar_mensual(plata: pd.DataFrame) -> pd.DataFrame:
    """Una fila por (centro, periodo) sumando las categorías 2 a 5 estrellas. Cocientes de sumas; sin imputar.

    Columnas: centro, periodo, anio, mes, tipo_centro, subtipo_centro, cuartos_disponibles, cuartos_ocupados,
    cuartos_ocupados_residentes, cuartos_ocupados_no_residentes, llegadas_turistas, turistas_noche (nulo si falta algún
    valor de la fuente), ocupacion_pct, pct_no_residentes, estadia_promedio (nulo con noches faltantes), n_categorias, bandera.
    """
    d = solo_categorias(plata)
    if d.empty:
        raise ValueError("no hay filas de 2 a 5 estrellas")
    validar_denominadores(d)
    if d.duplicated(["centro", "periodo", "categoria"]).any():
        raise ValueError("categorías duplicadas por centro y periodo: se contarían dos veces")
    d = d.copy()
    for c in NUM + NOCHES:
        d[c] = d[c].astype("float64")           # NA -> NaN: sum(min_count=...) distingue faltante de cero
    d["faltante"] = d.faltante_turistas_noche.astype(bool) | d[NOCHES].isna().any(axis=1)
    g = d.groupby(["centro", "periodo"], sort=True)
    s = g[NUM].sum()
    noches = g[NOCHES].sum(min_count=1)         # NaN si todas son NaN; abajo se anula si hay cualquier faltante
    faltante = g.faltante.any()
    s["turistas_noche"] = (noches.sum(axis=1, min_count=1)).where(~faltante)
    s["n_categorias"] = g.categoria.nunique()
    meta = g[["tipo_centro", "subtipo_centro"]].first()
    out = s.join(meta).reset_index()
    out["cuartos_ocupados"] = out.cuartos_ocupados_residentes + out.cuartos_ocupados_no_residentes
    out["llegadas_turistas"] = out.llegada_turistas_residentes + out.llegada_turistas_no_residentes
    out["ocupacion_pct"] = 100 * out.cuartos_ocupados / out.cuartos_disponibles
    out["pct_no_residentes"] = 100 * out.cuartos_ocupados_no_residentes / out.cuartos_ocupados.where(out.cuartos_ocupados > 0)
    out["estadia_promedio"] = out.turistas_noche / out.llegadas_turistas.where(out.llegadas_turistas > 0)
    out["anio"] = out.periodo.str[:4].astype(int)
    out["mes"] = out.periodo.str[5:7].astype(int)
    out["bandera"] = np.where(faltante.reindex(pd.MultiIndex.from_frame(out[["centro", "periodo"]])).to_numpy(),
                              BANDERA_NOCHES_FALTANTE, BANDERA_COMPLETO)
    if (out.cuartos_ocupados > out.cuartos_disponibles).any():
        raise ValueError("hay meses con más cuartos ocupados que disponibles")
    cols = ["centro", "periodo", "anio", "mes", "tipo_centro", "subtipo_centro", "cuartos_disponibles", "cuartos_ocupados",
            "cuartos_ocupados_residentes", "cuartos_ocupados_no_residentes", "llegadas_turistas", "turistas_noche",
            "ocupacion_pct", "pct_no_residentes", "estadia_promedio", "n_categorias", "bandera"]
    return out[cols].reset_index(drop=True)


def cobertura(mensual: pd.DataFrame) -> pd.DataFrame:
    """Por centro: meses con dato, primer y último periodo, años con los 12 meses."""
    r = []
    for centro, g in mensual.groupby("centro", sort=True):
        por_anio = g.groupby("anio").mes.nunique()
        r.append({"centro": centro, "tipo_centro": g.tipo_centro.iloc[0], "subtipo_centro": g.subtipo_centro.iloc[0],
                  "meses_cobertura": int(len(g)), "periodo_inicio": g.periodo.min(), "periodo_fin": g.periodo.max(),
                  "anios_completos": [int(a) for a, n in por_anio.items() if n == 12]})
    return pd.DataFrame(r)


def agregar_anual(mensual: pd.DataFrame) -> pd.DataFrame:
    """Por (centro, anio): cociente de sumas sobre los meses con dato y bandera ``completo`` (12 meses)."""
    g = mensual.groupby(["centro", "anio"], sort=True)
    a = g[["cuartos_disponibles", "cuartos_ocupados", "cuartos_ocupados_no_residentes", "llegadas_turistas"]].sum()
    a["meses_con_dato"] = g.periodo.nunique()
    a = a.reset_index()
    a["completo"] = a.meses_con_dato == 12
    a["ocupacion_pct"] = 100 * a.cuartos_ocupados / a.cuartos_disponibles
    a["pct_no_residentes"] = 100 * a.cuartos_ocupados_no_residentes / a.cuartos_ocupados.where(a.cuartos_ocupados > 0)
    return a


def ranking_anual(anual: pd.DataFrame, tipo: pd.DataFrame) -> pd.DataFrame:
    """Ranking (1 = mayor ocupación; empates con el mismo lugar) y percentil por año, solo entre destinos con 12 meses.

    ``tipo``: DataFrame con ``centro`` y ``tipo_centro``. Devuelve columnas: centro, anio, ranking, n_ranking, percentil,
    ranking_playa, n_ranking_playa. Percentil = % de destinos comparables con ocupación menor o igual (0-100).
    """
    a = anual[anual.completo].merge(tipo[["centro", "tipo_centro"]], on="centro")
    filas = []
    for anio, g in a.groupby("anio"):
        for subset, sufijo in ((g, ""), (g[g.tipo_centro == "Centros de Playa"], "_playa")):
            n = len(subset)
            rk = subset.ocupacion_pct.rank(method="min", ascending=False)
            pc = subset.ocupacion_pct.apply(lambda v: 100 * (subset.ocupacion_pct <= v).sum() / n)
            for centro, r_, p_ in zip(subset.centro, rk, pc):
                filas.append({"centro": centro, "anio": int(anio), f"ranking{sufijo}": int(r_), f"n_ranking{sufijo}": n,
                              f"percentil{sufijo}": float(p_)})
    if not filas:
        return pd.DataFrame(columns=["centro", "anio", "ranking", "n_ranking", "percentil"])
    df = pd.DataFrame(filas)
    return df.groupby(["centro", "anio"], as_index=False).first()


def cambio_pp(anual: pd.DataFrame, centro: str, desde: int = 2019, hasta: int = 2024) -> "float | None":
    """Ocupación(hasta) - ocupación(desde) en puntos porcentuales; ``None`` si falta alguno de los dos años completos."""
    a = anual[(anual.centro == centro) & anual.completo].set_index("anio").ocupacion_pct
    if desde in a.index and hasta in a.index:
        return float(a[hasta] - a[desde])
    return None


def ocupacion_movil_12m(mensual_centro: pd.DataFrame) -> pd.Series:
    """Ocupación ponderada de ventanas de 12 meses (suma de ocupados / suma de disponibles), indexada por el último mes.

    Una ventana con algún mes sin registro es NaN (no se interpola)."""
    idx = pd.period_range(mensual_centro.periodo.min(), mensual_centro.periodo.max(), freq="M")
    m = mensual_centro.assign(p=pd.PeriodIndex(mensual_centro.periodo, freq="M")).set_index("p").reindex(idx)
    oc = m.cuartos_ocupados.rolling(12).sum()
    di = m.cuartos_disponibles.rolling(12).sum()
    return 100 * oc / di


def meses_a_recuperar(mensual_centro: pd.DataFrame, anual: pd.DataFrame, centro: str, base: int = 2019) -> dict:
    """Meses desde 2020-03 hasta que la ocupación móvil de 12 meses vuelve al nivel de ``base`` tras su mínimo.

    ``{"meses": int|None, "recuperado": bool|None}``: ``None`` si no hay ocupación 2019 completa o ventanas completas
    (2019-01 a 2024-12); ``meses=None, recuperado=False`` si no se recupera hasta 2024-12.
    """
    a = anual[(anual.centro == centro) & anual.completo & (anual.anio == base)]
    if a.empty:
        return {"meses": None, "recuperado": None}
    nivel = float(a.ocupacion_pct.iloc[0])
    mov = ocupacion_movil_12m(mensual_centro)
    ini = pd.Period(COVID_INICIO, "M")
    tramo = mov[mov.index >= ini]
    previo = mov[(mov.index >= pd.Period("2019-12", "M")) & (mov.index < ini)]
    if tramo.isna().any() or len(tramo) == 0 or previo.isna().any():
        return {"meses": None, "recuperado": None}
    pico = tramo.idxmin()
    if tramo.min() >= nivel:
        return {"meses": 0, "recuperado": True}
    despues = tramo[tramo.index > pico]
    ok = despues[despues >= nivel]
    if ok.empty:
        return {"meses": None, "recuperado": False}
    return {"meses": int((ok.index[0] - ini).n), "recuperado": True}


def perfil_estacional(mensual_centro: pd.DataFrame, anios: tuple = PERFIL_ANIOS) -> "pd.Series | None":
    """Ocupación ponderada por mes calendario (12 valores) sobre ``anios``; ``None`` si falta algún mes de esos años."""
    d = mensual_centro[mensual_centro.anio.isin(anios)]
    if len(d) != 12 * len(anios) or d.groupby("anio").mes.nunique().ne(12).any():
        return None
    g = d.groupby("mes")[["cuartos_ocupados", "cuartos_disponibles"]].sum()
    return 100 * g.cuartos_ocupados / g.cuartos_disponibles


def amplitud_y_cv(perfil: "pd.Series | None") -> tuple:
    """(amplitud en pp = máximo - mínimo, coeficiente de variación en % = desv. est. muestral / media x 100) del perfil."""
    if perfil is None:
        return None, None
    return float(perfil.max() - perfil.min()), float(100 * perfil.std(ddof=1) / perfil.mean())


def crecimiento_cuartos_pct(anual: pd.DataFrame, centro: str, desde: int = 2016, hasta: int = 2024) -> "float | None":
    a = anual[(anual.centro == centro) & anual.completo].set_index("anio").cuartos_disponibles
    if desde in a.index and hasta in a.index and a[desde] > 0:
        return float(100 * (a[hasta] / a[desde] - 1))
    return None


def mediana_segura(valores) -> "float | None":
    v = [x for x in valores if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return float(np.median(v)) if v else None
