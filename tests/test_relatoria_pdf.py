"""Convertidor Markdown -> HTML de calidad/relatoria_a_pdf.py (la renderización a PDF necesita un navegador y no se prueba aquí)."""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("relatoria_a_pdf", RAIZ / "calidad" / "relatoria_a_pdf.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def test_convierte_titulos_tablas_listas_y_enlaces():
    md = "# T\n\n## 1. Uno\n\n| a | b |\n|---|---|\n| **x** | `y` |\n\n1. primero\n2. segundo\n\nTexto con [enlace](a.md) y *cursiva*.\n"
    h = r.md_a_html(md)
    assert "<h1>T</h1>" in h and "<h2>1. Uno</h2>" in h
    assert "<th>a</th>" in h and "<td><strong>x</strong></td>" in h and "<td><code>y</code></td>" in h
    assert "<ol><li>primero</li><li>segundo</li></ol>" in h
    assert '<a href="a.md">enlace</a>' in h and "<em>cursiva</em>" in h


def test_la_relatoria_real_tiene_las_seis_preguntas_en_orden():
    h = r.md_a_html((RAIZ / "docs" / "relatoria-E3.md").read_text(encoding="utf-8"))
    posiciones = [h.index(f"<h2>{n}. ") for n in range(1, 7)]
    assert posiciones == sorted(posiciones)
