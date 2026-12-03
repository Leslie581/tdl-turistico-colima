"""Hallazgos para el cliente (E4): cálculo determinista y reproducible de las cifras de ``docs/E4/hallazgos.md``.

    python -m laboratorio.hallazgos.calcular            # escribe laboratorio/hallazgos/resultados/hallazgos.json

Entrada: ``data/bronce/datatur/Base70centros.csv`` (SECTUR, DataTur; 2016-2024), pasada por la misma puerta de calidad del pipeline y agregada con
``pipeline.indicadores`` (ocupación ponderada; categorías 2 a 5 estrellas). Semilla fija. No usa la hora actual ni la bitácora.

Incertidumbre usada (los datos DataTur son un registro casi censal de hoteles que reportan, no una muestra aleatoria; por eso el intervalo mide
sensibilidad, no error de muestreo):
  * **remuestreo común de meses**: se sortean 12 meses con reposición (los MISMOS meses para todos los destinos, para conservar la correlación
    entre destinos) y se recalcula la ocupación anual ponderada. Mide cuánto depende la cifra de qué meses pesan en el año;
  * **bootstrap de destinos** (remuestreo de destinos con reposición) para la mediana nacional;
  * **prueba de signos exacta** (binomial) para la regularidad del mínimo estacional.
"""
from __future__ import annotations

import json
import sys
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline import exportar_web as ew
from pipeline import indicadores as ind
from pipeline.config import RAIZ

SEMILLA = 20261201
B = 5000
CENTRO = "Manzanillo"
SALIDA = Path(__file__).resolve().parent / "resultados" / "hallazgos.json"


def _matrices(mensual: pd.DataFrame, anio: int, centros: list[str]):
    """Arreglos (n_destinos, 12) de cuartos ocupados y disponibles del año, en el orden de ``centros``."""
    d = mensual[mensual.anio == anio].set_index(["centro", "mes"])
    oc = np.array([[d.loc[(c, m), "cuartos_ocupados"] for m in ind.MESES] for c in centros], dtype=float)
    di = np.array([[d.loc[(c, m), "cuartos_disponibles"] for m in ind.MESES] for c in centros], dtype=float)
    return oc, di


def _completos(anual: pd.DataFrame, *anios: int) -> list[str]:
    ok = None
    for a in anios:
        c = set(anual[(anual.anio == a) & anual.completo].centro)
        ok = c if ok is None else ok & c
    return sorted(ok)


def _rango(valor: float, todos: np.ndarray) -> int:
    return int(1 + (todos > valor).sum())          # lugar 1 = mayor; empates comparten lugar


def percentil_ic(x: np.ndarray, nivel: float = 0.95) -> list:
    a = (1 - nivel) / 2
    return [float(np.quantile(x, a)), float(np.quantile(x, 1 - a))]


def h1_posicion(mensual: pd.DataFrame, anual: pd.DataFrame, tipo: pd.DataFrame, rng: np.random.Generator) -> dict:
    centros = _completos(anual, 2024)
    playa = [c for c in centros if tipo.loc[c] == "Centros de Playa"]
    oc, di = _matrices(mensual, 2024, centros)
    i = centros.index(CENTRO)
    ip = [centros.index(c) for c in playa]
    ocup = 100 * oc.sum(1) / di.sum(1)
    lugar, lugar_playa = _rango(ocup[i], ocup), _rango(ocup[i], ocup[ip])
    cerca = int(((np.abs(ocup - ocup[i]) <= 2) & (np.arange(len(centros)) != i)).sum())
    rk, rkp, oc_b = [], [], []
    for _ in range(B):
        m = rng.integers(0, 12, 12)
        o = 100 * oc[:, m].sum(1) / di[:, m].sum(1)
        rk.append(_rango(o[i], o))
        rkp.append(_rango(o[i], o[ip]))
        oc_b.append(o[i])
    por_anio = {}
    for a in (2022, 2023, 2024):
        cs = _completos(anual, a)
        v = anual[(anual.anio == a) & anual.centro.isin(cs)].set_index("centro").ocupacion_pct
        por_anio[a] = {"lugar": _rango(v[CENTRO], v.to_numpy()), "de": len(cs), "ocupacion_pct": float(v[CENTRO])}
    srt = sorted(zip(ocup, centros), reverse=True)
    return {"anio": 2024, "ocupacion_pct": float(ocup[i]), "lugar": lugar, "de": len(centros), "percentil": float(100 * (ocup <= ocup[i]).sum() / len(centros)),
            "lugar_playa": lugar_playa, "de_playa": len(playa), "mediana_nacional_pct": float(np.median(ocup)), "mediana_playa_pct": float(np.median(ocup[ip])),
            "destinos_a_menos_de_2pp": cerca, "ic95_ocupacion_remuestreo_meses": percentil_ic(np.array(oc_b)),
            "ic95_lugar_remuestreo_meses": [float(np.quantile(rk, 0.025)), float(np.quantile(rk, 0.975))],
            "ic95_lugar_playa_remuestreo_meses": [float(np.quantile(rkp, 0.025)), float(np.quantile(rkp, 0.975))],
            "prob_lugar_en_mitad_central_20_a_40": float(np.mean([20 <= r <= 40 for r in rk])),
            "estabilidad_2022_2024": por_anio, "top3": [{"destino": c, "ocupacion_pct": float(v)} for v, c in srt[:3]]}


