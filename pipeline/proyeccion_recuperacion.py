"""Proyección diaria de recuperación de la disponibilidad de la captura (criterio del Sello TDL: «95 % en los últimos 14 días»).

NO es un resultado: es aritmética determinista sobre un ESCENARIO explícito. Solo biblioteca estándar; sin hora actual ni red.

Regla de la ventana (misma definición histórica de O1, aplicada a 14 días locales):
  * Ejecución válida = una ejecución de captura con resultado ``exito`` o ``fallo`` (bitácora + fallos de Actions sin línea, conciliados con
    ``pipeline.conciliacion_actions``). No cuentan ``omitida_duplicada`` ni las validaciones ``solo_validar``.
  * Día local = fecha en UTC-6 (Colima) del inicio de la ejecución.
  * La ventana del día D abarca los 14 días locales COMPLETOS D-13 a D; se evalúa al terminar el día D (con la captura de ese día ya registrada).
  * Tasa = éxitos / (éxitos + fallos) de las ejecuciones válidas de esos 14 días. Cumple si tasa >= 0.95.
  * Con una ejecución válida diaria, 95 % exige 0 fallos (13/14 = 92.86 %): un solo fallo en la ventana la incumple, y esa ventana tarda 14 días
    en dejar de contenerlo (un fallo el día F impide el cumplimiento hasta el día F + 14).

Los días hasta el corte (``--corte``) son REAL (datos de la bitácora y de Actions). Los posteriores son ESCENARIO: se agrega una captura programada
exitosa por día (una ejecución válida por día) salvo los fallos hipotéticos indicados. La captura de respaldo se omite si la de la mañana ya
capturó (``omitida_duplicada``), así que no suma ejecuciones válidas; solo recupera el día si la primera falló (el fallo sigue contando).

Uso: ``python -m pipeline.proyeccion_recuperacion [--bitacora RUTA] [--actions RUTA] [--corte AAAA-MM-DD] [--salida RUTA]``.
"""
from __future__ import annotations

import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .config import RAIZ
from .conciliacion_actions import cargar_actions, conciliar

UTC_MENOS_6 = timezone(timedelta(hours=-6))
BITACORA = RAIZ / "calidad" / "bitacora_capturas.jsonl"
ACTIONS = RAIZ / "calidad" / "ejecuciones_actions.json"
SALIDA = RAIZ / "calidad" / "proyeccion_recuperacion.json"
CORTE = date(2026, 11, 30)
OBJETIVO = 0.95
DIAS = 14
LIMITE_DIAS = 120   # tope de seguridad del escenario
ESCENARIO = "una captura programada exitosa por día, sin fallos, desde el 2026-12-01 (una ejecución válida por día)"
ADVERTENCIA = ("PROYECCIÓN CONDICIONADA, NO UN RESULTADO. Las filas ESCENARIO no son mediciones: suponen capturas que aún no ocurren. "
               "La corrección necesita ejecuciones programadas reales que la confirmen; el criterio sigue NO CUMPLE hasta entonces.")


def dia_local(inicio_utc: str) -> date:
    return datetime.fromisoformat(inicio_utc.replace("Z", "+00:00")).astimezone(UTC_MENOS_6).date()


def ejecuciones_validas(filas: list[dict], runs: list[dict], corte: date = CORTE, incluir_manuales: bool = True) -> list[dict]:
    """Ejecuciones válidas conciliadas hasta el día local ``corte`` (inclusive): ``{"dia": date, "resultado": "exito"|"fallo", "disparador": str}``."""
    todas, _ = conciliar(filas, runs)
    out = []
    for f in todas:
        if f.get("resultado") not in ("exito", "fallo"):
            continue
        d = dia_local(f["inicio_utc"])
        if d > corte or (not incluir_manuales and f.get("disparador") == "workflow_dispatch"):
            continue
        out.append({"dia": d, "resultado": f["resultado"], "disparador": f.get("disparador")})
    return out


def ventana(ejecs: list[dict], fin: date, dias: int = DIAS) -> dict:
    """Ejecuciones válidas de los ``dias`` días locales completos que terminan en ``fin``."""
    w = [e for e in ejecs if fin - timedelta(days=dias - 1) <= e["dia"] <= fin]
    ex = sum(e["resultado"] == "exito" for e in w)
    return {"validas": len(w), "exitos": ex, "fallos": len(w) - ex, "tasa": None if not w else round(ex / len(w), 4)}


