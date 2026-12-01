"""Capa oro (contrato §4): serie mensual de ocupación de Manzanillo y agregado municipal de DENUE.

Variable objetivo: ocupacion_pct = 100 x suma(ocupados residentes + no residentes) / suma(disponibles)
de las categorías 2 a 5 estrellas (cociente de sumas, NO promedio de porcentajes; contrato §1.1b).
"""
from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd
import pandera.pandas as pa

from .calidad.cuarentena import ErrorPuertaCalidad
from .jerarquias import DICCIONARIO_JERARQUIAS
from .config import (CATEGORIAS_OBJETIVO, CENTRO_OBJETIVO, COVID_FIN, COVID_INICIO, N_PERIODOS, OFERTA_2017,
                     PERIODO_FIN, PERIODO_INICIO, RANGOS_CELDA, UMBRAL_CELDA, VERSION_CONTRATO)

COLUMNAS_ORO = [
    "periodo", "fecha_inicio", "ocupacion_pct", "cuartos_disponibles", "cuartos_ocupados",
    "cuartos_ocupados_residentes", "cuartos_ocupados_no_residentes", "pct_cuartos_no_residentes",
    "llegadas_turistas", "turistas_noche", "estadia_promedio", "densidad_ocupacion", "d_covid",
    "d_oferta_2017", "diag_atipico_iqr", "categorias_incluidas", "n_categorias_fuente",
    "sha256_bronce", "ejecucion", "version_contrato",
]
COLUMNAS_OFERTA = ["fecha_captura_local", "municipio_clave", "clase_actividad", "scian_clase", "estrato",
                   "establecimientos", "rango_establecimientos", "personal_min_total"]
COLUMNAS_AGEB = ["fecha_referencia", "cvegeo", "cve_loc", "cve_ageb", "tipo_ageb", "area_km2", "n_establecimientos", "rango",
                 "establecimientos_por_km2", "sha256_bronce", "sha256_poligonos", "ejecucion"]
DECIMALES = 6

# Esquema del oro mensual (pandera): columnas exactas y en orden, tipos y rangos
ESQUEMA_ORO = pa.DataFrameSchema({
    "periodo": pa.Column(str, pa.Check.str_matches(r"^\d{4}-(0[1-9]|1[0-2])$"), unique=True),
    "fecha_inicio": pa.Column(str, pa.Check.str_matches(r"^\d{4}-\d{2}-01$")),
    "ocupacion_pct": pa.Column(float, pa.Check.in_range(0, 100)),
    "cuartos_disponibles": pa.Column(int, pa.Check.gt(0)),
    "cuartos_ocupados": pa.Column(int, pa.Check.ge(0)),
    "cuartos_ocupados_residentes": pa.Column(int, pa.Check.ge(0)),
    "cuartos_ocupados_no_residentes": pa.Column(int, pa.Check.ge(0)),
    "pct_cuartos_no_residentes": pa.Column(float, pa.Check.in_range(0, 100)),
    "llegadas_turistas": pa.Column(int, pa.Check.gt(0)),
    "turistas_noche": pa.Column(int, pa.Check.gt(0)),
    "estadia_promedio": pa.Column(float, pa.Check.gt(0)),
    "densidad_ocupacion": pa.Column(float, pa.Check.gt(0)),
    "d_covid": pa.Column(int, pa.Check.isin([0, 1])),
    "d_oferta_2017": pa.Column(int, pa.Check.isin([0, 1])),
    "diag_atipico_iqr": pa.Column(int, pa.Check.isin([0, 1])),
    "categorias_incluidas": pa.Column(str, pa.Check.isin(["2-5 estrellas"])),
    "n_categorias_fuente": pa.Column(int, pa.Check.isin([len(CATEGORIAS_OBJETIVO)])),
    "sha256_bronce": pa.Column(str, pa.Check.str_matches(r"^[0-9a-f]{64}$")),
    "ejecucion": pa.Column(str),
    "version_contrato": pa.Column(str, pa.Check.isin([VERSION_CONTRATO])),
}, strict=True, ordered=True)