def h2_recuperacion(mensual: pd.DataFrame, anual: pd.DataFrame, tipo: pd.DataFrame, rng: np.random.Generator) -> dict:
    centros = _completos(anual, 2019, 2024)
    a = anual.set_index(["centro", "anio"])
    cambio = np.array([a.loc[(c, 2024), "ocupacion_pct"] - a.loc[(c, 2019), "ocupacion_pct"] for c in centros])
    i = centros.index(CENTRO)
    playa = [j for j, c in enumerate(centros) if tipo.loc[c] == "Centros de Playa"]
    med = float(np.median(cambio))
    med_boot = [float(np.median(cambio[rng.integers(0, len(cambio), len(cambio))])) for _ in range(B)]
    o19, d19 = _matrices(mensual, 2019, centros)
    o24, d24 = _matrices(mensual, 2024, centros)
    dif_boot, lug_boot = [], []
    for _ in range(B):
        m1, m2 = rng.integers(0, 12, 12), rng.integers(0, 12, 12)
        ch = 100 * o24[:, m2].sum(1) / d24[:, m2].sum(1) - 100 * o19[:, m1].sum(1) / d19[:, m1].sum(1)
        dif_boot.append(ch[i])
        lug_boot.append(_rango(ch[i], ch))
    # oferta frente a demanda en Manzanillo
    m = a.loc[CENTRO]
    disp19, disp24 = m.loc[2019, "cuartos_disponibles"], m.loc[2024, "cuartos_disponibles"]
    ocu19, ocu24 = m.loc[2019, "cuartos_ocupados"], m.loc[2024, "cuartos_ocupados"]
    meses = {c: ind.meses_a_recuperar(mensual[mensual.centro == c], anual, c) for c in centros}
    rec = [v["recuperado"] for v in meses.values()]
    mm = [v["meses"] for v in meses.values() if v["meses"] is not None]
    cuartos_cambio = np.array([100 * (a.loc[(c, 2024), "cuartos_disponibles"] / a.loc[(c, 2019), "cuartos_disponibles"] - 1) for c in centros])
    return {"desde": 2019, "hasta": 2024, "cambio_pp": float(cambio[i]), "lugar_cambio": _rango(cambio[i], cambio), "de": len(centros),
            "ic95_cambio_remuestreo_meses_pp": percentil_ic(np.array(dif_boot)),
            "ic95_lugar_cambio_remuestreo_meses": [float(np.quantile(lug_boot, 0.025)), float(np.quantile(lug_boot, 0.975))],
            "mediana_cambio_pp": med, "ic95_mediana_bootstrap_destinos": percentil_ic(np.array(med_boot)),
            "mediana_cambio_playa_pp": float(np.median(cambio[playa])), "de_playa": len(playa),
            "destinos_que_mejoran_mas_de_5pp": int((cambio > 5).sum()), "destinos_con_cambio_negativo": int((cambio < 0).sum()),
            "ocupacion_2019_pct": float(a.loc[(CENTRO, 2019), "ocupacion_pct"]), "ocupacion_2024_pct": float(a.loc[(CENTRO, 2024), "ocupacion_pct"]),
            "cuartos_disponibles_2019": int(disp19), "cuartos_disponibles_2024": int(disp24), "cuartos_ocupados_2019": int(ocu19), "cuartos_ocupados_2024": int(ocu24),
            "cambio_cuartos_disponibles_pct": float(100 * (disp24 / disp19 - 1)), "cambio_cuartos_ocupados_pct": float(100 * (ocu24 / ocu19 - 1)),
            "ocupacion_2024_con_oferta_2019_pct": float(100 * ocu24 / disp19),
            "pp_atribuibles_a_menos_cuartos": float(100 * ocu24 / disp24 - 100 * ocu24 / disp19),
            "mediana_cambio_cuartos_pct": float(np.median(cuartos_cambio)),
            "meses_a_recuperar_manzanillo": meses[CENTRO]["meses"], "recuperados": int(sum(bool(r) for r in rec)), "evaluados": len(rec),
            "mediana_meses_a_recuperar": float(np.median(mm)) if mm else None}


