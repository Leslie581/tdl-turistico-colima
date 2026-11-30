"""Orquestador bronce -> plata -> oro con puerta de calidad y cuarentena (contrato 1.0.0).

    python -m pipeline.ejecutar

    python -m pipeline.ejecutar --geoespacial {auto,si,no} [--fecha-geo AAAA-MM-DD]

Etapa geoespacial (E3, AC-E2-04): DENUE x AGEB -> data/oro/manzanillo_oferta_ageb.csv, DESPUÉS de una captura validada y escrita.
Necesita geopandas/pyshp/shapely/pyproj, que NO están en requirements.txt (la captura diaria solo instala ese archivo):
  * auto (por omisión): si faltan las librerías o los polígonos, se omite con un aviso en stderr y la corrida sigue en código 0;
  * si: la etapa es obligatoria; si no puede ejecutarse o falla, código 3 (la plata y el oro ya quedaron escritos);
  * no: no se intenta.

Códigos de salida: 0 = correcto; 2 = la puerta de calidad impide una salida confiable (no se escribe plata ni oro,
solo un resumen de la falla en data/cuarentena/); 3 = etapa geoespacial fallida u obligatoria no disponible; 1 = error inesperado.
Nunca modifica data/bronce/.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


from . import jerarquias as j
from . import oro as o
from .calidad.cuarentena import Cuarentena, ErrorPuertaCalidad, csv_bytes, escribir_atomico
from .config import ATRIBUCION, CATEGORIAS_OBJETIVO, CENTRO_OBJETIVO, RAIZ, UMBRAL_CELDA, VERSION_CONTRATO, VERSION_CONTRATO_OFERTA, rutas
from .frescura import frescura_agregado
from .plata_datatur import procesar_base70
from .plata_denue import listar_capturas, procesar_capturas


def _json(d: dict) -> bytes:
    return (json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def id_corrida(sha_base70: str, bronce_denue: Path) -> str:
    """Determinista: la misma entrada produce la misma identificación (y los mismos archivos)."""
    shas = sorted(json.loads(Path(str(p) + ".meta.json").read_text(encoding="utf-8")).get("sha256", "")
                  for p in listar_capturas(bronce_denue) if Path(str(p) + ".meta.json").is_file())
    return "e1-" + hashlib.sha256("|".join([sha_base70, *shas]).encode()).hexdigest()[:12]


def etapa_geoespacial(raiz: Path, plata_denue, modo: str = "auto", fecha: "str | None" = None) -> dict:
    """Etapa geoespacial posterior a una captura validada. Nunca lanza por falta de librerías: informa su estado.

    Estados: ``omitida`` (modo no, o modo auto sin librerías o sin polígonos), ``ok``, ``error`` y ``no_disponible`` (modo si sin librerías/polígonos)."""
    if modo == "no":
        return {"estado": "omitida", "motivo": "desactivada con --geoespacial no"}
    exigida = modo == "si"
    try:
        geo = importlib.import_module(".geoespacial", __package__)   # import perezoso: la captura diaria no instala geopandas
    except ImportError as e:
        return {"estado": "no_disponible" if exigida else "omitida",
                "motivo": f"faltan librerías geoespaciales ({e.name or e}); se instalan con requirements-lab.txt, no con requirements.txt"}
    if not (Path(raiz) / geo.RUTA_AGEB.relative_to(RAIZ)).is_file():
        return {"estado": "no_disponible" if exigida else "omitida", "motivo": f"no están los polígonos {geo.RUTA_AGEB.name} en data/oro/"}
    try:
        ficha = geo.ejecutar(raiz=raiz, plata=plata_denue, fecha=fecha)
    except Exception as e:  # noqa: BLE001 - la etapa es posterior a la captura validada: se informa, no se oculta
        return {"estado": "error", "tipo": type(e).__name__, "mensaje": str(e)}
    return {"estado": "ok", "fecha_referencia": ficha["fecha_referencia"], "filas": ficha["filas"], "sha256_csv": ficha["sha256_csv"],
            "agebs_con_conteo_oculto": ficha["agebs_con_conteo_oculto"]}


def ejecutar(raiz: Path = RAIZ, ahora: "str | None" = None, geoespacial: str = "auto", fecha_geo: "str | None" = None) -> dict:
    ahora = ahora or datetime.now(timezone.utc).isoformat(timespec="seconds")
    r = rutas(raiz)
    cuar = Cuarentena(ahora)
    try:
        plata_d, sha = procesar_base70(r["base70"], cuar)
        plata_e = procesar_capturas(r["bronce_denue"], cuar)
        oro_m = o.construir_oro_mensual(plata_d, sha)
        oro_o = o.construir_oferta_hospedaje(plata_e)
        dim_t = j.construir_dim_tiempo(oro_m)
        dim_g = j.construir_dim_geografia(plata_d)
        dim_u = j.construir_dim_ubicacion_denue(plata_e)
        j.verificar_integridad(oro_m, dim_t, dim_g, dim_u, oro_o)
        corrida = id_corrida(sha, r["bronce_denue"])
    except ErrorPuertaCalidad as e:
        cuar.informativo["error_controlado"] = {"regla": e.regla, "mensaje": e.mensaje}
        ruta = r["cuarentena"] / f"resumen_fallida-{ahora.replace(':', '').replace('-', '')[:15]}.json"
        escribir_atomico(ruta, _json(cuar.resumen()))
        return {"estado": "error_controlado", "regla": e.regla, "mensaje": e.mensaje,
                "resumen": str(ruta.relative_to(raiz)) if raiz in ruta.parents else str(ruta)}

    # todo se calculó y validó: recién ahora se escribe (salidas atómicas, bronce intacto)
    csv_m, csv_o = csv_bytes(oro_m), csv_bytes(oro_o)
    meta_m = {"archivo": "manzanillo_ocupacion_mensual.csv", "filas": len(oro_m), "periodo_min": oro_m.periodo.iloc[0],
              "periodo_max": oro_m.periodo.iloc[-1], "sha256_csv": o.hash_bytes(csv_m), "sha256_bronce": sha,
              "version_contrato": VERSION_CONTRATO, "ejecucion": oro_m.ejecucion.iloc[0], "corrida": corrida,
              "fecha_proceso_utc": ahora, "definicion_objetivo": "100 x suma(ocupados residentes + no residentes) / suma(disponibles), "
              "categorias 2 a 5 estrellas de Manzanillo (cociente de sumas)", "atribucion": ATRIBUCION["datatur"]}
    meta_o = {"archivo": "manzanillo_oferta_hospedaje.csv", "filas": len(oro_o), "sha256_csv": o.hash_bytes(csv_o),
              "version_contrato": VERSION_CONTRATO, "version_contrato_oferta": VERSION_CONTRATO_OFERTA, "corrida": corrida, "fecha_proceso_utc": ahora,
              "nota": "contexto agregado por municipio, sin coordenadas ni CLEE; no se asigna ocupación a establecimientos",
              "privacidad": {"requisito": "RNF-PRI-03", "umbral_celda": UMBRAL_CELDA,
                             "regla": "las celdas con menos de 3 establecimientos no publican conteo ni personal (columna rango_establecimientos); "
                                      "supresión complementaria por captura para que no se recupere por diferencia con el total",
                             "celdas_suprimidas": int((oro_o["rango_establecimientos"] != "").sum()),
                             "celdas_con_conteo_exacto_menor_a_3": int((oro_o["establecimientos"].dropna() < UMBRAL_CELDA).sum()),
                             "limitacion": "el bronce publicado conserva los conteos exactos (docs/etica-datos.md); la regla rige para los productos del oro y el tablero"},
              "atribucion": ATRIBUCION["denue"]}
    escritos = {
        r["plata"] / "datatur_base70.csv": csv_bytes(plata_d),
        r["plata"] / "denue_establecimientos.csv": csv_bytes(plata_e),
        r["oro"] / "manzanillo_ocupacion_mensual.csv": csv_m,
        r["oro"] / "manzanillo_ocupacion_mensual.meta.json": _json(meta_m),
        r["oro"] / "manzanillo_oferta_hospedaje.csv": csv_o,
        r["oro"] / "manzanillo_oferta_hospedaje.meta.json": _json(meta_o),
        r["oro"] / "diccionario_datos.csv": csv_bytes(o.diccionario_df()),
        r["oro"] / "dim_tiempo.csv": csv_bytes(dim_t),
        r["oro"] / "dim_geografia.csv": csv_bytes(dim_g),
        r["oro"] / "dim_ubicacion_denue.csv": csv_bytes(dim_u),
    }
    for ruta, contenido in escritos.items():
        escribir_atomico(ruta, contenido)
    cuar_paths = cuar.escribir(r["cuarentena"], corrida)
    res = cuar.resumen()
    geo_res = etapa_geoespacial(raiz, plata_e, geoespacial, fecha_geo)
    geo_res["frescura"] = frescura_agregado(raiz)       # aviso si el mapa por AGEB quedó viejo (pipeline/frescura.py)
    m_filas = int(((plata_d["centro"] == CENTRO_OBJETIVO) & plata_d["categoria"].isin(CATEGORIAS_OBJETIVO)).sum())
    reduccion = {   # reducción de datos (rúbrica de E1): agregación categoría x mes -> mes, y selección de Manzanillo dentro de todo Base70
        "filas_plata_datatur": int(len(plata_d)), "filas_manzanillo_2_a_5_estrellas": m_filas, "filas_oro_mensual": int(len(oro_m)),
        "reduccion_pct_agregacion_categoria_mes": round(100 * (1 - len(oro_m) / m_filas), 2),
        "reduccion_pct_plata_a_oro": round(100 * (1 - len(oro_m) / len(plata_d)), 2),
        "se_pierde": "el detalle por categoría de estrellas y los demás destinos; los conteos se conservan por suma"}
    return {"estado": "ok", "corrida": corrida, "reduccion": reduccion, "geoespacial": geo_res,
            "plata": {"datatur_base70": len(plata_d), "denue_establecimientos": len(plata_e)},
            "oro": {"manzanillo_ocupacion_mensual": len(oro_m), "manzanillo_oferta_hospedaje": len(oro_o),
                    "dim_tiempo": len(dim_t), "dim_geografia": len(dim_g), "dim_ubicacion_denue": len(dim_u)},
            "calidad": res["fuentes"], "lotes_rechazados": res["lotes_rechazados"],
            "archivos": sorted(str(p.relative_to(raiz)).replace("\\", "/") for p in [*escritos, *cuar_paths])}


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--geoespacial", choices=("auto", "si", "no"), default="auto", help="etapa DENUE x AGEB (por omisión: auto)")
    ap.add_argument("--fecha-geo", default=None, help="captura de referencia de la etapa geoespacial (por omisión, la más reciente)")
    a = ap.parse_args(argv)
    try:
        res = ejecutar(geoespacial=a.geoespacial, fecha_geo=a.fecha_geo)
    except Exception as e:  # noqa: BLE001 - error inesperado: se informa sin ocultarlo
        print(json.dumps({"estado": "error_inesperado", "tipo": type(e).__name__, "mensaje": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2, default=str))
    if res["estado"] != "ok":
        return 2
    geo = res["geoespacial"]
    if (geo.get("frescura") or {}).get("vigente") is False:
        print(f"AVISO: {geo['frescura']['mensaje']}", file=sys.stderr)
    if geo["estado"] == "omitida":
        print(f"AVISO: etapa geoespacial omitida: {geo['motivo']}", file=sys.stderr)
    elif geo["estado"] in ("error", "no_disponible"):
        print(f"ERROR: etapa geoespacial {geo['estado']}: {geo.get('motivo') or geo.get('mensaje')}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