def id_ejecucion(sha256_bronce: str) -> str:
    """Identifica la combinación entrada + contrato (no un instante): hace el oro reproducible byte a byte."""
    return f"oro-{sha256_bronce[:12]}-v{VERSION_CONTRATO}"


def _iqr_atipico(y: pd.Series) -> pd.Series:
    q1, q3 = y.quantile([0.25, 0.75])
    i = q3 - q1
    return ((y < q1 - 1.5 * i) | (y > q3 + 1.5 * i)).astype(int)


def construir_oro_mensual(plata: pd.DataFrame, sha256_bronce: str) -> pd.DataFrame:
    """Plata de Base70 -> serie mensual de Manzanillo (2 a 5 estrellas). Lanza ErrorPuertaCalidad si no es confiable."""
    m = plata[(plata.centro == CENTRO_OBJETIVO) & plata.categoria.isin(CATEGORIAS_OBJETIVO)].copy()
    if m.empty:
        raise ErrorPuertaCalidad("ORO", f"no hay filas de {CENTRO_OBJETIVO} de 2 a 5 estrellas en la plata")
    if m.duplicated(["periodo", "categoria"]).any():
        raise ErrorPuertaCalidad("ORO", "categorías duplicadas por periodo: el total se contaría dos veces")
    por_mes = m.groupby("periodo").categoria.nunique()
    if not (por_mes == len(CATEGORIAS_OBJETIVO)).all():
        malos = por_mes[por_mes != len(CATEGORIAS_OBJETIVO)].index.tolist()[:5]
        raise ErrorPuertaCalidad("ORO", f"meses sin las 4 categorías de 2 a 5 estrellas (p. ej. {malos}): "
                                        "faltan filas por cuarentena o por la fuente")
    if m.faltante_turistas_noche.any():
        raise ErrorPuertaCalidad("ORO", "hay faltantes de turistas-noche en Manzanillo: no se imputan en E1")
    cols = ["cuartos_disponibles", "cuartos_ocupados_residentes", "cuartos_ocupados_no_residentes",
            "llegada_turistas_residentes", "llegada_turistas_no_residentes",
            "turistas_noche_residentes", "turistas_noche_no_residentes"]
    g = m.groupby("periodo")[cols].sum().astype("int64").sort_index()
    ocupados = g.cuartos_ocupados_residentes + g.cuartos_ocupados_no_residentes
    llegadas = g.llegada_turistas_residentes + g.llegada_turistas_no_residentes
    noches = g.turistas_noche_residentes + g.turistas_noche_no_residentes
    idx = pd.PeriodIndex(g.index, freq="M")
    out = pd.DataFrame({
        "periodo": g.index.astype(str),
        "fecha_inicio": [p.start_time.strftime("%Y-%m-%d") for p in idx],
        "ocupacion_pct": (100 * ocupados / g.cuartos_disponibles).astype(float),
        "cuartos_disponibles": g.cuartos_disponibles.values,
        "cuartos_ocupados": ocupados.values,
        "cuartos_ocupados_residentes": g.cuartos_ocupados_residentes.values,
        "cuartos_ocupados_no_residentes": g.cuartos_ocupados_no_residentes.values,
        "pct_cuartos_no_residentes": (100 * g.cuartos_ocupados_no_residentes / ocupados).astype(float),
        "llegadas_turistas": llegadas.values,
        "turistas_noche": noches.values,
        "estadia_promedio": (noches / llegadas).astype(float),
        "densidad_ocupacion": (noches / ocupados).astype(float),
        "d_covid": ((idx >= pd.Period(COVID_INICIO, "M")) & (idx <= pd.Period(COVID_FIN, "M"))).astype(int),
        "d_oferta_2017": (idx >= pd.Period(OFERTA_2017, "M")).astype(int),
    }).reset_index(drop=True)
    out["diag_atipico_iqr"] = _iqr_atipico(out.ocupacion_pct).values
    out["categorias_incluidas"] = "2-5 estrellas"
    out["n_categorias_fuente"] = len(CATEGORIAS_OBJETIVO)
    out["sha256_bronce"] = sha256_bronce
    out["ejecucion"] = id_ejecucion(sha256_bronce)
    out["version_contrato"] = VERSION_CONTRATO
    out = out[COLUMNAS_ORO]
    for c in ("ocupacion_pct", "pct_cuartos_no_residentes", "estadia_promedio", "densidad_ocupacion"):
        out[c] = out[c].round(DECIMALES)
    validar_oro_mensual(out)
    return out