def proyectar(reales: list[dict], corte: date = CORTE, fallos_futuros: dict | None = None, objetivo: float = OBJETIVO, dias: int = DIAS) -> dict:
    """Tabla diaria desde ``corte`` hasta el primer día cuya ventana cumple ``objetivo``.

    ``fallos_futuros``: ``{fecha: "fallo" | "fallo_recuperado"}``; el segundo añade una captura de respaldo exitosa el mismo día (el fallo sigue contando).
    Cada día sin entrada recibe una captura exitosa (el ESCENARIO). Las ejecuciones reales posteriores al corte se ignoran.
    """
    fallos_futuros = fallos_futuros or {}
    ejecs = [e for e in reales if e["dia"] <= corte]
    tabla, cumple_el = [], None
    dia = corte
    while (dia - corte).days <= LIMITE_DIAS:
        real = dia <= corte
        if not real:
            tipo = fallos_futuros.get(dia)
            if tipo is None:
                ejecs.append({"dia": dia, "resultado": "exito", "disparador": "schedule"})
            else:
                ejecs.append({"dia": dia, "resultado": "fallo", "disparador": "schedule"})
                if tipo == "fallo_recuperado":
                    ejecs.append({"dia": dia, "resultado": "exito", "disparador": "schedule"})
        w = ventana(ejecs, dia, dias)
        cumple = w["tasa"] is not None and w["tasa"] >= objetivo
        tabla.append({"fecha": dia.isoformat(), "tipo": "REAL" if real else "ESCENARIO", "ejecuciones_validas": w["validas"],
                      "exitos": w["exitos"], "fallos": w["fallos"], "tasa": w["tasa"], "cumple": cumple})
        if cumple:
            cumple_el = dia.isoformat()
            break
        dia += timedelta(days=1)
    return {"tabla": tabla, "fecha_cumplimiento": cumple_el}


def _leer(bitacora: Path, actions: Path) -> tuple[list[dict], list[dict]]:
    filas = [json.loads(x) for x in Path(bitacora).read_text(encoding="utf-8").splitlines() if x.strip()]
    return filas, cargar_actions(Path(actions))


def _ultimo_fallo(ejecs: list[dict]) -> str | None:
    fs = [e["dia"] for e in ejecs if e["resultado"] == "fallo"]
    return max(fs).isoformat() if fs else None


def construir(bitacora: Path = BITACORA, actions: Path = ACTIONS, corte: date = CORTE) -> dict:
    """Documento completo (determinista: depende solo de los archivos de entrada y del corte)."""
    filas, runs = _leer(bitacora, actions)
    reales = ejecuciones_validas(filas, runs, corte)
    sin_manuales = ejecuciones_validas(filas, runs, corte, incluir_manuales=False)
    primero = corte + timedelta(days=1)
    base = proyectar(reales, corte)
    fallo1 = proyectar(reales, corte, {primero: "fallo"})
    recup = proyectar(reales, corte, {primero: "fallo_recuperado"})
    sinman = proyectar(sin_manuales, corte)
    return {
        "advertencia": ADVERTENCIA,
        "corte": corte.isoformat(),
        "regla": {"ventana_dias_locales_completos": DIAS, "objetivo": OBJETIVO, "zona_horaria": "UTC-6 (Colima)",
                  "formula": "éxitos / (éxitos + fallos) de las ejecuciones válidas de los 14 días locales D-13..D, evaluada al terminar el día D; "
                             "sin omitidas por duplicado ni validaciones solo_validar; fallos de Actions sin línea de bitácora incluidos"},
        "escenario": ESCENARIO,
        "ultimo_fallo_real": _ultimo_fallo(reales),
        "fecha_cumplimiento_escenario": base["fecha_cumplimiento"],
        "tabla": base["tabla"],
        "variantes": {
            "con_captura_de_respaldo": {"supuesto": "la captura de respaldo se omite si ya hay captura: no suma ejecuciones válidas; la fecha no cambia",
                                        "fecha_cumplimiento": base["fecha_cumplimiento"]},
            "un_fallo_el_primer_dia_del_escenario": {"supuesto": f"la única ejecución del {primero.isoformat()} falla; el resto, exitosas",
                                                     "fecha_cumplimiento": fallo1["fecha_cumplimiento"], "tabla": fallo1["tabla"]},
            "un_fallo_el_primer_dia_recuperado_por_el_respaldo": {"supuesto": f"la captura de la mañana del {primero.isoformat()} falla y el respaldo recupera el día; "
                                                                              "el fallo sigue contando",
                                                                  "fecha_cumplimiento": recup["fecha_cumplimiento"]},
            "sin_ejecuciones_manuales": {"supuesto": "se excluyen las ejecuciones manuales (workflow_dispatch) de los datos reales",
                                         "ventana_real_al_corte": ventana(sin_manuales, corte), "fecha_cumplimiento": sinman["fecha_cumplimiento"]},
        },
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Proyección diaria de recuperación de la disponibilidad (escenario, no resultado).")
    p.add_argument("--bitacora", type=Path, default=BITACORA)
    p.add_argument("--actions", type=Path, default=ACTIONS)
    p.add_argument("--corte", type=date.fromisoformat, default=CORTE)
    p.add_argument("--salida", type=Path, default=SALIDA)
    a = p.parse_args(argv)
    doc = construir(a.bitacora, a.actions, a.corte)
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    a.salida.write_text(json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=False) + "\n", encoding="utf-8", newline="\n")
    print(f"Proyección escrita en {a.salida}: cumplimiento en el escenario el {doc['fecha_cumplimiento_escenario']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
