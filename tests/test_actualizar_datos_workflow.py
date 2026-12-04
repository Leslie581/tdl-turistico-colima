"""Estructura de actualizar-datos.yml (E4). No demuestra que funcione en GitHub: eso exige una ejecución real (docs/E4/demo-en-vivo.md)."""
import re
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
RUTA = RAIZ / ".github" / "workflows" / "actualizar-datos.yml"
CAPTURA = RAIZ / ".github" / "workflows" / "captura-diaria.yml"
SHAS = {"actions/checkout": "11d5960a326750d5838078e36cf38b85af677262", "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
        "actions/upload-artifact": "ea165f8d65b6e75b540449e92b4886f43607fa02"}


@pytest.fixture(scope="module")
def wf():
    return yaml.safe_load(RUTA.read_text(encoding="utf-8"))


def _cmd(job):
    return "\n".join(p.get("run", "") for p in job["steps"])


def test_disparadores_solo_tras_la_captura_exitosa_o_a_mano(wf):
    on = wf.get("on", wf.get(True))
    assert set(on) == {"workflow_run", "workflow_dispatch"}                      # sin push, schedule ni pull_request: no hay bucle
    assert on["workflow_run"]["workflows"] == [yaml.safe_load(CAPTURA.read_text(encoding="utf-8"))["name"]]
    assert on["workflow_run"]["types"] == ["completed"]
    cond = wf["jobs"]["actualizar"]["if"]
    assert "conclusion == 'success'" in cond and "workflow_dispatch" in cond


def test_comparte_concurrencia_con_la_captura_sin_cancelar_la_que_corre(wf):
    cap = yaml.safe_load(CAPTURA.read_text(encoding="utf-8"))
    assert wf["concurrency"]["group"] == cap["concurrency"]["group"] and wf["concurrency"]["cancel-in-progress"] is False


def test_permisos_minimos_y_escritura_de_incidencias_solo_en_la_alerta(wf):
    assert wf["permissions"] == {"contents": "read"}
    assert "permissions" not in wf["jobs"]["actualizar"]
    assert wf["jobs"]["alerta"]["permissions"] == {"issues": "write"}
    assert wf["jobs"]["alerta"]["needs"] == ["actualizar", "agebs", "web-datos"] and "always()" in wf["jobs"]["alerta"]["if"]
    assert "permissions" not in wf["jobs"]["agebs"] and "permissions" not in wf["jobs"]["web-datos"]


def test_acciones_fijadas_por_sha_y_solo_oficiales():
    texto = RUTA.read_text(encoding="utf-8")
    usos = re.findall(r"^\s*-?\s*uses:\s*(\S+)", texto, flags=re.M)
    assert usos and not re.search(r"uses:\s*\S+@v\d", texto)
    for u in usos:
        nombre, _, ref = u.partition("@")
        assert SHAS.get(nombre) == ref, u


def test_sin_secretos_en_claro_y_solo_la_llave_de_despliegue():
    texto = RUTA.read_text(encoding="utf-8")
    assert re.findall(r"secrets\.(\w+)", texto) == ["CAPTURA_DEPLOY_KEY"] * texto.count("secrets.")   # ni INEGI_TOKEN: no captura
    assert texto.count("secrets.CAPTURA_DEPLOY_KEY") == 3          # un checkout por trabajo que empuja (actualizar, agebs y web-datos)
    assert not re.search(r"(ghp_|github_pat_|BEGIN [A-Z ]*PRIVATE KEY)", texto)


def test_instala_solo_requirements_txt_y_ejecuta_la_puerta_sin_geoespacial(wf):
    cmd = _cmd(wf["jobs"]["actualizar"])
    assert "-r requirements.txt" in cmd and "requirements-lab" not in cmd and "requirements-dev" not in cmd
    assert "pipeline.publicar --geoespacial no" in cmd
    assert not any(p.get("continue-on-error") for p in wf["jobs"]["actualizar"]["steps"])           # si la puerta falla, el trabajo falla


