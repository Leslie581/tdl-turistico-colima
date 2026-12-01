"""Publicación segura de datos (E4): bronce -> plata -> oro con puerta de calidad y reversión.

    python -m pipeline.publicar [--raiz RUTA] [--geoespacial {auto,si,no}]

Envuelve a ``pipeline.ejecutar`` para el flujo ``actualizar-datos.yml``. Garantías:
  * Si la puerta de calidad falla (la del orquestador o la comprobación posterior de cuentas y privacidad RNF-PRI-03),
    ``data/plata``, ``data/oro`` y ``data/cuarentena`` quedan IDÉNTICOS byte a byte a como estaban: se conserva la última
    publicación válida. El resumen de la falla se devuelve en el resultado (no se deja archivo que pueda confirmarse).
  * Idempotencia: si lo único que cambió es la hora de la corrida (``fecha_proceso_utc``), se restaura el archivo anterior;
    sin datos nuevos no queda ningún cambio y el flujo no confirma nada (no duplica commits).
  * Nunca modifica ``data/bronce/``.

Códigos de salida: 0 = publicado o sin cambios; 2 = la puerta de calidad impide publicar; 1 = error inesperado.
Con ``GITHUB_STEP_SUMMARY`` y ``GITHUB_OUTPUT`` definidos (Actions) escribe el resumen y ``hay_cambios=true|false``.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pandas as pd

from . import ejecutar as ej
from .config import RAIZ, UMBRAL_CELDA, rutas

CARPETAS = ("data/plata", "data/oro", "data/cuarentena")
VOLATIL = "fecha_proceso_utc"     # hora de la corrida: no es un cambio de datos


def _instantanea(raiz: Path) -> dict[str, bytes]:
    out = {}
    for c in CARPETAS:
        base = raiz / c
        if base.is_dir():
            for p in sorted(base.rglob("*")):
                if p.is_file():
                    out[p.relative_to(raiz).as_posix()] = p.read_bytes()
    return out


def _restaurar(raiz: Path, antes: dict[str, bytes]) -> None:
    """Deja las carpetas exactamente como en la instantánea (reescribe lo distinto, borra lo nuevo)."""
    actual = _instantanea(raiz)
    for rel in actual.keys() - antes.keys():
        (raiz / rel).unlink()
    for rel, contenido in antes.items():
        if actual.get(rel) != contenido:
            (raiz / rel).write_bytes(contenido)
    for c in CARPETAS:      # carpetas que quedaron vacías por la reversión (p. ej. data/cuarentena/<fuente>/<corrida>/)
        base = raiz / c
        if base.is_dir():
            for d in sorted((p for p in base.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
                if not any(d.iterdir()):
                    d.rmdir()


def _sin_volatil(valor):
    if isinstance(valor, dict):
        return {k: _sin_volatil(v) for k, v in valor.items() if k != VOLATIL}
    if isinstance(valor, list):
        return [_sin_volatil(v) for v in valor]
    return valor


def _equivalentes(ruta: str, a: bytes, b: bytes) -> bool:
    """¿Difieren solo en la hora de la corrida?"""
    if a == b:
        return True
    try:
        if ruta.endswith(".json"):
            return _sin_volatil(json.loads(a)) == _sin_volatil(json.loads(b))
        if ruta.endswith(".csv") and ruta.startswith("data/cuarentena/"):
            da, db = (pd.read_csv(io.BytesIO(x), dtype=str, keep_default_na=False) for x in (a, b))
            return da.drop(columns=[VOLATIL], errors="ignore").equals(db.drop(columns=[VOLATIL], errors="ignore"))
    except (ValueError, UnicodeDecodeError):
        return False
    return False


def comprobar_salida(raiz: Path, res: dict) -> list[str]:
    """Comprobación posterior a la corrida: cuentas de la puerta y privacidad de la oferta (RNF-PRI-03). Devuelve los problemas."""
    problemas = []
    for fuente, c in res["calidad"].items():
        if c["leidos"] != c["aceptados"] + c["rechazados"]:
            problemas.append(f"{fuente}: leídos ({c['leidos']}) != aceptados ({c['aceptados']}) + rechazados ({c['rechazados']})")
        if c["leidos"] <= 0 or c["aceptados"] <= 0:
            problemas.append(f"{fuente}: sin registros aceptados ({c['aceptados']} de {c['leidos']} leídos); no se publica un resultado vacío")
    if not res["oro"]["manzanillo_oferta_hospedaje"]:
        problemas.append("la oferta de hospedaje quedó vacía")
    oro = rutas(raiz)["oro"]
    oferta = pd.read_csv(oro / "manzanillo_oferta_hospedaje.csv")
    meta = json.loads((oro / "manzanillo_oferta_hospedaje.meta.json").read_text(encoding="utf-8"))
    if (oferta["establecimientos"].dropna() < UMBRAL_CELDA).any() or meta["privacidad"]["celdas_con_conteo_exacto_menor_a_3"] != 0:
        problemas.append(f"RNF-PRI-03: la oferta publica conteos exactos menores a {UMBRAL_CELDA}")
    if {"clee", "latitud", "longitud"} & set(oferta.columns.str.lower()):
        problemas.append("RNF-PRI-03: la oferta trae columnas de establecimientos individuales")
    return problemas


def publicar(raiz: Path = RAIZ, geoespacial: str = "no", ahora: "str | None" = None) -> dict:
    raiz = Path(raiz)
    antes = _instantanea(raiz)
    puerta_estado, detalle, res = "ok", {}, None
    try:
        res = ej.ejecutar(raiz=raiz, ahora=ahora, geoespacial=geoespacial)
        if res["estado"] != "ok":
            puerta_estado, detalle = "rechazada", {"regla": res.get("regla"), "mensaje": res.get("mensaje")}
        elif (problemas := comprobar_salida(raiz, res)):
            puerta_estado, detalle = "rechazada", {"regla": "POST-PUBLICACION", "mensaje": " | ".join(problemas)}
        elif res["geoespacial"]["estado"] in ("error", "no_disponible"):
            puerta_estado, detalle = "rechazada", {"regla": "GEOESPACIAL", "mensaje": str(res["geoespacial"])}
    except Exception as e:  # noqa: BLE001 - se revierte y se informa; nunca se publica una salida a medias
        puerta_estado, detalle = "error_inesperado", {"regla": "INESPERADO", "mensaje": f"{type(e).__name__}: {e}"}
    if puerta_estado != "ok":
        _restaurar(raiz, antes)
        return {"estado": puerta_estado, "puerta": detalle, "cambios": [], "conservada_ultima_publicacion_valida": True}

    despues = _instantanea(raiz)
    for rel, nuevo in despues.items():     # idempotencia: solo cambió la hora de la corrida
        if rel in antes and _equivalentes(rel, antes[rel], nuevo):
            if antes[rel] != nuevo:
                (raiz / rel).write_bytes(antes[rel])
    despues = _instantanea(raiz)
    cambios = sorted(rel for rel, v in despues.items() if antes.get(rel) != v)
    return {"estado": "publicado" if cambios else "sin_cambios", "puerta": {"calidad": res["calidad"], "lotes_rechazados": res["lotes_rechazados"],
            "corrida": res["corrida"], "plata": res["plata"], "oro": res["oro"]}, "cambios": cambios,
            "conservada_ultima_publicacion_valida": False}


def resumen_markdown(r: dict) -> str:
    L = ["## Actualización de datos (plata y oro)", f"**Resultado: {r['estado']}**"]
    p = r["puerta"]
    if r["estado"] in ("publicado", "sin_cambios"):
        L += [f"Corrida de datos: `{p['corrida']}` · lotes rechazados: {len(p['lotes_rechazados'])}", "",
              "| Fuente | Leídos | Aceptados | Rechazados |", "|---|---|---|---|"]
        L += [f"| {f} | {c['leidos']} | {c['aceptados']} | {c['rechazados']} |" for f, c in p["calidad"].items()]
        L += ["", "Privacidad RNF-PRI-03 en la oferta: sin conteos exactos menores a 3 ni columnas individuales.",
              f"Archivos con cambios: {len(r['cambios'])}" + ("" if r["cambios"] else " (sin datos nuevos: no se confirma nada)")]
        L += [f"- `{c}`" for c in r["cambios"]]
    else:
        L += [f"**La puerta de calidad impidió publicar.** Regla `{p.get('regla')}`: {p.get('mensaje')}",
              "Se conserva la última publicación válida: `data/plata`, `data/oro` y `data/cuarentena` no se modificaron."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raiz", default=str(RAIZ))
    ap.add_argument("--geoespacial", choices=("auto", "si", "no"), default="no")
    a = ap.parse_args(argv)
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            r = publicar(Path(a.raiz), a.geoespacial)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"estado": "error_inesperado", "mensaje": f"{type(e).__name__}: {e}"}, ensure_ascii=False))
        return 1
    print(json.dumps(r, ensure_ascii=False, indent=2, default=str))
    md = resumen_markdown(r)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(md)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"hay_cambios={'true' if r['cambios'] else 'false'}\nestado={r['estado']}\n")
    return 0 if r["estado"] in ("publicado", "sin_cambios") else (2 if r["estado"] == "rechazada" else 1)


if __name__ == "__main__":
    sys.exit(main())
