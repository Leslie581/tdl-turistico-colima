"""Renderiza docs/relatoria-E3.md a PDF A4 (márgenes de 2 cm, cuerpo de 10.5 pt, tablas de 9 pt) y cuenta sus páginas.

    python calidad/relatoria_a_pdf.py                      # escribe docs/E3/evidencia/relatoria-E3.pdf y muestra el número de páginas
    python calidad/relatoria_a_pdf.py --entrada docs/relatoria-E3.md --salida /ruta/salida.pdf

Es la comprobación del límite de «máximo dos páginas» del PDF del proyecto. Necesita Microsoft Edge o Google Chrome (modo headless) y, para contar páginas,
``pdftotext`` (poppler); si no está, cuenta los objetos ``/Type /Page`` del PDF. El convertidor Markdown → HTML es mínimo y cubre solo lo que usa la relatoría
(títulos, párrafos, listas, tablas, negritas, cursivas, código en línea y enlaces); no sustituye a un procesador Markdown completo.
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge",
]
CSS = """
@page { size: A4; margin: 2cm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.3; margin: 0; }
h1 { font-size: 15pt; margin: 0 0 4pt 0; } h2 { font-size: 12pt; margin: 8pt 0 3pt 0; } h3 { font-size: 11pt; margin: 6pt 0 2pt 0; }
p { margin: 3pt 0; } ul, ol { margin: 3pt 0 3pt 16pt; padding: 0; } li { margin: 1pt 0; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 3pt 0; }
th, td { border: 1px solid #999; padding: 1.5pt 4pt; text-align: left; vertical-align: top; }
code { font-family: Consolas, monospace; font-size: 9pt; } a { color: #1a4f9c; text-decoration: none; }
"""


def _en_linea(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\w)", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def md_a_html(md: str) -> str:
    salida: list[str] = []
    lineas = md.splitlines()
    i = 0
    while i < len(lineas):
        l = lineas[i]
        if l.startswith("|"):                                   # tabla
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                filas.append([c.strip() for c in lineas[i].strip().strip("|").split("|")])
                i += 1
            cab, cuerpo = filas[0], [f for f in filas[2:]]
            salida.append("<table><tr>" + "".join(f"<th>{_en_linea(c)}</th>" for c in cab) + "</tr>"
                          + "".join("<tr>" + "".join(f"<td>{_en_linea(c)}</td>" for c in f) + "</tr>" for f in cuerpo) + "</table>")
            continue
        m = re.match(r"(#{1,3}) (.*)", l)
        if m:
            n = len(m.group(1))
            salida.append(f"<h{n}>{_en_linea(m.group(2))}</h{n}>")
        elif re.match(r"\s*(\d+\.|[-*]) ", l):
            ordenada = bool(re.match(r"\s*\d+\.", l))
            items = []
            while i < len(lineas) and re.match(r"\s*(\d+\.|[-*]) ", lineas[i]):
                items.append(re.sub(r"^\s*(\d+\.|[-*]) ", "", lineas[i]))
                i += 1
            etiqueta = "ol" if ordenada else "ul"
            salida.append(f"<{etiqueta}>" + "".join(f"<li>{_en_linea(x)}</li>" for x in items) + f"</{etiqueta}>")
            continue
        elif l.strip():
            salida.append(f"<p>{_en_linea(l)}</p>")
        i += 1
    return f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(salida)}</body></html>"


def navegador() -> str:
    for ruta in NAVEGADORES:
        if Path(ruta).exists():
            return ruta
    raise SystemExit("No se encontró Microsoft Edge ni Chrome para renderizar el PDF.")


def contar_paginas(pdf: Path) -> int:
    exe = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
    if Path(exe).exists() or shutil.which("pdftotext"):
        r = subprocess.run([exe, "-layout", str(pdf), "-"], capture_output=True, check=True)
        return r.stdout.count(b"\f")
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))


def renderizar(entrada: Path, salida: Path) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        htm = Path(tmp) / "relatoria.html"
        htm.write_text(md_a_html(entrada.read_text(encoding="utf-8")), encoding="utf-8")
        salida.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([navegador(), "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={salida}", htm.as_uri()],
                       check=True, capture_output=True, timeout=120)
    return contar_paginas(salida)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", type=Path, default=RAIZ / "docs" / "relatoria-E3.md")
    ap.add_argument("--salida", type=Path, default=RAIZ / "docs" / "E3" / "evidencia" / "relatoria-E3.pdf")
    a = ap.parse_args(argv)
    entrada, salida = a.entrada.resolve(), a.salida.resolve()      # rutas absolutas: el navegador no resuelve las relativas
    n = renderizar(entrada, salida)
    print(f"{salida}: {n} página(s)")
    return 0 if n <= 2 else 1


if __name__ == "__main__":
    sys.exit(main())
