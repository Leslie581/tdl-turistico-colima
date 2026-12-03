"""Carga y validación de los datos del tablero (Observatorio de Ocupación Hotelera · Manzanillo, E1).

Este módulo SOLO lee archivos versionados del repositorio (capa oro y resultados del laboratorio de pronósticos), los valida y
prepara textos para el cliente. No reentrena modelos, no ejecuta el pipeline, no usa red ni secretos y no lee datos de DENUE.
Depende únicamente de pandas y numpy (no de Streamlit), de modo que se prueba en cualquier entorno.

Las rutas se calculan a partir de la ubicación de ESTE archivo, así que funcionan desde cualquier directorio de trabajo.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
# Streamlit Community Cloud solo agrega ``tablero/`` al sys.path (no la raíz del repositorio): sin esto ``from pipeline.frescura import ...``
# lanza ModuleNotFoundError en la nube aunque funcione en local (donde ``python -m streamlit`` sí agrega el directorio actual).
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
RUTA_ORO = Path("data") / "oro" / "manzanillo_ocupacion_mensual.csv"
RUTA_META_ORO = Path("data") / "oro" / "manzanillo_ocupacion_mensual.meta.json"
CARPETA_RESULTADOS = Path("laboratorio") / "pronosticos" / "resultados"

# Constantes del contrato de datos 1.0.0 (docs/E1/contrato_datos.md); una prueba las compara con pipeline.config.
N_MESES = 108
PRIMER_PERIODO, ULTIMO_PERIODO = "2016-01", "2024-12"
FIN_ENTRENAMIENTO = "2023-12"
COVID_INICIO, COVID_FIN = "2020-03", "2021-06"
FAMILIAS = ("SES", "Holt", "Holt-Winters", "SARIMA")
FAMILIA_REFERENCIA = "ingenuo"
NOMBRES = {
    "SES": "Suavizamiento exponencial simple (SES)", "Holt": "Holt", "Holt-Winters": "Holt-Winters", "SARIMA": "SARIMA",
    FAMILIA_REFERENCIA: "Referencia ingenua estacional",
}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
TIPO_RETRO, TIPO_PROYECCION = "proyeccion_retrospectiva", "proyeccion_futura"  # así vienen rotulados en el CSV del laboratorio
TOLERANCIA_COHERENCIA = 1e-4  # los CSV redondean a 6 decimales


class ErrorDatos(Exception):
    """Un archivo falta, está incompleto o no es coherente con el laboratorio: el tablero no debe mostrar cifras dudosas."""


def mes_texto(ts: pd.Timestamp) -> str:
    """«marzo de 2024» (en español, sin depender de la configuración regional del sistema)."""
    return f"{MESES[ts.month - 1]} de {ts.year}"


def _ruta(raiz: Path, relativa: Path) -> Path:
    ruta = Path(raiz) / relativa
    if not ruta.is_file():
        raise ErrorDatos(f"Falta el archivo {relativa.as_posix()}: el tablero lee solo archivos versionados del repositorio.")
    return ruta


def _csv(raiz: Path, relativa: Path, columnas: set) -> pd.DataFrame:
    df = pd.read_csv(_ruta(raiz, relativa), dtype={"periodo": str})
    faltan = columnas - set(df.columns)
    if faltan:
        raise ErrorDatos(f"{relativa.name}: faltan las columnas {sorted(faltan)}.")
    return df


def _json(raiz: Path, relativa: Path) -> dict:
    try:
        return json.loads(_ruta(raiz, relativa).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ErrorDatos(f"{relativa.name} no es un JSON válido: {e}") from e


def _con_fecha(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["fecha"] = pd.to_datetime(df["periodo"] + "-01", format="%Y-%m-%d", errors="coerce")
    if df["fecha"].isna().any():
        raise ErrorDatos("Hay periodos con formato distinto de AAAA-MM.")
    df["mes_texto"] = df["fecha"].map(mes_texto)
    return df


# ---------------------------------------------------------------- capa oro
def cargar_oro(raiz: Path = RAIZ) -> pd.DataFrame:
    """Ocupación mensual de Manzanillo (2 a 5 estrellas) desde la capa oro: 108 meses, 2016-01 a 2024-12."""
    df = _csv(raiz, RUTA_ORO, {"periodo", "ocupacion_pct", "d_covid"})
    if len(df) != N_MESES:
        raise ErrorDatos(f"La capa oro debe tener {N_MESES} meses y tiene {len(df)}.")
    if df["periodo"].duplicated().any():
        raise ErrorDatos("La capa oro tiene periodos repetidos.")
    df = _con_fecha(df).sort_values("fecha").reset_index(drop=True)
    esperado = pd.period_range(PRIMER_PERIODO, ULTIMO_PERIODO, freq="M").astype(str)
    if list(df["periodo"]) != list(esperado):
        raise ErrorDatos(f"La capa oro debe cubrir {PRIMER_PERIODO} a {ULTIMO_PERIODO} sin huecos.")
    y = pd.to_numeric(df["ocupacion_pct"], errors="coerce")
    if y.isna().any() or not np.isfinite(y).all() or ((y < 0) | (y > 100)).any():
        raise ErrorDatos("La ocupación debe ser numérica y estar entre 0 y 100 en todos los meses.")
    if not set(df["d_covid"].unique()) <= {0, 1}:
        raise ErrorDatos("d_covid debe valer 0 o 1.")
    df["ocupacion_pct"] = y.astype(float)
    df["conjunto"] = np.where(df["periodo"] <= FIN_ENTRENAMIENTO, "Entrenamiento (2016–2023)", "Prueba (2024)")
    return df[["periodo", "fecha", "mes_texto", "ocupacion_pct", "d_covid", "conjunto"]]


def cargar_meta_oro(raiz: Path = RAIZ) -> dict:
    meta = _json(raiz, RUTA_META_ORO)
    for clave in ("atribucion", "version_contrato", "filas", "periodo_min", "periodo_max", "sha256_csv"):
        if clave not in meta:
            raise ErrorDatos(f"La ficha de la capa oro no tiene el campo {clave}.")
    return meta


# ---------------------------------------------------------------- resultados del laboratorio
def cargar_resumen(raiz: Path = RAIZ) -> dict:
    r = _json(raiz, CARPETA_RESULTADOS / "resumen.json")
    for clave in ("elegido", "referencia_ingenuo_estacional", "elegido_frente_a_referencia", "criterio_seleccion", "particion"):
        if clave not in r:
            raise ErrorDatos(f"resumen.json no tiene la clave {clave}.")
    return r


def cargar_ejecucion(raiz: Path = RAIZ) -> dict:
    e = _json(raiz, CARPETA_RESULTADOS / "ejecucion.json")
    for clave in ("fin_utc", "versiones", "fuente", "version_contrato"):
        if clave not in e:
            raise ErrorDatos(f"ejecucion.json no tiene la clave {clave}.")
    return e


def cargar_comparacion(raiz: Path = RAIZ) -> pd.DataFrame:
    """Errores de los cuatro modelos en 2024 (tabla del laboratorio) más la referencia ingenua estacional (de resumen.json)."""
    t = _csv(raiz, CARPETA_RESULTADOS / "comparacion_modelos_2024.csv", {"familia", "especificacion", "MAE", "RMSE", "MAPE", "sesgo_medio", "cobertura_IP95_2024"})
    if sorted(t["familia"]) != sorted(FAMILIAS):
        raise ErrorDatos(f"La comparación debe tener los modelos {list(FAMILIAS)}; trae {list(t['familia'])}.")
    r = cargar_resumen(raiz)
    ref = r["referencia_ingenuo_estacional"]
    fila = {"familia": FAMILIA_REFERENCIA, "especificacion": "Valor del mismo mes del año anterior", "MAE": ref["MAE"], "RMSE": ref["RMSE"],
            "MAPE": ref["MAPE"], "sesgo_medio": ref["sesgo_medio"], "cobertura_IP95_2024": np.nan}
    t = pd.concat([t[["familia", "especificacion", "MAE", "RMSE", "MAPE", "sesgo_medio", "cobertura_IP95_2024"]], pd.DataFrame([fila])], ignore_index=True)
    if (t[["MAE", "RMSE", "MAPE"]] <= 0).any().any() or t[["MAE", "RMSE", "MAPE"]].isna().any().any():
        raise ErrorDatos("Las métricas de error deben ser números positivos.")
    t["modelo"] = t["familia"].map(NOMBRES)
    t["es_elegido"] = t["familia"] == r["elegido"]["familia"]
    t["es_referencia"] = t["familia"] == FAMILIA_REFERENCIA
    return t


def cargar_pronosticos_2024(raiz: Path = RAIZ) -> pd.DataFrame:
    """Proyección retrospectiva de 2024 de cada modelo (entrenados con 2016–2023), con el valor observado."""
    d = _csv(raiz, CARPETA_RESULTADOS / "pronosticos_2024_por_modelo.csv", {"periodo", "tipo", "familia", "observado", "media", "li", "ls"})
    d = _con_fecha(d)
    esperadas = set(FAMILIAS) | {FAMILIA_REFERENCIA}
    if set(d["familia"]) != esperadas:
        raise ErrorDatos(f"pronosticos_2024_por_modelo.csv debe traer {sorted(esperadas)}.")
    for fam, g in d.groupby("familia"):
        if list(g["periodo"]) != [f"2024-{m:02d}" for m in range(1, 13)]:
            raise ErrorDatos(f"{fam}: debe haber un valor por cada mes de 2024.")
    con_ip = d[d["familia"].isin(FAMILIAS)]
    if con_ip[["li", "ls"]].isna().any().any() or not ((con_ip["li"] <= con_ip["media"]) & (con_ip["media"] <= con_ip["ls"])).all():
        raise ErrorDatos("Cada intervalo de predicción debe cumplir límite inferior ≤ media ≤ límite superior.")
    d["modelo"] = d["familia"].map(NOMBRES)
    return d.sort_values(["familia", "fecha"]).reset_index(drop=True)


def cargar_pronostico_elegido(raiz: Path = RAIZ) -> pd.DataFrame:
    """SARIMA elegido: comparación retrospectiva de 2024 (entrenado hasta 2023-12) y proyección de 2025 (entrenado hasta 2024-12)."""
    e = _csv(raiz, CARPETA_RESULTADOS / "pronostico_modelo_elegido.csv", {"periodo", "tipo", "modelo", "entrenado_con", "observado", "media", "li", "ls"})
    e = _con_fecha(e)
    if set(e["tipo"]) != {TIPO_RETRO, TIPO_PROYECCION}:
        raise ErrorDatos("pronostico_modelo_elegido.csv debe traer la proyección retrospectiva de 2024 y la proyección de 2025.")
    if list(e["periodo"]) != [f"{a}-{m:02d}" for a in (2024, 2025) for m in range(1, 13)]:
        raise ErrorDatos("El pronóstico elegido debe cubrir 2024-01 a 2025-12 mes por mes.")
    if e[["media", "li", "ls"]].isna().any().any() or not ((e["li"] <= e["media"]) & (e["media"] <= e["ls"])).all():
        raise ErrorDatos("Cada intervalo de predicción debe cumplir límite inferior ≤ media ≤ límite superior.")
    proy = e[e["tipo"] == TIPO_PROYECCION]
    if proy["observado"].notna().any():
        raise ErrorDatos("La proyección de 2025 no debe traer valores observados (la fuente termina en 2024-12).")
    e["serie"] = np.where(e["tipo"] == TIPO_RETRO, "Comparación retrospectiva 2024", "Proyección 2025 (calculada con datos hasta diciembre de 2024)")
    e["semiancho"] = (e["ls"] - e["li"]) / 2
    return e


# ---------------------------------------------------------------- coherencia y cálculos derivados
def metricas(observado, pronostico) -> dict:
    o, p = np.asarray(observado, dtype=float), np.asarray(pronostico, dtype=float)
    err = p - o
    return {"MAE": float(np.mean(np.abs(err))), "RMSE": float(np.sqrt(np.mean(err ** 2))), "MAPE": float(100 * np.mean(np.abs(err) / o)),
            "sesgo_medio": float(np.mean(err))}


def cobertura_ip95(df: pd.DataFrame) -> tuple[int, int]:
    """(meses cuyo valor observado cae dentro del intervalo del 95 %, meses evaluables)."""
    g = df.dropna(subset=["observado", "li", "ls"])
    return int(((g["observado"] >= g["li"]) & (g["observado"] <= g["ls"])).sum()), int(len(g))


def resumen_proyeccion(e: pd.DataFrame) -> dict:
    p = e[e["tipo"] == TIPO_PROYECCION]
    alto, bajo = p.loc[p["media"].idxmax()], p.loc[p["media"].idxmin()]
    return {"media_anual": float(p["media"].mean()), "mes_max": MESES[alto["fecha"].month - 1], "valor_max": float(alto["media"]),
            "mes_min": MESES[bajo["fecha"].month - 1], "valor_min": float(bajo["media"]),
            "semiancho_min": float(p["semiancho"].min()), "semiancho_max": float(p["semiancho"].max())}


# ---------------------------------------------------------------- filtro de la serie histórica (solo visualización)
# Clave -> (etiqueta, primer periodo, último periodo). Filtra lo que se DIBUJA; no toca entrenamiento, parámetros ni resultados.
# Enero y febrero de 2020 solo aparecen en «Toda la serie»: no son «antes del COVID» con la definición 2016–2019 ni parte del periodo COVID.
PERIODOS_HISTORICOS = {
    "todo": ("Toda la serie (2016–2024)", PRIMER_PERIODO, ULTIMO_PERIODO),
    "pre_covid": ("Antes del COVID (2016–2019)", "2016-01", "2019-12"),
    "covid": ("Periodo COVID (marzo de 2020 a junio de 2021)", COVID_INICIO, COVID_FIN),
    "recuperacion": ("Recuperación (julio de 2021 a diciembre de 2024)", "2021-07", ULTIMO_PERIODO),
}


def filtrar_periodo(oro: pd.DataFrame, clave: str) -> pd.DataFrame:
    """Meses de la capa oro dentro del periodo elegido. Devuelve una copia; no modifica ``oro``."""
    if clave not in PERIODOS_HISTORICOS:
        raise ValueError(f"Periodo desconocido: {clave!r}; use uno de {list(PERIODOS_HISTORICOS)}.")
    _, inicio, fin = PERIODOS_HISTORICOS[clave]
    return oro[(oro["periodo"] >= inicio) & (oro["periodo"] <= fin)].reset_index(drop=True).copy()


def resumen_periodo(df: pd.DataFrame) -> dict:
    """Media, mínimo y máximo de la ocupación en los meses dados, con el mes de cada extremo."""
    y = df["ocupacion_pct"]
    bajo, alto = df.loc[y.idxmin()], df.loc[y.idxmax()]
    return {"n": int(len(df)), "media": float(y.mean()), "min": float(bajo["ocupacion_pct"]), "mes_min": bajo["mes_texto"],
            "max": float(alto["ocupacion_pct"]), "mes_max": alto["mes_texto"],
            "desde": df["mes_texto"].iloc[0], "hasta": df["mes_texto"].iloc[-1]}


def validar_coherencia(oro: pd.DataFrame, comparacion: pd.DataFrame, por_modelo: pd.DataFrame, elegido: pd.DataFrame, resumen: dict) -> list:
    """Cotejo entre archivos: devuelve la lista de problemas (vacía si todo es coherente con el laboratorio y con la capa oro)."""
    problemas = []
    obs_oro = oro.set_index("periodo")["ocupacion_pct"]
    for nombre, df in (("pronosticos_2024_por_modelo.csv", por_modelo), ("pronostico_modelo_elegido.csv", elegido[elegido["tipo"] == TIPO_RETRO])):
        mal = [p for p, o in zip(df["periodo"], df["observado"]) if abs(o - obs_oro[p]) > TOLERANCIA_COHERENCIA]
        if mal:
            problemas.append(f"{nombre}: el valor observado no coincide con la capa oro en {sorted(set(mal))[:3]}.")
    for fam, g in por_modelo.groupby("familia"):
        calc = metricas(g["observado"], g["media"])
        fila = comparacion.set_index("familia").loc[fam]
        for m in ("MAE", "RMSE", "MAPE"):
            if abs(calc[m] - fila[m]) > TOLERANCIA_COHERENCIA:
                problemas.append(f"{fam}: {m} recalculado desde los pronósticos ({calc[m]:.6f}) difiere de la tabla del laboratorio ({fila[m]:.6f}).")
    retro = elegido[elegido["tipo"] == TIPO_RETRO]
    calc = metricas(retro["observado"], retro["media"])
    fam_elegida = resumen["elegido"]["familia"]
    fila = comparacion.set_index("familia").loc[fam_elegida]
    for m in ("MAE", "RMSE", "MAPE"):
        if abs(calc[m] - fila[m]) > TOLERANCIA_COHERENCIA:
            problemas.append(f"El pronóstico elegido ({fam_elegida}): {m} recalculado difiere de la tabla del laboratorio.")
    sar = por_modelo[por_modelo["familia"] == fam_elegida].set_index("periodo")
    if not np.allclose(sar.loc[retro["periodo"], "media"], retro.set_index("periodo")["media"], atol=TOLERANCIA_COHERENCIA):
        problemas.append("La media 2024 del modelo elegido no coincide entre los dos archivos del laboratorio.")
    cob = cobertura_ip95(retro)
    if abs(cob[0] / cob[1] - float(fila["cobertura_IP95_2024"])) > TOLERANCIA_COHERENCIA:
        problemas.append("La cobertura del intervalo del 95 % recalculada difiere de la tabla del laboratorio.")
    if resumen["particion"]["entrenamiento"][:2] != [PRIMER_PERIODO, FIN_ENTRENAMIENTO]:
        problemas.append("La partición de entrenamiento del laboratorio no es 2016-01 a 2023-12.")
    return problemas


@dataclass(frozen=True)
class Datos:
    oro: pd.DataFrame
    meta_oro: dict
    comparacion: pd.DataFrame
    por_modelo: pd.DataFrame
    elegido: pd.DataFrame
    resumen: dict
    ejecucion: dict
    intervalos: "dict | None" = None   # intervalos sin supuesto de normalidad (bootstrap de bloques), mejora de E1
    mapa: "dict | None" = None         # oferta DENUE por AGEB (E2)


CARPETA_INTERVALOS = CARPETA_RESULTADOS / "intervalos"


def cargar_intervalos_bootstrap(raiz: Path = RAIZ) -> dict:
    """Intervalos del 95 % sin supuesto de normalidad (bootstrap de bloques), 2024 mes a mes, proyección 2025 y cobertura en origen móvil."""
    m = _csv(raiz, CARPETA_INTERVALOS / "intervalos_2024_mensual.csv",
             {"periodo", "observado", "media_gauss", "li_gauss", "ls_gauss", "media_bootstrap", "li_bootstrap", "ls_bootstrap"})
    p = _csv(raiz, CARPETA_INTERVALOS / "proyeccion_2025_2027.csv",
             {"periodo", "media_gauss", "li_gauss", "ls_gauss", "media_bootstrap", "li_bootstrap", "ls_bootstrap", "tipo"})
    o = _csv(raiz, CARPETA_INTERVALOS / "intervalos_origen_movil_resumen.csv", {"metodo", "meses", "meses_evaluados", "cobertura", "ancho_medio_pp"})
    mo = _csv(raiz, CARPETA_INTERVALOS / "origen_movil_modelos.csv", {"modelo", "meses", "MAE", "RMSE", "MAPE_pct"})
    return {"modelos_origen_movil": mo, "mensual_2024": _con_fecha(m), "proyeccion": _con_fecha(p.reset_index(drop=True)), "origen_movil": o}


def validar_intervalos(iv: "dict | None", elegido: pd.DataFrame) -> list:
    """Los intervalos gaussianos del archivo de bootstrap deben ser los mismos que publica el tablero (mismo modelo, mismos datos)."""
    if iv is None:
        return ["Faltan los intervalos sin supuesto de normalidad."]
    problemas = []
    for clave, tipo in (("mensual_2024", TIPO_RETRO), ("proyeccion", TIPO_PROYECCION)):
        b = elegido[elegido["tipo"] == tipo].reset_index(drop=True)
        a = iv[clave].iloc[:12].reset_index(drop=True)          # la proyección llega a 2027-12; los primeros 12 meses son los publicados
        if len(iv[clave]) != (36 if clave == "proyeccion" else 12) or list(a["periodo"]) != list(b["periodo"]):
            problemas.append(f"Los intervalos bootstrap de {clave} no cubren los mismos meses que el pronóstico publicado.")
            continue
        if not (np.allclose(a["li_gauss"], b["li"], atol=1e-3) and np.allclose(a["ls_gauss"], b["ls"], atol=1e-3)):
            problemas.append(f"El intervalo gaussiano de {clave} no coincide con el del pronóstico publicado.")
        if not ((a["li_bootstrap"] <= a["media_bootstrap"]) & (a["media_bootstrap"] <= a["ls_bootstrap"])).all():
            problemas.append(f"Un intervalo bootstrap de {clave} tiene los límites invertidos.")
    return problemas


RUTA_OFERTA_AGEB = Path("data") / "oro" / "manzanillo_oferta_ageb.csv"
RUTA_FICHA_OFERTA_AGEB = Path("data") / "oro" / "manzanillo_oferta_ageb.meta.json"
RUTA_POLIGONOS = Path("data") / "oro" / "manzanillo_ageb_poligonos.geojson"
RANGOS_MAPA = ["0", "1-2", "3-5", "6-10", "11 o más"]
COLUMNAS_MAPA = {"fecha_referencia", "cvegeo", "cve_loc", "cve_ageb", "tipo_ageb", "area_km2", "n_establecimientos", "rango",
                 "establecimientos_por_km2", "sha256_bronce", "sha256_poligonos", "ejecucion"}


def _sha256(ruta: Path) -> str:
    import hashlib
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def cargar_mapa_oferta(raiz: Path = RAIZ) -> dict:
    """Oferta de hospedaje DENUE por AGEB y los polígonos del Marco Geoestadístico; valida hashes, claves y que no haya datos individuales."""
    csv = _ruta(raiz, RUTA_OFERTA_AGEB)
    df = pd.read_csv(csv, dtype={"cvegeo": str, "cve_loc": str, "cve_ageb": str, "fecha_referencia": str})
    ficha = _json(raiz, RUTA_FICHA_OFERTA_AGEB)
    ruta_poligonos = _ruta(raiz, RUTA_POLIGONOS)
    ficha_poligonos = json.loads(Path(str(ruta_poligonos) + ".meta.json").read_text(encoding="utf-8"))
    if _sha256(csv) != ficha["sha256_csv"]:
        raise ErrorDatos("manzanillo_oferta_ageb.csv no coincide con el SHA-256 de su ficha.")
    if _sha256(ruta_poligonos) != ficha_poligonos["sha256_geojson"]:
        raise ErrorDatos("El GeoJSON de AGEB no coincide con el SHA-256 de su ficha.")
    if set(df.columns) != COLUMNAS_MAPA:
        raise ErrorDatos("El agregado por AGEB debe traer solo las columnas publicadas, sin datos de establecimientos individuales.")
    if not set(df["rango"]) <= set(RANGOS_MAPA) or df["cvegeo"].duplicated().any():
        raise ErrorDatos("El agregado por AGEB tiene rangos o claves inválidos.")
    if (df.loc[df["rango"] == "1-2", "n_establecimientos"].notna()).any() or (df["n_establecimientos"].between(1, 2)).any():
        raise ErrorDatos("Las celdas con 1 o 2 establecimientos no deben publicar el conteo exacto.")
    geo = json.loads(ruta_poligonos.read_text(encoding="utf-8"))
    por_clave = df.set_index("cvegeo")
    if {f["properties"]["cvegeo"] for f in geo["features"]} != set(por_clave.index):
        raise ErrorDatos("Los polígonos y el agregado por AGEB no tienen las mismas claves.")
    for f in geo["features"]:
        fila = por_clave.loc[f["properties"]["cvegeo"]]
        n = fila["n_establecimientos"]
        f["properties"] = {"cvegeo": f["properties"]["cvegeo"], "ageb": f["properties"]["cve_ageb"], "tipo": f["properties"]["tipo_ageb"], "rango": fila["rango"],
                           "establecimientos": (str(int(n)) if pd.notna(n) else "menos de 3" if fila["rango"] == "1-2" else f"{fila['rango']} (suprimido)"),
                           "densidad": None if pd.isna(fila["establecimientos_por_km2"]) else float(fila["establecimientos_por_km2"])}
    from pipeline.frescura import frescura_agregado
    return {"agebs": df, "geojson": geo, "ficha": ficha, "ficha_poligonos": ficha_poligonos, "frescura": frescura_agregado(raiz)}


def cargar_todo(raiz: Path = RAIZ, validar: bool = True) -> Datos:
    """Lee y valida todo lo que muestra el tablero. Si algo no es coherente, lanza ``ErrorDatos`` con el motivo."""
    d = Datos(cargar_oro(raiz), cargar_meta_oro(raiz), cargar_comparacion(raiz), cargar_pronosticos_2024(raiz),
              cargar_pronostico_elegido(raiz), cargar_resumen(raiz), cargar_ejecucion(raiz), cargar_intervalos_bootstrap(raiz), cargar_mapa_oferta(raiz))
    if validar:
        problemas = validar_coherencia(d.oro, d.comparacion, d.por_modelo, d.elegido, d.resumen)
        problemas += validar_intervalos(d.intervalos, d.elegido)
        if problemas:
            raise ErrorDatos("Los resultados no son coherentes con el laboratorio: " + " | ".join(problemas))
    return d


# ---------------------------------------------------------------- textos para el cliente (todo sale de los datos)
def fecha_generacion(ejecucion: dict) -> str:
    """«13 de noviembre de 2026, 02:20 (hora de la Ciudad de México; 08:20 UTC)» a partir de ejecucion.json."""
    utc = pd.Timestamp(ejecucion["fin_utc"])
    local = utc.tz_convert("America/Mexico_City")
    return f"{local.day} de {MESES[local.month - 1]} de {local.year}, {local:%H:%M} (hora de la Ciudad de México; {utc:%H:%M} UTC)"


def _fecha_local(utc_texto: str) -> str:
    utc = pd.Timestamp(utc_texto)
    local = utc.tz_convert("America/Mexico_City")
    return f"{local.day} de {MESES[local.month - 1]} de {local.year}, {local:%H:%M} (hora de la Ciudad de México)"


def fechas_clave(d: Datos) -> dict:
    """Las fechas que el tablero puede VERIFICAR desde los archivos versionados (no se inventa ninguna).

    No incluye una «fecha de actualización del tablero»: la aplicación no puede comprobar desde sus archivos cuándo se desplegó.
    """
    ultimo = pd.Timestamp(d.meta_oro["periodo_max"] + "-01")
    out = {"ultimo_observado": mes_texto(ultimo), "resultados": fecha_generacion(d.ejecucion)}
    if d.meta_oro.get("fecha_proceso_utc"):
        out["capa_oro"] = _fecha_local(d.meta_oro["fecha_proceso_utc"])
    return out


def destacado_comparacion(d: Datos) -> dict:
    """Qué modelo tiene el menor error por métrica, calculado desde la tabla (no escrito a mano).

    Devuelve si el elegido tiene el menor RMSE entre los cuatro modelos obligatorios y en qué métricas lo supera la referencia ingenua.
    """
    t = d.comparacion.set_index("familia")
    eleg = d.resumen["elegido"]["familia"]
    obligatorios = t.loc[list(FAMILIAS)]
    ref = t.loc[FAMILIA_REFERENCIA]
    return {"elegido": eleg, "menor_rmse_entre_obligatorios": obligatorios["RMSE"].idxmin() == eleg,
            "referencia_mejor_en": [m for m in ("MAE", "RMSE", "MAPE") if ref[m] < t.loc[eleg, m]],
            "elegido_mejor_que_referencia_en": [m for m in ("MAE", "RMSE", "MAPE") if t.loc[eleg, m] < ref[m]]}


def textos_cliente(d: Datos) -> dict:
    """Explicaciones para el cliente, con cifras tomadas de los archivos (no escritas a mano)."""
    retro = d.elegido[d.elegido["tipo"] == TIPO_RETRO]
    cob, n = cobertura_ip95(retro)
    fila = d.comparacion.set_index("familia")
    s, ref = fila.loc["SARIMA"], fila.loc[FAMILIA_REFERENCIA]
    p = resumen_proyeccion(d.elegido)
    gen = pd.Timestamp(d.ejecucion["fin_utc"]).tz_convert("America/Mexico_City")
    mes_generacion = f"{MESES[gen.month - 1]} de {gen.year}"
    media_obs, media_pron = float(retro["observado"].mean()), float(retro["media"].mean())
    mejora = [m for m in ("MAE", "RMSE", "MAPE") if s[m] < ref[m]]
    peor = [m for m in ("MAE", "RMSE", "MAPE") if s[m] >= ref[m]]
    dest = destacado_comparacion(d)
    ultimo = mes_texto(pd.Timestamp(d.meta_oro["periodo_max"] + "-01"))
    if dest["menor_rmse_entre_obligatorios"]:
        frase_rmse = f"El SARIMA obtuvo el **menor RMSE de los cuatro modelos obligatorios** ({s['RMSE']:.2f} puntos porcentuales)"
    else:
        frase_rmse = f"El SARIMA se eligió con el criterio del laboratorio (RMSE {s['RMSE']:.2f} puntos porcentuales)"
    if dest["referencia_mejor_en"]:
        frase_ref = (f", pero la **referencia ingenua estacional obtuvo mejor {' y '.join(dest['referencia_mejor_en'])}** "
                     f"(MAE {ref['MAE']:.2f} frente a {s['MAE']:.2f}; MAPE {ref['MAPE']:.2f} % frente a {s['MAPE']:.2f} %).")
    else:
        frase_ref = ", y también tuvo menor error que la referencia ingenua estacional en las tres métricas."
    return {
        "ejecutivo": (
            f"**El modelo seleccionado es un SARIMA.** Se probó con 2024: entrenado solo con datos hasta diciembre de 2023, "
            f"proyectó una ocupación media de {media_pron:.1f} % frente a {media_obs:.1f} % observado, con un error medio de "
            f"{s['MAE']:.1f} puntos porcentuales por mes, y los valores reales cayeron dentro de su intervalo del 95 % en {cob} de {n} meses. "
            f"**La incertidumbre es alta:** el intervalo del 95 % abarca de ±{p['semiancho_min']:.0f} a ±{p['semiancho_max']:.0f} puntos porcentuales "
            "alrededor del valor central. Significa que, si los patrones del pasado se mantienen, se espera que el valor real caiga dentro de esa franja "
            "en 95 de cada 100 casos; no es una garantía. **No hay un ganador claro** frente a la referencia ingenua estacional, que repite el valor "
            "del año anterior."),
        "historia": (
            "**Qué se hizo con esta historia.** Con estos datos se hicieron dos ejercicios distintos. "
            "(1) Una **evaluación retrospectiva de 2024**: los modelos se entrenaron solo con datos hasta diciembre de 2023 y su pronóstico de 2024 "
            "se comparó con lo que realmente ocurrió. "
            f"(2) Una **proyección histórica de 2025**: el modelo elegido se volvió a ajustar con los datos hasta {ultimo}; como la fuente no trae "
            "datos de 2025, esa proyección no se ha podido comparar con la realidad y no es un pronóstico vigente."),
        "destacado": frase_rmse + frase_ref + " Con solo 12 meses de prueba, ninguna diferencia permite afirmar que un modelo sea mejor de forma general.",
        "intervalo": (
            "**Qué es el intervalo del 95 %.** Cada pronóstico mensual es un valor central (la línea) y una franja alrededor de él. "
            "La franja es el rango en el que, si los patrones del pasado se mantienen, esperamos que caiga el valor real con una confianza del 95 %. "
            f"Es amplia: en la proyección de 2025 va de ±{p['semiancho_min']:.0f} a ±{p['semiancho_max']:.0f} puntos porcentuales alrededor del valor central, "
            "porque la serie incluye el periodo de COVID, que aumentó mucho la variación. Una franja amplia es honesta, pero limita su uso para decisiones finas."),
        "resultado_2024": (
            f"**Qué pasó en 2024 (comparación retrospectiva).** El modelo se entrenó solo con datos hasta diciembre de 2023 y se comparó con lo que realmente ocurrió en 2024. "
            f"La ocupación observada promedió {media_obs:.1f} % y el modelo proyectó {media_pron:.1f} %. "
            f"Los valores reales cayeron dentro del intervalo en {cob} de {n} meses, y el error medio fue de {s['MAE']:.1f} puntos porcentuales por mes."),
        "comparacion": (
            f"**SARIMA frente a la referencia ingenua.** La referencia ingenua repite el valor del mismo mes del año anterior. "
            f"El SARIMA tuvo menor error en {', '.join(mejora) if mejora else 'ninguna métrica'} y no fue mejor en {', '.join(peor) if peor else 'ninguna métrica'} "
            f"(MAE {s['MAE']:.2f} frente a {ref['MAE']:.2f}; RMSE {s['RMSE']:.2f} frente a {ref['RMSE']:.2f}; MAPE {s['MAPE']:.2f} % frente a {ref['MAPE']:.2f} %). "
            "Con solo 12 meses de prueba, las diferencias son pequeñas y no permiten declarar un ganador claro. "
            "El SARIMA se eligió entre los cuatro modelos obligatorios por su menor RMSE entre los que tenían residuos sin autocorrelación; la referencia ingenua no participa en esa elección."),
        "proyeccion_2025": (
            "**Proyección 2025: una proyección histórica, no un pronóstico vigente.** Se calculó con la información disponible hasta diciembre de 2024, "
            f"que es donde termina la fuente de datos. Cuando se generaron estos resultados ({mes_generacion}) 2025 ya había transcurrido, pero la fuente usada no trae datos observados de 2025, "
            f"así que esta proyección no puede compararse con valores observados. Su valor central anual es {p['media_anual']:.1f} %, con {p['mes_max']} ({p['valor_max']:.1f} %) como el mes más alto "
            f"y {p['mes_min']} ({p['valor_min']:.1f} %) como el más bajo. No debe usarse como una predicción para decisiones de 2026."),
    }


LIMITACIONES = (
    "Los datos son mensuales y llegan hasta diciembre de 2024; no incluyen 2025 ni 2026.",
    "Describen la ocupación de los hoteles de 2 a 5 estrellas de Manzanillo en conjunto; no representan a un hotel en particular ni a otras categorías.",
    "La prueba del modelo usa un solo año (12 meses): con tan pocos meses no se puede afirmar que un modelo sea mejor que otro de forma estable.",
    "El periodo de COVID (marzo de 2020 a junio de 2021) aumenta la variación y hace los intervalos muy amplios.",
    "Los modelos suponen que los patrones del pasado (estacionalidad y nivel) se mantienen; no anticipan eventos nuevos ni cambios de oferta.",
    "Los resultados se calcularon una vez y se leen de archivos versionados; el tablero no vuelve a entrenar modelos ni a consultar fuentes.",
)


# ---------------------------------------------------------------- E3: mapa multivariado (resultados versionados del laboratorio)
CARPETA_MULTIVARIADO = Path("laboratorio") / "multivariado" / "resultados"
GRUPOS_MULTIVARIADO = ("Integralmente Planeados", "Tradicionales", "Otros")


def cargar_multivariado(raiz: Path = RAIZ) -> dict:
    """Puntajes PC1-PC2 por centro-año y por centro, cargas, varianza explicada, MANOVA y Mardia, tal como los dejó ``python -m laboratorio.multivariado``."""
    c = CARPETA_MULTIVARIADO
    puntajes = _csv(raiz, c / "pca_puntajes.csv", {"centro", "grupo", "anio", "PC1", "PC2"})
    centros = _csv(raiz, c / "pca_centros.csv", {"centro", "grupo", "PC1", "PC2"})
    cargas = _csv(raiz, c / "pca_cargas.csv", {"variable", "PC1", "PC2"})
    varianza = _csv(raiz, c / "pca_varianza.csv", {"componente", "varianza_explicada", "varianza_acumulada"})
    d = {"puntajes": puntajes, "centros": centros, "cargas": cargas, "varianza": varianza, "componentes": _json(raiz, c / "pca_componentes.json"),
         "manova": _json(raiz, c / "manova.json"), "mardia": _json(raiz, c / "mardia.json"), "resumen": _json(raiz, c / "resumen.json"),
         "medias": _csv(raiz, c / "medias_por_grupo.csv", {"grupo", "centros", "observaciones"})}
    if not set(puntajes["grupo"]) <= set(GRUPOS_MULTIVARIADO) or not set(centros["grupo"]) <= set(GRUPOS_MULTIVARIADO):
        raise ErrorDatos("Los resultados multivariados traen un grupo que no es de los definidos en E0.")
    if len(puntajes) != d["resumen"]["observaciones"] or centros["centro"].nunique() != d["resumen"]["centros"]:
        raise ErrorDatos("Los puntajes multivariados no coinciden con el resumen (observaciones o centros).")
    if not puntajes[["PC1", "PC2"]].notna().all().all():
        raise ErrorDatos("Los puntajes multivariados tienen valores vacíos.")
    return d


def textos_multivariado(mv: dict) -> dict:
    """Lectura para el cliente: todo sale de los archivos (varianza, valores p, nombres de componentes); nada se escribe a mano."""
    v = mv["varianza"].set_index("componente")["varianza_explicada"]
    man = mv["manova"]
    p_perm = man["permutacion_pillai_medias_por_centro"]["p_permutacion"]
    p_cent = man["principal_medias_por_centro_n19"]["p_pillai"]
    comp = mv["componentes"]["componentes"]
    significativo = p_perm < 0.05 and p_cent < 0.05
    return {
        "varianza": f"{100 * v['PC1']:.0f} % + {100 * v['PC2']:.0f} % = {100 * (v['PC1'] + v['PC2']):.0f} %",
        "eje_x": f"PC1: {comp['PC1']['nombre']} ({100 * v['PC1']:.0f} % de la variación)",
        "eje_y": f"PC2: {comp['PC2']['nombre']} ({100 * v['PC2']:.0f} % de la variación)",
        "significativo": significativo, "p_permutacion": p_perm, "p_pillai_centros": p_cent,
        "veredicto": ("Con 19 centros no hay evidencia suficiente de que los tres tipos de centro tengan perfiles distintos "
                      f"(valor p {p_cent:.2f} con la prueba clásica y {p_perm:.2f} por permutación)." if not significativo else
                      "Los tres tipos de centro muestran perfiles distintos con las pruebas a nivel de centro."),
    }


# ---------------------------------------------------------------- huella de los datos (invalida la caché del tablero)
CARPETAS_HUELLA = (Path("data") / "oro", Path("calidad"), Path("laboratorio"))
EXTENSIONES_HUELLA = (".csv", ".json", ".jsonl", ".geojson")


def huella_datos(raiz: Path = RAIZ) -> str:
    """SHA-256 del contenido de los archivos que lee el tablero. Cambia en cuanto cambia cualquiera de ellos (p. ej., tras una captura),
    así la caché de Streamlit se renueva sin reiniciar la aplicación. Normaliza CRLF a LF para dar lo mismo en Windows y en Linux."""
    import hashlib

    h = hashlib.sha256()
    for carpeta in CARPETAS_HUELLA:
        base = Path(raiz) / carpeta
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*")):
            if f.is_file() and f.suffix.lower() in EXTENSIONES_HUELLA and "__pycache__" not in f.parts:
                h.update(f.relative_to(raiz).as_posix().encode())
                h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


# ---------------------------------------------------------------- E3: calidad de la captura (conciliada con las ejecuciones reales del servicio de automatización)
RUTA_ACTIONS = Path("calidad") / "ejecuciones_actions.json"
RUTA_BITACORA = Path("calidad") / "bitacora_capturas.jsonl"
OBJETIVO_DISPONIBILIDAD = 0.95
DIAS_VENTANA = 14


# Fecha de la reparación: la misma constante que usa la plataforma web (pipeline.sello), para que ambas plataformas den las mismas cifras.
REPARACION_UTC = "2026-11-30T22:00:48+00:00"


def _indicadores_sello(raiz: Path, objetivo: float = OBJETIVO_DISPONIBILIDAD, dias: int = DIAS_VENTANA) -> "dict | None":
    """Indicadores de disponibilidad con ``pipeline.sello.indicadores``: el MISMO cálculo que exporta la plataforma web."""
    if str(raiz) not in sys.path:
        sys.path.insert(0, str(raiz))
    from pipeline import conciliacion_actions as ca
    from pipeline import sello

    ruta_a, ruta_b = _ruta(raiz, RUTA_ACTIONS), _ruta(raiz, RUTA_BITACORA)
    try:
        filas = [json.loads(x) for x in ruta_b.read_text(encoding="utf-8").splitlines() if x.strip()]
        instantanea = json.loads(ruta_a.read_text(encoding="utf-8"))
        runs = ca.cargar_actions(ruta_a)
    except (json.JSONDecodeError, KeyError) as e:
        raise ErrorDatos(f"Los registros de la captura no se pueden leer: {e}") from e
    if sello.REPARACION_UTC != REPARACION_UTC:
        raise ErrorDatos("La fecha de reparación del tablero no coincide con la de pipeline.sello.")
    ind = sello.indicadores(filas, runs, objetivo, dias)
    if ind is not None:
        ind["consultado_el"] = instantanea.get("consultado_el")
    return ind


def cargar_calidad_captura(raiz: Path = RAIZ, dias: int = DIAS_VENTANA, objetivo: float = OBJETIVO_DISPONIBILIDAD) -> dict:
    """Disponibilidad de la captura CONCILIADA con Actions, calculada con ``pipeline.sello`` (la misma metodología que la plataforma web).

    Determinista: no usa la hora actual. La ventana de ``dias`` días locales termina en el último día con registro.
    """
    ind = _indicadores_sello(raiz, objetivo, dias)
    if ind is None:
        raise ErrorDatos("No hay ejecuciones válidas de la captura.")

    def cumple(t: dict):
        return None if t["tasa"] is None else t["tasa"] >= objetivo

    so, v, post = ind["solo_bitacora"], ind["ventana"], ind["posterior_a_la_reparacion"]
    return {"acumulada": {**ind["acumulada"]},
            "solo_bitacora": {"exitos": so["exitos"], "validas": so["validas"], "tasa": so["tasa"], "cumple": cumple(so)},
            "ventana": {"exitos": v["exitos"], "validas": v["validas"], "tasa": v["tasa"], "cumple": v["cumple"], "desde": v["desde"], "hasta": v["hasta"], "dias": dias},
            "posterior_a_la_reparacion": {"exitos": post["exitos"], "validas": post["validas"], "fallos": post["fallos"], "tasa": post["tasa"], "desde": post["desde"]},
            "fallos_sin_registro": ind["fallos_sin_registro"], "objetivo": objetivo, "consultado_el": ind["consultado_el"]}


# ---------------------------------------------------------------- E3: proyeccion de recuperacion de la disponibilidad (ESCENARIO, no resultado)
RUTA_PROYECCION = Path("calidad") / "proyeccion_recuperacion.json"


def cargar_proyeccion_recuperacion(raiz: Path = RAIZ) -> "dict | None":
    """Proyección de recuperación calculada en cada carga con la bitácora real (``pipeline.sello``), igual que la plataforma web.

    Tolerante: ``None`` si faltan los registros o no se pueden leer. Tabla = último día REAL más los días del ESCENARIO.
    """
    try:
        ind = _indicadores_sello(raiz)
    except (OSError, ErrorDatos):
        return None
    if ind is None:
        return None
    ultimo = ind["historia"][-1]
    real = {"fecha": ultimo["fecha"], "tipo": "REAL", "ejecuciones_validas": ultimo["validas"], "exitos": ultimo["exitos"], "fallos": ultimo["fallos"],
            "tasa": ultimo["tasa"], "cumple": ind["ventana"]["cumple"]}
    return {"corte": ind["corte"], "escenario": ind["escenario"]["supuesto"], "advertencia": ind["escenario"]["advertencia"],
            "fecha_cumplimiento_escenario": ind["escenario"]["fecha_estimada_95"], "tabla": [real, *ind["escenario"]["filas"]]}
