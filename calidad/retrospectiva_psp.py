"""Retrospectiva PSP de E3 a partir de los registros individuales de tiempo y defectos (solo lectura).

Uso:  python -m calidad.retrospectiva_psp [--escribir]   (o: python calidad/retrospectiva_psp.py --escribir)

Determinista: no usa reloj ni azar; con los mismos CSV produce los mismos bytes. Solo biblioteca estándar.
Lee calidad/tiempo-integrante-{a,b}.csv, calidad/tiempo-mejoras-e1-integrante-a.csv (mejoras de E1 de A) y
calidad/defectos-integrante-{a,b}.csv. NO modifica ningún CSV.

Reglas (declaradas, no ocultas):
- Etapa de una fila: la etiqueta [E1], [E2], [E3] o [MEJORA E1] de la actividad/descripción; [PROTOTIPO] y [DEFINITIVO] son E0.
  Sin etiqueta: fecha <= 2026-11-11 -> E0; si no -> E1 (las filas sin etiqueta de E1 llevan fechas 2026-11-12 y 2026-11-13).
- Tipo de medición del tiempo: «medido» (hay inicio y fin: minutos = fin - inicio - interrupción), «estimado retrospectivo»
  (solo minutos_estimados) o «pendiente» (sin minutos). Las estimaciones retrospectivas NO son mediciones.
- Exactitud de estimaciones: requiere pares (minutos estimados antes, minutos reales). Ninguna fila tiene ambos; si algún día
  una fila trae inicio/fin y minutos_estimados, el script calcula el error relativo; hoy el resultado es «no calculable».
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAL = RAIZ / "calidad"
SALIDA_JSON = CAL / "retrospectiva_psp_e3.json"
ETAPAS = ["E0", "E1", "E2", "E3"]
FASES = ["planeacion", "diseno", "codigo", "revision", "pruebas", "documentacion", "entrevista"]
CORTE_E0 = date(2026, 11, 11)
_ETIQUETA = re.compile(r"\[(PROTOTIPO|DEFINITIVO|E1|E2|E3|MEJORA E1)\]")
_ETAPA_DE = {"PROTOTIPO": "E0", "DEFINITIVO": "E0", "E1": "E1", "MEJORA E1": "E1", "E2": "E2", "E3": "E3"}


def _leer(ruta: Path) -> list[dict]:
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def etapa_de(texto: str, fecha: str) -> str:
    """Etapa por etiqueta y, si no la hay, por fecha (regla del encabezado)."""
    m = _ETIQUETA.search(texto)
    if m:
        return _ETAPA_DE[m.group(1)]
    return "E0" if date.fromisoformat(fecha) <= CORTE_E0 else "E1"


def _min_dia(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def minutos_medidos(fila: dict) -> int | None:
    """Minutos de una fila con inicio y fin reales (cruza medianoche si fin < inicio); None si no hay horario."""
    if not (fila.get("inicio") and fila.get("fin")):
        return None
    d = _min_dia(fila["fin"]) - _min_dia(fila["inicio"])
    if d < 0:
        d += 24 * 60
    return d - int(fila.get("interrupcion_min") or 0)


def _entero(valor: str | None) -> int | None:
    return int(valor) if valor not in (None, "") else None


def clasificar_tiempo(fila: dict) -> tuple[str, int | None]:
    """(tipo, minutos): medido, estimado_retrospectivo o pendiente."""
    medido = minutos_medidos(fila)
    if medido is not None:
        return "medido", medido
    est = _entero(fila.get("minutos_estimados"))
    if est is not None:
        return "estimado_retrospectivo", est
    return "pendiente", None


def resumen_tiempo(filas: list[dict]) -> dict:
    por_etapa: dict[str, dict] = {}
    pares_error: list[dict] = []
    for e in ETAPAS:
        sel = [f for f in filas if etapa_de(f["actividad"], f["fecha"]) == e]
        tipos = [clasificar_tiempo(f) for f in sel]
        por_fase: Counter = Counter()
        for f, (t, m) in zip(sel, tipos):
            if m is not None:
                por_fase[f["fase"]] += m
        fechas = sorted(f["fecha"] for f in sel)
        por_etapa[e] = {
            "filas": len(sel),
            "fecha_min": fechas[0] if fechas else None,
            "fecha_max": fechas[-1] if fechas else None,
            "filas_medidas": sum(1 for t, _ in tipos if t == "medido"),
            "filas_estimadas_retrospectivas": sum(1 for t, _ in tipos if t == "estimado_retrospectivo"),
            "filas_pendientes": sum(1 for t, _ in tipos if t == "pendiente"),
            "minutos_medidos": sum(m for t, m in tipos if t == "medido"),
            "minutos_estimados_retrospectivos": sum(m for t, m in tipos if t == "estimado_retrospectivo"),
            "minutos_por_fase": {k: por_fase[k] for k in FASES if por_fase[k]},
        }
    for f in filas:
        real = minutos_medidos(f)
        est = _entero(f.get("minutos_estimados"))
        if real is not None and est is not None and real > 0:
            pares_error.append({"fecha": f["fecha"], "estimado": est, "real": real,
                                "error_relativo": round((est - real) / real, 4)})
    return {"por_etapa": por_etapa, "pares_estimado_vs_real": pares_error,
            "exactitud_de_estimaciones": ("calculable" if pares_error else "no_calculable: ninguna fila tiene a la vez "
                                          "una estimacion previa y un tiempo medido")}


def resumen_defectos(filas: list[dict]) -> dict:
    por_etapa: dict[str, dict] = {}
    for e in ETAPAS:
        sel = [f for f in filas if etapa_de(f["descripcion"], f["fecha"]) == e]
        intro = Counter(f["fase_introducido"] for f in sel)
        elim = Counter(f["fase_eliminado"] for f in sel)
        con_min = [f for f in sel if f["minutos_correccion"] != ""]
        n_rev, n_pru = elim["revision"], elim["pruebas"]
        fechas = sorted(f["fecha"] for f in sel)
        por_etapa[e] = {
            "defectos": len(sel),
            "numeros": [int(f["numero"]) for f in sel],
            "fecha_min": fechas[0] if fechas else None,
            "fecha_max": fechas[-1] if fechas else None,
            "inyectados_por_fase": {k: intro[k] for k in FASES if intro[k]},
            "eliminados_por_fase": {k: elim[k] for k in FASES if elim[k]},
            "por_tipo": dict(sorted(Counter(f["tipo"] for f in sel).items())),
            "eliminados_en_revision": n_rev,
            "eliminados_en_pruebas": n_pru,
            "proporcion_revision_vs_pruebas": round(n_rev / (n_rev + n_pru), 4) if (n_rev + n_pru) else None,
            "eliminados_en_la_misma_fase": sum(1 for f in sel if f["fase_introducido"] == f["fase_eliminado"]),
            "con_minutos_de_correccion": len(con_min),
            "sin_minutos_de_correccion": len(sel) - len(con_min),
            "minutos_de_correccion": sum(int(f["minutos_correccion"]) for f in con_min),
        }
    total_rev = sum(d["eliminados_en_revision"] for d in por_etapa.values())
    total_pru = sum(d["eliminados_en_pruebas"] for d in por_etapa.values())
    return {"por_etapa": por_etapa, "total": len(filas),
            "proporcion_revision_vs_pruebas_total": round(total_rev / (total_rev + total_pru), 4)
            if (total_rev + total_pru) else None}


def _densidad(res_t: dict, res_d: dict) -> dict:
    """Defectos por hora de trabajo por etapa. Indicativa: mezcla tiempo medido y estimado; ver «tipo_de_tiempo»."""
    out = {}
    for e in ETAPAS:
        t, d = res_t["por_etapa"][e], res_d["por_etapa"][e]
        minutos = t["minutos_medidos"] + t["minutos_estimados_retrospectivos"]
        if minutos == 0:
            out[e] = {"defectos_por_hora": None, "motivo": "sin minutos registrados"}
            continue
        if d["defectos"] == 0:
            out[e] = {"defectos_por_hora": None, "motivo": "sin defectos registrados en la etapa", "minutos": minutos}
            continue
        tipo =("medido" if t["minutos_estimados_retrospectivos"] == 0 else
                "estimado_retrospectivo" if t["minutos_medidos"] == 0 else "mixto")
        out[e] = {"defectos_por_hora": round(d["defectos"] / (minutos / 60), 3), "minutos": minutos,
                  "tipo_de_tiempo": tipo}
    return out


def persona(ruta_tiempo: list[Path], ruta_defectos: Path) -> dict:
    filas_t = [f for r in ruta_tiempo for f in _leer(r)]
    filas_d = _leer(ruta_defectos)
    t, d = resumen_tiempo(filas_t), resumen_defectos(filas_d)
    return {"tiempo": t, "defectos": d, "densidad_defectos_por_hora": _densidad(t, d)}


def defecto(filas: list[dict], numero: int) -> dict | None:
    for f in filas:
        if int(f["numero"]) == numero:
            return {k: f[k] for k in ("numero", "fecha", "tipo", "fase_introducido", "fase_eliminado",
                                      "minutos_correccion", "descripcion")}
    return None


LIMITACIONES = [
    "El tiempo de A (E0 a E3) es estimado retrospectivo o pendiente: no hay una sola fila cronometrada; no son mediciones.",
    "El tiempo de B es medido (inicio y fin) en E1 y E2, salvo las 9 filas de E0 (633 min, estimadas) y la revision conjunta "
    "de E2 (45 min, aproximada); casi todas las filas medidas se declaran asistidas por Claude Code, asi que son minutos de "
    "sesion con la herramienta, no esfuerzo humano exclusivo, y no son comparables con los de A.",
    "B no tiene defectos registrados en E0 (el registro de defectos de B empieza el 2026-11-12): un cero "
    "es ausencia de registro, no evidencia de ausencia de defectos.",
    "Ninguna fila tiene estimacion previa y tiempo real a la vez: la exactitud de las estimaciones no se puede calcular.",
    "Las muestras son pequenas (14 a 49 defectos por persona) y desiguales entre etapas; las proporciones no son "
    "significativas estadisticamente y no se extrapolan.",
    "A no registra minutos de correccion en los defectos 29 a 36 (E2) ni 44 a 49 (E3); los defectos 37 a 43 llevan 110 min estimados dentro de los 300 de E3, "
    "y los 440 min de los defectos 1 a 28 son estimaciones retrospectivas.",
    "Los 410 min de E3 de A son estimaciones retrospectivas de A (300 min confirmados el 2026-11-30 y 110 min de siete actividades posteriores confirmados despues, sin solape verificable con los primeros mas alla de lo declarado por A); no son cronometraje ni incluyen el tiempo de ejecucion autonoma de los agentes de IA.",
    "No hay fase de compilacion en el registro: el rendimiento PSP clasico (yield de fase) no se calcula; se informa la "
    "proporcion de defectos eliminados en revision frente a pruebas.",
    "No se calcula densidad por KLOC: el registro no asocia defectos a lineas de codigo; contar lineas de Git mezclaria "
    "documentacion, datos y codigo.",
    "La asignacion de etapa de las filas sin etiqueta usa la fecha (regla del encabezado); la fecha de E1 de A es la del commit.",
    "Los registros de A y B no son comparables en rigor: criterios de severidad y granularidad de filas distintos.",
]


def construir(cal: Path = CAL) -> dict:
    a = persona([cal / "tiempo-integrante-a.csv", cal / "tiempo-mejoras-e1-integrante-a.csv"],
                cal / "defectos-integrante-a.csv")
    b = persona([cal / "tiempo-integrante-b.csv"], cal / "defectos-integrante-b.csv")
    return {
        "fuentes": ["calidad/tiempo-integrante-a.csv", "calidad/tiempo-mejoras-e1-integrante-a.csv",
                    "calidad/tiempo-integrante-b.csv", "calidad/defectos-integrante-a.csv",
                    "calidad/defectos-integrante-b.csv"],
        "integrante_a": a,
        "integrante_b": b,
        "defecto_37_de_a": defecto(_leer(cal / "defectos-integrante-a.csv"), 37),
        "limitaciones": LIMITACIONES,
    }


def serializar(datos: dict) -> str:
    return json.dumps(datos, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--escribir", action="store_true", help="escribe calidad/retrospectiva_psp_e3.json (si no, lo imprime)")
    args = p.parse_args(argv)
    texto = serializar(construir())
    if args.escribir:
        with open(SALIDA_JSON, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
    else:
        sys.stdout.buffer.write(texto.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
