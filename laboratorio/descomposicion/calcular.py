"""Descomposición STL robusta y meses anómalos de Manzanillo y Colima (E4): cálculo determinista y reproducible.

    python -m laboratorio.descomposicion.calcular     # escribe laboratorio/descomposicion/resultados/descomposicion.json

Entrada: ``data/bronce/datatur/Base70centros.csv`` pasada por la puerta de calidad del pipeline y agregada con ``pipeline.indicadores``
(ocupación = cociente de sumas, 2 a 5 estrellas). Método idéntico al de E1 (``laboratorio/pronosticos/estadistica.py``): ``STL(y, period=12, robust=True)``.
No usa la hora actual ni números aleatorios.

Qué se publica y qué NO:
  * Serie = tendencia + estacional + residuo (suma exacta, en puntos porcentuales de ocupación).
  * **Fuerza de la tendencia y de la estacionalidad** (Wang, Smith y Hyndman, 2006): ``max(0, 1 - Var(R) / Var(T + R))`` y ``max(0, 1 - Var(R) / Var(S + R))``.
    Son índices entre 0 y 1; NO son porcentajes de la varianza ni suman 100 %, porque las varianzas de los componentes no son aditivas (covarianzas).
  * ``fuerza_estacional_sin_covid``: la misma fuerza estacional calculada solo con los meses fuera de la ventana COVID (el residuo de esos meses
    deprime el índice completo). Es informativa: la descomposición se ajusta con los 108 meses.
  * **Meses atípicos**: puntaje z robusto del residuo (mediana y MAD, constante 0.6745) con umbral |z| > 3.5 (Iglewicz y Hoaglin), el mismo criterio de E1.
    Se marca si el mes cae dentro de la ventana COVID de la plataforma (2020-03 a 2021-06), solo como dato de calendario: no se atribuye ninguna causa.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

from laboratorio.exploracion.ruido import CONSTANTE_MAD, UMBRAL_Z
from pipeline import exportar_web as ew
from pipeline import indicadores as ind
from pipeline.config import RAIZ

PERIODO = 12
DESTINOS = ("Manzanillo", "Colima")
SALIDA = Path(__file__).resolve().parent / "resultados" / "descomposicion.json"


def fuerza(r: np.ndarray, otro: np.ndarray) -> float:
    """``max(0, 1 - Var(R) / Var(componente + R))`` con varianza muestral (ddof=1)."""
    return float(max(0.0, 1.0 - np.var(r, ddof=1) / np.var(otro + r, ddof=1)))


def z_robusto(x: np.ndarray) -> np.ndarray:
    mad = float(np.median(np.abs(x - np.median(x))))
    return CONSTANTE_MAD * (x - np.median(x)) / mad


def descomponer_destino(y: pd.Series, n_categorias: "list | None" = None) -> dict:
    """``y``: ocupación mensual (108 valores sin faltantes, índice ``AAAA-MM``); ``n_categorias``: categorías de 2 a 5 estrellas que reportan cada mes."""
    if len(y) != 108 or y.isna().any():
        raise ValueError("la descomposición exige los 108 meses sin faltantes (no se imputa)")
    v = y.to_numpy(dtype=float)
    stl = STL(pd.Series(v, index=pd.period_range("2016-01", periods=108, freq="M").to_timestamp()), period=PERIODO, robust=True).fit()
    t, s, r = (np.asarray(c, dtype=float) for c in (stl.trend, stl.seasonal, stl.resid))
    z = z_robusto(r)
    periodos = list(y.index)
    fuera_covid = np.array([not (ind.COVID_INICIO <= p <= ind.COVID_FIN) for p in periodos])
    anom = []
    for i in np.flatnonzero(np.abs(z) > UMBRAL_Z):
        p = periodos[i]
        anom.append({"periodo": p, "observado_pct": round(float(v[i]), 2), "esperado_pct": round(float(t[i] + s[i]), 2), "residuo_pp": round(float(r[i]), 2),
                     "z_robusto": round(float(z[i]), 2), "sentido": "por encima" if r[i] > 0 else "por debajo",
                     "en_ventana_covid": bool(ind.COVID_INICIO <= p <= ind.COVID_FIN)})
    return {"observado": [round(float(a), 3) for a in v], "tendencia": [round(float(a), 3) for a in t], "estacional": [round(float(a), 3) for a in s],
            "residuo": [round(float(a), 3) for a in r], "fuerza_tendencia": round(fuerza(r, t), 4), "fuerza_estacional": round(fuerza(r, s), 4),
            "fuerza_estacional_sin_covid": round(fuerza(r[fuera_covid], s[fuera_covid]), 4),
            "desviacion_residuo_pp": round(float(np.std(r, ddof=1)), 3), "anomalias": anom,
            "n_categorias": None if n_categorias is None else [int(a) for a in n_categorias]}


def calcular(raiz: Path = RAIZ) -> dict:
    plata, sha = ew.cargar_plata(Path(raiz) / ew.ENTRADAS["base70"])
    mensual = ind.agregar_mensual(plata)
    periodos = pd.period_range("2016-01", "2024-12", freq="M").astype(str).tolist()
    destinos = {}
    for c in DESTINOS:
        g = mensual[mensual.centro == c].set_index("periodo").reindex(periodos)
        destinos[ew.slug(c)] = {"nombre": c, **descomponer_destino(g.ocupacion_pct, g.n_categorias.tolist())}
    return {"metodo": "STL robusta (statsmodels), periodo 12, la misma llamada de E1; serie = tendencia + estacional + residuo",
            "umbral_z_robusto": UMBRAL_Z, "sha256_bronce_base70": sha, "periodos": periodos, "destinos": destinos}


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    r = calcular()
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(r, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"escrito {SALIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
