"""Estructura de web.yml y del trabajo web-datos (E4), y exportación de datos web. No demuestra el despliegue real: eso exige ejecutar en GitHub."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
RUTA = RAIZ / ".github" / "workflows" / "web.yml"
ACTUALIZAR = RAIZ / ".github" / "workflows" / "actualizar-datos.yml"
SHAS = {"actions/checkout": "11d5960a326750d5838078e36cf38b85af677262", "actions/setup-node": "49933ea5288caeca8642d1e84afbd3f7d6820020",
        "actions/upload-pages-artifact": "56afc609e74202658d3ffba0e8f6dda462b719fa", "actions/deploy-pages": "d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e"}


@pytest.fixture(scope="module")
def wf():
    return yaml.safe_load(RUTA.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def act():
    return yaml.safe_load(ACTUALIZAR.read_text(encoding="utf-8"))


def _on(w):
    return w.get("on", w.get(True))


def _cmd(job):
    return "\n".join(p.get("run", "") for p in job["steps"])


def test_disparadores_incluyen_workflow_run_de_actualizar_datos_solo_en_main(wf, act):
    on = _on(wf)
    assert {"pull_request", "push", "workflow_dispatch", "workflow_run"} <= set(on)
    assert on["workflow_run"] == {"workflows": [act["name"]], "types": ["completed"], "branches": ["main"]}


def test_despliegue_automatico_exige_exito_y_la_variable_pages_auto(wf):
    cond = wf["jobs"]["desplegar"]["if"]
    assert "workflow_run.conclusion == 'success'" in cond and "vars.PAGES_AUTO == 'true'" in cond
    assert "workflow_dispatch" in cond and "inputs.desplegar" in cond            # el manual se conserva
    cb = wf["jobs"]["construir"]["if"]
    assert "vars.PAGES_AUTO == 'true'" in cb and "workflow_run.conclusion == 'success'" in cb
    assert wf["jobs"]["desplegar"]["needs"] == "construir"                         # sin build ni humo en verde no hay despliegue
    assert "secrets." not in RUTA.read_text(encoding="utf-8")


def test_permisos_minimos_y_entorno_github_pages(wf):
    assert wf["permissions"] == {"contents": "read"}
    assert "permissions" not in wf["jobs"]["construir"]
    assert wf["jobs"]["desplegar"]["permissions"] == {"pages": "write", "id-token": "write"}
    assert wf["jobs"]["desplegar"]["environment"]["name"] == "github-pages"


def test_construye_desde_la_punta_de_main_y_ejecuta_todas_las_comprobaciones(wf):
    pasos = wf["jobs"]["construir"]["steps"]
    co = pasos[0]
    assert "default_branch" in co["with"]["ref"] and co["with"]["persist-credentials"] is False
    cmds = [p.get("run", "") for p in pasos]
    for c in ("npm ci", "npm run lint", "npm test", "npm run build", "npm run smoke"):
        assert c in cmds, c
    assert not any(p.get("continue-on-error") for p in pasos)


def test_concurrencia_no_cancela_el_despliegue_automatico(wf):
    c = wf["concurrency"]
    assert "despliegue-auto" in c["group"] and "workflow_run" in c["group"]
    assert "!= 'workflow_run'" in c["cancel-in-progress"]


def test_acciones_fijadas_por_sha():
    texto = RUTA.read_text(encoding="utf-8")
    usos = re.findall(r"^\s*-?\s*uses:\s*(\S+)", texto, flags=re.M)
    assert usos
    for u in usos:
        nombre, _, ref = u.partition("@")
        assert SHAS.get(nombre) == ref, u


def test_configuracion_vite_y_lecturas_de_datos_bajo_la_base():
    vite = (RAIZ / "web" / "vite.config.ts").read_text(encoding="utf-8")
    assert "'/tdl-turistico-colima/'" in vite
    assert "BASE_URL" in (RAIZ / "web/src/lib/data.ts").read_text(encoding="utf-8")
    html = (RAIZ / "web" / "index.html").read_text(encoding="utf-8")
    assert 'href="./' not in html and 'href="/favicon' not in html
    assert "HashRouter" in (RAIZ / "web/src/main.tsx").read_text(encoding="utf-8")   # sin 404 al refrescar en Pages
    for f in (RAIZ / "web" / "src").rglob("*.ts*"):
        if ".test." in f.name:
            continue
        assert not re.search(r"""fetch\(\s*['"`]/""", f.read_text(encoding="utf-8")), f   # ninguna ruta absoluta que rompa bajo la base


# ---- trabajo web-datos de actualizar-datos.yml ----
def test_web_datos_solo_tras_puerta_y_agebs_exitosos_y_sin_geoespacial(act):
    j = act["jobs"]["web-datos"]
    assert j["needs"] == ["actualizar", "agebs"]
    assert "needs.actualizar.result == 'success'" in j["if"] and "needs.agebs.result == 'success'" in j["if"]
    cmd = _cmd(j)
    assert "-r requirements.txt" in cmd and "requirements-lab" not in cmd and "geo-requirements" not in cmd
    assert "pipeline.exportar_web --salida" in cmd                      # escribe en directorio temporal, no directamente en web/public/data
    assert not any(p.get("continue-on-error") for p in j["steps"])
    co = j["steps"][0]["with"]                                          # punta actual de la rama y misma llave de despliegue
    assert co["ref"] == "${{ github.ref_name }}" and co["ssh-key"] == "${{ secrets.CAPTURA_DEPLOY_KEY }}"
    assert "permissions" not in j


def test_web_datos_confirma_solo_web_public_data_con_skip_ci_y_restaura_si_falla(act):
    pasos = act["jobs"]["web-datos"]["steps"]
    run = next(p for p in pasos if "git commit" in p.get("run", ""))["run"]
    assert "git add -A -- web/public/data" in run and "git add ." not in run and "data/oro" not in run
    assert "[skip ci]" in run and "git diff --cached --quiet" in run and "--force" not in run
    assert "git pull --rebase" in run and run.index("git commit") < run.index("git pull --rebase") < run.index("git push")
    rest = next(p for p in pasos if "git checkout -- web/public/data" in p.get("run", ""))
    assert "failure()" in rest["if"]
    assert any("diff -r" in p.get("run", "") for p in pasos)            # comprobación de determinismo


def test_web_datos_no_consulta_actions_ni_pide_permisos_extra_y_alerta(act):
    texto = ACTUALIZAR.read_text(encoding="utf-8")
    assert "actions: read" not in texto and "api.github.com" not in texto   # el corte de calidad.json es fijo: la instantánea versionada basta
    assert act["permissions"] == {"contents": "read"}
    assert "web-datos" in act["jobs"]["alerta"]["if"]
    assert act["concurrency"]["group"] == "captura-denue" and all("concurrency" not in j for j in act["jobs"].values())


# ---- exportación: conserva los JSON ante un fallo y es idempotente (copia temporal) ----
def _copia(destino: Path) -> Path:
    from pipeline import exportar_web as ew
    for rel in ew.ENTRADAS.values():
        d = destino / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RAIZ / rel, d)
        ficha = RAIZ / (str(rel) + ".meta.json")                      # la puerta de integridad exige la ficha junto a la base
        if ficha.is_file():
            shutil.copy2(ficha, destino / (str(rel) + ".meta.json"))
    # la oferta de hospedaje y el bronce del DENUE se congelan (no dependen de la captura del día)
    from tests.test_exportar_web import FIX_E4, _bronce_sintetico
    shutil.copy2(FIX_E4 / "manzanillo_oferta_hospedaje.csv", destino / ew.ENTRADAS["oferta_hospedaje"])
    filas, _, _ = _bronce_sintetico(FIX_E4 / "manzanillo_oferta_hospedaje.csv")
    dia = destino / "data" / "bronce" / "denue" / "2026-12-01"
    dia.mkdir(parents=True, exist_ok=True)
    (dia / "20261201T000000Z_02_BuscarAreaAct.json").write_text(json.dumps(filas), encoding="utf-8")
    return destino


def test_exportar_es_idempotente_y_no_depende_de_la_hora(tmp_path):
    from pipeline import exportar_web as ew
    raiz = _copia(tmp_path / "r")
    a, b = tmp_path / "a", tmp_path / "b"
    sa = ew.exportar(raiz, a)
    sb = ew.exportar(raiz, b)
    assert sa == sb and set(sa) == set(ew.ARCHIVOS)
    for n in ew.ARCHIVOS:
        assert (a / n).read_bytes() == (b / n).read_bytes()


def test_un_fallo_no_modifica_la_salida_existente(tmp_path):
    from pipeline import exportar_web as ew
    raiz = _copia(tmp_path / "r")
    salida = tmp_path / "web-data"
    ew.exportar(raiz, salida)
    antes = {n: (salida / n).read_bytes() for n in ew.ARCHIVOS}
    (raiz / ew.ENTRADAS["oro_mensual"]).write_text("x\n", encoding="utf-8")     # entrada corrupta
    r = subprocess.run([sys.executable, "-X", "utf8", "-m", "pipeline.exportar_web", "--raiz", str(raiz), "--salida", str(salida)],
                       cwd=RAIZ, capture_output=True, text=True)
    assert r.returncode != 0
    assert {n: (salida / n).read_bytes() for n in ew.ARCHIVOS} == antes
    assert not list(salida.glob("*.tmp"))


def test_web_datos_valida_el_conjunto_exacto_del_contrato_sin_un_numero_fijo(act):
    """La ejecución #7 falló porque el paso exigía 12 archivos escritos a mano cuando el contrato ya tenía 19."""
    paso = next(p for p in act["jobs"]["web-datos"]["steps"] if p.get("name", "").startswith("Exportar y validar"))
    assert "ARCHIVOS" in paso["run"] and "wc -l" not in paso["run"] and "-eq 12" not in paso["run"]


def test_la_comprobacion_del_paso_acepta_la_exportacion_real(tmp_path, monkeypatch):
    """Ejecuta el mismo script del paso contra una exportación real (no solo lee el YAML)."""
    from pipeline import exportar_web as ew
    act = yaml.safe_load((RAIZ / ".github" / "workflows" / "actualizar-datos.yml").read_text(encoding="utf-8"))
    paso = next(p for p in act["jobs"]["web-datos"]["steps"] if p.get("name", "").startswith("Exportar y validar"))
    script = re.search(r"python - <<'PY'\n(.*?)\n\s*PY\n", paso["run"], re.S).group(1)
    script = "\n".join(line[0:] for line in script.splitlines())
    salida = tmp_path / "web-data"
    ew.exportar(_copia(tmp_path / "r"), salida)
    r = subprocess.run([sys.executable, "-c", script], cwd=RAIZ, env={**__import__("os").environ, "RUNNER_TEMP": str(tmp_path)}, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    (salida / "sobrante.json").write_text("{}", encoding="utf-8")
    r = subprocess.run([sys.executable, "-c", script], cwd=RAIZ, env={**__import__("os").environ, "RUNNER_TEMP": str(tmp_path)}, capture_output=True, text=True)
    assert r.returncode != 0 and "sobrante.json" in r.stderr