def test_confirma_solo_oro_y_cuarentena_solo_si_hay_cambios_y_con_skip_ci(wf):
    pasos = wf["jobs"]["actualizar"]["steps"]
    i_puerta = next(i for i, p in enumerate(pasos) if "pipeline.publicar" in p.get("run", ""))
    i_commit = next(i for i, p in enumerate(pasos) if "git commit" in p.get("run", ""))
    assert i_puerta < i_commit
    paso = pasos[i_commit]
    assert "hay_cambios == 'true'" in paso["if"] and pasos[i_puerta]["id"] in paso["if"]
    run = paso["run"]
    assert "git add -A -- data/oro data/cuarentena" in run and "data/bronce" not in run and "git add ." not in run
    assert "[skip ci]" in run and "git diff --cached --quiet" in run
    assert "git pull --rebase" in run and run.index("git commit") < run.index("git push")
    assert "--force" not in run and "-f " not in run


def test_los_modulos_que_invoca_existen_y_el_resumen_va_a_step_summary():
    import importlib.util
    for m in set(re.findall(r"python -m ([\w.]+)", RUTA.read_text(encoding="utf-8"))) - {"pip"}:
        assert importlib.util.find_spec(m) is not None, m
    assert "GITHUB_STEP_SUMMARY" in (RAIZ / "pipeline" / "publicar.py").read_text(encoding="utf-8")


def test_la_captura_no_se_modifico_para_encadenar_este_flujo():
    cap = CAPTURA.read_text(encoding="utf-8")
    assert "actualizar-datos" not in cap and "pipeline.publicar" not in cap and "pipeline.ejecutar" not in cap


def test_agebs_solo_corre_si_la_puerta_paso_e_instala_solo_lo_geoespacial(wf):
    j = wf["jobs"]["agebs"]
    assert j["needs"] == "actualizar" and j["if"].strip("${} ") == "needs.actualizar.result == 'success'"     # nunca tras una puerta fallida
    cmd = _cmd(j)
    assert "-r requirements.txt" in cmd and "-r geo-requirements.txt" in cmd
    assert "requirements-lab.txt > geo-requirements.txt" in cmd and "statsmodels" not in cmd and "pip install -r requirements-lab" not in cmd
    lab = (RAIZ / "requirements-lab.txt").read_text(encoding="utf-8")
    for lib in ("geopandas", "shapely", "pyproj", "pyshp", "pyogrio"):
        assert lib in cmd and re.search(rf"^{lib}==", lab, flags=re.M), lib          # versión exacta que se extrae
    assert "pipeline.publicar --geoespacial si" in cmd and not any(p.get("continue-on-error") for p in j["steps"])


def test_agebs_confirma_solo_el_agregado_con_skip_ci(wf):
    paso = next(p for p in wf["jobs"]["agebs"]["steps"] if "git commit" in p.get("run", ""))
    run = paso["run"]
    assert "hay_cambios == 'true'" in paso["if"]
    assert "git add -A -- data/oro/manzanillo_oferta_ageb.csv data/oro/manzanillo_oferta_ageb.meta.json" in run
    assert "[skip ci]" in run and "git diff --cached --quiet" in run and "--force" not in run
    assert wf["jobs"]["agebs"]["steps"][0]["with"]["ssh-key"] == "${{ secrets.CAPTURA_DEPLOY_KEY }}"


def test_agebs_parte_de_la_punta_de_la_rama_y_no_del_commit_del_disparo(wf):
    """Regresión del 3-dic (ejecución 47144022002): con el commit del disparo, agebs regeneraba los cambios de oro que `actualizar` ya
    había confirmado; quedaban sin confirmar y `git pull --rebase` fallaba con «You have unstaged changes»."""
    co = wf["jobs"]["agebs"]["steps"][0]
    assert co["uses"].startswith("actions/checkout@") and co["with"]["ref"] == "${{ github.ref_name }}"
    assert wf["jobs"]["web-datos"]["steps"][0]["with"]["ref"] == "${{ github.ref_name }}"      # mismo criterio en web-datos


@pytest.mark.parametrize("trabajo", ["actualizar", "agebs"])
def test_antes_del_pull_se_exige_un_arbol_limpio_sin_descartar_nada(wf, trabajo):
    run = next(p for p in wf["jobs"][trabajo]["steps"] if "git commit" in p.get("run", ""))["run"]
    guardia = run.index("git status --porcelain --untracked-files=no")
    assert run.index("git commit") < guardia < run.index("git pull --rebase origin") < run.index("git push")
    assert "exit 1" in run[guardia:run.index("git pull --rebase origin")]
    for destructivo in ("git stash", "git checkout --", "git restore", "git reset", "git clean", "--autostash", "--force"):
        assert destructivo not in run, destructivo
