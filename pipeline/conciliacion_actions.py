"""Conciliación de la bitácora de capturas con las ejecuciones REALES de GitHub Actions (P0 de E3, incidente de la captura del 24 al 29-nov-2026).

La bitácora (``calidad/bitacora_capturas.jsonl``) la escribe solo el extractor. Si el flujo falla ANTES de él (p. ej. en las pruebas), no queda
línea y la ejecución fallida desaparecía de la disponibilidad. Aquí se cruzan los ``github_run_id`` de la bitácora con la lista de ejecuciones
del flujo que entrega la API de Actions (``calidad/ejecuciones_actions.json``, instantánea con fecha de consulta; o la que baje el flujo).

Reglas (no se inventa ni se reescribe nada):
  * La bitácora NO se modifica. Se construye una lista en memoria con sus filas más una fila ``origen = "actions_sin_bitacora"`` por cada
    ejecución terminada con ``conclusion = failure`` cuyo ``run_id`` no está en la bitácora (contada como ``fallo``).
  * Una ejecución ``success`` sin línea de bitácora NO se cuenta como éxito (no hay evidencia de captura): se lista en ``exitosas_sin_registro``.
  * ``cancelled``, ``skipped`` y las no terminadas no son ni éxito ni fallo; se listan aparte.
  * Una ejecución marcada `solo_validar` (validación previa; la anota quien la lanzó, la API no lo expone) no es un intento de captura y se lista aparte.
  * Solo se consideran ejecuciones ``schedule`` y ``workflow_dispatch`` del flujo captura-diaria. Solo biblioteca estándar (corre en la captura diaria).
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import RAIZ

ACTIONS = RAIZ / "calidad" / "ejecuciones_actions.json"
ORIGEN = "actions_sin_bitacora"
UTC_MENOS_6 = timezone(timedelta(hours=-6))   # hora de la Ciudad de México/Colima (sin horario de verano desde 2022)


def cargar_actions(ruta: Path = ACTIONS) -> list[dict]:
    """Lee la instantánea (``{"ejecuciones": [...]}``) o la respuesta cruda de la API (``{"workflow_runs": [...]}``)."""
    d = json.loads(Path(ruta).read_text(encoding="utf-8"))
    return list(d.get("ejecuciones") or d.get("workflow_runs") or [])


def _fila_fallo(r: dict) -> dict:
    ini = r.get("run_started_at") or r["created_at"]
    fin = r.get("updated_at") or ini
    a = datetime.fromisoformat(ini.replace("Z", "+00:00"))
    return {"resultado": "fallo", "origen": ORIGEN, "github_run_id": str(r["id"]), "github_run_number": r.get("run_number"),
            "disparador": r.get("event"), "inicio_utc": a.isoformat(), "fin_utc": datetime.fromisoformat(fin.replace("Z", "+00:00")).isoformat(),
            "fecha_local": a.astimezone(UTC_MENOS_6).date().isoformat(), "fuente": "denue",
            "error": "sin línea en la bitácora: fallo según GitHub Actions (conclusion=failure) antes de que la captura registrara su resultado"}


def conciliar(filas: list[dict], runs: list[dict]) -> tuple[list[dict], dict]:
    """Devuelve (filas de la bitácora + filas de fallo sin registro, resumen). No modifica las entradas."""
    en_bitacora = {str(f.get("github_run_id")) for f in filas if f.get("github_run_id") is not None}
    runs = [r for r in runs if r.get("event") in ("schedule", "workflow_dispatch")]
    ids_actions = {str(r["id"]) for r in runs}
    nuevas, exitosas_sin_registro, otras, validaciones = [], [], [], []
    for r in sorted(runs, key=lambda x: x.get("run_number", 0)):
        if str(r["id"]) in en_bitacora:
            continue
        if r.get("solo_validar"):   # validación previa de configuración: no intenta capturar, no es una ejecución de captura (la anota quien la lanzó)
            validaciones.append({"run_id": r["id"], "run_number": r.get("run_number"), "conclusion": r.get("conclusion")})
            continue
        c = r.get("conclusion")
        if r.get("status") == "completed" and c == "failure":
            nuevas.append(_fila_fallo(r))
        elif r.get("status") == "completed" and c == "success":
            exitosas_sin_registro.append({"run_id": r["id"], "run_number": r.get("run_number")})
        else:
            otras.append({"run_id": r["id"], "run_number": r.get("run_number"), "status": r.get("status"), "conclusion": c})
    resumen = {"ejecuciones_actions": len(runs), "lineas_bitacora": len(filas), "fallos_sin_registro": len(nuevas),
               "fallos_sin_registro_run_number": [n["github_run_number"] for n in nuevas],
               "exitosas_sin_registro": exitosas_sin_registro, "otras_sin_registro": otras, "validaciones_previas_excluidas": validaciones,
               "bitacora_sin_ejecucion_en_actions": sorted(i for i in en_bitacora if i not in ids_actions)}
    return sorted([*filas, *nuevas], key=lambda f: f["inicio_utc"]), resumen


def ventanas_7_dias(filas: list[dict], dias: int = 7, objetivo: float = 0.95) -> dict:
    """Mismo criterio que ``medicion_iso._o1_por_ventanas`` (ventanas de 7 × 24 h desde cada ejecución válida que caben completas), sin dependencias."""
    v = [f for f in filas if f.get("resultado") in ("exito", "fallo")]
    t = datetime.fromisoformat
    fin = max(t(f["fin_utc"]) for f in v)
    vent = []
    for f in v:
        a = t(f["inicio_utc"])
        if a + timedelta(days=dias) > fin:
            continue
        w = [g for g in v if a <= t(g["inicio_utc"]) < a + timedelta(days=dias)]
        e = sum(g["resultado"] == "exito" for g in w)
        vent.append({"inicio_utc": a.isoformat(), "exitos": e, "fallos": len(w) - e, "tasa": round(e / len(w), 4)})
    peor = min(vent, key=lambda x: (x["tasa"], x["inicio_utc"])) if vent else None
    return {"ventanas_evaluadas": len(vent), "ventanas_por_debajo_del_objetivo": sum(x["tasa"] < objetivo for x in vent), "peor_ventana": peor}


def disponibilidad_conciliada(filas: list[dict], runs: list[dict], objetivo: float = 0.95) -> dict:
    """Disponibilidad O1 con las ejecuciones fallidas que no dejaron línea en la bitácora."""
    todas, resumen = conciliar(filas, runs)
    v = [f for f in todas if f.get("resultado") in ("exito", "fallo")]
    ex = sum(f["resultado"] == "exito" for f in v)
    tasa = ex / len(v) if v else None
    return {"ejecuciones": len(v), "exitosas": ex, "tasa_exito": None if tasa is None else round(tasa, 4), "objetivo_cumplido": None if tasa is None else tasa >= objetivo,
            "ventanas_7_dias": ventanas_7_dias(todas, objetivo=objetivo) if v else None, "conciliacion": resumen}
