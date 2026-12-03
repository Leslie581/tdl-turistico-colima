"""Indicadores del criterio de disponibilidad del Sello TDL: ÚNICA fuente de cálculo para la plataforma web y para el tablero de Streamlit.

Misma definición, misma fecha de reparación y misma metodología en ambas plataformas (no hay dos cálculos que puedan divergir):
  * Ejecuciones válidas = bitácora conciliada con los fallos de GitHub Actions sin línea (``pipeline.conciliacion_actions``); resultado
    ``exito`` o ``fallo`` (no cuentan las omitidas por duplicado ni las validaciones).
  * Día local = fecha en UTC-6 (Colima) del inicio de la ejecución (``pipeline.proyeccion_recuperacion.dia_local``).
  * Corte = último día local con algún registro (no la hora actual): el cálculo es determinista y se actualiza con cada captura.
  * Ventana = 14 días locales completos que terminan en el corte; cumple si éxitos / válidas >= 95 %.
  * Posterior a la reparación = ejecuciones válidas que INICIARON en o después de ``REPARACION_UTC`` (integración de la corrección de la
    captura, PR #35). Incluye los fallos posteriores a la reparación: no se cuenta desde el último fallo, porque eso daría una cifra más favorable.
  * Escenario = días posteriores al corte con una captura programada exitosa por día (``pipeline.proyeccion_recuperacion.proyectar``).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from .conciliacion_actions import conciliar, disponibilidad_conciliada
from .proyeccion_recuperacion import ADVERTENCIA, DIAS, ESCENARIO, OBJETIVO, dia_local, ejecuciones_validas, proyectar, ventana

# Corrección de la captura (PR #35) integrada en main el 2026-11-30 22:00:48 UTC.
REPARACION_UTC = "2026-11-30T22:00:48+00:00"


def _tasa(filas: list) -> dict:
    v = [f for f in filas if f.get("resultado") in ("exito", "fallo")]
    ex = sum(f["resultado"] == "exito" for f in v)
    return {"exitos": ex, "validas": len(v), "fallos": len(v) - ex, "tasa": None if not v else ex / len(v)}


def _utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def indicadores(filas: list[dict], runs: list[dict], objetivo: float = OBJETIVO, dias: int = DIAS) -> "dict | None":
    """Todos los indicadores de disponibilidad a partir de la bitácora (``filas``) y la instantánea de Actions (``runs``). ``None`` sin datos."""
    todas, _ = conciliar(filas, runs)
    con_hora = [f for f in todas if f.get("inicio_utc")]
    validas = [f for f in con_hora if f.get("resultado") in ("exito", "fallo")]
    if not validas:
        return None
    corte: date = max(dia_local(f["inicio_utc"]) for f in con_hora)
    reales = ejecuciones_validas(filas, runs, corte)
    v = ventana(reales, corte, dias)
    cumple = v["tasa"] is not None and v["tasa"] >= objetivo
    conc = disponibilidad_conciliada(filas, runs, objetivo)
    reparacion = _utc(REPARACION_UTC)
    post = _tasa([f for f in validas if _utc(f["inicio_utc"]) >= reparacion])
    historia, d = [], min(e["dia"] for e in reales)
    while d <= corte:
        w = ventana(reales, d, dias)
        historia.append({"fecha": d.isoformat(), "tipo": "REAL", "tasa": w["tasa"], "validas": w["validas"], "exitos": w["exitos"], "fallos": w["fallos"],
                         "ejecuciones_del_dia": sum(e["dia"] == d for e in reales)})
        d += timedelta(days=1)
    pr = proyectar(reales, corte, objetivo=objetivo, dias=dias)
    exitos_hora = [f["inicio_utc"] for f in con_hora if f.get("resultado") == "exito"]
    return {
        "corte": corte.isoformat(),
        "regla": {"objetivo": objetivo, "ventana_dias": dias, "zona_horaria": "UTC-6 (Colima)",
                  "formula": "éxitos / ejecuciones válidas (bitácora conciliada con Actions) de los 14 días locales completos D-13..D"},
        "ventana": {**v, "cumple": cumple, "desde": (corte - timedelta(days=dias - 1)).isoformat(), "hasta": corte.isoformat()},
        "acumulada": {"exitos": conc["exitosas"], "validas": conc["ejecuciones"], "tasa": conc["tasa_exito"], "cumple": conc["objetivo_cumplido"]},
        "solo_bitacora": _tasa(filas),
        "posterior_a_la_reparacion": {**post, "desde": REPARACION_UTC},
        "fallos_sin_registro": conc["conciliacion"]["fallos_sin_registro"],
        "ultima_captura_exitosa_utc": max(exitos_hora) if exitos_hora else None,
        "ultimo_registro_utc": max(f["inicio_utc"] for f in con_hora),
        "dias_sin_ejecucion_valida": [h["fecha"] for h in historia if h["ejecuciones_del_dia"] == 0],
        "historia": historia,
        "escenario": {"etiqueta": "ESCENARIO", "supuesto": ESCENARIO.replace("desde el 2026-12-01", f"desde el {(corte + timedelta(days=1)).isoformat()}"),
                      "advertencia": ADVERTENCIA, "fecha_estimada_95": None if cumple else pr["fecha_cumplimiento"],
                      "filas": [r for r in pr["tabla"] if r["tipo"] == "ESCENARIO"]},
        "estado": "cumple" if cumple else "no_cumple",
    }