def h3_estacionalidad(mensual: pd.DataFrame, anual: pd.DataFrame) -> dict:
    mz = mensual[mensual.centro == CENTRO]
    anios = [2016, 2017, 2018, 2019, 2022, 2023, 2024]                # años completos sin meses de COVID (2020-03 a 2021-06 los afecta)
    tab = mz[mz.anio.isin(anios)].pivot(index="anio", columns="mes", values="ocupacion_pct")
    minimo = tab.idxmin(axis=1)
    k = int((minimo == 9).sum())
    p_signos = float(sum(comb(len(anios), j) * (1 / 12) ** j * (11 / 12) ** (len(anios) - j) for j in range(k, len(anios) + 1)))
    per = ind.perfil_estacional(mz)
    amp, cv = ind.amplitud_y_cv(per)
    amp_por_anio = (tab.max(axis=1) - tab.min(axis=1)).to_dict()
    por = ind.PERFIL_ANIOS
    rec = mz[mz.anio.isin(por)]
    por_mes_anio = rec.pivot(index="anio", columns="mes", values="ocupacion_pct")
    centros = _completos(anual, 2022, 2023, 2024)
    amps = {c: ind.amplitud_y_cv(ind.perfil_estacional(mensual[mensual.centro == c]))[0] for c in centros}
    v = np.array([x for x in amps.values() if x is not None])
    return {"perfil_2022_2024_pct": {int(m): float(per[m]) for m in ind.MESES}, "mes_valle": int(per.idxmin()), "mes_pico": int(per.idxmax()),
            "amplitud_pp": amp, "cv_pct": cv, "septiembre_pct": float(per[9]), "promedio_anual_pct": float(per.mean()),
            "septiembre_menos_promedio_pp": float(per[9] - per.mean()),
            "rango_septiembre_entre_anios_2022_2024_pct": [float(por_mes_anio[9].min()), float(por_mes_anio[9].max())],
            "rango_pico_julio_entre_anios_pct": [float(por_mes_anio[7].min()), float(por_mes_anio[7].max())],
            "anios_sin_covid_evaluados": anios, "anios_con_septiembre_como_minimo": k,
            "anios_donde_el_minimo_no_fue_septiembre": {int(a): int(m) for a, m in minimo[minimo != 9].items()}, "p_signos_exacta_un_minimo_igual_de_frecuente": p_signos,
            "amplitud_por_anio_pp": {int(a): float(x) for a, x in amp_por_anio.items()},
            "amplitud_destinos_mediana_pp": float(np.median(v)), "amplitud_manzanillo_lugar_de_mayor_a_menor": int(1 + (v > amp).sum()), "destinos_comparables": len(v),
            "meses_bajo_el_promedio_anual": [int(m) for m in ind.MESES if per[m] < per.mean()]}


def calcular(raiz: Path = RAIZ) -> dict:
    raiz = Path(raiz)
    plata, sha = ew.cargar_plata(raiz / ew.ENTRADAS["base70"])
    mensual = ind.agregar_mensual(plata)
    anual = ind.agregar_anual(mensual)
    cov = ind.cobertura(mensual)
    tipo = cov.set_index("centro").tipo_centro
    rng = np.random.default_rng(SEMILLA)
    return {"semilla": SEMILLA, "remuestreos": B, "sha256_bronce_base70": sha, "datos_hasta": "2024-12",
            "metodo": "ocupación ponderada (suma de ocupados / suma de disponibles), 2 a 5 estrellas; intervalos = remuestreo común de meses (sensibilidad), no error de muestreo",
            "h1_posicion": h1_posicion(mensual, anual, tipo, rng), "h2_recuperacion": h2_recuperacion(mensual, anual, tipo, rng),
            "h3_estacionalidad": h3_estacionalidad(mensual, anual)}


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