def validar_oro_mensual(df: pd.DataFrame) -> None:
    """Puerta de calidad del oro: 108 meses 2016-01..2024-12, sin huecos, orden, rangos y coherencia de la fórmula."""
    try:
        ESQUEMA_ORO.validate(df, lazy=True)
    except pa.errors.SchemaErrors as e:
        casos = e.failure_cases[["column", "check", "failure_case"]].head(5).to_dict("records")
        raise ErrorPuertaCalidad("ORO", f"esquema del oro incumplido: {casos}") from None
    esperado = pd.period_range(PERIODO_INICIO, PERIODO_FIN, freq="M").astype(str).tolist()
    if len(df) != N_PERIODOS or df.periodo.tolist() != esperado:
        raise ErrorPuertaCalidad("ORO", f"el oro debe tener exactamente {N_PERIODOS} meses, {PERIODO_INICIO} a {PERIODO_FIN}, "
                                        f"ascendentes y sin huecos; hay {len(df)}")
    recomputo = 100 * (df.cuartos_ocupados_residentes + df.cuartos_ocupados_no_residentes) / df.cuartos_disponibles
    if not np.allclose(recomputo, df.ocupacion_pct, atol=10 ** -(DECIMALES - 1)):
        raise ErrorPuertaCalidad("ORO", "ocupacion_pct no coincide con el cociente de sumas")
    if (df.cuartos_ocupados != df.cuartos_ocupados_residentes + df.cuartos_ocupados_no_residentes).any():
        raise ErrorPuertaCalidad("ORO", "cuartos_ocupados no es la suma de residentes y no residentes")
    if (df.cuartos_ocupados > df.cuartos_disponibles).any():
        raise ErrorPuertaCalidad("ORO", "hay meses con más cuartos ocupados que disponibles")


def etiqueta_rango(n: int) -> str:
    """Rango publicable de un conteo (mismas bandas que el agregado por AGEB)."""
    for lo, hi, etiqueta in RANGOS_CELDA:
        if lo <= n <= hi:
            return etiqueta
    return "11 o más"


def _limites(etiqueta: str) -> tuple[int, int]:
    for lo, hi, e in RANGOS_CELDA:
        if e == etiqueta:
            return lo, hi
    return 11, 10 ** 9


