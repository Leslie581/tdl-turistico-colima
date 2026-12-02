"""Incorpora al repositorio el artefacto de una ejecución real de ``piloto-denue-ampliado`` SOLO si supera sus controles.

    python -m pipeline.incorporar_ampliado RUTA_DEL_ARTEFACTO_DESCOMPRIMIDO

Controles (si uno falla, no se escribe nada):
  * la última línea de ``calidad/bitacora_ampliado.jsonl`` del artefacto es un éxito de la misma ejecución que la ficha;
  * en los conjuntos por AGEB, la puerta frente a ``Cuantificar`` pasó y todas las solicitudes respondieron HTTP 200;
  * el SHA-256 del CSV coincide con su ficha y el CSV pasa la puerta de privacidad (ningún conteo exacto menor a 3);
  * un total por clase solo se versiona si, con él, cada celda suprimida de la clase admite al menos 2 valores (fuerza bruta).

Escribe ``data/ampliado/ecosistema_turistico_ageb.csv`` + ``procedencia.json`` (conjuntos ``viajes`` y ``servicios``) o
``data/ampliado/comparacion_municipios.csv`` + ``procedencia_municipios.json`` (conjunto ``municipios``). La ficha y la bitácora completas
(con conteos exactos) se quedan en el artefacto de GitHub Actions: no se versionan.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

from extractores.captura_denue_ampliado import ARCHIVO_AGREGADO, ARCHIVO_MUNICIPIOS, GRUPO_DE_CLASE
from .config import RAIZ, UMBRAL_CELDA
from .exportar_web import _alcance_cuenta, valores_factibles

DESTINO = Path("data/ampliado")


class ArtefactoRechazado(Exception):
    pass


def _exigir(cond: bool, msg: str) -> None:
    if not cond:
        raise ArtefactoRechazado(msg)


def _ultima_bitacora(art: Path) -> dict:
    ruta = art / "calidad" / "bitacora_ampliado.jsonl"
    _exigir(ruta.is_file(), "el artefacto no trae calidad/bitacora_ampliado.jsonl")
    lineas = [x for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]
    _exigir(bool(lineas), "bitácora vacía")
    return json.loads(lineas[-1])


def _csv_verificado(art: Path, nombre: str) -> tuple[Path, dict, pd.DataFrame]:
    csv = art / "data" / "ampliado" / nombre
    meta = Path(str(csv) + ".meta.json")
    _exigir(csv.is_file() and meta.is_file(), f"falta {nombre} o su ficha")
    ficha = json.loads(meta.read_text(encoding="utf-8"))
    _exigir(hashlib.sha256(csv.read_bytes()).hexdigest() == ficha["sha256"], f"{nombre}: el SHA-256 no coincide con la ficha")
    df = pd.read_csv(csv, dtype=str, keep_default_na=False)
    exactos = pd.to_numeric(df.n_establecimientos[df.n_establecimientos != ""])
    _exigir(not ((exactos > 0) & (exactos < UMBRAL_CELDA)).any(), f"{nombre}: conteo exacto menor a {UMBRAL_CELDA}")
    return csv, ficha, df


def procedencia_por_agebs(bit: dict, ficha: dict, df: pd.DataFrame) -> dict:
    _exigir(bit.get("puerta_cuantificar", {}).get("ok") is True, "la puerta frente a Cuantificar no pasó")
    _exigir(all(s.get("estado") == 200 for s in bit.get("solicitudes", [])) and bit.get("solicitudes"), "alguna solicitud no respondió 200")
    totales = ficha["cuantificar_por_clase"]
    nombres = {**ficha["clases"], **ficha.get("evaluada_sin_descargar", {})}
    clases = {}
    for scian, nombre in sorted(nombres.items()):
        g = df[df.scian_clase == scian]
        celdas = [{"cvegeo": str(i), "n_establecimientos": int(r.n_establecimientos) if r.n_establecimientos else None, "rango": r.rango or "0"}
                  for i, r in enumerate(g.itertuples())]
        total = int(totales.get(scian, 0))
        lo = sum(c["n_establecimientos"] if c["n_establecimientos"] is not None else _alcance_cuenta(c["rango"])[0] for c in celdas)
        hi = sum(c["n_establecimientos"] if c["n_establecimientos"] is not None else _alcance_cuenta(c["rango"])[1] for c in celdas)
        _exigir(lo <= total <= hi or (not celdas and total == 0), f"{scian}: el total de Cuantificar no es compatible con el agregado")
        publicable = total == 0 or (0 < total and total >= UMBRAL_CELDA and all(len(v) >= 2 for v in valores_factibles(celdas, total).values()))
        clases[scian] = {"nombre": nombre, "grupo": ficha.get("grupos", {}).get(scian, GRUPO_DE_CLASE.get(scian, "otros")),
                         "total": total if publicable else None}
        if not publicable:
            clases[scian]["motivo_total"] = "No se versiona: el total exacto permitiría recuperar una celda protegida (RNF-PRI-03)."
    return clases


def incorporar(art: Path, raiz: Path = RAIZ) -> Path:
    art = Path(art)
    bit = _ultima_bitacora(art)
    _exigir(bit.get("resultado") == "exito", f"la ejecución no terminó en éxito: {bit.get('error')}")
    destino = Path(raiz) / DESTINO
    destino.mkdir(parents=True, exist_ok=True)
    conjunto = bit.get("conjunto", "viajes")
    comunes = {"fuente": "INEGI, DENUE (API de consulta); agregado del equipo", "flujo": "piloto-denue-ampliado (GitHub Actions)",
               "github_run_id": str(bit.get("github_run_id")), "ejecucion": bit["ejecucion"], "conjunto": conjunto}
    if conjunto == "municipios":
        csv, ficha, df = _csv_verificado(art, ARCHIVO_MUNICIPIOS)
        _exigir(ficha["ejecucion"] == bit["ejecucion"], "la ficha no corresponde a la última ejecución de la bitácora")
        _exigir(all(s.get("estado") == 200 for s in bit.get("solicitudes", [])), "alguna solicitud no respondió 200")
        shutil.copyfile(csv, destino / ARCHIVO_MUNICIPIOS)
        proc = {**comunes, "archivo": ARCHIVO_MUNICIPIOS, "fecha_referencia": ficha["fecha_referencia"], "sha256_csv": ficha["sha256"],
                "actividades": ficha["actividades"], "controles": {"solicitudes_http_200": len(bit["solicitudes"]), "resultado": "exito"}}
        salida = destino / "procedencia_municipios.json"
    else:
        csv, ficha, df = _csv_verificado(art, ARCHIVO_AGREGADO)
        _exigir(ficha["ejecucion"] == bit["ejecucion"], "la ficha no corresponde a la última ejecución de la bitácora")
        clases = procedencia_por_agebs(bit, ficha, df)
        shutil.copyfile(csv, destino / ARCHIVO_AGREGADO)
        ctl = bit.get("control_registros", {})
        proc = {**comunes, "archivo": ARCHIVO_AGREGADO, "fecha_referencia": ficha["fecha_referencia"], "municipio": ficha["municipio"],
                "sha256_csv": ficha["sha256"], "clases": clases,
                "controles": {"solicitudes_http_200": len(bit["solicitudes"]), "puerta_cuantificar_ok": True,
                              "duplicados": sum(int(v.get("duplicados", 0)) for v in ctl.values()),
                              "clase_inconsistente": sum(int(v.get("clase_inconsistente", 0)) for v in ctl.values()), "resultado": "exito"},
                "nota": "Los conteos exactos por clase solo se versionan cuando no permiten reconstruir celdas con 1 o 2 establecimientos; "
                        "la ficha y la bitácora completas quedan en el artefacto de GitHub Actions."}
        salida = destino / "procedencia.json"
    salida.write_text(json.dumps(proc, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return salida


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("artefacto", type=Path)
    a = ap.parse_args(argv)
    try:
        print(f"incorporado: {incorporar(a.artefacto)}")
    except ArtefactoRechazado as e:
        print(f"RECHAZADO: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
