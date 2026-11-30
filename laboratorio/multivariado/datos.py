"""Matriz multivariada de E3: centros de playa de Base70 por centro-año (grupos de E0: subtipo de centro).

Unidad de análisis: **centro-año** (19 centros de playa x 9 años, 2016-2024 = 171 observaciones; E0, docs/E0/propuesta.md).
Grupos: subtipo de centro (Integralmente Planeados 5, Tradicionales 7, Otros 7), tal como los fijó el equipo en E0.
Las 7 variables salen SOLO de los conteos de Base70 (sumas de 12 meses y de todas las categorías de 2 a 5 estrellas, con las razones
calculadas sobre las sumas, no promedios de porcentajes). La lectura pasa por las reglas de calidad de la capa plata
(``pipeline.plata_datatur.procesar_base70``), así que una fila rechazada o un archivo alterado no entran al análisis.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.calidad.cuarentena import Cuarentena
from pipeline.config import RAIZ
from pipeline.plata_datatur import procesar_base70

RUTA_BASE70 = RAIZ / "data" / "bronce" / "datatur" / "Base70centros.csv"
TIPO_PLAYA = "Centros de Playa"
GRUPOS = ("Integralmente Planeados", "Tradicionales", "Otros")
# Variables de la matriz multivariada (nombre -> descripción para el cliente).
VARIABLES = {
    "ocupacion_pct": "Ocupación (% de cuartos disponibles que se ocuparon en el año)",
    "estadia_noches": "Estadía promedio (turistas-noche por turista que llega)",
    "llegadas_por_100_cuartos": "Llegadas de turistas por cada 100 cuartos-noche disponibles",
    "pct_no_residentes": "Proporción de no residentes (% de cuartos ocupados por no residentes)",
    "densidad_ocupacion": "Densidad de ocupación (turistas-noche por cuarto ocupado)",
    "log10_cuartos_disponibles": "Tamaño de la oferta (log10 de cuartos-noche disponibles en el año)",
    "cv_estacional_pct": "Estacionalidad (coeficiente de variación de la ocupación mensual, %)",
}
RESPUESTAS_MANOVA = ["ocupacion_pct", "estadia_noches", "llegadas_por_100_cuartos", "pct_no_residentes"]  # las 4 respuestas de E0
COVID = (2020, 2021)


def cargar_matriz(ruta: Path = RUTA_BASE70) -> pd.DataFrame:
    """Una fila por centro-año con las 7 variables. Determinista: orden por grupo, centro y año."""
    plata, sha = procesar_base70(Path(ruta), Cuarentena("e3-multivariado"))
    p = plata[plata["tipo_centro"] == TIPO_PLAYA].copy()
    p["anio"] = p["periodo"].str[:4].astype(int)
    p["ocupados"] = (p["cuartos_ocupados_residentes"] + p["cuartos_ocupados_no_residentes"]).astype(float)
    p["llegadas"] = (p["llegada_turistas_residentes"] + p["llegada_turistas_no_residentes"]).astype(float)
    p["tn"] = (p["turistas_noche_residentes"] + p["turistas_noche_no_residentes"]).astype(float)
    p["disp"] = p["cuartos_disponibles"].astype(float)
    p["nores"] = p["cuartos_ocupados_no_residentes"].astype(float)
    # Un centro-año con un mes de turistas-noche faltante (R-D07) no se completa ni se imputa: se excluye entero.
    incompleto = p.groupby(["centro", "anio"])["faltante_turistas_noche"].transform("any").astype(bool)
    p = p[~incompleto]
    mensual = p.groupby(["centro", "anio", "periodo"], as_index=False)[["disp", "ocupados"]].sum()
    mensual["occ_mes"] = 100 * mensual["ocupados"] / mensual["disp"]
    cv = mensual.groupby(["centro", "anio"])["occ_mes"].agg(["std", "mean", "count"])
    anual = p.groupby(["centro", "subtipo_centro", "anio"], as_index=False)[["disp", "ocupados", "llegadas", "tn", "nores"]].sum()
    anual = anual.merge(cv.reset_index(), on=["centro", "anio"])
    anual = anual[anual["count"] == 12]  # solo años completos
    out = pd.DataFrame({
        "centro": anual["centro"], "grupo": anual["subtipo_centro"], "anio": anual["anio"],
        "ocupacion_pct": 100 * anual["ocupados"] / anual["disp"],
        "estadia_noches": anual["tn"] / anual["llegadas"],
        "llegadas_por_100_cuartos": 100 * anual["llegadas"] / anual["disp"],
        "pct_no_residentes": 100 * anual["nores"] / anual["ocupados"],
        "densidad_ocupacion": anual["tn"] / anual["ocupados"],
        "log10_cuartos_disponibles": np.log10(anual["disp"]),
        "cv_estacional_pct": 100 * anual["std"] / anual["mean"],
    })
    out["grupo"] = pd.Categorical(out["grupo"], categories=GRUPOS, ordered=True)
    out = out.sort_values(["grupo", "centro", "anio"]).reset_index(drop=True)
    out["grupo"] = out["grupo"].astype(str)
    out.attrs["sha256_bronce"] = sha
    return out


def medias_por_centro(m: pd.DataFrame, excluir_covid: bool = False) -> pd.DataFrame:
    """Medias de cada variable por centro (n = 19): la unidad independiente para contrastar grupos de centros."""
    base = m[~m["anio"].isin(COVID)] if excluir_covid else m
    g = base.groupby(["grupo", "centro"], as_index=False, observed=True)[list(VARIABLES)].mean()
    g["grupo"] = pd.Categorical(g["grupo"], categories=GRUPOS, ordered=True)
    g = g.sort_values(["grupo", "centro"]).reset_index(drop=True)
    g["grupo"] = g["grupo"].astype(str)
    return g