def suprimir_celdas(n: pd.Series) -> pd.Series:
    """RNF-PRI-03 para UNA captura: devuelve, por celda, la etiqueta de rango que se publica en lugar del conteo exacto
    (cadena vacía = se publica exacto). Supresión primaria (n < 3) y complementaria: el total de la captura puede ser
    público (p. ej. por el agregado AGEB), así que se ocultan celdas adicionales, de menor a mayor conteo, hasta que
    ninguna celda primaria quede determinada por total - suma(celdas exactas) y los rangos de las ocultas."""
    n = n.astype(int)
    ocultas = n < UMBRAL_CELDA
    if not ocultas.any():
        return pd.Series("", index=n.index)
    total = int(n.sum())
    while True:
        cotas = {i: _limites(etiqueta_rango(v)) for i, v in n.items() if ocultas[i]}
        lo = pd.Series({i: c[0] for i, c in cotas.items()})
        hi = pd.Series({i: c[1] for i, c in cotas.items()})
        suma_oculta = total - int(n[~ocultas].sum())
        determinada = False
        for i in n.index[ocultas & (n < UMBRAL_CELDA)]:
            resto_lo, resto_hi = int(lo.sum() - lo[i]), int(hi.sum() - hi[i])
            posibles = [v for v in (1, 2) if resto_lo <= suma_oculta - v <= resto_hi]
            if len(posibles) < 2:
                determinada = True
                break
        if not determinada:
            break
        candidatas = n[~ocultas]
        if candidatas.empty:
            raise ErrorPuertaCalidad("ORO", "RNF-PRI-03: no es posible suprimir sin que se recupere el valor exacto de una celda")
        ocultas[candidatas.sort_values(kind="stable").index[0]] = True
    return pd.Series([etiqueta_rango(v) if o else "" for v, o in zip(n, ocultas)], index=n.index)


def construir_oferta_hospedaje(plata_denue: pd.DataFrame) -> pd.DataFrame:
    """Contexto agregado por clase y tamaño, SIN coordenadas ni CLEE y sin relación alguna con la ocupación.

    Contrato de la oferta 1.1.0 (RNF-PRI-03): las celdas con menos de 3 establecimientos no publican el conteo exacto ni el
    personal (``establecimientos`` y ``personal_min_total`` nulos) sino su rango en ``rango_establecimientos``; además se
    suprimen celdas complementarias para que el conteo no se recupere por diferencia con el total de la captura. En las
    celdas publicadas con conteo, ``rango_establecimientos`` queda vacío."""
    g = (plata_denue.groupby(["fecha_captura_local", "municipio_clave", "clase_actividad", "scian_clase", "estrato"], dropna=False)
         .agg(establecimientos=("clee", "nunique"), personal_min_total=("personal_min", "sum")).reset_index())
    g = g.sort_values(["fecha_captura_local", "scian_clase", "estrato"]).reset_index(drop=True)
    g["rango_establecimientos"] = ""
    for _, idx in g.groupby("fecha_captura_local").groups.items():
        g.loc[idx, "rango_establecimientos"] = suprimir_celdas(g.loc[idx, "establecimientos"])
    oculta = g["rango_establecimientos"] != ""
    g["personal_min_total"] = g.personal_min_total.astype("Int64").where(~oculta, pd.NA)
    g["establecimientos"] = pd.array(g.establecimientos.astype(int).where(~oculta, None), dtype="Int64")
    out = g[COLUMNAS_OFERTA].reset_index(drop=True)
    if "clee" in out.columns or {"latitud", "longitud"} & set(out.columns):
        raise ErrorPuertaCalidad("ORO", "el agregado público no puede traer CLEE ni coordenadas")
    validar_oferta(out)
    return out


def validar_oferta(df: pd.DataFrame) -> None:
    """Puerta de privacidad de la oferta municipal (RNF-PRI-03): ningún conteo exacto menor a 3 y nulos solo donde hay rango."""
    exacto = df["establecimientos"]
    if (exacto.dropna() < UMBRAL_CELDA).any():
        raise ErrorPuertaCalidad("ORO", f"RNF-PRI-03: hay celdas con menos de {UMBRAL_CELDA} establecimientos publicadas con conteo exacto")
    oculta = df["rango_establecimientos"] != ""
    if (exacto.isna() != oculta).any() or (df["personal_min_total"].isna() & ~oculta).any() or (df["personal_min_total"].notna() & oculta).any():
        raise ErrorPuertaCalidad("ORO", "RNF-PRI-03: el conteo y el personal solo pueden ser nulos en celdas con rango, y viceversa")
    if not set(df.loc[oculta, "rango_establecimientos"]) <= {e for _, _, e in RANGOS_CELDA} | {"11 o más"}:
        raise ErrorPuertaCalidad("ORO", "RNF-PRI-03: rango de supresión desconocido")


