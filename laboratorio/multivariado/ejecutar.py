"""Orquestador del análisis multivariado de E3.

    python -m laboratorio.multivariado                  # escribe en laboratorio/multivariado/resultados/
    python -m laboratorio.multivariado --salida DIR     # otra carpeta (las pruebas usan una temporal)

Lee Base70 (bronce, con verificación de SHA-256 y reglas de la capa plata) y escribe tablas CSV/JSON y figuras PNG deterministas
(semilla fija, sin marcas de tiempo). El tablero solo LEE estos archivos. Interpretación y limitaciones: docs/E3/multivariado.md.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd

from . import datos as dt
from . import estadistica as est
from . import figuras as fg

SALIDA = Path(__file__).resolve().parent / "resultados"
NIVEL = 8  # decimales de los archivos publicados
CORTOS = {"ocupacion_pct": "Ocupación", "estadia_noches": "Estadía", "llegadas_por_100_cuartos": "Llegadas/100 cuartos",
          "pct_no_residentes": "% no residentes", "densidad_ocupacion": "Densidad", "log10_cuartos_disponibles": "Tamaño (log10)",
          "cv_estacional_pct": "Estacionalidad (CV)"}
# Nombres de negocio de los componentes. Cada nombre se justifica con las cargas reales (docs/E3/multivariado.md §4) y una prueba
# comprueba que las variables que lo sostienen siguen teniendo ese signo y magnitud.
COMPONENTES = {
    "PC1": {"nombre": "Escala y estancia larga",
            "lectura": "Destinos grandes, con estadías largas, alta ocupación y mucho turista no residente; poca rotación de llegadas por cuarto.",
            "sostienen": {"estadia_noches": 1, "ocupacion_pct": 1, "log10_cuartos_disponibles": 1, "pct_no_residentes": 1}},
    "PC2": {"nombre": "Rotación de llegadas y estabilidad estacional",
            "lectura": "Muchas llegadas por cuarto y ocupación pareja a lo largo del año (poca estacionalidad); en el extremo opuesto, destinos de temporada marcada.",
            "sostienen": {"llegadas_por_100_cuartos": 1, "cv_estacional_pct": -1}},
    "PC3": {"nombre": "Densidad de ocupación por cuarto",
            "lectura": "Más turistas por cuarto ocupado (viajes en grupo o familia), con algo más de estacionalidad.",
            "sostienen": {"densidad_ocupacion": 1}},
}
UMBRAL_CARGA = 0.5


def _r(x):
    """Redondeo recursivo para que los archivos sean idénticos entre corridas y plataformas."""
    if isinstance(x, dict):
        return {str(k): _r(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_r(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return None if not np.isfinite(x) else float(f"{float(x):.10g}")
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def _json(ruta: Path, obj: dict) -> None:
    ruta.write_text(json.dumps(_r(obj), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def _csv(ruta: Path, df: pd.DataFrame, indice: bool = False) -> None:
    df.round(NIVEL).to_csv(ruta, index=indice, lineterminator="\n", encoding="utf-8")


def _versiones() -> dict:
    return {"python": platform.python_version(), **{p: metadata.version(p) for p in ("numpy", "scipy", "pandas", "matplotlib")}}


def ejecutar(salida: Path = SALIDA, permutaciones: int = 9999, bootstrap: int = 1000) -> dict:
    salida = Path(salida)
    (salida / "figuras").mkdir(parents=True, exist_ok=True)
    m = dt.cargar_matriz()
    V = list(dt.VARIABLES)
    X = m[V].to_numpy(float)
    _csv(salida / "matriz_multivariada.csv", m)

    # 1) covarianzas y correlaciones
    S, R = est.covarianza_correlacion(X)
    _csv(salida / "covarianzas.csv", pd.DataFrame(S, index=V, columns=V), indice=True)
    corr = pd.DataFrame(R, index=V, columns=V)
    _csv(salida / "correlaciones.csv", corr, indice=True)
    fg.mapa_correlaciones(corr, CORTOS, salida / "figuras" / "01_correlaciones.png")

    # 2) normalidad multivariada
    cm = dt.medias_por_centro(m)
    Yc = cm[dt.RESPUESTAS_MANOVA].to_numpy(float)
    gc = cm["grupo"].to_numpy()
    resid = Yc - cm.groupby("grupo")[dt.RESPUESTAS_MANOVA].transform("mean").to_numpy(float)
    mardia = {"matriz_7_variables_171_centro_anio": est.mardia(X),
              "respuestas_4_variables_171_centro_anio": est.mardia(m[dt.RESPUESTAS_MANOVA].to_numpy(float)),
              "residuos_medias_por_centro_4_variables_n19": est.mardia(resid)}
    _json(salida / "mardia.json", mardia)
    qq = est.qq_mahalanobis(X)
    _csv(salida / "qq_mahalanobis.csv", qq)
    fg.qq_mahalanobis(qq, len(V), salida / "figuras" / "02_qq_mahalanobis.png")

    # 3) PCA estandarizado (+ incertidumbre por remuestreo de centros)
    pca = est.pca_estandarizado(X)
    bs = est.pca_bootstrap_centros(X, m["centro"].to_numpy(), B=bootstrap)
    k = len(V)
    var = pd.DataFrame({"componente": [f"PC{i + 1}" for i in range(k)], "valor_propio": pca["valores"],
                        "varianza_explicada": pca["varianza_explicada"], "varianza_acumulada": np.cumsum(pca["varianza_explicada"]),
                        "retenido_kaiser": pca["valores"] > 1})
    var["varianza_ic95_inf"] = list(bs["var_inf"]) + [np.nan] * (k - len(bs["var_inf"]))
    var["varianza_ic95_sup"] = list(bs["var_sup"]) + [np.nan] * (k - len(bs["var_sup"]))
    _csv(salida / "pca_varianza.csv", var)
    cargas = pd.DataFrame(pca["cargas"], index=V, columns=[f"PC{i + 1}" for i in range(k)])
    cargas.index.name = "variable"
    cb = cargas.copy()
    for j in range(len(bs["var_inf"])):
        cb[f"PC{j + 1}_ic95_inf"] = bs["carga_inf"][j]
        cb[f"PC{j + 1}_ic95_sup"] = bs["carga_sup"][j]
    _csv(salida / "pca_cargas.csv", cb, indice=True)
    pc = pd.DataFrame(pca["puntajes"][:, :3], columns=["PC1", "PC2", "PC3"])
    puntajes = pd.concat([m[["centro", "grupo", "anio"]], pc], axis=1)
    _csv(salida / "pca_puntajes.csv", puntajes)
    por_centro = puntajes.groupby(["grupo", "centro"], as_index=False, sort=False)[["PC1", "PC2", "PC3"]].mean()
    _csv(salida / "pca_centros.csv", por_centro)
    fg.sedimentacion(pca["valores"], salida / "figuras" / "03_sedimentacion.png")
    fg.biplot(puntajes, cargas[["PC1", "PC2"]], pca["varianza_explicada"], CORTOS, salida / "figuras" / "04_biplot_pc1_pc2.png")
    dominantes = {c: {v: float(cargas.loc[v, c]) for v in V if abs(cargas.loc[v, c]) >= UMBRAL_CARGA} for c in COMPONENTES}
    _json(salida / "pca_componentes.json", {"umbral_carga_interpretada": UMBRAL_CARGA, "criterio_retencion": "valor propio > 1 (Kaiser)",
                                            "componentes_retenidos": int((pca["valores"] > 1).sum()), "componentes": COMPONENTES,
                                            "cargas_dominantes": dominantes})

    # 4) MANOVA a nivel de centro (n = 19) + permutaciones + referencia ingenua (invalida) con 171 observaciones
    Y171 = m[dt.RESPUESTAS_MANOVA].to_numpy(float)
    cm2 = dt.medias_por_centro(m, excluir_covid=True)
    man = {
        "respuestas": dt.RESPUESTAS_MANOVA,
        "principal_medias_por_centro_n19": est.manova(Yc, gc),
        "permutacion_pillai_medias_por_centro": est.prueba_permutacion_centros(Yc, gc, B=permutaciones),
        "permutacion_pillai_171_etiquetas_entre_centros": est.prueba_permutacion_observaciones_por_centro(
            Y171, m["centro"].to_numpy(), m["grupo"].to_numpy(), B=permutaciones),
        "sensibilidad_sin_covid_medias_por_centro_n19": est.manova(cm2[dt.RESPUESTAS_MANOVA].to_numpy(float), cm2["grupo"].to_numpy()),
        "ingenuo_171_observaciones_NO_VALIDO": est.manova(Y171, m["grupo"].to_numpy()),
        "box_m_medias_por_centro_n19": est.box_m(Yc, gc),
        "box_m_171_observaciones_indicativo": est.box_m(Y171, m["grupo"].to_numpy()),
        "tamanos": {"centros_por_grupo": cm.groupby("grupo")["centro"].count().to_dict(),
                    "observaciones_por_grupo": m.groupby("grupo")["centro"].count().to_dict()},
        "correlacion_entre_respuestas_medias_por_centro": pd.DataFrame(Yc, columns=dt.RESPUESTAS_MANOVA).corr().round(NIVEL).to_dict(),
    }
    _json(salida / "manova.json", man)
    anova = est.anova_univariados(Yc, gc, dt.RESPUESTAS_MANOVA)
    _csv(salida / "anova_univariados_medias_por_centro.csv", anova)
    medias = m.groupby("grupo")[V].mean().reindex(dt.GRUPOS)
    medias["centros"] = cm.groupby("grupo")["centro"].count().reindex(dt.GRUPOS)
    medias["observaciones"] = m.groupby("grupo")["centro"].count().reindex(dt.GRUPOS)
    medias.index.name = "grupo"
    _csv(salida / "medias_por_grupo.csv", medias, indice=True)

    resumen = {"unidad_de_analisis": "centro-año", "observaciones": len(m), "centros": int(m["centro"].nunique()), "anios": [int(m["anio"].min()), int(m["anio"].max())],
               "grupos": {g: int(cm[cm["grupo"] == g]["centro"].count()) for g in dt.GRUPOS}, "variables": dt.VARIABLES,
               "sha256_base70": m.attrs["sha256_bronce"], "semilla": est.SEMILLA, "permutaciones": permutaciones, "bootstrap_centros": bootstrap,
               "varianza_pc1_pc2": float(pca["varianza_explicada"][:2].sum()), "versiones": _versiones(),
               "mardia_rechaza_normalidad": bool(mardia["matriz_7_variables_171_centro_anio"]["rechaza_normalidad_5pct"])}
    _json(salida / "resumen.json", resumen)
    return resumen


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m laboratorio.multivariado", description=__doc__.split("\n\n")[0])
    ap.add_argument("--salida", type=Path, default=SALIDA)
    ap.add_argument("--permutaciones", type=int, default=9999)
    ap.add_argument("--bootstrap", type=int, default=1000)
    a = ap.parse_args(argv)
    r = ejecutar(a.salida, a.permutaciones, a.bootstrap)
    print(f"Listo: {r['observaciones']} centro-año, {r['centros']} centros; PC1+PC2 = {100 * r['varianza_pc1_pc2']:.1f} % de la varianza. Salida: {a.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
