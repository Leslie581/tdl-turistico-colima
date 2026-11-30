"""Medición ANTES/DESPUÉS de la optimización de la obtención de datos (E3, ruta ingeniería).

    python -m laboratorio.optimizacion.medir --repeticiones 12                  # ambos escenarios, base = BASE_ANTES
    python -m laboratorio.optimizacion.medir --base <commit> --escenarios pipeline_completo
    python -m laboratorio.optimizacion.medir --trabajador ...                    # uso interno (un proceso por medición)

Qué se compara
  ANTES   el código del commit ``--base`` (se extrae con ``git archive`` a una carpeta temporal: pipeline/ y extractores/).
  DESPUÉS el árbol de trabajo actual del repositorio.
  Cada medición corre en un PROCESO NUEVO de Python (``trabajador``) sobre una copia temporal de los datos: los dos árboles
  ven exactamente los mismos bytes de entrada y el repositorio no se modifica. El orden se alterna (ABBA...) para repartir
  la deriva del equipo entre las dos versiones; una pareja de calentamiento inicial no se registra.

Escenarios
  pipeline_completo  ``pipeline.ejecutar.ejecutar`` (bronce -> plata -> oro, puerta de calidad y escritura) con los 14
                     capturas reales del bronce. Es la carga REAL de la captura diaria.
  tramo_carga16      tramo bronce -> plata de DENUE (``plata_denue.procesar_una_captura``) sobre 16 copias del bronce
                     (224 capturas), la carga del experimento de E2. Carga SINTÉTICA de rendimiento: no es dato analítico.

Qué se registra por medición: tiempo de pared del cálculo (``perf_counter``, sin la importación de Python), errores
(excepción, ejecución fallida o ``estado`` distinto de ``ok``), calidad (filas de plata/oro, registros en cuarentena, lotes
rechazados) y el SHA-256 de cada salida, para comprobar igualdad byte a byte entre ANTES y DESPUÉS.

Estadística (sin SciPy): prueba de permutación por cambio de signo sobre las diferencias pareadas (exacta si n <= 16),
tamaño de efecto dz de Cohen pareado e IC95 % bootstrap de la mediana de las diferencias. Las cifras salen de ejecuciones
reales de este script; el equipo es un Windows personal, no el runner de GitHub Actions.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
BASE_ANTES = "49da2f5fa852ec69deb862401df21c480e268525"      # último commit de E2 (main), previo a la optimización
RESULTADOS = Path(__file__).resolve().parent / "resultados"
ESCENARIOS = ("pipeline_completo", "tramo_carga16", "regla_r_e05")
COPIAS_CARGA = 16
AHORA_FIJO = "2026-11-30T12:00:00+00:00"                      # fecha de proceso fija: hace las salidas reproducibles byte a byte
SEMILLA = 20261130


# ------------------------------------------------------------------ estadística (pura, probada sin hardware)
def percentil(valores: list[float], q: float) -> float:
    """Percentil ``q`` (0-100) con interpolación lineal (igual que numpy.percentile por omisión)."""
    v = sorted(valores)
    if not v:
        raise ValueError("sin valores")
    pos = (len(v) - 1) * q / 100
    i = int(pos)
    return v[i] if i + 1 >= len(v) else v[i] + (v[i + 1] - v[i]) * (pos - i)


def resumen_tiempos(valores: list[float]) -> dict:
    n = len(valores)
    media = sum(valores) / n
    de = (sum((x - media) ** 2 for x in valores) / (n - 1)) ** 0.5 if n > 1 else 0.0
    return {"n": n, "mediana_s": percentil(valores, 50), "p90_s": percentil(valores, 90), "min_s": min(valores),
            "max_s": max(valores), "media_s": media, "de_s": de}


def permutacion_signos(dif: list[float], maximo_exacto: int = 16, remuestras: int = 100_000, semilla: int = SEMILLA) -> dict:
    """Prueba bilateral de permutación por cambio de signo de la media de las diferencias pareadas."""
    import random
    n = len(dif)
    if n == 0:
        raise ValueError("sin diferencias")
    obs = abs(sum(dif))
    if n <= maximo_exacto:
        total = 2 ** n
        extremos = sum(1 for s in itertools.product((1, -1), repeat=n) if abs(sum(si * d for si, d in zip(s, dif))) >= obs - 1e-12)
        return {"p": extremos / total, "metodo": f"exacta ({total} combinaciones de signo)"}
    rng = random.Random(semilla)
    extremos = sum(1 for _ in range(remuestras)
                   if abs(sum(d if rng.random() < 0.5 else -d for d in dif)) >= obs - 1e-12)
    return {"p": (extremos + 1) / (remuestras + 1), "metodo": f"Monte Carlo ({remuestras} remuestras, semilla {semilla})"}


def ic_mediana_bootstrap(dif: list[float], remuestras: int = 5000, semilla: int = SEMILLA) -> tuple[float, float]:
    import random
    rng = random.Random(semilla)
    n = len(dif)
    meds = sorted(percentil([dif[rng.randrange(n)] for _ in range(n)], 50) for _ in range(remuestras))
    return meds[int(0.025 * remuestras)], meds[int(0.975 * remuestras) - 1]


def contraste(antes: list[float], despues: list[float]) -> dict:
    """Compara mediciones pareadas por repetición (diferencia = antes - después; positiva = el después es más rápido)."""
    if len(antes) != len(despues) or not antes:
        raise ValueError("se requieren mediciones pareadas y no vacías")
    dif = [a - d for a, d in zip(antes, despues)]
    media = sum(dif) / len(dif)
    de = (sum((x - media) ** 2 for x in dif) / (len(dif) - 1)) ** 0.5 if len(dif) > 1 else float("nan")
    perm = permutacion_signos(dif)
    lo, hi = ic_mediana_bootstrap(dif)
    med_a, med_d = percentil(antes, 50), percentil(despues, 50)
    return {"n_pares": len(dif), "mediana_antes_s": med_a, "mediana_despues_s": med_d,
            "mejora_mediana_pct": 100 * (med_a - med_d) / med_a, "mediana_dif_pareada_s": percentil(dif, 50),
            "ic95_mediana_dif_s": [lo, hi], "dz_cohen": (media / de) if de and de == de and de > 0 else None,
            "p_permutacion_bilateral": perm["p"], "metodo_p": perm["metodo"],
            "pares_donde_despues_es_mas_rapido": sum(1 for x in dif if x > 0)}


def orden_alternado(n: int) -> list[tuple[int, str, str]]:
    """(repetición, primero, segundo): ANTES/DESPUÉS y DESPUÉS/ANTES alternados para repartir la deriva."""
    return [(i + 1, *(("antes", "despues") if i % 2 == 0 else ("despues", "antes"))) for i in range(n)]


# ------------------------------------------------------------------ trabajador (un proceso por medición)
def _sha(ruta: Path) -> str:
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def _trabajador(arbol: Path, escenario: str, datos: Path) -> dict:
    """Ejecuta UNA medición con el código de ``arbol`` sobre una copia de los datos. Imprime el resultado como JSON."""
    sys.path.insert(0, str(arbol))
    tmp = Path(tempfile.mkdtemp(prefix="tdl_e3_"))
    salida: dict = {"estado": "fallo", "tiempo_s": None, "error": None}
    try:
        raiz = tmp / "repo"
        shutil.copytree(datos / "bronce", raiz / "data" / "bronce")
        import pipeline.plata_denue as pd_mod
        from pipeline.calidad.cuarentena import Cuarentena, ErrorPuertaCalidad, csv_bytes
        salida["analizador"] = getattr(pd_mod, "analizar_rapido", pd_mod.analizar_json).__name__
        salida["orjson_disponible"] = getattr(pd_mod, "_orjson", None) is not None
        if escenario == "pipeline_completo":
            from pipeline.ejecutar import ejecutar
            t0, c0 = time.perf_counter(), time.process_time()
            res = ejecutar(raiz, ahora=AHORA_FIJO)
            t1, c1 = time.perf_counter(), time.process_time()
            salida.update(tiempo_s=t1 - t0, cpu_s=c1 - c0, estado_pipeline=res["estado"])
            if res["estado"] != "ok":
                salida["error"] = f"{res.get('regla')}: {res.get('mensaje')}"
            else:
                salida["estado"] = "ok"
                salida["calidad"] = {"plata": res["plata"], "oro": res["oro"], "lotes_rechazados": len(res["lotes_rechazados"]),
                                     "fuentes": res["calidad"]}
                salida["hashes"] = {p.relative_to(raiz).as_posix(): _sha(p) for p in sorted((raiz / "data").rglob("*"))
                                    if p.is_file() and "bronce" not in p.relative_to(raiz / "data").parts}
        elif escenario == "regla_r_e05":
            import random
            from pipeline.calidad import reglas_denue as rd
            lotes = [pd_mod.analizar_json(p.read_bytes()) for p in sorted((raiz / "data" / "bronce" / "denue").glob("*/*_02_BuscarAreaAct.json"))]
            rng = random.Random(SEMILLA)
            raras = ["Nombre", "NOMBRE", "razón social", "Razon_social", "Telefono", "Teléfono", "CALLE", "Calle", "numero_ext",
                     "Número_Exterior", "e_mail", "Correo_e", "sitio_internet", "Clee", "x", "ÁREA", "ñandú", "Edificio_piso"]
            sinteticos = [[{rng.choice(raras): "v", "CLEE": "1", rng.choice(raras): "w"} for _ in range(rng.randint(1, 40))] for _ in range(60)]
            sinteticos += [[], [1, "no dict", None], [{}]]

            def correr(lote):
                try:
                    rd.r_e05_privacidad(lote, "x.json")
                    return "sin infractores"
                except ErrorPuertaCalidad as e:
                    return e.mensaje
            RONDAS = 20
            t0, c0 = time.perf_counter(), time.process_time()
            for _ in range(RONDAS):
                veredictos = [correr(lote) for lote in lotes]
            t1, c1 = time.perf_counter(), time.process_time()
            veredictos_sint = [correr(lote) for lote in sinteticos]
            salida.update(tiempo_s=t1 - t0, cpu_s=c1 - c0, estado="ok")
            salida["calidad"] = {"lotes_reales": len(lotes), "registros_reales": sum(len(x) for x in lotes), "rondas": RONDAS,
                                 "lotes_sinteticos": len(sinteticos), "con_infractores_reales": sum(v != "sin infractores" for v in veredictos),
                                 "con_infractores_sinteticos": sum(v != "sin infractores" for v in veredictos_sint)}
            salida["hashes"] = {"veredictos": hashlib.sha256(json.dumps([veredictos, veredictos_sint]).encode()).hexdigest()}
        else:
            origen = raiz / "data" / "bronce" / "denue"
            carga = tmp / "carga"
            for k in range(1, COPIAS_CARGA + 1):
                shutil.copytree(origen, carga / f"copia_{k:03d}")
            capturas = sorted(carga.glob("*/*/*_02_BuscarAreaAct.json"))
            t0, c0 = time.perf_counter(), time.process_time()
            filas, errores, cuarentena_n, puerta = [], 0, 0, 0
            for ruta in capturas:
                c = Cuarentena("e3")
                try:
                    df = pd_mod.procesar_una_captura(ruta, ruta.parent.parent, c)
                except ErrorPuertaCalidad:
                    errores += 1
                    continue
                if df is None:
                    puerta += 1
                    continue
                filas.append(df)
                cuarentena_n += sum(v["rechazados"] for v in c.resumen()["fuentes"].values())
            t1, c1 = time.perf_counter(), time.process_time()
            import pandas as pd
            plata = pd.concat(filas, ignore_index=True)
            salida.update(tiempo_s=t1 - t0, cpu_s=c1 - c0, estado="ok" if not errores and not puerta else "fallo")
            salida["calidad"] = {"capturas": len(capturas), "filas_validas": int(len(plata)), "registros_en_cuarentena": cuarentena_n,
                                 "lotes_rechazados": puerta, "capturas_con_excepcion_de_puerta": errores}
            plata["archivo_bronce"] = plata["archivo_bronce"].map(lambda s: Path(s).name)   # la ruta temporal no entra en el hash
            salida["hashes"] = {"plata_tramo_csv": hashlib.sha256(csv_bytes(plata)).hexdigest()}
    except Exception as e:                                    # noqa: BLE001 - se registra como error, no se oculta
        salida["error"] = f"{type(e).__name__}: {e}"[:400]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return salida


# ------------------------------------------------------------------ orquestador
def _git(*args: str, cwd: Path = RAIZ) -> str:
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=60, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def extraer_base(commit: str, destino: Path) -> Path:
    """Extrae pipeline/ y extractores/ del commit con ``git archive`` (no toca el árbol de trabajo)."""
    zip_ruta = destino / "base.zip"
    subprocess.run(["git", "archive", "--format=zip", "-o", str(zip_ruta), commit, "pipeline", "extractores"],
                   cwd=RAIZ, check=True, timeout=120)
    arbol = destino / "antes"
    with zipfile.ZipFile(zip_ruta) as z:
        z.extractall(arbol)
    return arbol


def medir_una(arbol: Path, escenario: str, datos: Path, python: str = sys.executable) -> dict:
    """Lanza un trabajador en un proceso nuevo y devuelve su registro (un fallo del proceso también es un registro)."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    p = subprocess.run([python, "-X", "utf8", str(Path(__file__).resolve()), "--trabajador", "--arbol", str(arbol),
                        "--escenario", escenario, "--datos", str(datos)],
                       capture_output=True, text=True, timeout=1800, env=env, cwd=str(arbol))
    linea = next((x for x in reversed(p.stdout.splitlines()) if x.startswith("{")), None)
    if p.returncode != 0 or linea is None:
        return {"estado": "fallo", "tiempo_s": None, "error": f"proceso terminó con código {p.returncode}: {(p.stderr or p.stdout)[-300:]}"}
    return json.loads(linea)