# ---------------------------------------------------------------- diccionario de datos (rúbrica E1)
def _d(dataset, col, tipo, unidad, definicion, fuente, regla):
    return {"dataset": dataset, "columna": col, "tipo": tipo, "unidad": unidad, "definicion": definicion,
            "fuente": fuente, "regla_de_calculo": regla}


_M = "manzanillo_ocupacion_mensual"
_O = "manzanillo_oferta_hospedaje"
_A = "manzanillo_oferta_ageb"
_G = "manzanillo_ageb_poligonos"
DICCIONARIO = [
    _d(_M, "periodo", "texto AAAA-MM", "mes", "Mes de referencia (clave única, ascendente)", "DATATUR Base70", "anio y mes del bronce"),
    _d(_M, "fecha_inicio", "fecha ISO", "día", "Primer día del mes", "derivada", "periodo + '-01'"),
    _d(_M, "ocupacion_pct", "decimal 0-100 (6 decimales)", "%", "Variable objetivo: ocupación hotelera de Manzanillo, categorías 2 a 5 estrellas",
       "DATATUR Base70", "100 x suma(ocupados residentes + no residentes) / suma(disponibles) de las 4 categorías; cociente de sumas, no promedio de porcentajes"),
    _d(_M, "cuartos_disponibles", "entero", "cuartos-noche al mes", "Oferta mensual de cuartos", "DATATUR Base70", "suma de las 4 categorías"),
    _d(_M, "cuartos_ocupados", "entero", "cuartos-noche al mes", "Cuartos ocupados", "DATATUR Base70", "residentes + no residentes"),
    _d(_M, "cuartos_ocupados_residentes", "entero", "cuartos-noche al mes", "Cuartos ocupados por residentes", "DATATUR Base70", "suma de las 4 categorías"),
    _d(_M, "cuartos_ocupados_no_residentes", "entero", "cuartos-noche al mes", "Cuartos ocupados por no residentes", "DATATUR Base70", "suma de las 4 categorías"),
    _d(_M, "pct_cuartos_no_residentes", "decimal 0-100", "%", "Variable adicional exploratoria (D7): peso de los no residentes. Riesgo de correlación mecánica con el objetivo; no es regresor por defecto",
       "DATATUR Base70", "100 x cuartos_ocupados_no_residentes / cuartos_ocupados"),
    _d(_M, "llegadas_turistas", "entero", "personas al mes", "Llegadas de turistas", "DATATUR Base70", "residentes + no residentes, suma de las 4 categorías"),
    _d(_M, "turistas_noche", "entero", "personas-noche al mes", "Turistas-noche", "DATATUR Base70", "residentes + no residentes, suma de las 4 categorías"),
    _d(_M, "estadia_promedio", "decimal", "noches", "Variable adicional exploratoria (D7): se publica junto con el objetivo, no se conoce antes de él", "DATATUR Base70", "turistas_noche / llegadas_turistas"),
    _d(_M, "densidad_ocupacion", "decimal", "personas por cuarto", "Variable adicional exploratoria (D7): dependencia mecánica con el objetivo (mismo numerador en el denominador)", "DATATUR Base70", "turistas_noche / cuartos_ocupados"),
    _d(_M, "d_covid", "0/1", "indicador", "1 de 2020-03 a 2021-06 (regla de calendario, conocida de antemano)", "derivada", "periodo entre 2020-03 y 2021-06"),
    _d(_M, "d_oferta_2017", "0/1", "indicador", "1 desde 2017-06 (primer salto de la oferta; calendario). El segundo salto (2017-11) no tiene indicador en 1.0.0", "derivada", "periodo >= 2017-06"),
    _d(_M, "diag_atipico_iqr", "0/1", "indicador", "SOLO DIAGNÓSTICO (se calcula con toda la serie): prohibido como regresor", "derivada", "ocupacion_pct fuera de [Q1 - 1.5 IQR, Q3 + 1.5 IQR]"),
    _d(_M, "categorias_incluidas", "texto", "-", "Categorías que componen el total ('1 estrella' se excluye: solo existe 2016-01 a 2017-09)", "constante", "2-5 estrellas"),
    _d(_M, "n_categorias_fuente", "entero", "categorías", "Categorías sumadas en cada mes", "constante", "4"),
    _d(_M, "sha256_bronce", "texto", "-", "SHA-256 del archivo de bronce del que proviene", "procedencia", "hash de Base70centros.csv"),
    _d(_M, "ejecucion", "texto", "-", "Identifica la combinación entrada + contrato (no un instante)", "procedencia", "oro-<12 primeros hex del hash>-v<versión>"),
    _d(_M, "version_contrato", "texto", "-", "Versión del esquema del contrato de datos", "procedencia", "1.0.0"),
    _d(_O, "fecha_captura_local", "fecha ISO", "día (America/Mexico_City)", "Día de la captura DENUE", "INEGI DENUE", "capturado_utc de la ficha de bronce, en hora local"),
    _d(_O, "municipio_clave", "texto", "-", "Clave INEGI del municipio (Manzanillo = 06007)", "INEGI DENUE", "primeros 5 dígitos de AreaGeo"),
    _d(_O, "clase_actividad", "texto", "-", "Clase SCIAN 721 (alojamiento temporal)", "INEGI DENUE", "Clase_actividad"),
    _d(_O, "scian_clase", "texto 6 dígitos", "-", "Código SCIAN de la clase", "INEGI DENUE", "CLASE_ACTIVIDAD_ID"),
    _d(_O, "estrato", "texto", "personas ocupadas (rango)", "Tamaño del establecimiento por personal ocupado (NO mide cuartos)", "INEGI DENUE", "Estrato"),
    _d(_O, "establecimientos", "entero (vacío si la celda se suprime)", "establecimientos", "Conteo en esa fecha, clase y estrato. Contexto: no se relaciona con la ocupación mensual ni con hoteles individuales. Vacío en las celdas suprimidas (RNF-PRI-03, contrato de la oferta 1.1.0)", "INEGI DENUE",
       "CLEE distintos; vacío si la celda tiene menos de 3 establecimientos o es complementaria de una suprimida"),
    _d(_O, "rango_establecimientos", "texto (vacío si se publica el conteo)", "establecimientos", "Rango del conteo en las celdas suprimidas (1-2 las primarias; 3-5, 6-10 u 11 o más las complementarias que evitan recuperar el valor por diferencia con el total de la captura)", "derivada",
       "etiqueta_rango(conteo) solo cuando la celda se suprime (pipeline/oro.py, suprimir_celdas)"),
    _d(_O, "personal_min_total", "entero (vacío si la celda se suprime)", "personas", "Suma de los mínimos de personal ocupado del estrato (cota inferior). Vacío en las celdas suprimidas porque, con el mínimo del estrato, revelaría el conteo", "INEGI DENUE", "suma de personal_min; vacío si la celda se suprime"),
    _d(_A, "fecha_referencia", "fecha ISO", "día (America/Mexico_City)", "Captura DENUE de referencia con la que se calcula el agregado (la más reciente salvo que se pida otra)", "INEGI DENUE", "fecha_captura_local de la captura elegida"),
    _d(_A, "cvegeo", "texto", "-", "Clave geoestadística de la AGEB (municipio 06007 + localidad + AGEB)", "INEGI Marco Geoestadístico 2020", "CVEGEO del polígono"),
    _d(_A, "cve_loc", "texto 4 dígitos (vacío en AGEB rurales)", "-", "Clave de la localidad urbana", "INEGI Marco Geoestadístico 2020", "CVE_LOC de la capa de AGEB urbanas"),
    _d(_A, "cve_ageb", "texto 4 caracteres", "-", "Clave de la AGEB dentro del municipio", "INEGI Marco Geoestadístico 2020", "CVE_AGEB del polígono"),
    _d(_A, "tipo_ageb", "texto", "-", "Tipo de AGEB: urbana o rural", "INEGI Marco Geoestadístico 2020", "capa de origen (06a urbana, 06ar rural)"),
    _d(_A, "area_km2", "decimal", "km2", "Superficie del polígono de la AGEB", "derivada", "área del polígono en EPSG:6372 / 1e6, 6 decimales"),
    _d(_A, "n_establecimientos", "entero (vacío si el rango es 1-2)", "establecimientos", "Establecimientos DENUE de la captura de referencia dentro de la AGEB. Vacío cuando hay 1 o 2 (RNF-PRI-03)", "INEGI DENUE", "unión espacial punto-en-polígono (within); vacío si 0 < n < 3"),
    _d(_A, "rango", "texto", "establecimientos", "Rango del conteo: 0, 1-2, 3-5, 6-10 u 11 o más", "derivada", "etiqueta_rango(n)"),
    _d(_A, "establecimientos_por_km2", "decimal (vacío si el rango es 1-2)", "establecimientos por km2", "Densidad de oferta registrada en DENUE; no es ocupación ni demanda", "derivada", "n / area_km2, 3 decimales; vacío si el conteo está oculto"),
    _d(_A, "sha256_bronce", "texto", "-", "SHA-256 de la respuesta de BuscarAreaAct de la captura de referencia", "procedencia", "hash del bronce de la captura de referencia"),
    _d(_A, "sha256_poligonos", "texto", "-", "SHA-256 del GeoJSON de polígonos usado", "procedencia", "hash de manzanillo_ageb_poligonos.geojson"),
    _d(_A, "ejecucion", "texto", "-", "Identifica la combinación captura + polígonos (no un instante)", "procedencia", "geo-<12 hex bronce>-<12 hex polígonos>-v1"),
    # Propiedades de cada elemento del GeoJSON de polígonos (data/oro/manzanillo_ageb_poligonos.geojson); mismas claves y significado que en el agregado.
    _d(_G, "cvegeo", "texto", "-", "Clave geoestadística de la AGEB (municipio 06007 + localidad + AGEB)", "INEGI Marco Geoestadístico 2020", "CVEGEO del polígono"),
    _d(_G, "cve_loc", "texto 4 dígitos (vacío en AGEB rurales)", "-", "Clave de la localidad urbana", "INEGI Marco Geoestadístico 2020", "CVE_LOC de la capa de AGEB urbanas"),
    _d(_G, "cve_ageb", "texto 4 caracteres", "-", "Clave de la AGEB dentro del municipio", "INEGI Marco Geoestadístico 2020", "CVE_AGEB del polígono"),
    _d(_G, "tipo_ageb", "texto", "-", "Tipo de AGEB: urbana o rural", "INEGI Marco Geoestadístico 2020", "capa de origen (06a urbana, 06ar rural)"),
    _d(_G, "area_km2", "decimal", "km2", "Superficie del polígono de la AGEB", "derivada", "área del polígono en EPSG:6372 / 1e6, 6 decimales"),
    _d(_G, "geometry", "polígono GeoJSON (EPSG:4326)", "grados", "Contorno de la AGEB reproyectado a EPSG:4326 con precisión de 1e-6 grados (~0.1 m)", "INEGI Marco Geoestadístico 2020", "geometría del polígono reproyectada de EPSG:6372 a EPSG:4326"),
]


def diccionario_df() -> pd.DataFrame:
    """Diccionario de las capas oro: el oro mensual, la oferta DENUE y las dimensiones de las jerarquías conceptuales."""
    return pd.DataFrame(DICCIONARIO + DICCIONARIO_JERARQUIAS)


def hash_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()
