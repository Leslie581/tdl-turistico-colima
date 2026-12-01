"""Piloto de ampliación del DENUE: agencias de viajes y operadores de tours en Manzanillo (decisión D6, E4).

Uso (manual; no hay programación):
    python -m extractores.captura_denue_ampliado --validar-configuracion   # sin red; no escribe nada
    python -m extractores.captura_denue_ampliado                           # piloto real (requiere INEGI_TOKEN)

Qué hace una ejecución (3 solicitudes a la API como máximo, pausa >= 1.5 s, User-Agent identificable de ``base.py``):
1. ``Cuantificar`` de las clases SCIAN 561510, 561520 y 561590 para Manzanillo (06007): una sola solicitud. 561590 solo se CUENTA
   (evaluación, ver docs/fuentes/denue-ampliado.md); no se descarga.
2. ``BuscarAreaAct`` de cada clase descargada (561510 y 561520): una página de 1000 registros por clase; si Cuantificar anuncia más
   de 1000 en una clase, el piloto se detiene sin pedir esa clase (no está diseñado para paginar).
3. Cada respuesta se reduce EN MEMORIA a clase, localidad y AGEB. Se descartan, antes de que nada llegue al disco: nombre, razón
   social, teléfono, correo, sitio de internet, domicilio y números, CP, latitud, longitud, manzana, CLEE/Id, colonia y fecha de
   alta. El cuerpo crudo no se guarda (no hay bronce de registros individuales).
4. Puerta frente a ``Cuantificar``: registros únicos por clase / Total entre 0.98 y 1.02 (la misma regla del hospedaje). Si falla,
   NO se escribe el agregado.
5. Agrega por AGEB y clase con RNF-PRI-03 (``pipeline.ecosistema``) y escribe ``data/ampliado/ecosistema_turistico_ageb.csv`` con su
   ficha ``.meta.json``. Añade UNA línea a ``calidad/bitacora_ampliado.jsonl`` (solo conteos y estados; sin datos de establecimientos).

Código de salida: 0 = éxito; 1 = fallo (también si la puerta no pasa).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from pipeline import ecosistema

from . import denue
from .base import RAIZ, Bitacora, ExtractorEtico, ocultar_credenciales

SALIDA = RAIZ / "data" / "ampliado"
ARCHIVO_AGREGADO = "ecosistema_turistico_ageb.csv"
BITACORA_AMPLIADO = RAIZ / "calidad" / "bitacora_ampliado.jsonl"
BITACORA_HTTP = RAIZ / "logs" / "bitacora_ampliado_http.jsonl"
FUENTE_ID = "denue_ampliado"
MUNICIPIO_CLAVE = denue.ENTIDAD_COLIMA + denue.MUNICIPIO_MANZANILLO     # "06007"

# Estructura SCIAN México 2018 (INEGI); verificadas en docs/fuentes/denue-ampliado.md
CLASES = {
    "561510": "Agencias de viajes",
    "561520": "Organización de excursiones y paquetes turísticos para agencias de viajes (operadores de tours)",
}
CLASES_SOLO_CONTEO = {"561590": "Otros servicios de reservaciones"}
TAM_PAGINA = 1000
MAX_SOLICITUDES = 1 + len(CLASES)          # Cuantificar + una página por clase
TOLERANCIA = (0.98, 1.02)                   # misma regla de completitud que el hospedaje (denue.validar)

# Campos que el extractor descarta SIEMPRE (la lista es la referencia de las pruebas de privacidad)
CAMPOS_DESCARTADOS = ("nombre", "razon_social", "telefono", "correo_e", "sitio_internet", "tipo_vialidad", "calle", "num_exterior",
                      "num_interior", "edificio", "edificio_piso", "numero_local", "cp", "latitud", "longitud", "manzana", "clee",
                      "id", "colonia", "fecha_alta")


class LimiteDeSolicitudes(RuntimeError):
    pass


class ClienteAmpliado(denue.ClienteDenue):
    """Cliente del DENUE con tope de solicitudes y sin conservar el cuerpo de las respuestas."""

    def _get_json(self, ruta: str):
        if len(self.respuestas) >= MAX_SOLICITUDES:
            raise LimiteDeSolicitudes(f"el piloto no hace más de {MAX_SOLICITUDES} solicitudes por ejecución")
        datos = super()._get_json(ruta)
        self.respuestas[-1]["contenido"] = b""      # solo quedan metadatos (URL con token enmascarado, estado, SHA-256, bytes)
        return datos

    def cuantificar_clases(self, clases):
        return self._get_json(f"Cuantificar/{','.join(clases)}/{MUNICIPIO_CLAVE}/0")

    def buscar_clase(self, clase: str):
        # Se rellena toda la jerarquía (sector/subsector/rama/clase) de forma coherente; ver docs/fuentes/denue-ampliado.md
        return self._get_json(f"BuscarAreaAct/{denue.ENTIDAD_COLIMA}/{denue.MUNICIPIO_MANZANILLO}/0/0/0/"
                              f"{clase[:2]}/{clase[:3]}/{clase[:4]}/{clase}/0/1/{TAM_PAGINA}/0")


def totales_por_clase(respuesta) -> dict[str, int] | None:
    """Suma ``Total`` de la respuesta de Cuantificar por actividad (``AE``). None si no se puede atribuir cada total a una clase."""
    try:
        out: dict[str, int] = {}
        for x in respuesta:
            ae = str(x.get("AE", x.get("ae", ""))).strip()
            if not ae:
                return None
            out[ae] = out.get(ae, 0) + int(str(x.get("Total", x.get("total"))).replace(",", ""))
        return out
    except (TypeError, ValueError, AttributeError):
        return None


def proyectar(registros: list[dict], clase: str) -> tuple[pd.DataFrame, dict]:
    """Reduce los registros a (scian, localidad, ageb) y descarta todo lo demás. Devuelve (mínimos, información de control).

    Los duplicados (misma CLEE o Id) se eliminan aquí, en memoria, antes de descartar la clave. Un registro cuya clase declarada no
    coincide con la pedida se cuenta como inconsistente y no entra al agregado."""
    filas, vistos, dup, incons = [], set(), 0, 0
    for r in registros:
        if not isinstance(r, dict):
            continue
        d = {denue._normalizar_clave(k): v for k, v in r.items()}
        clave = str(d.get("clee") or d.get("id") or "").strip()
        if clave and clave in vistos:
            dup += 1
            continue
        vistos.add(clave)
        declarada = str(d.get("id_actividad", "")).strip()
        if declarada and declarada != clase:
            incons += 1
            continue
        loc = str(d.get("localidad") or "").strip()
        if not loc:
            loc = str(d.get("ubicacion") or "").split(",")[0].strip()
        filas.append({"scian": clase, "localidad": loc, "ageb": str(d.get("ageb") or "").strip()})
    df = pd.DataFrame(filas, columns=["scian", "localidad", "ageb"])
    return df, {"recibidos": len(registros), "unicos": len(df), "duplicados": dup, "clase_inconsistente": incons}


def puerta_cuantificar(unicos: dict[str, int], esperado: dict[str, int] | None) -> dict:
    """Equivalente de la puerta R-E02 del hospedaje: únicos / Total de Cuantificar entre 0.98 y 1.02, por clase."""
    controles = []
    for clase, n in unicos.items():
        if esperado is None or clase not in esperado:
            controles.append({"clase": clase, "ok": False, "unicos": n, "esperado": None, "razon": "Cuantificar no trae total de la clase"})
            continue
        e = esperado[clase]
        ok = (n == 0) if e == 0 else TOLERANCIA[0] <= n / e <= TOLERANCIA[1]
        controles.append({"clase": clase, "ok": bool(ok), "unicos": n, "esperado": e,
                          "razon": "" if ok else f"únicos/Total fuera de {TOLERANCIA}"})
    return {"ok": bool(controles) and all(c["ok"] for c in controles), "controles": controles}


def validar_configuracion(env: dict | None = None) -> dict:
    """Comprobación previa SIN red y SIN escribir: ``INEGI_TOKEN`` (forma) y ``TDL_CONTACTO`` (User-Agent identificable)."""
    env = os.environ if env is None else env
    token = env.get(denue.ENV_TOKEN, "")
    problemas = []
    if not token.strip():
        problemas.append(f"falta {denue.ENV_TOKEN}")
    elif token != token.strip() or any(c.isspace() for c in token):
        problemas.append(f"{denue.ENV_TOKEN} contiene espacios o saltos de línea")
    if not env.get("TDL_CONTACTO", "").strip():
        problemas.append("falta TDL_CONTACTO (User-Agent identificable)")
    return {"ok": not problemas, "token_configurado": bool(token.strip()), "contacto_configurado": bool(env.get("TDL_CONTACTO", "").strip()),
            "problemas": problemas, "alcance": "solo presencia y forma; no se consultó la API ni se escribió nada"}


def registrar(fila: dict, ruta: Path = BITACORA_AMPLIADO) -> dict:
    fila = ocultar_credenciales(fila)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(fila, ensure_ascii=False, sort_keys=True, default=str) + "\n")
    return fila


def escribir_agregado(agregado: pd.DataFrame, salida: Path, ficha: dict) -> Path:
    salida.mkdir(parents=True, exist_ok=True)
    ruta = salida / ARCHIVO_AGREGADO
    ruta.write_text(agregado.to_csv(index=False, lineterminator="\n"), encoding="utf-8", newline="\n")
    ficha = {**ficha, "archivo": ARCHIVO_AGREGADO, "sha256": hashlib.sha256(ruta.read_bytes()).hexdigest(), "filas": int(len(agregado))}
    Path(str(ruta) + ".meta.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return ruta


def ejecutar(salida: Path = SALIDA, bitacora: Path = BITACORA_AMPLIADO, bitacora_http: Path = BITACORA_HTTP,
             ex: ExtractorEtico | None = None, ahora: datetime | None = None, token: str | None = None) -> dict:
    t0 = time.time()
    inicio = ahora or datetime.now(timezone.utc)
    ejecucion = inicio.strftime("%Y%m%dT%H%M%SZ")
    fila = {"ejecucion": ejecucion, "fuente": FUENTE_ID, "municipio": MUNICIPIO_CLAVE, "inicio_utc": inicio.isoformat(timespec="seconds"),
            "disparador": os.getenv("GITHUB_EVENT_NAME") or "local", "github_run_id": os.getenv("GITHUB_RUN_ID") or None,
            "clases": sorted(CLASES), "clases_solo_conteo": sorted(CLASES_SOLO_CONTEO), "resultado": "fallo", "error": None}
    cli = None
    try:
        ex = ex or ExtractorEtico(bitacora=Bitacora(bitacora_http, ejecucion_id=ejecucion))
        cli = ClienteAmpliado(ex, token=token)       # lanza TokenNoConfigurado si falta INEGI_TOKEN
        resp = cli.cuantificar_clases([*CLASES, *CLASES_SOLO_CONTEO])
        esperado = totales_por_clase(resp)
        fila["cuantificar_por_clase"] = esperado
        if esperado is None:
            raise ValueError("Cuantificar no permite atribuir el total a cada clase (falta AE); se detiene sin descargar")
        grandes = {c: esperado.get(c) for c in CLASES if (esperado.get(c) or 0) > TAM_PAGINA}
        if grandes:
            raise ValueError(f"el piloto solo descarga una página de {TAM_PAGINA} por clase y Cuantificar anuncia {grandes}")
        minimos, unicos, control = [], {}, {}
        for clase in CLASES:
            if esperado.get(clase, 0) == 0:
                unicos[clase], control[clase] = 0, {"recibidos": 0, "unicos": 0, "duplicados": 0, "clase_inconsistente": 0}
                continue
            df, info = proyectar(cli.buscar_clase(clase), clase)
            minimos.append(df)
            unicos[clase], control[clase] = info["unicos"], info
        fila["control_registros"] = control
        puerta = puerta_cuantificar(unicos, esperado)
        fila["puerta_cuantificar"] = puerta
        fila["solicitudes"] = [{"metodo": r["metodo"], "estado": r["estado_http"], "sha256_respuesta": r["sha256"], "bytes": r["bytes"]}
                               for r in cli.respuestas]
        if not puerta["ok"]:
            fila["error"] = "la puerta frente a Cuantificar falló; no se escribió el agregado"
        else:
            minimos = pd.concat(minimos, ignore_index=True) if minimos else pd.DataFrame(columns=["scian", "localidad", "ageb"])
            agregado = ecosistema.agregar(minimos, inicio.strftime("%Y-%m-%d"), MUNICIPIO_CLAVE, CLASES)
            ficha = {"fuente": "INEGI DENUE API", "atribucion": "Fuente: INEGI, Directorio Estadístico Nacional de Unidades Económicas "
                     "(DENUE), API de consulta; agregado del equipo.", "origen": "oficial", "ejecucion": ejecucion,
                     "fecha_referencia": inicio.strftime("%Y-%m-%d"), "municipio": MUNICIPIO_CLAVE, "clases": CLASES,
                     "cuantificar_por_clase": esperado, "evaluada_sin_descargar": CLASES_SOLO_CONTEO,
                     "privacidad": {"requisito": "RNF-PRI-03", "umbral_celda": 3,
                                    "celdas_suprimidas": int((agregado["rango"].fillna("") != "").sum()),
                                    "campos_descartados_antes_de_escribir": list(CAMPOS_DESCARTADOS),
                                    "bronce_individual": "no se guarda: el cuerpo de las respuestas se descarta en memoria"}}
            escribir_agregado(agregado, salida, ficha)
            fila.update(resultado="exito", filas_agregado=int(len(agregado)))
    except denue.TokenNoConfigurado as e:
        fila["error"] = f"sin_token: {e}"
    except Exception as e:  # noqa: BLE001 - se registra y se devuelve código 1
        fila["error"] = f"{type(e).__name__}: {e}"
        if cli is not None:
            fila["solicitudes_realizadas"] = len(cli.respuestas)
    fila["fin_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fila["duracion_s"] = round(time.time() - t0, 2)
    return registrar(fila, bitacora)


def cargar_env(ruta: Path = RAIZ / ".env") -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv(ruta, override=False)
    except ImportError:
        pass


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(description="Piloto DENUE ampliado: agencias de viajes y tours en Manzanillo")
    p.add_argument("--validar-configuracion", action="store_true", help="Solo comprobar token y contacto; sin red y sin escribir")
    args = p.parse_args(argv)
    cargar_env()
    if args.validar_configuracion:
        informe = validar_configuracion()
        print(json.dumps(informe, ensure_ascii=False, indent=2))
        return 0 if informe["ok"] else 1
    sys.path.insert(0, str(RAIZ))
    fila = ejecutar()
    print(json.dumps({k: fila.get(k) for k in ("ejecucion", "resultado", "cuantificar_por_clase", "puerta_cuantificar", "filas_agregado", "error")},
                     ensure_ascii=False, indent=2))
    return 0 if fila["resultado"] == "exito" else 1


if __name__ == "__main__":
    raise SystemExit(main())
