"""Exportación de los archivos de datos del sitio web (E4): ``python -m pipeline.exportar_web``.

Escribe ``web/public/data/*.json`` y ``oferta_ageb.geojson`` según ``web/CONTRATO.md``. Determinista: mismos archivos de entrada
=> mismos bytes (JSON compacto con llaves ordenadas, redondeo fijo, sin hora actual: ``generado_utc`` es la fecha de corte de los datos).
Cada archivo pasa por un validador explícito antes de escribirse; si alguno falla no se escribe nada. No modifica oro, plata ni bronce.

    python -m pipeline.exportar_web [--raiz RUTA] [--salida RUTA]

Códigos de salida: 0 correcto; 2 incumplimiento del contrato o de las reglas de privacidad; 1 error inesperado.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from . import indicadores as ind
from .calidad.cuarentena import Cuarentena
from .config import ATRIBUCION, CENTRO_OBJETIVO, RAIZ, UMBRAL_CELDA
from .plata_datatur import procesar_base70

ESQUEMA_VERSION = "1.4.0"
SALIDA_REL = Path("web") / "public" / "data"
LIMITE_BYTES = 1_000_000
PALABRAS_PROHIBIDAS = ("latitud", "longitud", "clee")          # RNF-PRI-03: nunca en un archivo publicado
AVISO_PRONOSTICO = ("Pronóstico histórico generado con datos hasta 2024-12 (modelo elegido en E1). No es una predicción hecha en "
                    "diciembre de 2026 ni un dato observado: no incorpora nada ocurrido después de 2024.")
NOMBRES_MES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
ARCHIVOS = ["meta.json", "destinos.json", "series_destinos.json", "comparador.json", "pronostico_manzanillo.json",
            "estacionalidad_manzanillo.json", "oferta_ageb.geojson", "oferta_resumen.json", "multivariado.json",
            "experimento.json", "calidad.json", "ecosistema.json", "categorias_hotel.json", "descomposicion.json", "oferta_perfil.json",
            "playa_ciudades.json", "escenario_estres.json", "municipios_colima.json", "capacidad_alojamiento.json"]

LAB = Path("laboratorio")
ENTRADAS = {
    "base70": Path("data/bronce/datatur/Base70centros.csv"),
    "oro_mensual": Path("data/oro/manzanillo_ocupacion_mensual.csv"),
    "oferta_ageb": Path("data/oro/manzanillo_oferta_ageb.csv"),
    "oferta_ageb_meta": Path("data/oro/manzanillo_oferta_ageb.meta.json"),
    "poligonos": Path("data/oro/manzanillo_ageb_poligonos.geojson"),
    "pron_resumen": LAB / "pronosticos/resultados/resumen.json",
    "pron_elegido": LAB / "pronosticos/resultados/pronostico_modelo_elegido.csv",
    "pron_comparacion": LAB / "pronosticos/resultados/comparacion_modelos_2024.csv",
    "pron_proyeccion": LAB / "pronosticos/resultados/intervalos/proyeccion_2025_2027.csv",
    "mv_varianza": LAB / "multivariado/resultados/pca_varianza.csv",
    "mv_cargas": LAB / "multivariado/resultados/pca_cargas.csv",
    "mv_puntajes": LAB / "multivariado/resultados/pca_puntajes.csv",
    "mv_centros": LAB / "multivariado/resultados/pca_centros.csv",
    "mv_manova": LAB / "multivariado/resultados/manova.json",
    "mv_mardia": LAB / "multivariado/resultados/mardia.json",
    "mv_componentes": LAB / "multivariado/resultados/pca_componentes.json",
    "mv_resumen": LAB / "multivariado/resultados/resumen.json",
    "exp_anova_resumen": LAB / "experimento/resultados/anova/resumen.json",
    "exp_anova": LAB / "experimento/resultados/anova/anova.csv",
    "exp_efectos": LAB / "experimento/resultados/anova/efectos.csv",
    "exp_2f_resumen": LAB / "experimento/resultados/dos_factores/resumen.json",
    "exp_2f_anova": LAB / "experimento/resultados/dos_factores/anova.csv",
    "exp_confirmacion": LAB / "experimento/resultados/confirmacion/resumen.json",
    "opt_1": LAB / "optimizacion/resultados/resumen.json",
    "opt_2": LAB / "optimizacion/resultados/segunda_optimizacion/resumen.json",
    "descomposicion": LAB / "descomposicion/resultados/descomposicion.json",
    "oferta_hospedaje": Path("data/oro/manzanillo_oferta_hospedaje.csv"),
    "ampliado": Path("data/ampliado/ecosistema_turistico_ageb.csv"),
    "ampliado_procedencia": Path("data/ampliado/procedencia.json"),
    "anuario_hospedaje": Path("data/referencia/anuario_colima_2022_hospedaje.csv"),
    "anuario_hospedaje_meta": Path("data/referencia/anuario_colima_2022_hospedaje.meta.json"),
    "flujo_captura": Path(".github/workflows/captura-diaria.yml"),
    "proyeccion_calidad": Path("calidad/proyeccion_recuperacion.json"),
    "actions": Path("calidad/ejecuciones_actions.json"),
}
OPCIONALES_HASH = {"actions", "ampliado", "ampliado_procedencia"}
BRONCE_DENUE = Path("data/bronce/denue")
DESTINOS_LOCALES = ("Manzanillo", "Colima")
ORDEN_ESTRATO = ["0 a 5 personas", "6 a 10 personas", "11 a 30 personas", "31 a 50 personas", "51 a 100 personas", "101 a 250 personas", "251 y más personas"]
PERIODOS_ALTA = [("hasta 2010", 0, 2010), ("2011 a 2014", 2011, 2014), ("2015 a 2019", 2015, 2019), ("2020 a 2022", 2020, 2022), ("2023 a 2024", 2023, 2024),
                 ("2025 a 2026", 2025, 2026)]


class ErrorContrato(Exception):
    """El archivo exportado incumple ``web/CONTRATO.md`` o las reglas de privacidad."""


# ------------------------------------------------------------------ utilidades
def _n(x, d: int = 2):
    """Número redondeado; ``None`` para nulos y NaN. Los enteros se conservan."""
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    x = float(x)
    if math.isnan(x) or math.isinf(x):
        return None
    return round(x, d)


def _lista(s, d: int = 2) -> list:
    return [_n(v, d) for v in s]


def _limpiar(o, d: int = 4):
    """Recorre cualquier estructura: floats redondeados a ``d`` decimales (NaN -> None), tipos numpy a nativos."""
    if isinstance(o, dict):
        return {str(k): _limpiar(v, d) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_limpiar(v, d) for v in o]
    if isinstance(o, (np.floating, float)):
        return _n(o, d)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def serializar(obj) -> bytes:
    """JSON canónico: compacto, llaves ordenadas, UTF-8, salto de línea final. Falla ante NaN/Infinity."""
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def slug(nombre: str) -> str:
    t = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def _json(ruta: Path):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def _csv(ruta: Path, **kw) -> pd.DataFrame:
    return pd.read_csv(ruta, **kw)


def _base(archivo: str, **resto) -> dict:
    return {"archivo": archivo, "esquema_version": ESQUEMA_VERSION, **resto}


# ------------------------------------------------------------------ plata en memoria
def cargar_plata(ruta_base70: Path) -> tuple[pd.DataFrame, str]:
    """Plata de Base70 construida en memoria con la misma puerta de calidad del pipeline (no escribe nada)."""
    return procesar_base70(Path(ruta_base70), Cuarentena("2026-01-01T00:00:00+00:00"))


# ------------------------------------------------------------------ constructores
def construir_destinos(cov: pd.DataFrame) -> dict:
    filas = []
    for r in cov.itertuples():
        filas.append({"id": slug(r.centro), "nombre": r.centro, "tipo": r.tipo_centro, "subtipo": r.subtipo_centro,
                      "meses_cobertura": int(r.meses_cobertura), "periodo_inicio": r.periodo_inicio, "periodo_fin": r.periodo_fin,
                      "anios_completos": list(r.anios_completos), "es_manzanillo": r.centro == CENTRO_OBJETIVO})
    filas.sort(key=lambda f: f["nombre"].casefold())
    ids = [f["id"] for f in filas]
    if len(set(ids)) != len(ids):
        raise ErrorContrato("identificadores de destino repetidos")
    return _base("destinos.json", destinos=filas)


def construir_series(mensual: pd.DataFrame, periodos: list[str]) -> dict:
    series = {}
    for centro, g in mensual.groupby("centro", sort=True):
        g = g.set_index("periodo").reindex(periodos)
        faltante_fila = g.cuartos_disponibles.isna()
        bandera = np.where(faltante_fila, ind.BANDERA_SIN_REGISTRO, g.bandera.fillna(0).astype(int))
        series[slug(centro)] = {
            "ocupacion_pct": _lista(g.ocupacion_pct, 2), "cuartos_disponibles": _lista(g.cuartos_disponibles, 0),
            "cuartos_ocupados": _lista(g.cuartos_ocupados, 0), "pct_no_residentes": _lista(g.pct_no_residentes, 2),
            "estadia_promedio": _lista(g.estadia_promedio, 3), "llegadas_turistas": _lista(g.llegadas_turistas, 0),
            "n_categorias": [None if pd.isna(v) else int(v) for v in g.n_categorias], "bandera": [int(b) for b in bandera]}
    return _base("series_destinos.json", periodos=periodos,
                 bandera_codigos={"0": "completo", "1": "sin_registro_del_mes", "2": "turistas_noche_faltante"}, series=series)


def construir_comparador(mensual: pd.DataFrame, anual: pd.DataFrame, cov: pd.DataFrame) -> dict:
    rk = ind.ranking_anual(anual, cov[["centro", "tipo_centro"]])
    rk_i = rk.set_index(["centro", "anio"]) if len(rk) else rk
    destinos, cambios, meses_rec, rec_flags = {}, [], [], []
    for centro in cov.centro:
        a = anual[anual.centro == centro].set_index("anio")
        mc = mensual[mensual.centro == centro]

        def por_anio(col, d=2, solo_completo=True):
            out = []
            for y in ind.ANIOS:
                if y not in a.index or (solo_completo and not bool(a.loc[y, "completo"])):
                    out.append(None)
                else:
                    out.append(_n(a.loc[y, col], d))
            return out

        def del_rk(col, d=2):
            return [(_n(rk_i.loc[(centro, y), col], d) if (centro, y) in rk_i.index and col in rk_i.columns else None) for y in ind.ANIOS]
        cam = ind.cambio_pp(anual, centro)
        rec = ind.meses_a_recuperar(mc, anual, centro)
        amp, cv = ind.amplitud_y_cv(ind.perfil_estacional(mc))
        cambios.append(cam)
        if rec["recuperado"] is not None:
            rec_flags.append(rec["recuperado"])
        if rec["meses"] is not None:
            meses_rec.append(rec["meses"])
        destinos[slug(centro)] = {
            "ocupacion_pct": por_anio("ocupacion_pct"),
            "meses_con_dato": [int(a.loc[y, "meses_con_dato"]) if y in a.index else 0 for y in ind.ANIOS],
            "ranking": [None if v is None else int(v) for v in del_rk("ranking", 0)],
            "n_ranking": [None if v is None else int(v) for v in del_rk("n_ranking", 0)],
            "percentil": del_rk("percentil", 1),
            "ranking_playa": [None if v is None else int(v) for v in del_rk("ranking_playa", 0)],
            "n_ranking_playa": [None if v is None else int(v) for v in del_rk("n_ranking_playa", 0)],
            "cambio_2019_2024_pp": _n(cam, 2), "meses_a_recuperar": rec["meses"], "recuperado": rec["recuperado"],
            "amplitud_estacional_pp": _n(amp, 2), "cv_estacional_pct": _n(cv, 2),
            "crecimiento_cuartos_pct_2016_2024": _n(ind.crecimiento_cuartos_pct(anual, centro), 2),
            "pct_no_residentes_2024": (_n(a.loc[2024, "pct_no_residentes"], 2) if 2024 in a.index and bool(a.loc[2024, "completo"]) else None)}
    a24 = anual[(anual.anio == 2024) & anual.completo]
    resumen = {"mediana_cambio_2019_2024_pp": _n(ind.mediana_segura(cambios), 2),
               "n_destinos_cambio": int(sum(c is not None for c in cambios)),
               "mediana_ocupacion_2024": _n(a24.ocupacion_pct.median(), 2) if len(a24) else None,
               "n_destinos_2024": int(len(a24)),
               "n_recuperados": int(sum(bool(x) for x in rec_flags)), "n_evaluados_recuperacion": len(rec_flags),
               "mediana_meses_a_recuperar": _n(ind.mediana_segura(meses_rec), 1)}
    reglas = {
        "ranking": "Solo entre destinos con los 12 meses del año. Lugar 1 = mayor ocupación; empates comparten lugar.",
        "percentil": "% de destinos comparables del año con ocupación menor o igual (100 = mejor).",
        "agregacion": "Ocupación ponderada: 100 x suma(cuartos ocupados) / suma(cuartos disponibles), categorías 2 a 5 estrellas.",
        "cambio_2019_2024_pp": "Ocupación 2024 menos ocupación 2019, en puntos porcentuales; requiere ambos años completos.",
        "meses_a_recuperar": "Meses desde 2020-03 hasta que la ocupación móvil de 12 meses recupera el nivel de 2019 tras su mínimo; null si no se recupera hasta 2024-12.",
        "amplitud_y_cv": "Sobre el perfil mensual ponderado de 2022-2024 (máximo menos mínimo; desviación estándar muestral / media).",
        "anios_con_cambio_de_marco": [2016, 2017], "anios_covid": list(ind.ANIOS_COVID),
        "comparabilidad": "Comparar 2016 con años posteriores mezcla el cambio de marco de 2017-06; 2020 y 2021 están afectados por el COVID (2020-03 a 2021-06). "
                          "Las categorías presentes cambian entre meses y destinos (n_categorias en series_destinos.json)."}
    return _base("comparador.json", anios=ind.ANIOS, reglas=reglas, destinos=destinos, resumen_nacional=resumen)


def construir_pronostico(raiz: Path, oro: pd.DataFrame) -> dict:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    res = _json(ent["pron_resumen"])
    elegido = res["elegido"]["especificacion"]
    retro = _csv(ent["pron_elegido"])
    retro = retro[retro.tipo == "proyeccion_retrospectiva"].sort_values("periodo")
    proy = _csv(ent["pron_proyeccion"]).sort_values("periodo")
    comp = _csv(ent["pron_comparacion"])
    errores = [{"familia": r.familia, "especificacion": r.especificacion, "mae": _n(r.MAE, 3), "rmse": _n(r.RMSE, 3), "mape": _n(r.MAPE, 2),
                "sesgo_medio": _n(r.sesgo_medio, 3), "cobertura_ip95": _n(r.cobertura_IP95_2024, 3), "elegido": r.especificacion == elegido}
               for r in comp.itertuples()]
    return _base(
        "pronostico_manzanillo.json", aviso=AVISO_PRONOSTICO,
        modelo={"especificacion": elegido, "elegido_por": "E1: " + res["elegido"]["motivo"], "entrenado_con": "2016-01..2023-12 (retrospectiva) y 2016-01..2024-12 (proyección)"},
        observado={"periodos": oro.periodo.tolist(), "ocupacion_pct": _lista(oro.ocupacion_pct, 2), "tipo": "observado"},
        retrospectiva_2024={"tipo": "pronostico_historico", "periodos": retro.periodo.tolist(), "observado": _lista(retro.observado, 2),
                            "media": _lista(retro.media, 2), "li": _lista(retro.li, 2), "ls": _lista(retro.ls, 2), "nivel_intervalo": 0.95},
        proyeccion_2025_2027={"tipo": "pronostico_historico", "entrenado_con": "2016-01..2024-12", "nivel_intervalo": 0.95,
                              "periodos": proy.periodo.tolist(), "media": _lista(proy.media_gauss, 2), "li_gauss": _lista(proy.li_gauss, 2),
                              "ls_gauss": _lista(proy.ls_gauss, 2), "media_bootstrap": _lista(proy.media_bootstrap, 2),
                              "li_bootstrap": _lista(proy.li_bootstrap, 2), "ls_bootstrap": _lista(proy.ls_bootstrap, 2)},
        errores_modelos_2024=errores,
        errores_referencia_ingenuo_estacional={k: _n(v, 3) for k, v in res["referencia_ingenuo_estacional"].items()})


def construir_estacionalidad(raiz: Path, oro: pd.DataFrame) -> dict:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    d = oro.copy()
    d["anio"], d["mes"] = d.periodo.str[:4].astype(int), d.periodo.str[5:7].astype(int)
    sc = d[d.d_covid == 0]
    g = sc.groupby("mes")[["cuartos_ocupados", "cuartos_disponibles"]].sum()
    perfil_sc = 100 * g.cuartos_ocupados / g.cuartos_disponibles
    rec = d[d.anio.isin(ind.PERFIL_ANIOS)].groupby("mes")[["cuartos_ocupados", "cuartos_disponibles"]].sum()
    perfil_rec = 100 * rec.cuartos_ocupados / rec.cuartos_disponibles
    stl = _json(ent["pron_resumen"])["descomposicion"]["additive"]["indice_estacional"]
    media = float(perfil_sc.mean())
    perfil = [{"mes": m, "nombre": NOMBRES_MES[m - 1], "media_sin_covid_pct": _n(perfil_sc[m], 2), "indice": _n(perfil_sc[m] / media, 4),
               "media_2022_2024_pct": _n(perfil_rec[m], 2), "indice_aditivo_e1_pp": _n(stl[str(m)], 2)} for m in ind.MESES]
    matriz = [[_n(d[(d.anio == y) & (d.mes == m)].ocupacion_pct.iloc[0], 2) for m in ind.MESES] for y in ind.ANIOS]
    return _base("estacionalidad_manzanillo.json", tipo="observado",
                 perfil_mensual=perfil, matriz_anio_mes={"anios": ind.ANIOS, "valores": matriz},
                 amplitud_pp_sin_covid=_n(perfil_sc.max() - perfil_sc.min(), 2), amplitud_pp_2022_2024=_n(perfil_rec.max() - perfil_rec.min(), 2),
                 mes_pico=int(perfil_sc.idxmax()), mes_valle=int(perfil_sc.idxmin()), mes_valle_2022_2024=int(perfil_rec.idxmin()),
                 periodo_perfil="2016-2024 sin los meses de COVID (2020-03 a 2021-06); perfil reciente 2022-2024",
                 nota="Medias ponderadas por mes calendario (suma de ocupados / suma de disponibles). El índice aditivo (pp) es la descomposición de E1.")


# ---- oferta y privacidad
def _alcance_cuenta(rango: str) -> tuple[int, int]:
    if rango == "0":
        return 0, 0
    if rango.endswith("o más"):
        return 11, 10 ** 6
    a, b = rango.split("-")
    return int(a), int(b)


def valores_factibles(celdas: list[dict], total: "int | None") -> dict:
    """Comprobación de fuerza bruta de la supresión: ¿qué valores exactos son compatibles con lo PUBLICADO para cada celda suprimida?

    Se usa solo lo publicado: el rango de cada celda suprimida, los conteos visibles y (si se publica) el total. Devuelve
    ``{cvegeo: [valores posibles]}``. Una celda cuya lista tenga un solo valor estaría revelada.
    """
    vis = sum(c["n_establecimientos"] for c in celdas if c["n_establecimientos"] is not None)
    ocultas = [c for c in celdas if c["n_establecimientos"] is None]
    lim = {c["cvegeo"]: _alcance_cuenta(c["rango"]) for c in ocultas}
    lo_tot = sum(a for a, _ in lim.values())
    hi_tot = sum(min(b, total if total is not None else b) for _, b in lim.values())
    out = {}
    for c in ocultas:
        a, b = lim[c["cvegeo"]]
        otros_lo, otros_hi = lo_tot - a, hi_tot - min(b, total if total is not None else b)
        posibles = []
        for v in range(a, min(b, total if total is not None else b) + 1):
            if total is None or otros_lo <= total - vis - v <= otros_hi:
                posibles.append(v)
        out[c["cvegeo"]] = posibles
    return out


def gini(valores: list) -> float:
    x = np.sort(np.asarray(valores, dtype=float))
    n = len(x)
    if n == 0 or x.sum() == 0:
        return float("nan")
    return float((2 * np.sum(np.arange(1, n + 1) * x)) / (n * x.sum()) - (n + 1) / n)


def construir_oferta(raiz: Path) -> tuple[dict, dict]:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    df = _csv(ent["oferta_ageb"], dtype={"cvegeo": str, "cve_loc": str, "cve_ageb": str, "rango": str})
    meta = _json(ent["oferta_ageb_meta"])
    celdas = []
    for r in df.sort_values("cvegeo").itertuples():
        n = None if pd.isna(r.n_establecimientos) else int(r.n_establecimientos)
        supr = n is None or (0 < n < UMBRAL_CELDA)
        celdas.append({"cvegeo": r.cvegeo, "tipo_ageb": r.tipo_ageb, "area_km2": _n(r.area_km2, 4), "rango": str(r.rango),
                       "n_establecimientos": None if supr else n,
                       "establecimientos_por_km2": None if supr or pd.isna(r.establecimientos_por_km2) else _n(r.establecimientos_por_km2, 2),
                       "suprimida": bool(supr)})
    visibles = [c["n_establecimientos"] for c in celdas if c["n_establecimientos"] is not None]
    total_real = int(meta["establecimientos_con_ageb"])
    # El total solo se publica si no permite recuperar ninguna celda suprimida (fuerza bruta sobre lo publicado)
    f_con = valores_factibles(celdas, total_real)
    total_publicable = all(len(v) >= 2 for v in f_con.values())
    total = total_real if total_publicable else None
    positivos = [v for v in visibles if v > 0]
    suma = sum(positivos)
    hhi = sum((100 * v / suma) ** 2 for v in positivos) if suma else float("nan")
    ocultos = None if total is None else total - sum(visibles)
    rangos = df.rango.astype(str).value_counts().to_dict()
    resumen = _base(
        "oferta_resumen.json", fecha_referencia=meta["fecha_referencia"], total_establecimientos=total,
        agebs=len(celdas), agebs_con_establecimientos=int(sum(1 for c in celdas if c["rango"] != "0")),
        agebs_suprimidas=int(sum(c["suprimida"] for c in celdas)), conteo_por_rango={k: int(v) for k, v in sorted(rangos.items())},
        concentracion={"hhi": _n(hhi, 1), "gini": _n(gini(positivos), 3), "n_agebs_base": len(positivos), "establecimientos_base": int(suma),
                       "establecimientos_en_celdas_suprimidas": ocultos,
                       "aviso": "Calculado solo sobre las AGEB con 3 o más establecimientos (celdas no suprimidas); los establecimientos de celdas con menos de 3 "
                                "no entran porque su conteo no se publica. Con pocas AGEB en la base, HHI y Gini son orientativos."},
        limitaciones=["Mide oferta registrada en el DENUE (establecimientos de hospedaje), no cuartos ni ocupación.",
                      "Las celdas con menos de 3 establecimientos se publican solo como rango (RNF-PRI-03).",
                      "Si el total municipal permitiera recuperar una celda suprimida, no se publica (total_establecimientos = null).",
                      "Los límites AGEB son del Marco Geoestadístico 2020 de INEGI (transformación propia)."],
        atribucion=ATRIBUCION["denue"] + " Límites: INEGI, Marco Geoestadístico 2020 (transformación propia).")
    geo = json.loads(Path(ent["poligonos"]).read_text(encoding="utf-8"))
    por_id = {c["cvegeo"]: c for c in celdas}
    feats = []
    for f in geo["features"]:
        cid = f["properties"]["cvegeo"]
        c = por_id.get(cid)
        if c is None:
            raise ErrorContrato(f"AGEB {cid} del polígono sin fila en la oferta")
        feats.append({"type": "Feature", "properties": dict(c), "geometry": {"type": f["geometry"]["type"],
                      "coordinates": _redondear_coords(f["geometry"]["coordinates"])}})
    feats.sort(key=lambda x: x["properties"]["cvegeo"])
    return {"type": "FeatureCollection", "features": feats}, resumen


def _redondear_coords(c):
    if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)):
        return [round(float(v), 5) for v in c[:2]]
    return [_redondear_coords(x) for x in c]


# ---- multivariado, experimento, calidad
def construir_multivariado(raiz: Path) -> dict:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    var = _csv(ent["mv_varianza"])
    cargas = _csv(ent["mv_cargas"])
    pj = _csv(ent["mv_puntajes"])
    pc = _csv(ent["mv_centros"])
    man, mar, comp, res = (_json(ent[k]) for k in ("mv_manova", "mv_mardia", "mv_componentes", "mv_resumen"))
    return _base(
        "multivariado.json", tipo="observado_analisis",
        alcance="19 centros de playa, centro-año 2016-2024 (171 observaciones), 7 variables; análisis exploratorio, no causal.",
        variables=res["variables"],
        varianza=[{"componente": r.componente, "valor_propio": _n(r.valor_propio, 4), "varianza_explicada": _n(r.varianza_explicada, 4),
                   "varianza_acumulada": _n(r.varianza_acumulada, 4), "ic95_inf": _n(r.varianza_ic95_inf, 4), "ic95_sup": _n(r.varianza_ic95_sup, 4),
                   "retenido_kaiser": bool(r.retenido_kaiser)} for r in var.itertuples()],
        cargas=[{"variable": r.variable, "PC1": _n(r.PC1, 4), "PC2": _n(r.PC2, 4), "PC1_ic95": [_n(r.PC1_ic95_inf, 4), _n(r.PC1_ic95_sup, 4)],
                 "PC2_ic95": [_n(r.PC2_ic95_inf, 4), _n(r.PC2_ic95_sup, 4)]} for r in cargas.itertuples()],
        lectura_componentes={k: {"nombre": v["nombre"], "lectura": v["lectura"]} for k, v in comp["componentes"].items() if k in ("PC1", "PC2")},
        puntajes_centros=[{"centro": r.centro, "grupo": r.grupo, "PC1": _n(r.PC1, 4), "PC2": _n(r.PC2, 4)} for r in pc.sort_values("centro").itertuples()],
        puntajes_centro_anio=[{"centro": r.centro, "grupo": r.grupo, "anio": int(r.anio), "PC1": _n(r.PC1, 4), "PC2": _n(r.PC2, 4)}
                              for r in pj.sort_values(["centro", "anio"]).itertuples()],
        manova={"principal_medias_por_centro_n19": man["principal_medias_por_centro_n19"],
                "permutacion_pillai_medias_por_centro": man["permutacion_pillai_medias_por_centro"],
                "sensibilidad_sin_covid_medias_por_centro_n19": man["sensibilidad_sin_covid_medias_por_centro_n19"],
                "box_m_medias_por_centro_n19": man["box_m_medias_por_centro_n19"], "tamanos": man["tamanos"], "respuestas": man["respuestas"],
                "conclusion": "No se detecta diferencia entre los tres grupos de centros (p de Pillai y de permutación mayores que 0.05); con 19 centros la potencia es baja."},
        supuestos={"mardia": {k: mar[k] for k in ("matriz_7_variables_171_centro_anio", "residuos_medias_por_centro_4_variables_n19") if k in mar},
                   "nota": "Normalidad multivariada rechazada con las 171 observaciones (no independientes); el análisis válido usa medias por centro (n=19). "
                           "El MANOVA con 171 observaciones se descarta por pseudo-replicación."},
        varianza_pc1_pc2=_n(res["varianza_pc1_pc2"], 4), semilla=res["semilla"], bootstrap_centros=res["bootstrap_centros"], permutaciones=res["permutaciones"])


def construir_experimento(raiz: Path) -> dict:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    a1, a2 = _json(ent["exp_anova_resumen"]), _json(ent["exp_2f_resumen"])
    conf, o1, o2 = _json(ent["exp_confirmacion"]), _json(ent["opt_1"]), _json(ent["opt_2"])
    an = _csv(ent["exp_anova"]).rename(columns={"Unnamed: 0": "termino"})
    an2 = _csv(ent["exp_2f_anova"]).rename(columns={"Unnamed: 0": "termino"})
    ef = _csv(ent["exp_efectos"])

    def opt(o, nombre):
        e = o["escenarios"][nombre]
        return {"mediciones": e["mediciones"], "tiempos": e["tiempos"], "contraste": e["contraste"], "errores": e["errores"]}
    return _base(
        "experimento.json", tipo="mediciones_propias",
        aviso="Mediciones de tiempo de ejecución en un equipo Windows personal (no en el runner de GitHub Actions); resultados de ingeniería, no sobre turismo.",
        experimento_2x3={"n": a1["n"], "formula": a1["formula"], "r2": a1["r2"], "cme": a1["cme"], "alfa": a1["alfa"], "anova": an.to_dict("records"),
                         "efectos": ef.to_dict("records"), "supuestos": {"normalidad_shapiro_wilk": a1["supuestos"]["normalidad_shapiro_wilk"],
                                                                         "homogeneidad_brown_forsythe": a1["supuestos"]["homogeneidad_brown_forsythe"]}},
        experimento_3x2={"n": a2["n"], "formula": a2["formula"], "medias_carga": a2["medias_carga"], "medias_procesos": a2["medias_procesos"],
                         "anova": an2.to_dict("records"), "supuestos": {"normalidad_shapiro_residuos": a2["supuestos"]["normalidad_shapiro_residuos"],
                                                                        "homogeneidad_brown_forsythe_celdas": a2["supuestos"]["homogeneidad_brown_forsythe_celdas"]}},
        confirmacion={k: conf[k] for k in ("corridas_registradas", "corridas_fallidas", "por_tratamiento", "diferencia_T1_menos_T8_s", "mejora_relativa",
                                           "ic95_diferencia_s", "welch_unilateral", "criterios", "confirmada")},
        optimizacion={"repeticiones": o1["repeticiones"], "semilla": o1["semilla"],
                      "primera": {"pipeline_completo": opt(o1, "pipeline_completo"), "tramo_carga16": opt(o1, "tramo_carga16")},
                      "segunda": {"regla_r_e05": opt(o2, "regla_r_e05"), "pipeline_completo": opt(o2, "pipeline_completo"),
                                  "tramo_carga16": opt(o2, "tramo_carga16")}})


def construir_capacidad(raiz: Path) -> dict:
    """Capacidad de alojamiento registrada (Anuario Estadístico de Colima 2022, corte 2021-12-31). Agregados oficiales por municipio."""
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    df = _csv(ent["anuario_hospedaje"])
    meta = _json(ent["anuario_hospedaje_meta"])
    ambitos = {}
    for amb, g in df.groupby("ambito", sort=False):
        tot = meta["totales_publicados"][amb]
        dims = {}
        for dim, h in g.groupby("dimension", sort=False):
            if int(h.establecimientos.sum()) != tot["establecimientos"] or int(h.cuartos.sum()) != tot["cuartos"]:
                raise ErrorContrato(f"anuario: la suma de {amb}/{dim} no coincide con el total publicado")
            dims[dim] = [{"valor": r.valor, "establecimientos": int(r.establecimientos), "cuartos": int(r.cuartos),
                          "promedio_cuartos": _n(r.cuartos / r.establecimientos, 1) if r.establecimientos >= UMBRAL_CELDA else None,
                          "participacion_cuartos_pct": _n(100 * r.cuartos / tot["cuartos"], 1)} for r in h.itertuples()]
        ambitos[amb] = {"establecimientos": tot["establecimientos"], "cuartos": tot["cuartos"],
                        "promedio_cuartos": _n(tot["cuartos"] / tot["establecimientos"], 1), **dims}
    man, est = ambitos["Manzanillo"], ambitos["Estado"]
    return _base("capacidad_alojamiento.json", tipo="observado", fecha_corte=meta["fecha_corte"], fecha_consulta=meta["fecha_consulta"],
                 fuente=meta["fuente"], fuente_primaria=meta["fuente_primaria_del_cuadro"], urls=meta["urls"], licencia=meta["licencia"],
                 diccionario=meta["diccionario"], notas=meta["notas"], ambitos=ambitos,
                 participacion_manzanillo_pct=_n(100 * man["cuartos"] / est["cuartos"], 1),
                 aviso_temporal="Registro al 31 de diciembre de 2021: no es contemporáneo del DENUE capturado por el observatorio (2026) y no se suma ni se compara con él como si lo fuera.",
                 promedio_nota="Promedio agregado = cuartos ÷ establecimientos del tipo o categoría; no es el tamaño de ningún establecimiento. Solo se calcula con 3 o más establecimientos.")


def validar_capacidad(o: dict) -> None:
    _exigir(o["archivo"] == "capacidad_alojamiento.json" and o["fecha_corte"] == "2021-12-31", "capacidad_alojamiento.json: corte 2021-12-31")
    for amb, a in o["ambitos"].items():
        for dim in ("tipo", "categoria"):
            _exigir(sum(x["cuartos"] for x in a[dim]) == a["cuartos"], f"{amb}/{dim}: los cuartos no suman el total")
            _exigir(all(x["promedio_cuartos"] is None or x["establecimientos"] >= UMBRAL_CELDA for x in a[dim]), f"{amb}/{dim}: promedio con menos de 3 establecimientos")


def horarios_programados(raiz: Path) -> list[str]:
    """Horarios UTC (HH:MM) de la captura programada, leídos del propio flujo (no escritos a mano)."""
    flujo = Path(raiz) / ENTRADAS["flujo_captura"]
    if not flujo.is_file():
        return []
    return sorted(f"{int(h):02d}:{int(m):02d}" for m, h in re.findall(r'cron:\s*"(\d+) (\d+) \* \* \*"', flujo.read_text(encoding="utf-8")))


def construir_seguimiento(raiz: Path, filas: list, runs: list) -> "dict | None":
    """Seguimiento dinámico del criterio de disponibilidad del Sello TDL, recalculado en cada exportación con la bitácora real.

    El corte es el último día local con registro en la bitácora (no la hora actual): la exportación sigue siendo determinista.
    REAL = días hasta el corte; ESCENARIO = días posteriores con una captura programada exitosa por día (``pipeline.proyeccion_recuperacion``).
    """
    from .proyeccion_recuperacion import ADVERTENCIA, DIAS, ESCENARIO, OBJETIVO, dia_local, ejecuciones_validas, proyectar, ventana
    con_hora = [f for f in filas if f.get("inicio_utc")]
    if not con_hora:
        return None
    corte = max(dia_local(f["inicio_utc"]) for f in con_hora)
    reales = ejecuciones_validas(filas, runs, corte)
    if not reales:
        return None
    primero = min(e["dia"] for e in reales)
    historia, d = [], primero
    while d <= corte:
        w = ventana(reales, d)
        historia.append({"fecha": d.isoformat(), "tipo": "REAL", "tasa": w["tasa"], "validas": w["validas"], "exitos": w["exitos"], "fallos": w["fallos"],
                         "ejecuciones_del_dia": sum(e["dia"] == d for e in reales)})
        d += timedelta(days=1)
    pr = proyectar(reales, corte)
    fallos = sorted(e["dia"] for e in reales if e["resultado"] == "fallo")
    ult = fallos[-1] if fallos else None
    post = [e for e in reales if ult is None or e["dia"] > ult]
    exitos_post = sum(e["resultado"] == "exito" for e in post)
    v14 = ventana(reales, corte)
    cumple = v14["tasa"] is not None and v14["tasa"] >= OBJETIVO
    ultima_ok = max((f["inicio_utc"] for f in con_hora if f.get("resultado") == "exito"), default=None)
    dias_sin = [h["fecha"] for h in historia if h["ejecuciones_del_dia"] == 0]
    return {"corte": corte.isoformat(), "metricas_actualizadas_utc": max(f["inicio_utc"] for f in con_hora),
            "ultima_captura_exitosa_utc": ultima_ok, "ultimo_intento_utc": max(f["inicio_utc"] for f in con_hora),
            "horarios_programados_utc": horarios_programados(raiz), "zona_horaria_local": "UTC-6 (Colima)",
            "regla": {"objetivo": OBJETIVO, "ventana_dias": DIAS, "formula": "éxitos / ejecuciones válidas de los 14 días locales completos D-13..D"},
            "ventana_14_dias": {**v14, "cumple": cumple, "fecha_fin": corte.isoformat()},
            "posterior_a_la_reparacion": {"ultimo_fallo_real": ult.isoformat() if ult else None, "validas": len(post), "exitos": exitos_post,
                                          "fallos": len(post) - exitos_post, "tasa": _n(exitos_post / len(post), 4) if post else None},
            "dias_sin_ejecucion_valida": dias_sin,
            "historia": historia,
            "escenario": {"etiqueta": "ESCENARIO", "supuesto": ESCENARIO.replace("desde el 2026-12-01", f"desde el {(corte + timedelta(days=1)).isoformat()}"),
                          "advertencia": ADVERTENCIA, "fecha_estimada_95": None if cumple else pr["fecha_cumplimiento"],
                          "filas": [r for r in pr["tabla"] if r["tipo"] == "ESCENARIO"]},
            "estado": "cumple" if cumple else "no_cumple",
            "limitacion": "Los fallos sin línea de bitácora se concilian con la instantánea de Actions versionada (calidad/ejecuciones_actions.json); "
                          "un día sin ninguna ejecución válida se lista en dias_sin_ejecucion_valida y no se cuenta como éxito."}


CRITERIOS_SELLO = [
    ("Disponibilidad medida de la captura", "95 % en los últimos 14 días"),
    ("Completitud de la capa oro (ISO/IEC 25012)", "95 %"),
    ("Cobertura de pruebas automáticas", "60 %"),
    ("Secretos expuestos", "0"),
    ("Hallazgos críticos de auditoría abiertos", "0"),
    ("Reproducibilidad", "Un tercero clona y obtiene los mismos resultados"),
]
ESTADOS_FIJOS_SELLO = {2: ("cumple", "100 % de celdas no nulas en oro"), 3: ("cumple", "87 % en el clon limpio de B; el CI exige 75 %"),
                       4: ("cumple", "0 hallazgos de gitleaks en el CI"), 5: ("cumple", "0 críticos; un hallazgo mayor (AC-E2-02) abierto"),
                       6: ("parcial", "verificada por B, no por un tercero ajeno al equipo")}


def criterios_sello(seg: "dict | None") -> list:
    out = []
    for i, (c, umbral) in enumerate(CRITERIOS_SELLO, start=1):
        if i == 1:
            v = (seg or {}).get("ventana_14_dias", {})
            estado = "cumple" if v.get("cumple") else "no_cumple"
            med = "sin datos" if v.get("tasa") is None else f"{100 * v['tasa']:.2f} % ({v['exitos']} de {v['validas']})"
        else:
            estado, med = ESTADOS_FIJOS_SELLO[i]
        out.append({"n": i, "criterio": c, "umbral": umbral, "estado": estado, "medicion": med,
                    "fuente": "medición automática de esta exportación" if i == 1 else "docs/E3/solicitud-sello-tdl.md"})
    return out



def construir_calidad(raiz: Path, meta_entradas: dict, bitacora: "Path | None" = None) -> dict:
    from . import frescura
    from .conciliacion_actions import cargar_actions
    from .proyeccion_recuperacion import ejecuciones_validas, ventana
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    proy = _json(ent["proyeccion_calidad"])
    corte = date.fromisoformat(proy["corte"])
    bit = Path(bitacora) if bitacora else Path(raiz) / "calidad" / "bitacora_capturas.jsonl"
    filas = [json.loads(x) for x in bit.read_text(encoding="utf-8").splitlines() if x.strip()] if bit.is_file() else []
    runs = cargar_actions(ent["actions"]) if ent["actions"].is_file() else []
    ejs = ejecuciones_validas(filas, runs, corte)
    tot = len(ejs)
    ex = sum(e["resultado"] == "exito" for e in ejs)
    ult = proy.get("ultimo_fallo_real")
    post = [e for e in ejs if ult and e["dia"].isoformat() > ult]
    v14 = ventana(ejs, corte, 14)
    fre = frescura.frescura_agregado(Path(raiz))
    seg = construir_seguimiento(Path(raiz), filas, runs)
    crit = criterios_sello(seg)
    return _base(
        "calidad.json", corte=proy["corte"], seguimiento_sello=seg, criterios_sello=crit,
        disponibilidad={"regla": proy["regla"], "ventana_14_dias": {"fecha_fin": proy["corte"], **v14, "objetivo": proy["regla"]["objetivo"],
                                                                    "cumple": v14["tasa"] is not None and v14["tasa"] >= proy["regla"]["objetivo"]},
                        "acumulada": {"validas": tot, "exitos": ex, "tasa": _n(ex / tot, 4) if tot else None},
                        "posterior_a_la_reparacion": {"desde_despues_de": ult, "validas": len(post), "exitos": sum(e["resultado"] == "exito" for e in post),
                                                      "nota": "ejecuciones válidas posteriores al último fallo real, hasta la fecha de corte; pueden ser cero"},
                        "criterio": "NO CUMPLE: la ventana de 14 días no alcanza el objetivo con ejecuciones reales",
                        "estado": "no_cumple" if not (v14["tasa"] is not None and v14["tasa"] >= proy["regla"]["objetivo"]) else "cumple"},
        proyeccion={"etiqueta": "ESCENARIO", "advertencia": proy["advertencia"], "escenario": proy["escenario"],
                    "fecha_cumplimiento_escenario": proy["fecha_cumplimiento_escenario"],
                    "filas": [{k: r[k] for k in ("fecha", "tipo", "ejecuciones_validas", "exitos", "fallos", "tasa", "cumple")} for r in proy["tabla"]]},
        frescura={"capas": {"datatur_base70": {"ultimo_periodo": "2024-12", "nota": "histórico autorizado 2016-2024; sin datos posteriores"},
                            "oferta_ageb": fre}},
        linaje={"entradas": meta_entradas, "transformaciones": ["Base70 (bronce) -> plata en memoria con la puerta de calidad R-D01..R-D08 -> pipeline.indicadores -> JSON",
                                                                  "oro y resultados de laboratorio leídos tal cual (sin recalcular modelos)"]},
        sello_tdl={"obtenido": False, "nota": "El Sello TDL no está obtenido; este archivo no lo declara."})


NOMBRES_GRUPO = {"hospedaje": "Hospedaje", "viajes": "Agencias y operadores de viajes", "restaurantes": "Restaurantes y preparación de alimentos",
                 "recreacion": "Recreación (balnearios, golf, marinas)", "transporte": "Transporte turístico", "cultura": "Cultura y patrimonio"}
GRUPOS_SERVICIOS = ("viajes", "restaurantes", "recreacion", "transporte", "cultura")


def construir_ecosistema(raiz: Path) -> dict:
    """Ecosistema turístico (DENUE ampliado). Sin datos reales validados: ``disponible = false``.

    Solo usa el agregado ya protegido (``data/ampliado``) y su procedencia (escrita por ``pipeline.incorporar_ampliado``). Un total por clase
    se publica solo si, con él, cada celda suprimida de esa clase sigue admitiendo al menos 2 valores (misma fuerza bruta que el hospedaje).
    """
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    if not (ent["ampliado"].is_file() and ent["ampliado_procedencia"].is_file()):
        return _base("ecosistema.json", disponible=False,
                     motivo="Aún no hay datos reales del piloto de DENUE ampliado (restaurantes, agencias, transporte); no se muestran cifras.")
    proc = _json(ent["ampliado_procedencia"])
    if sha256_bytes(ent["ampliado"].read_bytes()) != proc["sha256_csv"]:
        raise ErrorContrato("el agregado del piloto no coincide con su procedencia (SHA-256)")
    df = _csv(ent["ampliado"], dtype=str, keep_default_na=False)
    if (df.n_establecimientos != "").any() and (pd.to_numeric(df.n_establecimientos[df.n_establecimientos != ""]) < UMBRAL_CELDA).any():
        raise ErrorContrato("el agregado del piloto expone una celda con menos de 3 establecimientos")
    ofe = _csv(ent["oferta_ageb"], dtype={"cvegeo": str, "cve_loc": str, "cve_ageb": str, "rango": str})
    por_ageb = ofe.set_index("cve_ageb")
    clases, presentes = [], {}
    for scian, info in sorted(proc["clases"].items()):
        grupo = info.get("grupo", "viajes")
        g = df[df.scian_clase == scian]
        celdas = [{"cvegeo": f"{r.nivel}-{r.cve_ageb or 'municipio'}", "n_establecimientos": int(r.n_establecimientos) if r.n_establecimientos else None,
                   "rango": r.rango or "0"} for r in g.itertuples()]
        lo = sum(c["n_establecimientos"] if c["n_establecimientos"] is not None else _alcance_cuenta(c["rango"])[0] for c in celdas)
        hi = sum(c["n_establecimientos"] if c["n_establecimientos"] is not None else _alcance_cuenta(c["rango"])[1] for c in celdas)
        total = info.get("total")
        if total is not None and celdas:
            if not lo <= total <= hi:
                raise ErrorContrato(f"{scian}: el total de la procedencia no es compatible con las celdas")
            if total < UMBRAL_CELDA or any(len(v) < 2 for v in valores_factibles(celdas, total).values()):
                total = None
        if total is not None and not celdas and total != 0:
            raise ErrorContrato(f"{scian}: total sin celdas")
        agebs = [r.cve_ageb for r in g.itertuples() if r.nivel == "ageb" and r.cve_ageb != "sin_ageb"]
        for a in agebs:
            if a not in por_ageb.index:
                raise ErrorContrato(f"AGEB {a} del piloto sin polígono en la oferta")
            presentes.setdefault(grupo, set()).add(a)
        clases.append({"scian": scian, "clase": info["nombre"], "grupo": grupo, "establecimientos": total, "minimo": lo, "maximo": hi,
                       "nivel": "ageb" if agebs else ("municipio" if celdas else "sin_establecimientos"), "agebs_con_presencia": len(agebs),
                       "motivo_sin_total": None if total is not None else info.get("motivo_total", "El total revelaría una celda protegida.")})
    capturados = sorted({c["grupo"] for c in clases}, key=list(NOMBRES_GRUPO).index)
    grupos = []
    for gname in capturados:
        cs = [c for c in clases if c["grupo"] == gname]
        exacto = all(c["establecimientos"] is not None for c in cs)
        grupos.append({"grupo": gname, "nombre": NOMBRES_GRUPO[gname], "clases": [c["scian"] for c in cs],
                       "establecimientos": sum(c["establecimientos"] for c in cs) if exacto else None,
                       "minimo": sum(c["minimo"] if c["establecimientos"] is None else c["establecimientos"] for c in cs),
                       "maximo": sum(c["maximo"] if c["establecimientos"] is None else c["establecimientos"] for c in cs), "agebs_con_presencia": len(presentes.get(gname, set()))})
    con_hosp = set(ofe[ofe.rango != "0"].cve_ageb)
    servicios = set().union(*presentes.values()) if presentes else set()
    agebs = [{"cvegeo": por_ageb.loc[a, "cvegeo"], "cve_ageb": a, "rango_hospedaje": str(por_ageb.loc[a, "rango"]),
              "grupos": sorted(k for k, v in presentes.items() if a in v)} for a in sorted(servicios)]
    pendientes = [g for g in GRUPOS_SERVICIOS if g not in capturados]
    return _base(
        "ecosistema.json", disponible=True, tipo="observado", piloto=bool(pendientes), municipio="Manzanillo", fecha_referencia=proc["fecha_referencia"],
        procedencia={"flujo": proc["flujo"], "github_run_id": proc["github_run_id"], "ejecucion": proc["ejecucion"], "sha256_csv": proc["sha256_csv"],
                     "conjunto": proc.get("conjunto", "viajes"), "controles": proc["controles"]},
        clases=clases, grupos=grupos, grupos_capturados=capturados, grupos_pendientes=pendientes, agebs_con_servicios=agebs,
        cruce_hospedaje={"agebs_con_hospedaje": len(con_hosp), "con_hospedaje_y_servicios": len(con_hosp & servicios),
                         "con_hospedaje_sin_servicios": len(con_hosp - servicios), "con_servicios_sin_hospedaje": len(servicios - con_hosp),
                         "por_grupo": {g: {"con_hospedaje": len(con_hosp & presentes.get(g, set())), "sin_hospedaje": len(presentes.get(g, set()) - con_hosp)}
                                       for g in capturados}},
        limitaciones=["Solo cuenta establecimientos registrados en el DENUE de las clases SCIAN capturadas; no mide ventas, empleo ni calidad.",
                      "Las celdas con 1 o 2 establecimientos se publican solo como rango (RNF-PRI-03); un total solo se muestra si no revela ninguna celda.",
                      "Una AGEB sin un servicio puede estar junto a otra que sí lo tiene: la ausencia en la AGEB no equivale a falta de acceso del turista.",
                      "Las agencias de viajes atienden también a distancia."],
        pendiente_pregunta_19=("Faltan por capturar: " + ", ".join(NOMBRES_GRUPO[g].lower() for g in pendientes) + ". Con ellas se completa la pregunta 19.")
        if pendientes else "Están capturados los cinco grupos de servicios turísticos.",
        atribucion=ATRIBUCION["denue"])


def construir_municipios(raiz: Path) -> dict:
    """Comparación de los 10 municipios de Colima por grupo de actividad (DENUE, Cuantificar). Sin datos: ``disponible = false``."""
    base = Path(raiz) / "data" / "ampliado"
    csv, proc_ruta = base / "comparacion_municipios.csv", base / "procedencia_municipios.json"
    if not (csv.is_file() and proc_ruta.is_file()):
        return _base("municipios_colima.json", disponible=False,
                     motivo="Aún no se ejecuta la comparación municipal del DENUE (flujo piloto-denue-ampliado, conjunto «municipios»).")
    proc = _json(proc_ruta)
    if sha256_bytes(csv.read_bytes()) != proc["sha256_csv"]:
        raise ErrorContrato("la comparación municipal no coincide con su procedencia (SHA-256)")
    df = _csv(csv, dtype=str, keep_default_na=False)
    grupos = [g for g in NOMBRES_GRUPO if g in set(df.grupo)]
    municipios = []
    for (clave, nombre), g in df.groupby(["municipio_clave", "municipio"], sort=True):
        valores = {}
        for r in g.itertuples():
            n = int(r.n_establecimientos) if r.n_establecimientos else None
            if n is not None and 0 < n < UMBRAL_CELDA:
                raise ErrorContrato(f"{nombre}: conteo exacto menor a {UMBRAL_CELDA}")
            valores[r.grupo] = {"establecimientos": n, "rango": r.rango or None}
        municipios.append({"clave": clave, "nombre": nombre, "es_manzanillo": clave == "06007", "grupos": valores})
    return _base("municipios_colima.json", disponible=True, tipo="observado", fecha_referencia=proc["fecha_referencia"],
                 grupos=[{"grupo": g, "nombre": NOMBRES_GRUPO[g]} for g in grupos], municipios=municipios,
                 procedencia={"github_run_id": proc["github_run_id"], "ejecucion": proc["ejecucion"], "sha256_csv": proc["sha256_csv"]},
                 limitaciones=["Cuenta establecimientos registrados en el DENUE por municipio; no mide cuartos, ventas ni ocupación.",
                               "Los valores de 1 o 2 se publican solo como rango y no se publican totales por municipio ni por grupo (RNF-PRI-03).",
                               "Recreación usa solo balnearios, campos de golf y marinas; restaurantes, la rama 7225 completa."],
                 atribucion=ATRIBUCION["denue"])


# ---- E4: categoría de hotel, descomposición, perfil de la oferta y playa frente a ciudades
def construir_categorias(plata: pd.DataFrame) -> dict:
    """Ocupación anual por categoría (2 a 5 estrellas) de Manzanillo y Colima. Cociente de sumas; sin imputar.

    Un año solo se publica para una categoría si tiene los 12 meses de esa categoría (``meses_con_dato``); si no, ``null``.
    La participación en cuartos disponibles usa como denominador todas las categorías 2 a 5 del destino y año.
    """
    d = ind.solo_categorias(plata)
    d = d[d.centro.isin(DESTINOS_LOCALES)].copy()
    ind.validar_denominadores(d)
    d["anio"] = d.periodo.str[:4].astype(int)
    d["ocupados"] = d.cuartos_ocupados_residentes.astype("float64") + d.cuartos_ocupados_no_residentes.astype("float64")
    d["disponibles"] = d.cuartos_disponibles.astype("float64")
    destinos = {}
    for centro in DESTINOS_LOCALES:
        g = d[d.centro == centro]
        tot = g.groupby("anio")[["ocupados", "disponibles"]].sum()
        meses_tot = g.groupby("anio").periodo.nunique()
        cats = {}
        for cat in ind.CATEGORIAS:
            c = g[g.categoria == cat].groupby("anio").agg(ocupados=("ocupados", "sum"), disponibles=("disponibles", "sum"), meses=("periodo", "nunique"))
            ocup, part, disp, meses = [], [], [], []
            for y in ind.ANIOS:
                m = int(c.meses.get(y, 0))
                meses.append(m)
                if m == 12 and meses_tot.get(y, 0) == 12:
                    ocup.append(100 * c.ocupados[y] / c.disponibles[y])
                    part.append(100 * c.disponibles[y] / tot.disponibles[y])
                    disp.append(c.disponibles[y])
                else:
                    ocup.append(None)
                    part.append(None)
                    disp.append(None)
            cats[cat] = {"ocupacion_pct": _lista(ocup, 2), "participacion_cuartos_pct": _lista(part, 2), "cuartos_disponibles_anual": _lista(disp, 0),
                         "meses_con_dato": meses}
        destinos[slug(centro)] = {
            "nombre": centro, "categorias": cats, "meses_con_dato_destino": [int(meses_tot.get(y, 0)) for y in ind.ANIOS],
            "ocupacion_total_pct": _lista([100 * tot.ocupados[y] / tot.disponibles[y] if meses_tot.get(y, 0) == 12 else None for y in ind.ANIOS], 2)}
    return _base("categorias_hotel.json", tipo="observado", anios=ind.ANIOS, categorias=list(ind.CATEGORIAS), destinos=destinos,
                 notas=["Ocupación = 100 x suma(cuartos ocupados residentes y no residentes) / suma(cuartos disponibles) de la categoría y el año (cociente de sumas).",
                        "Solo se publica un año si la categoría tiene los 12 meses; si no, queda vacío (no se imputa ni se promedia).",
                        "DataTur no reporta todas las categorías en todos los meses: en Colima la oferta de 2 y 5 estrellas aparece solo en los primeros años y la de 3 y 4 estrellas es la que "
                        "cubre toda la serie; comparar categorías entre años exige mirar su cobertura.",
                        "Se excluyen «1 estrella» y «sin categoría» (ver el contrato). 2020 y 2021 están afectados por el COVID."])


def construir_descomposicion(raiz: Path) -> dict:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    r = _json(ent["descomposicion"])
    return _base("descomposicion.json", tipo="observado_analisis", periodos=r["periodos"], metodo=r["metodo"], umbral_z_robusto=r["umbral_z_robusto"],
                 ventana_covid={"inicio": ind.COVID_INICIO, "fin": ind.COVID_FIN}, destinos=r["destinos"],
                 lectura={"fuerza": "Fuerza = max(0, 1 - Var(residuo) / Var(componente + residuo)); va de 0 a 1 y NO es un porcentaje de la varianza (las fuerzas no suman 100 %).",
                          "anomalia": "Mes cuyo residuo STL tiene |z robusto| mayor que el umbral. Es una marca de revisión, no un error ni un evento confirmado: no se atribuye causa.",
                          "covid": "«Dentro de la ventana COVID» es solo la fecha del mes frente a la ventana definida por la plataforma; no demuestra causalidad."})


def _bronce_denue_vigente(raiz: Path, fecha: "str | None" = None) -> "tuple[Path, str]":
    """Archivo ``*_BuscarAreaAct.json`` más reciente (de la fecha pedida, si se indica) del bronce del DENUE de hospedaje. Devuelve (ruta, fecha)."""
    base = Path(raiz) / BRONCE_DENUE
    dias = sorted(p for p in base.iterdir() if p.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.name)) if base.is_dir() else []
    for dia in reversed(dias):
        if fecha is not None and dia.name != fecha:
            continue
        arch = sorted(dia.glob("*_BuscarAreaAct.json"))
        if arch:
            return arch[-1], dia.name
    raise ErrorContrato(f"no hay captura de bronce del DENUE{'' if fecha is None else ' del ' + fecha}")


def _agrupar_altas(anios: list) -> list:
    """Cuenta altas por periodos fijos y fusiona con el vecino todo periodo con 1 o 2 registros (RNF-PRI-03). Devuelve [etiqueta, desde, hasta, n]."""
    filas = [[etq, desde, hasta, sum(1 for a in anios if desde <= a <= hasta)] for etq, desde, hasta in PERIODOS_ALTA]
    if sum(f[3] for f in filas) != len(anios):
        raise ErrorContrato("hay fechas de alta fuera de los periodos definidos")
    while True:
        i = next((k for k, f in enumerate(filas) if 0 < f[3] < UMBRAL_CELDA), None)
        if i is None:
            break
        j = i + 1 if i + 1 < len(filas) else i - 1
        if j < 0:
            break
        a, b = sorted((i, j))
        ini = "hasta" if filas[a][1] == 0 else str(filas[a][1])
        etiqueta = f"{ini} a {filas[b][2]}" if ini != "hasta" else f"hasta {filas[b][2]}"
        filas[a] = [etiqueta, filas[a][1], filas[b][2], filas[a][3] + filas[b][3]]
        del filas[b]
    return filas


def construir_oferta_perfil(raiz: Path) -> dict:
    """Perfil de la oferta de hospedaje de Manzanillo (municipio): estrato, clase de actividad e incorporación al DENUE.

    Todo número sale de la tabla del oro YA protegida (celdas con 1 o 2 establecimientos solo como rango) o de periodos con 3 o más registros.
    Los totales por estrato o por clase son intervalos derivados de lo publicado: no agregan información sobre celdas suprimidas.
    """
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    df = _csv(ent["oferta_hospedaje"], dtype={"scian_clase": str, "rango_establecimientos": str})
    fecha = str(df.fecha_captura_local.max())
    df = df[df.fecha_captura_local == fecha]
    celdas = []
    for r in df.itertuples():
        n = None if pd.isna(r.establecimientos) else int(r.establecimientos)
        rango = None if n is not None else str(r.rango_establecimientos)
        if n is None and rango in (None, "nan"):
            raise ErrorContrato("celda sin conteo ni rango en la oferta de hospedaje")
        celdas.append({"clase": r.clase_actividad, "scian": str(r.scian_clase), "estrato": r.estrato, "n": n, "rango": rango})
    if {c["estrato"] for c in celdas} - set(ORDEN_ESTRATO):
        raise ErrorContrato("estrato desconocido en la oferta de hospedaje")
    estratos = [e for e in ORDEN_ESTRATO if any(c["estrato"] == e for c in celdas)]

    def acotar(sub: list) -> dict:
        conocido = sum(c["n"] for c in sub if c["n"] is not None)
        ocultas = [c for c in sub if c["n"] is None]
        lo = conocido + sum(_alcance_cuenta(c["rango"])[0] for c in ocultas)
        hi = conocido + sum(_alcance_cuenta(c["rango"])[1] for c in ocultas)
        return {"minimo": lo, "maximo": hi, "exacto": not ocultas}
    por_estrato = [{"estrato": e, **acotar([c for c in celdas if c["estrato"] == e])} for e in estratos]
    clases = sorted({(c["clase"], c["scian"]) for c in celdas}, key=lambda t: t[1])
    por_clase = [{"clase": cl, "scian": sc, **acotar([c for c in celdas if c["clase"] == cl])} for cl, sc in clases]
    cruce = [{"clase": c["clase"], "scian": c["scian"], "estrato": c["estrato"], "establecimientos": c["n"], "rango": c["rango"]}
             for c in sorted(celdas, key=lambda c: (c["scian"], ORDEN_ESTRATO.index(c["estrato"])))]
    # Incorporación al directorio (bronce de la MISMA fecha); el total solo se usa si no permite recuperar celdas suprimidas
    ruta, dia = _bronce_denue_vigente(raiz, fecha)
    filas = _json(ruta)
    claves = {x["CLEE"] for x in filas}
    if len(claves) != len(filas):
        raise ErrorContrato("establecimientos repetidos en la captura de bronce")
    total_real = len(filas)
    sonda = [{"cvegeo": str(i), "n_establecimientos": c["n"], "rango": c["rango"]} for i, c in enumerate(celdas)]
    if any(len(v) < 2 for v in valores_factibles(sonda, total_real).values()):
        raise ErrorContrato("el total de la captura permitiría recuperar una celda suprimida: no se publica la incorporación")
    anios = [int(x["Fecha_Alta"][:4]) for x in filas]
    top = max(Counter(anios).items(), key=lambda kv: (kv[1], -kv[0]))
    if top[1] < UMBRAL_CELDA:
        raise ErrorContrato("el año con más altas tiene menos de 3 registros")
    periodos = [{"periodo": g[0], "desde": g[1], "hasta": g[2], "establecimientos": g[3], "pct": _n(100 * g[3] / total_real, 1)} for g in _agrupar_altas(anios)]
    return _base(
        "oferta_perfil.json", tipo="observado", municipio="Manzanillo", fecha_referencia=fecha, fecha_bronce=dia, total_establecimientos=total_real,
        por_estrato=por_estrato, por_clase=por_clase, cruce_clase_estrato=cruce,
        incorporacion_al_directorio={"periodos": periodos, "anio_con_mas_altas": {"anio": top[0], "establecimientos": top[1], "pct": _n(100 * top[1] / total_real, 1)},
                                     "campo": "Fecha_Alta del DENUE",
                                     "significado": "Fecha de incorporación del establecimiento al DENUE (diccionario de datos del INEGI), no su fecha de apertura.",
                                     "limitaciones": ["Solo se ven los establecimientos que figuran hoy en el directorio: los que cerraron no aparecen (sesgo de supervivencia).",
                                                      "Una incorporación tardía no implica apertura tardía: el directorio también incorpora negocios que ya operaban.",
                                                      "Los periodos con 1 o 2 registros se fusionan con el vecino para proteger la privacidad (RNF-PRI-03)."]},
        limitaciones=["Mide oferta registrada en el DENUE para el municipio de Manzanillo, no cuartos ni ocupación; no equivale al centro de playa de DataTur.",
                      "Las celdas con 1 o 2 establecimientos se publican solo como rango (RNF-PRI-03); los totales por estrato o clase son intervalos cuando incluyen alguna.",
                      "El estrato es el tamaño de personal ocupado declarado en el directorio."],
        atribucion=ATRIBUCION["denue"])


def construir_playa_ciudades(anual: pd.DataFrame, cov: pd.DataFrame) -> dict:
    """Peso de los destinos de playa frente a las ciudades por año (solo destinos con los 12 meses del año, para no mezclar cambios de cobertura)."""
    a = anual[anual.completo].merge(cov[["centro", "tipo_centro"]], on="centro")
    tipos = ["Centros de Playa", "Ciudades"]
    out = {t: {"n_destinos": [], "cuartos_disponibles": [], "llegadas_turistas": [], "ocupacion_pct": []} for t in tipos}
    pesos = {"cuartos_disponibles": [], "llegadas_turistas": []}
    for y in ind.ANIOS:
        g = a[a.anio == y]
        suma = {t: g[g.tipo_centro == t] for t in tipos}
        for t in tipos:
            s = suma[t]
            out[t]["n_destinos"].append(int(len(s)))
            out[t]["cuartos_disponibles"].append(_n(s.cuartos_disponibles.sum(), 0))
            out[t]["llegadas_turistas"].append(_n(s.llegadas_turistas.sum(), 0))
            out[t]["ocupacion_pct"].append(_n(100 * s.cuartos_ocupados.sum() / s.cuartos_disponibles.sum(), 2) if len(s) else None)
        for k in pesos:
            tot = sum(float(suma[t][k].sum()) for t in tipos)
            pesos[k].append(_n(100 * float(suma["Centros de Playa"][k].sum()) / tot, 2) if tot > 0 else None)
    return _base("playa_ciudades.json", tipo="observado", anios=ind.ANIOS, grupos=out, peso_playa_pct=pesos,
                 notas=["Cada año suma solo los destinos con los 12 meses de ese año (n_destinos): una variación puede deberse a que cambia cuántos destinos reportan.",
                        "El peso de playa es la participación de los destinos de playa en la suma de playa y ciudades de los destinos monitoreados por DataTur; no es el total del país.",
                        "Llegadas de turistas son las reportadas por DataTur (residentes y no residentes); 2020 y 2021 están afectados por el COVID."])


def parecidos_a_manzanillo(centros: list, k: int = 5) -> list:
    """Centros de playa más cercanos a Manzanillo en el plano PC1-PC2 del multivariado (exploratorio; no es una prueba de similitud)."""
    man = next(c for c in centros if c["centro"] == CENTRO_OBJETIVO)
    d = sorted(({"centro": c["centro"], "grupo": c["grupo"], "distancia": math.hypot(c["PC1"] - man["PC1"], c["PC2"] - man["PC2"])}
                for c in centros if c["centro"] != CENTRO_OBJETIVO), key=lambda x: (x["distancia"], x["centro"]))
    return [{"centro": x["centro"], "grupo": x["grupo"], "distancia": _n(x["distancia"], 3)} for x in d[:k]]


def construir_escenario_estres(mensual: pd.DataFrame) -> dict:
    """ESCENARIO (no pronóstico): ¿qué pasaría con la ocupación de 2024 si se repitiera una caída con el perfil observado en 2020-2021?

    Analogía histórica: para cada mes de la ventana COVID (2020-03 a 2021-06) se toma la razón entre su ocupación y la del mismo mes de 2019
    (antes del choque) y se aplica a la ocupación del mismo mes calendario de 2024. Los cuartos-noche ocupados perdidos usan los cuartos
    disponibles de 2024 de ese mes. No estima la probabilidad del evento ni sus causas.
    """
    out = {}
    ventana = pd.period_range(ind.COVID_INICIO, ind.COVID_FIN, freq="M").astype(str).tolist()
    for centro in DESTINOS_LOCALES:
        g = mensual[mensual.centro == centro].set_index("periodo")
        filas = []
        for per in ventana:
            m = int(per[5:7])
            p19, p24 = f"2019-{m:02d}", f"2024-{m:02d}"
            if per not in g.index or p19 not in g.index or p24 not in g.index:
                raise ErrorContrato(f"{centro}: faltan meses para el escenario ({per})")
            razon = float(g.loc[per, "ocupacion_pct"]) / float(g.loc[p19, "ocupacion_pct"])
            base = float(g.loc[p24, "ocupacion_pct"])
            esc = base * razon
            perdidos = float(g.loc[p24, "cuartos_disponibles"]) * (base - esc) / 100
            filas.append({"mes_del_choque": len(filas) + 1, "mes_calendario": m, "analogo": per, "razon_frente_a_2019": _n(razon, 4),
                          "base_2024_pct": _n(base, 2), "escenario_pct": _n(esc, 2), "cuartos_noche_ocupados_perdidos": _n(perdidos, 0)})
        disp24 = float(g.loc[[f"2024-{m:02d}" for m in ind.MESES], "cuartos_disponibles"].sum())
        ocu24 = float(g.loc[[f"2024-{m:02d}" for m in ind.MESES], "cuartos_ocupados"].sum())
        perd = sum(f["cuartos_noche_ocupados_perdidos"] for f in filas)
        primeros12 = sum(f["cuartos_noche_ocupados_perdidos"] for f in filas[:12])
        out[slug(centro)] = {
            "nombre": centro, "trayectoria": filas, "minimo_pct": min(f["escenario_pct"] for f in filas),
            "meses_bajo_la_mitad_de_la_base": sum(1 for f in filas if f["escenario_pct"] < f["base_2024_pct"] / 2),
            "cuartos_noche_ocupados_perdidos_16_meses": _n(perd, 0), "pct_de_los_ocupados_de_2024_primeros_12_meses": _n(100 * primeros12 / ocu24, 1),
            "cuartos_disponibles_2024": _n(disp24, 0)}
    return _base("escenario_estres.json", tipo="ESCENARIO", ventana_analoga={"inicio": ind.COVID_INICIO, "fin": ind.COVID_FIN}, destinos=out,
                 metodo="Analogía histórica: razón de la ocupación de cada mes de 2020-03 a 2021-06 frente al mismo mes de 2019, aplicada al mismo mes de 2024.",
                 limitaciones=["Es un escenario de estrés, no una predicción: no dice si ni cuándo ocurrirá un evento así.",
                               "Supone que un choque futuro tendría el mismo perfil mensual que el de 2020-2021 y que la oferta de cuartos de 2024 no cambia.",
                               "No incluye respuestas del negocio (cierres temporales, descuentos) ni efectos en precios, que no se observan en los datos."])


def validar_escenario_estres(o: dict) -> None:
    _exigir(o["archivo"] == "escenario_estres.json" and o["tipo"] == "ESCENARIO", "escenario_estres.json: debe rotularse ESCENARIO")
    for i, d in o["destinos"].items():
        _exigir(len(d["trayectoria"]) == 16, f"{i}: la trayectoria debe tener 16 meses")
        for f in d["trayectoria"]:
            _exigir(0 <= f["escenario_pct"] <= 100 and f["razon_frente_a_2019"] >= 0, f"{i}: valor de escenario inválido")



def construir_meta(raiz: Path, plata_sha: str, salidas: dict[str, bytes]) -> dict:
    ent = {k: Path(raiz) / v for k, v in ENTRADAS.items()}
    ofe = _json(ent["oferta_ageb_meta"])
    proy = _json(ent["proyeccion_calidad"])
    hashes = {}
    for k, v in ENTRADAS.items():
        if ent[k].is_file():
            hashes[v.as_posix()] = sha256_bytes(ent[k].read_bytes())
        elif k not in OPCIONALES_HASH:
            raise ErrorContrato(f"falta la entrada {v.as_posix()}")
    ruta_br, _ = _bronce_denue_vigente(raiz, None)
    hashes[ruta_br.relative_to(Path(raiz)).as_posix()] = sha256_bytes(ruta_br.read_bytes())
    corte = max(ofe["fecha_referencia"], proy["corte"])
    tam = {n: len(b) for n, b in salidas.items()}
    return _base(
        "meta.json", generado_utc=f"{corte}T00:00:00Z",
        corte={"datatur_hasta": "2024-12", "denue_referencia": ofe["fecha_referencia"], "calidad_corte": proy["corte"]},
        fuentes=[{"id": "datatur", "nombre": "SECTUR, DataTur: Ocupación hotelera en los 70 destinos principales monitoreados (Base70)", "licencia": "CC BY 4.0",
                  "url": "https://www.datos.gob.mx/dataset/ocupacion_hotelera_70_destinos_principales_monitoreados_datatur", "atribucion": ATRIBUCION["datatur"]},
                 {"id": "denue", "nombre": "INEGI, DENUE (API de consulta)", "licencia": "Términos de libre uso del INEGI", "url": "https://www.inegi.org.mx/app/api/denue/",
                  "atribucion": ATRIBUCION["denue"]},
                 {"id": "mge", "nombre": "INEGI, Marco Geoestadístico (Censo 2020), AGEB de Manzanillo", "licencia": "Términos de libre uso del INEGI",
                  "url": "https://www.inegi.org.mx/temas/mg/", "atribucion": "Transformación propia; no es un producto del INEGI ni está avalada por él."}],
        limites=["Solo hay observaciones de 2016-01 a 2024-12 (histórico autorizado por el profesor); lo posterior es pronóstico histórico, no observación.",
                 "Residentes y no residentes solo aproximan demanda nacional y extranjera.",
                 "Cambio de marco de la fuente en 2017-06 y efecto COVID (2020-03 a 2021-06): comparar con cautela.",
                 "SECTUR puede revisar cifras publicadas; hay 1 valor faltante de turistas-noche (no se imputa) y un destino con 95 meses.",
                 "Se usan categorías de 2 a 5 estrellas; «1 estrella» (solo 2016-01 a 2017-09) y «sin categoría» se excluyen.",
                 "El DENUE mide oferta registrada de establecimientos, no ocupación ni cuartos; celdas con menos de 3 establecimientos solo como rango.",
                 "El Sello TDL no está obtenido."],
        definiciones={
            "ocupacion_pct": "100 x suma(cuartos ocupados residentes + no residentes) / suma(cuartos disponibles); cociente de sumas, nunca promedio de porcentajes.",
            "pct_no_residentes": "100 x cuartos ocupados por no residentes / cuartos ocupados.", "estadia_promedio": "turistas-noche / llegadas de turistas (noches).",
            "ranking": "Lugar entre destinos con los 12 meses del año; 1 = mayor ocupación.", "percentil": "% de destinos comparables con ocupación menor o igual.",
            "pronostico_historico": AVISO_PRONOSTICO,
            "ocupacion_por_categoria": "Cociente de sumas por categoria (2 a 5 estrellas), destino y anio; solo anios con los 12 meses de esa categoria.",
            "fuerza_estacional": "max(0, 1 - Var(residuo) / Var(estacional + residuo)) de la descomposicion STL; entre 0 y 1; no es un porcentaje de la varianza.",
            "mes_anomalo": "Mes con |z robusto| del residuo STL > 3.5 (mediana y MAD). Marca de revision, no un error ni un evento confirmado.",
            "incorporacion_al_directorio": "Fecha_Alta del DENUE: fecha de incorporacion del establecimiento al directorio, no de apertura."}, plata_sha256_bronce=plata_sha, entradas=hashes,
        salidas={n: {"sha256": sha256_bytes(b), "bytes": len(b)} for n, b in sorted(salidas.items())},
        tamanos={"bytes": dict(sorted(tam.items())), "excede_1mb": sorted(n for n, t in tam.items() if t > LIMITE_BYTES)})


# ------------------------------------------------------------------ validadores
def _exigir(cond: bool, msg: str) -> None:
    if not cond:
        raise ErrorContrato(msg)


def _sin_nan(o, ruta="$"):
    if isinstance(o, float):
        _exigir(math.isfinite(o), f"{ruta}: valor no finito")
    elif isinstance(o, dict):
        for k, v in o.items():
            _sin_nan(v, f"{ruta}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            _sin_nan(v, f"{ruta}[{i}]")


def validar_privacidad(b: bytes, nombre: str) -> None:
    bajo = b.decode("utf-8").lower()
    for p in PALABRAS_PROHIBIDAS:
        _exigir(p not in bajo, f"{nombre}: contiene «{p}» (RNF-PRI-03)")


def validar_destinos(o: dict) -> None:
    _exigir(o["archivo"] == "destinos.json" and len(o["destinos"]) == 64, "destinos.json debe traer 64 destinos")
    _exigir(len({d["id"] for d in o["destinos"]}) == 64, "ids repetidos")
    for d in o["destinos"]:
        _exigir(d["tipo"] in ("Ciudades", "Centros de Playa") and 90 <= d["meses_cobertura"] <= 108, f"destino inválido: {d['nombre']}")
    _exigir(sum(d["es_manzanillo"] for d in o["destinos"]) == 1, "debe haber un solo Manzanillo")


def validar_series(o: dict, ids: set) -> None:
    p = o["periodos"]
    _exigir(len(p) == 108 and p[0] == "2016-01" and p[-1] == "2024-12", "periodos 2016-01..2024-12")
    _exigir(set(o["series"]) == ids, "series no coincide con destinos")
    for i, s in o["series"].items():
        for k, v in s.items():
            _exigir(len(v) == 108, f"{i}.{k}: longitud distinta de 108")
        for j in range(108):
            if s["bandera"][j] == ind.BANDERA_SIN_REGISTRO:
                _exigir(all(s[k][j] is None for k in s if k != "bandera"), f"{i}: mes sin registro con valores")
            else:
                _exigir(s["cuartos_disponibles"][j] > 0, f"{i}: denominador no positivo en {p[j]}")
                _exigir(0 <= s["ocupacion_pct"][j] <= 100, f"{i}: ocupación fuera de 0-100 en {p[j]}")
                if s["bandera"][j] == ind.BANDERA_NOCHES_FALTANTE:
                    _exigir(s["estadia_promedio"][j] is None, f"{i}: estadía con turistas-noche faltante")


def validar_comparador(o: dict, ids: set) -> None:
    _exigir(set(o["destinos"]) == ids and o["anios"] == ind.ANIOS, "comparador: destinos o años distintos")
    for i, d in o["destinos"].items():
        for k in ("ocupacion_pct", "meses_con_dato", "ranking", "n_ranking", "percentil", "ranking_playa", "n_ranking_playa"):
            _exigir(len(d[k]) == 9, f"{i}.{k}: longitud distinta de 9")
        for j, y in enumerate(ind.ANIOS):
            if d["meses_con_dato"][j] != 12:
                _exigir(d["ocupacion_pct"][j] is None and d["ranking"][j] is None, f"{i}: año {y} incompleto con ranking u ocupación")
            if d["ranking"][j] is not None:
                _exigir(1 <= d["ranking"][j] <= d["n_ranking"][j] <= 64, f"{i}: ranking fuera de rango")


def validar_pronostico(o: dict) -> None:
    _exigir("histórico" in o["aviso"] and "2024-12" in o["aviso"], "falta el aviso de pronóstico histórico")
    _exigir(o["retrospectiva_2024"]["tipo"] == "pronostico_historico" and o["proyeccion_2025_2027"]["tipo"] == "pronostico_historico", "tipo de pronóstico")
    pr = o["proyeccion_2025_2027"]
    _exigir(pr["periodos"][0] == "2025-01" and len(pr["periodos"]) == 36, "proyección 2025-2027 de 36 meses")
    for k in ("media", "li_gauss", "ls_gauss", "media_bootstrap", "li_bootstrap", "ls_bootstrap"):
        _exigir(len(pr[k]) == 36, f"proyección: {k}")
    _exigir(all(a <= m <= b for a, m, b in zip(pr["li_gauss"], pr["media"], pr["ls_gauss"])), "intervalo gaussiano incoherente")
    _exigir(o["observado"]["periodos"][-1] == "2024-12", "observado debe terminar en 2024-12")
    _exigir(sum(e["elegido"] for e in o["errores_modelos_2024"]) == 1, "debe haber un modelo elegido")


def validar_estacionalidad(o: dict) -> None:
    _exigir(len(o["perfil_mensual"]) == 12 and len(o["matriz_anio_mes"]["valores"]) == 9, "estacionalidad: 12 meses x 9 años")
    _exigir(abs(np.mean([p["indice"] for p in o["perfil_mensual"]]) - 1) < 1e-3, "el índice estacional debe promediar 1")


def validar_oferta(geo: dict, res: dict) -> None:
    celdas = []
    for f in geo["features"]:
        p = f["properties"]
        _exigir(set(p) == {"cvegeo", "tipo_ageb", "area_km2", "rango", "n_establecimientos", "establecimientos_por_km2", "suprimida"}, "propiedades inesperadas en el GeoJSON")
        if p["suprimida"]:
            _exigir(p["n_establecimientos"] is None and p["establecimientos_por_km2"] is None, f"celda suprimida {p['cvegeo']} revela conteo o densidad")
            _exigir(p["rango"] in ("1-2",) or p["rango"] in ("3-5", "6-10"), f"rango inesperado {p['rango']}")
        else:
            _exigir(p["n_establecimientos"] is not None and p["n_establecimientos"] != 1 and p["n_establecimientos"] != 2, "celda visible con 1 o 2 establecimientos")
        _exigir(f["geometry"]["type"] in ("Polygon", "MultiPolygon"), "geometría de AGEB")
        celdas.append(p)
    _exigir(len(celdas) == res["agebs"], "oferta_resumen.agebs distinto del GeoJSON")
    fact = valores_factibles(celdas, res["total_establecimientos"])
    for c, v in fact.items():
        _exigir(len(v) >= 2, f"la celda suprimida {c} es recuperable con lo publicado")
    _exigir(res["concentracion"]["n_agebs_base"] >= 1, "sin base para la concentración")


def validar_multivariado(o: dict) -> None:
    _exigir(len(o["puntajes_centros"]) == 19 and len(o["puntajes_centro_anio"]) == 171, "multivariado: 19 centros y 171 observaciones")
    _exigir(len(o["cargas"]) == 7 and o["varianza"][0]["componente"] == "PC1", "multivariado: 7 variables")


def validar_experimento(o: dict) -> None:
    _exigir({"experimento_2x3", "experimento_3x2", "confirmacion", "optimizacion"} <= set(o), "experimento: faltan secciones")


def validar_calidad(o: dict) -> None:
    _exigir(o["sello_tdl"]["obtenido"] is False, "calidad.json no puede declarar el Sello")
    _exigir(o["proyeccion"]["etiqueta"] == "ESCENARIO" and all(f["tipo"] in ("REAL", "ESCENARIO") for f in o["proyeccion"]["filas"]), "proyección sin REAL/ESCENARIO")


def validar_ecosistema(o: dict) -> None:
    if o["disponible"] is False:
        _exigir(bool(o.get("motivo")), "ecosistema.json: sin datos reales debe declarar disponible=false y su motivo")
        return
    _exigir(o.get("procedencia", {}).get("controles", {}).get("puerta_cuantificar_ok") is True, "ecosistema.json: piloto sin controles en verde")
    for c in o["clases"] + o["grupos"]:
        _exigir(c["minimo"] <= c["maximo"], "ecosistema.json: intervalo invalido")
        _exigir(c["establecimientos"] is None or c["establecimientos"] == 0 or c["establecimientos"] >= UMBRAL_CELDA, "ecosistema.json: total con 1 o 2 establecimientos")
    x = o["cruce_hospedaje"]
    _exigir(x["con_hospedaje_y_servicios"] + x["con_hospedaje_sin_servicios"] == x["agebs_con_hospedaje"], "ecosistema.json: cruce incoherente")


def armonizar_municipios(mun: dict, eco: dict) -> dict:
    """Privacidad ENTRE archivos: si un grupo del ecosistema de Manzanillo tiene alguna clase solo como rango, el total exacto del mismo grupo
    en la comparación municipal permitiría recuperarla restando las clases exactas. En ese caso el valor de Manzanillo se publica como el
    mismo intervalo del ecosistema (las actividades municipales cubren exactamente las mismas clases que los grupos del ecosistema)."""
    if not (mun.get("disponible") and eco.get("disponible")):
        return mun
    grupos_eco = {g["grupo"]: g for g in eco["grupos"]}
    for m in mun["municipios"]:
        if not m["es_manzanillo"]:
            continue
        for gname, v in m["grupos"].items():
            g = grupos_eco.get(gname)
            if g is None or g["establecimientos"] is not None:
                continue
            if v["establecimientos"] is not None and not g["minimo"] <= v["establecimientos"] <= g["maximo"]:
                raise ErrorContrato(f"{gname}: la comparación municipal no coincide con el ecosistema de Manzanillo")
            v["establecimientos"], v["rango"] = None, f"{g['minimo']} a {g['maximo']}"
    mun["nota_privacidad"] = ("Los valores de Manzanillo de los grupos con alguna clase protegida en el ecosistema se publican como intervalo, "
                              "para que no se puedan recuperar esas clases por diferencia.")
    return mun


def validar_cruce_privacidad(mun: dict, eco: dict) -> None:
    if not (mun.get("disponible") and eco.get("disponible")):
        return
    protegidos = {g["grupo"] for g in eco["grupos"] if g["establecimientos"] is None}
    man = next(m for m in mun["municipios"] if m["es_manzanillo"])
    for gname in protegidos & set(man["grupos"]):
        _exigir(man["grupos"][gname]["establecimientos"] is None, f"{gname}: el total municipal exacto revelaría una clase protegida del ecosistema")


def validar_municipios(o: dict) -> None:
    if o["disponible"] is False:
        _exigir(bool(o.get("motivo")), "municipios_colima.json: sin datos debe declarar su motivo")
        return
    _exigir(len(o["municipios"]) == 10 and sum(m["es_manzanillo"] for m in o["municipios"]) == 1, "municipios_colima.json: deben ser los 10 municipios")
    for m in o["municipios"]:
        for v in m["grupos"].values():
            n = v["establecimientos"]
            _exigir((n is None) == (v["rango"] is not None) and (n is None or n == 0 or n >= UMBRAL_CELDA), f"{m['nombre']}: celda expuesta")
        _exigir("total" not in m, "municipios_colima.json: no se publican totales por municipio")


def validar_categorias(o: dict) -> None:
    _exigir(o["archivo"] == "categorias_hotel.json" and o["anios"] == ind.ANIOS, "categorias_hotel.json: anios 2016-2024")
    _exigir(set(o["destinos"]) == {slug(c) for c in DESTINOS_LOCALES}, "categorias_hotel.json: destinos")
    for i, d in o["destinos"].items():
        _exigir(set(d["categorias"]) == set(ind.CATEGORIAS), f"{i}: categorias")
        for cat, v in d["categorias"].items():
            for k in ("ocupacion_pct", "participacion_cuartos_pct", "cuartos_disponibles_anual", "meses_con_dato"):
                _exigir(len(v[k]) == 9, f"{i}.{cat}.{k}: longitud distinta de 9")
            for y in range(9):
                if v["ocupacion_pct"][y] is not None:
                    _exigir(v["meses_con_dato"][y] == 12 and 0 <= v["ocupacion_pct"][y] <= 100, f"{i}.{cat}: ocupacion invalida en {ind.ANIOS[y]}")
                    _exigir(0 < v["participacion_cuartos_pct"][y] <= 100 and v["cuartos_disponibles_anual"][y] > 0, f"{i}.{cat}: participacion invalida")
        for y in range(9):
            vs = [d["categorias"][c] for c in ind.CATEGORIAS]
            if all(v["ocupacion_pct"][y] is not None for v in vs):
                _exigir(abs(sum(v["participacion_cuartos_pct"][y] for v in vs) - 100) < 0.05, f"{i}: participaciones no suman 100 en {ind.ANIOS[y]}")
                pond = sum(v["ocupacion_pct"][y] * v["cuartos_disponibles_anual"][y] for v in vs) / sum(v["cuartos_disponibles_anual"][y] for v in vs)
                _exigir(abs(pond - d["ocupacion_total_pct"][y]) < 0.05, f"{i}: la ocupacion por categoria no recompone la total en {ind.ANIOS[y]}")


def validar_descomposicion(o: dict) -> None:
    _exigir(o["archivo"] == "descomposicion.json" and len(o["periodos"]) == 108, "descomposicion.json: 108 periodos")
    _exigir(set(o["destinos"]) == {slug(c) for c in DESTINOS_LOCALES}, "descomposicion.json: destinos")
    for i, d in o["destinos"].items():
        for k in ("observado", "tendencia", "estacional", "residuo", "n_categorias"):
            _exigir(len(d[k]) == 108, f"{i}.{k}: longitud distinta de 108")
        for j in range(108):
            _exigir(abs(d["observado"][j] - (d["tendencia"][j] + d["estacional"][j] + d["residuo"][j])) < 0.003, f"{i}: la serie no es la suma de sus componentes en {o['periodos'][j]}")
        _exigir(all(0 <= d[k] <= 1 for k in ("fuerza_tendencia", "fuerza_estacional", "fuerza_estacional_sin_covid")), f"{i}: fuerza fuera de 0-1")
        for a in d["anomalias"]:
            _exigir(abs(a["z_robusto"]) > o["umbral_z_robusto"] and a["periodo"] in o["periodos"], f"{i}: anomalia invalida")


def validar_oferta_perfil(o: dict) -> None:
    _exigir(o["archivo"] == "oferta_perfil.json" and o["total_establecimientos"] > 0, "oferta_perfil.json invalido")
    total = o["total_establecimientos"]
    for clave in ("por_estrato", "por_clase"):
        for f in o[clave]:
            _exigir(0 <= f["minimo"] <= f["maximo"] and (f["exacto"] == (f["minimo"] == f["maximo"])), f"{clave}: intervalo invalido")
        _exigir(sum(f["minimo"] for f in o[clave]) <= total <= sum(f["maximo"] for f in o[clave]), f"{clave}: el total queda fuera de los intervalos")
    for c in o["cruce_clase_estrato"]:
        n = c["establecimientos"]
        _exigir((n is not None and n >= UMBRAL_CELDA and c["rango"] is None) or (n is None and c["rango"] is not None), "cruce: celda con 1 o 2 establecimientos expuesta")
    inc = o["incorporacion_al_directorio"]
    _exigir(sum(p["establecimientos"] for p in inc["periodos"]) == total, "incorporacion: la suma no coincide con el total")
    _exigir(all(p["establecimientos"] >= UMBRAL_CELDA for p in inc["periodos"]) and inc["anio_con_mas_altas"]["establecimientos"] >= UMBRAL_CELDA,
            "incorporacion: periodo con menos de 3 registros")


def validar_playa_ciudades(o: dict) -> None:
    _exigir(o["archivo"] == "playa_ciudades.json" and o["anios"] == ind.ANIOS, "playa_ciudades.json: anios")
    for k, v in o["peso_playa_pct"].items():
        _exigir(len(v) == 9 and all(x is None or 0 <= x <= 100 for x in v), f"playa_ciudades.{k} invalido")
    for t, g in o["grupos"].items():
        for k, v in g.items():
            _exigir(len(v) == 9, f"playa_ciudades.{t}.{k}: longitud distinta de 9")


def validar_meta(o: dict) -> None:
    _exigir(re.fullmatch(r"\d{4}-\d{2}-\d{2}T00:00:00Z", o["generado_utc"]) is not None, "generado_utc debe ser la fecha de corte (T00:00:00Z)")
    _exigir(o["esquema_version"] == ESQUEMA_VERSION and o["fuentes"] and o["limites"] and o["entradas"], "meta incompleto")


# ------------------------------------------------------------------ orquestación
def exportar(raiz: Path = RAIZ, salida: "Path | None" = None, escribir: bool = True, bitacora: "Path | None" = None) -> dict[str, bytes]:
    """Construye, valida y (si ``escribir``) escribe los 12 archivos. Devuelve ``{nombre: bytes}``."""
    raiz = Path(raiz)
    salida = Path(salida) if salida else raiz / SALIDA_REL
    ent = {k: raiz / v for k, v in ENTRADAS.items()}
    plata, sha = cargar_plata(ent["base70"])
    mensual = ind.agregar_mensual(plata)
    cov = ind.cobertura(mensual)
    anual = ind.agregar_anual(mensual)
    periodos = pd.period_range("2016-01", "2024-12", freq="M").astype(str).tolist()
    oro = _csv(ent["oro_mensual"])

    destinos = construir_destinos(cov)
    series = construir_series(mensual, periodos)
    comparador = construir_comparador(mensual, anual, cov)
    pronostico = construir_pronostico(raiz, oro)
    estac = construir_estacionalidad(raiz, oro)
    geo, resumen = construir_oferta(raiz)
    multi = construir_multivariado(raiz)
    expe = construir_experimento(raiz)
    eco = construir_ecosistema(raiz)
    categorias = construir_categorias(plata)
    descomposicion = construir_descomposicion(raiz)
    perfil = construir_oferta_perfil(raiz)
    playa = construir_playa_ciudades(anual, cov)
    estres = construir_escenario_estres(mensual)
    municipios = armonizar_municipios(construir_municipios(raiz), eco)
    capacidad = construir_capacidad(raiz)
    multi["parecidos_a_manzanillo"] = parecidos_a_manzanillo(multi["puntajes_centros"])

    ids = {d["id"] for d in destinos["destinos"]}
    validar_destinos(destinos)
    validar_series(series, ids)
    validar_comparador(comparador, ids)
    validar_pronostico(pronostico)
    validar_estacionalidad(estac)
    validar_oferta(geo, resumen)
    validar_multivariado(multi)
    validar_experimento(expe)
    validar_ecosistema(eco)
    validar_categorias(categorias)
    validar_descomposicion(descomposicion)
    validar_oferta_perfil(perfil)
    validar_playa_ciudades(playa)
    validar_escenario_estres(estres)
    validar_municipios(municipios)
    validar_cruce_privacidad(municipios, eco)
    validar_capacidad(capacidad)

    objs = {"destinos.json": destinos, "series_destinos.json": series, "comparador.json": comparador, "pronostico_manzanillo.json": pronostico,
            "estacionalidad_manzanillo.json": estac, "oferta_resumen.json": resumen, "multivariado.json": multi, "experimento.json": expe,
            "ecosistema.json": eco, "categorias_hotel.json": categorias, "descomposicion.json": descomposicion, "oferta_perfil.json": perfil,
            "playa_ciudades.json": playa, "escenario_estres.json": estres, "municipios_colima.json": municipios, "capacidad_alojamiento.json": capacidad}
    salidas = {n: serializar(_limpiar(o, 4)) for n, o in objs.items()}
    salidas["oferta_ageb.geojson"] = serializar(geo)
    meta_ent = {v.as_posix(): sha256_bytes(ent[k].read_bytes()) for k, v in ENTRADAS.items() if ent[k].is_file() and k in ("base70", "oro_mensual", "oferta_ageb", "poligonos", "proyeccion_calidad")}
    cal = construir_calidad(raiz, meta_ent, bitacora)
    validar_calidad(cal)
    salidas["calidad.json"] = serializar(_limpiar(cal, 4))
    meta = construir_meta(raiz, sha, salidas)
    validar_meta(meta)
    salidas["meta.json"] = serializar(_limpiar(meta, 4))
    for n, b in salidas.items():
        validar_privacidad(b, n)
        if n.endswith(".json"):
            _sin_nan(json.loads(b))
    if set(salidas) != set(ARCHIVOS):
        raise ErrorContrato(f"archivos exportados distintos del contrato: {sorted(set(salidas) ^ set(ARCHIVOS))}")
    if escribir:
        salida.mkdir(parents=True, exist_ok=True)
        for n in ARCHIVOS:
            tmp = salida / (n + ".tmp")
            tmp.write_bytes(salidas[n])
            tmp.replace(salida / n)
    return salidas


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raiz", type=Path, default=RAIZ)
    ap.add_argument("--salida", type=Path, default=None)
    a = ap.parse_args(argv)
    try:
        s = exportar(a.raiz, a.salida)
    except ErrorContrato as e:
        print(f"ERROR de contrato: {e}", file=sys.stderr)
        return 2
    for n in ARCHIVOS:
        print(f"{n}\t{len(s[n])} bytes")
    exc = [n for n in ARCHIVOS if len(s[n]) > LIMITE_BYTES]
    if exc:
        print("AVISO: exceden 1 MB: " + ", ".join(exc), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
