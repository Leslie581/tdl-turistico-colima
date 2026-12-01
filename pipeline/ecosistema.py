"""Agregador del piloto de ecosistema turístico (DENUE ampliado): conteo por AGEB y clase SCIAN con RNF-PRI-03.

Entrada: registros YA MINIMIZADOS en memoria (``extractores.captura_denue_ampliado.proyectar``): solo clase SCIAN, localidad y AGEB.
Salida publicable: ``data/ampliado/ecosistema_turistico_ageb.csv``, sin coordenadas, CLEE, nombre, domicilio, manzana ni colonia.

Regla de privacidad (la misma del oro hotelero, ``pipeline.oro.suprimir_celdas``): una celda con 1 o 2 establecimientos no publica
el conteo exacto sino el rango «1-2», y se suprimen celdas complementarias para que el conteo no se recupere por diferencia con el
total de la clase. La supresión se aplica por clase (el total municipal de cada clase es público en el DENUE).
Si una clase no se puede proteger a nivel AGEB, solo se publica su total municipal (con rango si es menor a 3).
"""
from __future__ import annotations

import pandas as pd

from .calidad.cuarentena import ErrorPuertaCalidad
from .config import RANGOS_CELDA, UMBRAL_CELDA
from .oro import etiqueta_rango, suprimir_celdas

COLUMNAS_ECOSISTEMA = ["fecha_referencia", "municipio_clave", "scian_clase", "clase_actividad", "localidad", "cve_ageb",
                       "nivel", "n_establecimientos", "rango"]
PROHIBIDAS = {"clee", "id", "nombre", "razon_social", "telefono", "correo_e", "sitio_internet", "calle", "num_exterior",
              "num_interior", "cp", "latitud", "longitud", "manzana", "colonia", "domicilio", "edificio", "numero_local",
              "fecha_alta"}
SIN_AGEB = "sin_ageb"


def _fila(fecha, municipio, clase, nombre, loc, ageb, nivel, n, etiqueta):
    return {"fecha_referencia": fecha, "municipio_clave": municipio, "scian_clase": clase, "clase_actividad": nombre,
            "localidad": loc, "cve_ageb": ageb, "nivel": nivel,
            "n_establecimientos": pd.NA if etiqueta else n, "rango": etiqueta}


def agregar(minimos: pd.DataFrame, fecha: str, municipio: str, nombres_clase: dict[str, str]) -> pd.DataFrame:
    """Cuenta establecimientos por clase, localidad y AGEB y aplica la supresión primaria y complementaria por clase.

    ``minimos`` trae las columnas ``scian``, ``localidad`` y ``ageb``. Las clases pedidas sin registros no generan filas
    (su total cero queda en la bitácora y en la ficha)."""
    filas = []
    for clase, grupo in minimos.groupby("scian"):
        g = (grupo.assign(localidad=grupo["localidad"].fillna("").astype(str).str.strip(),
                          ageb=grupo["ageb"].fillna("").astype(str).str.strip().replace("", SIN_AGEB))
             .groupby(["localidad", "ageb"], dropna=False).size().rename("n").reset_index()
             .sort_values(["localidad", "ageb"]).reset_index(drop=True))
        nombre = nombres_clase.get(clase, clase)
        try:
            etiquetas = suprimir_celdas(g["n"]) if len(g) else pd.Series(dtype=str)
        except ErrorPuertaCalidad:
            etiquetas = None
        if etiquetas is None:     # no hay forma de proteger el desglose: se publica solo el total municipal de la clase
            total = int(g["n"].sum())
            filas.append(_fila(fecha, municipio, clase, nombre, "", "", "municipio", total,
                               etiqueta_rango(total) if total < UMBRAL_CELDA else ""))
            continue
        for (_, r), et in zip(g.iterrows(), etiquetas):
            filas.append(_fila(fecha, municipio, clase, nombre, r["localidad"], r["ageb"], "ageb", int(r["n"]), et))
    out = pd.DataFrame(filas, columns=COLUMNAS_ECOSISTEMA)
    out["n_establecimientos"] = out["n_establecimientos"].astype("Int64")
    validar_ecosistema(out)
    return out.reset_index(drop=True)


def validar_ecosistema(df: pd.DataFrame) -> None:
    """Puerta de privacidad: sin columnas sensibles, ningún conteo exacto menor a 3, nulos solo donde hay rango."""
    if list(df.columns) != COLUMNAS_ECOSISTEMA or PROHIBIDAS & {c.lower() for c in df.columns}:
        raise ErrorPuertaCalidad("ECOSISTEMA", "RNF-PRI-03: columnas distintas del contrato o con datos sensibles")
    exacto = df["n_establecimientos"]
    if (exacto.dropna() < UMBRAL_CELDA).any():
        raise ErrorPuertaCalidad("ECOSISTEMA", f"RNF-PRI-03: hay celdas con menos de {UMBRAL_CELDA} establecimientos con conteo exacto")
    oculta = df["rango"].fillna("") != ""
    if (exacto.isna() != oculta).any():
        raise ErrorPuertaCalidad("ECOSISTEMA", "RNF-PRI-03: el conteo solo puede ser nulo en celdas con rango, y viceversa")
    if not set(df.loc[oculta, "rango"]) <= {e for _, _, e in RANGOS_CELDA} | {"11 o más"}:
        raise ErrorPuertaCalidad("ECOSISTEMA", "RNF-PRI-03: rango de supresión desconocido")
