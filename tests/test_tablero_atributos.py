"""Regresión del AttributeError del tablero público (E3): `cg.cargar_multivariado` no existía en el módulo importado.

Comprueba, sin necesidad de Streamlit ni Altair (análisis estático), que todo `cg.<nombre>` y `gr.<nombre>` que usa `tablero/streamlit_app.py`
está definido en `tablero/cargador.py` / `tablero/graficas.py`, y que la aplicación protege la caché de módulos de Streamlit."""
import ast
from pathlib import Path

TABLERO = Path(__file__).resolve().parents[1] / "tablero"


def _definidos(archivo: str) -> set[str]:
    nombres: set[str] = set()
    for n in ast.parse((TABLERO / archivo).read_text(encoding="utf-8")).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            nombres.add(n.name)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                nombres |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            nombres.add(n.target.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            nombres |= {(a.asname or a.name).split(".")[0] for a in n.names}
    return nombres


def _usados(alias: str) -> set[str]:
    arbol = ast.parse((TABLERO / "streamlit_app.py").read_text(encoding="utf-8"))
    return {n.attr for n in ast.walk(arbol) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == alias}


def test_todo_lo_que_usa_la_app_de_cargador_existe():
    faltan = _usados("cg") - _definidos("cargador.py")
    assert not faltan, f"streamlit_app.py usa cg.{sorted(faltan)} y cargador.py no lo define"
    assert "cargar_multivariado" in _usados("cg")           # el uso que falló en el tablero público


def test_todo_lo_que_usa_la_app_de_graficas_existe():
    faltan = _usados("gr") - _definidos("graficas.py")
    assert not faltan, f"streamlit_app.py usa gr.{sorted(faltan)} y graficas.py no lo define"


def test_la_app_descarta_los_modulos_hermanos_en_memoria_y_los_importa_del_disco():
    texto = (TABLERO / "streamlit_app.py").read_text(encoding="utf-8")
    assert 'for _modulo in ("cargador", "graficas")' in texto and "sys.modules.pop(_modulo, None)" in texto