def _cpu() -> str | None:
    try:
        return subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Select-Object -First 1).Name"],
                              capture_output=True, text=True, timeout=30, errors="replace").stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return platform.processor() or None


def _ram_gb() -> float | None:
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"],
                             capture_output=True, text=True, timeout=30, errors="replace").stdout.strip()
        return round(int(out) / 2**30, 1)
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return None


def entorno() -> dict:
    import importlib.metadata as md

    def v(p: str):
        try:
            return md.version(p)
        except md.PackageNotFoundError:
            return None
    return {"python": platform.python_version(), "sistema": platform.platform(), "arquitectura": platform.machine(),
            "cpu": _cpu(), "cpu_logicas": os.cpu_count(), "ram_gb": _ram_gb(),
            "equipo": "equipo Windows personal (no es el runner de GitHub Actions)",
            "bibliotecas": {p: v(p) for p in ("pandas", "numpy", "pandera", "orjson", "pyarrow")}}


def comparar_salidas(registros: list[dict]) -> dict:
    """Igualdad de hashes entre todas las mediciones OK de ANTES y de DESPUÉS (y consistencia interna de cada versión)."""
    por_version = {}
    for ver in ("antes", "despues"):
        hs = [json.dumps(r["hashes"], sort_keys=True) for r in registros if r["version"] == ver and r.get("estado") == "ok"]
        por_version[ver] = sorted(set(hs))
    a, d = por_version["antes"], por_version["despues"]
    return {"salidas_distintas_antes": len(a), "salidas_distintas_despues": len(d),
            "identicas_antes_y_despues": bool(a) and a == d and len(a) == 1}


