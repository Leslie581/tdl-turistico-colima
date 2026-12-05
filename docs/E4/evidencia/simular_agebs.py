"""Simulación aislada de actualizar-datos (actualizar → agebs) con un origen local, usando los pasos reales del workflow.

Escenario real del 3-dic: el disparo fue la captura a08d473 y `actualizar` produjo oro nuevo.
Se ejecuta agebs dos veces: con el checkout ANTERIOR (commit del disparo) y con el NUEVO (punta de la rama, PR #48).
No toca el repositorio real ni GitHub: todo ocurre en el directorio temporal.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(sys.argv[1])          # repositorio real (solo lectura: se clona)
TMP = Path(sys.argv[2])
PY = sys.argv[3]                  # python con las dependencias (geopandas incluido)
DISPARO = "a08d473"
WF = yaml.safe_load((REPO / ".github/workflows/actualizar-datos.yml").read_text(encoding="utf-8"))
BASH = shutil.which("bash")


def sh(cmd, cwd, env=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, env=env, shell=isinstance(cmd, str), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        raise RuntimeError(f"{cmd}\n{r.stdout}\n{r.stderr}")
    return r


def paso(job, contiene):
    return next(p["run"] for p in WF["jobs"][job]["steps"] if contiene in p.get("run", ""))


def clonar(nombre, ref):
    d = TMP / nombre
    sh(["git", "clone", "-q", str(TMP / "origen.git"), str(d)], TMP)
    sh(["git", "-c", "advice.detachedHead=false", "checkout", "-q", ref], d)
    return d


def ejecutar_job(d, job, geo):
    out = d / "gh_output"
    env = dict(os.environ, GITHUB_OUTPUT=str(out), GITHUB_REF_NAME="main", GITHUB_RUN_ID=f"sim-{job}", PYTHONUTF8="1")
    sh([PY, "-m", "pipeline.publicar", "--geoespacial", geo], d, env)
    hay = "hay_cambios=true" in out.read_text(encoding="utf-8")
    modificados = sh(["git", "status", "--porcelain", "--untracked-files=no"], d).stdout.split("\n")
    if not hay:
        return {"hay_cambios": False, "modificados": [m for m in modificados if m]}
    script = paso(job, "git commit")
    r = subprocess.run([BASH, "-e", "-o", "pipefail", "-c", script], cwd=d, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"hay_cambios": True, "modificados_antes_del_commit": [m for m in modificados if m], "codigo": r.returncode,
            "salida": (r.stdout + r.stderr).strip().splitlines()[-6:]}


shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir(parents=True)
sh(["git", "clone", "-q", "--bare", "--no-local", str(REPO), str(TMP / "origen.git")], TMP)
sh(["git", "update-ref", "refs/heads/main", DISPARO], TMP / "origen.git")            # origen como estaba al dispararse el flujo

# Trabajo 1: actualizar (checkout del disparo, como en el workflow)
a = clonar("actualizar", DISPARO)
print("ACTUALIZAR:", ejecutar_job(a, "actualizar", "no"))
punta = sh(["git", "rev-parse", "--short", "main"], TMP / "origen.git").stdout.strip()
print("punta del origen tras actualizar:", punta)

# Trabajo 2, comportamiento ANTERIOR: checkout del commit del disparo
viejo = clonar("agebs_anterior", DISPARO)
print("AGEBS ANTERIOR (commit del disparo):", ejecutar_job(viejo, "agebs", "si"))

# Trabajo 2, comportamiento NUEVO (PR #48): checkout de github.ref_name = punta de main
nuevo = clonar("agebs_nuevo", "main")
print("AGEBS NUEVO (punta de main):", ejecutar_job(nuevo, "agebs", "si"))
print("historial del origen:", sh(["git", "log", "--oneline", "-4", "main"], TMP / "origen.git").stdout)