def ejecutar(base: str, repeticiones: int, escenarios: tuple[str, ...], salida: Path = RESULTADOS, python: str = sys.executable) -> dict:
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    codigo = _git("status", "--porcelain")
    resumen = {"base_antes": base, "commit_despues": _git("rev-parse", "HEAD"), "codigo_sin_confirmar": bool(codigo),
               "repeticiones": repeticiones, "entorno": entorno(), "escenarios": {}, "semilla": SEMILLA}
    with tempfile.TemporaryDirectory(prefix="tdl_e3_base_") as tmp:
        tmp = Path(tmp)
        antes = extraer_base(base, tmp)
        arboles = {"antes": antes, "despues": RAIZ}
        datos = RAIZ / "data"
        for esc in escenarios:
            medir_una(antes, esc, datos, python), medir_una(RAIZ, esc, datos, python)      # calentamiento: no se registra
            regs = []
            for rep, primero, segundo in orden_alternado(repeticiones):
                for orden, ver in enumerate((primero, segundo), start=1):
                    r = medir_una(arboles[ver], esc, datos, python)
                    regs.append({"escenario": esc, "repeticion": rep, "orden": orden, "version": ver, **r})
                    print(f"{esc} rep {rep} {ver}: {r.get('estado')} {r.get('tiempo_s')}", flush=True)
            ok = {v: {r["repeticion"]: r["tiempo_s"] for r in regs if r["version"] == v and r["estado"] == "ok"} for v in arboles}
            comunes = sorted(set(ok["antes"]) & set(ok["despues"]))
            res = {"mediciones": len(regs), "errores": {v: sum(1 for r in regs if r["version"] == v and r["estado"] != "ok") for v in arboles},
                   "detalle_errores": [r["error"] for r in regs if r["estado"] != "ok"][:10],
                   "tiempos": {v: resumen_tiempos(list(ok[v].values())) for v in arboles if ok[v]},
                   "salidas": comparar_salidas(regs),
                   "calidad": {v: next((r["calidad"] for r in regs if r["version"] == v and r["estado"] == "ok"), None) for v in arboles}}
            if comunes:
                res["contraste"] = contraste([ok["antes"][i] for i in comunes], [ok["despues"][i] for i in comunes])
            resumen["escenarios"][esc] = res
            _escribir_csv(salida / f"mediciones_{esc}.csv", regs)
    (salida / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return resumen


def _escribir_csv(ruta: Path, regs: list[dict]) -> None:
    import csv
    cols = ["escenario", "repeticion", "orden", "version", "estado", "tiempo_s", "cpu_s", "analizador", "orjson_disponible", "error"]
    with Path(ruta).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(regs)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Medición antes/después de la optimización de E3")
    ap.add_argument("--base", default=BASE_ANTES, help="commit del código ANTES")
    ap.add_argument("--repeticiones", type=int, default=12)
    ap.add_argument("--escenarios", nargs="*", default=list(ESCENARIOS), choices=ESCENARIOS)
    ap.add_argument("--salida", default=str(RESULTADOS))
    ap.add_argument("--trabajador", action="store_true", help="uso interno")
    ap.add_argument("--arbol")
    ap.add_argument("--escenario")
    ap.add_argument("--datos")
    a = ap.parse_args(argv)
    if a.trabajador:
        print(json.dumps(_trabajador(Path(a.arbol), a.escenario, Path(a.datos)), ensure_ascii=False))
        return 0
    if a.repeticiones < 10:
        ap.error("se exigen al menos 10 repeticiones")
    res = ejecutar(a.base, a.repeticiones, tuple(a.escenarios), Path(a.salida))
    print(json.dumps({k: v for k, v in res.items() if k != "entorno"}, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
