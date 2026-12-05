"""Construye docs/reporte-final.pdf (Reporte Técnico Ejecutivo de E4) desde fuentes Markdown del repositorio.

    python docs/reporte-final/construir.py            # escribe docs/reporte-final.pdf (el HTML intermedio queda en la carpeta temporal)

Parte I: docs/reporte-final/reporte-final.md (fuente editable). Parte II: los documentos técnicos de ANEXOS, incluidos íntegros
y sin modificar. Los enlaces relativos se convierten en enlaces al repositorio público en GitHub; las imágenes locales se incrustan.
Necesita: markdown-it-py, websocket-client y pymupdf (para la paginación del índice), y Microsoft Edge o Google Chrome.
Imprime en dos pasadas: la primera localiza la página de cada capítulo y anexo; la segunda escribe el índice con esas páginas.
"""
from __future__ import annotations

import base64
import html
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from markdown_it import MarkdownIt

RAIZ = Path(__file__).resolve().parents[2]
DIR = RAIZ / "docs" / "reporte-final"
SALIDA_PDF = RAIZ / "docs" / "reporte-final.pdf"
SALIDA_HTML = Path(tempfile.gettempdir()) / "reporte-final-e4.html"  # intermedio con rutas locales: fuera del repositorio
REPO = "https://github.com/Leslie581/tdl-turistico-colima"
RAMA = "main"
NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge",
]

# Letra, título y documentos (rutas desde la raíz del repositorio), en el orden en que aparecen.
ANEXOS = [
    ("A", "Propuesta de E0: problema, pregunta central y validación con usuarios", ["docs/E0/propuesta.md"]),
    ("B", "Fuentes, licencias, ética y legalidad", ["docs/fuentes/README.md", "docs/etica-datos.md"]),
    ("C", "Pipeline de datos", ["docs/E1/pipeline.md"]),
    ("D", "Contrato de datos (diccionario y linaje)", ["docs/E1/contrato_datos.md"]),
    ("E", "Transformaciones y limpieza", ["docs/E1/transformaciones.md"]),
    ("F", "Series de tiempo y pronóstico", ["docs/E1/pronostico.md"]),
    ("G", "Experimento factorial 2³, ANOVA y confirmación", ["docs/E2/experimento_2x3.md", "docs/E2/anova_2x3.md"]),
    ("H", "Experimento de dos factores 3×2 e interacciones", ["docs/E2/dos_factores_3x2.md"]),
    ("I", "Diseño completo frente a fraccionado", ["docs/E2/diseno_completo_fraccionado.md"]),
    ("J", "Análisis multivariado: PCA y MANOVA", ["docs/E3/multivariado.md"]),
    ("K", "Plan de aseguramiento de la calidad (IEEE 730)", ["docs/E1/plan_sqa.md"]),
    ("L", "Evaluación ISO/IEC 25010", ["docs/E2/iso25010.md"]),
    ("M", "Evaluación ISO/IEC 25012", ["docs/E2/iso25012.md"]),
    ("N", "Seguridad, respaldo y privacidad", ["docs/E1/seguridad.md"]),
    ("O", "Auditoría cruzada y cierre de hallazgos", ["docs/E2/auditoria-cruzada-recibida.md", "docs/E3/cierre-auditoria.md"]),
    ("P", "Automatización de los flujos y validación en producción", ["docs/E4/automatizacion-flujos.md"]),
    ("Q", "Plataforma web", ["docs/E4/web-plataforma.md"]),
    ("R", "Modelos de proceso, tendencias, retrospectiva PSP y optimización",
     ["docs/E3/modelos-proceso.md", "docs/E3/tendencias.md", "docs/E3/retrospectiva-psp.md", "docs/E3/optimizacion.md"]),
    ("S", "Ficha técnica del dataset publicado", ["docs/E3/datasheet.md"]),
    ("T", "Hallazgos y reporte de inteligencia", ["docs/E4/hallazgos.md", "docs/E4/reporte-inteligencia.md"]),
    ("U", "Disponibilidad y Sello TDL", ["docs/E3/disponibilidad-y-sello.md", "docs/E3/solicitud-sello-tdl.md"]),
    ("V", "Modelo de negocio", ["docs/E4/modelo-negocio.md"]),
    ("W", "Relatorías de E1, E2 y E3", ["docs/relatoria-E1.md", "docs/relatoria-E2.md", "docs/relatoria-E3.md"]),
    ("X", "Relatoría final de E0 a E4", ["docs/relatoria-E4.md"]),
    ("Y", "Cobertura de las preguntas de negocio", ["docs/E4/cobertura-preguntas-negocio.md"]),
]

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10pt; line-height: 1.38; color: #1d2733; margin: 0; }
h1 { font-size: 17pt; color: #103B56; border-bottom: 2px solid #078B95; padding-bottom: 3pt; margin: 0 0 8pt; page-break-before: always; }
h2 { font-size: 12.5pt; color: #103B56; margin: 12pt 0 4pt; page-break-after: avoid; }
h3 { font-size: 11pt; color: #103B56; margin: 10pt 0 3pt; page-break-after: avoid; }
h4, h5, h6 { font-size: 10pt; margin: 8pt 0 2pt; page-break-after: avoid; }
p { margin: 4pt 0; } ul, ol { margin: 4pt 0 4pt 18pt; padding: 0; } li { margin: 1.5pt 0; }
a { color: #0b5f8a; text-decoration: none; word-break: break-word; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 8.6pt; background: #f1f4f7; padding: 0 2px; word-break: break-word; }
pre { background: #f1f4f7; border: 1px solid #d6dde4; padding: 6pt; white-space: pre-wrap; word-break: break-all; font-size: 8.4pt; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
blockquote { margin: 5pt 0; padding: 3pt 8pt; border-left: 3px solid #078B95; background: #f4fafa; }
table { border-collapse: collapse; width: 100%; margin: 3pt 0 8pt; font-size: 8.6pt; table-layout: auto; }
th, td { border: 1px solid #b9c4ce; padding: 2.5pt 4pt; text-align: left; vertical-align: top; word-break: normal; overflow-wrap: break-word; hyphens: manual; }
td code, td a { overflow-wrap: anywhere; }
th { background: #e8eef3; } tr { page-break-inside: avoid; }
.cap { font-size: 8.8pt; font-weight: 600; color: #103B56; margin: 8pt 0 2pt; page-break-after: avoid; }
figure { margin: 8pt 0 10pt; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 205mm; border: 1px solid #d6dde4; }
figcaption { font-size: 8.8pt; color: #333; margin-top: 3pt; text-align: left; }
.anexo-doc img { max-width: 100%; }
.portada { page-break-after: always; height: 255mm; display: flex; flex-direction: column; justify-content: space-between; }
.portada .banda { background: #103B56; color: #fff; padding: 26pt 24pt; border-radius: 8px; }
.portada h1 { color: #fff; border: 0; font-size: 24pt; page-break-before: auto; margin: 6pt 0; }
.portada .sub { color: #E9DCC6; font-size: 13pt; margin: 0; }
.portada table { font-size: 9.5pt; } .portada img { width: 100%; border-radius: 6px; margin: 10pt 0; }
.indice { page-break-after: always; } .indice h1 { page-break-before: auto; }
.indice ol { list-style: none; margin: 0; padding: 0; } .indice li { display: flex; font-size: 9.6pt; margin: 1.2pt 0; }
.indice li a { color: #1d2733; } .indice li .pts { flex: 1; border-bottom: 1px dotted #9aa7b3; margin: 0 4pt 3pt; }
.indice li.parte { font-weight: 700; color: #103B56; margin-top: 7pt; }
.anexo-doc h2 { font-size: 12pt; } .anexo-doc h3 { font-size: 10.8pt; }
.nota-anexo { font-size: 8.8pt; color: #4a5866; border: 1px solid #d6dde4; padding: 4pt 7pt; background: #fafbfc; }
"""

md = MarkdownIt("commonmark", {"html": True, "linkify": False}).enable("table").enable("strikethrough")


def _url_repo(ruta_rel: str, base: Path) -> str | None:
    """Convierte un enlace relativo de un documento en un enlace al repositorio en GitHub (o None si sale del repositorio)."""
    destino, _, ancla = ruta_rel.partition("#")
    if not destino:
        return None
    p = (base / destino).resolve()
    try:
        rel = p.relative_to(RAIZ).as_posix()
    except ValueError:
        return None
    url = f"{REPO}/blob/{RAMA}/{rel}"
    return url + (f"#{ancla}" if ancla else "")


def _procesar_html(h: str, base: Path, demote: int) -> str:
    def enlace(m):
        href = html.unescape(m.group(1))
        if re.match(r"^(https?:|mailto:)", href):
            return m.group(0)
        if href.startswith("#"):
            return '<a class="sin-enlace">'  # anclas internas de documentos incluidos: sin destino en el PDF
        url = _url_repo(href, base)
        return f'<a href="{html.escape(url)}">' if url else '<a class="sin-enlace">'
    h = re.sub(r'<a href="([^"]*)">', enlace, h)

    def imagen(m):
        src, alt = html.unescape(m.group(1)), html.unescape(m.group(2))
        if not re.match(r"^(https?:|data:)", src):
            p = (base / src.split("#")[0]).resolve()
            if not p.exists():
                return f'<span class="sin-enlace">[imagen no disponible: {html.escape(src)}]</span>'
            src = p.as_uri()
        if alt.startswith("Figura:"):
            return f'<figure><img src="{html.escape(src)}" alt="{html.escape(alt[7:].strip())}"><figcaption data-fig="1">{html.escape(alt[7:].strip())}</figcaption></figure>'
        return f'<img src="{html.escape(src)}" alt="{html.escape(alt)}">'
    h = re.sub(r'<img src="([^"]*)" alt="([^"]*)"\s*/?>', imagen, h)
    h = re.sub(r"<p>(<figure>.*?</figure>)</p>", r"\1", h, flags=re.S)
    if demote:
        h = re.sub(r"<(/?)h([1-6])\b", lambda m: f"<{m.group(1)}h{min(6, int(m.group(2)) + demote)}", h)
    return h


def _numerar(h: str) -> str:
    """Numera tablas y figuras en orden. «Tabla: título» antes de una tabla se convierte en su leyenda."""
    n_t = n_f = 0
    partes = re.split(r"(<p>Tabla: .*?</p>\s*<table>|<table>|<figcaption data-fig=\"1\">)", h)
    salida = []
    anexo = None
    for trozo in partes:
        m_anexo = re.findall(r'data-anexo="([A-Z])"', trozo)
        if trozo.startswith("<p>Tabla: "):
            n_t += 1
            titulo = trozo[len("<p>Tabla: "):trozo.index("</p>")]
            salida.append(f'<p class="cap">Tabla {n_t}. {titulo}</p><table>')
        elif trozo == "<table>":
            n_t += 1
            salida.append(f'<p class="cap">Tabla {n_t}' + (f" (Anexo {anexo})" if anexo else "") + ".</p><table>")
        elif trozo == '<figcaption data-fig="1">':
            n_f += 1
            salida.append(f"<figcaption><b>Figura {n_f}.</b> ")
        else:
            salida.append(trozo)
        if m_anexo:
            anexo = m_anexo[-1]
    return "".join(salida)


def construir_html(paginas: dict[str, int] | None) -> str:
    fuente = (DIR / "reporte-final.md").read_text(encoding="utf-8")
    parte1, _, _ = fuente.partition("[[ANEXOS]]")
    h1 = _procesar_html(md.render(parte1), DIR, 0)
    capitulos = []

    def ancla_h1(m):
        texto = re.sub("<[^>]+>", "", m.group(1))
        ident = f"c{len(capitulos) + 1}"
        capitulos.append((ident, html.unescape(texto)))
        return f'<h1 id="{ident}">{m.group(1)}</h1>'
    h1 = re.sub(r"<h1>(.*?)</h1>", ancla_h1, h1)

    anexos_html, entradas_anexos = [], []
    for letra, titulo, docs in ANEXOS:
        ident = f"anexo-{letra}"
        entradas_anexos.append((ident, f"Anexo {letra}. {titulo}"))
        cuerpo = [f'<h1 id="{ident}" data-anexo="{letra}">Anexo {letra}. {html.escape(titulo)}</h1>']
        for d in docs:
            ruta = RAIZ / d
            texto = ruta.read_text(encoding="utf-8")
            texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
            cuerpo.append(f'<p class="nota-anexo">Documento incluido íntegro: <a href="{REPO}/blob/{RAMA}/{d}">{d}</a> (versión de la etiqueta de entrega).</p>')
            cuerpo.append(f'<div class="anexo-doc">{_procesar_html(md.render(texto), ruta.parent, 1)}</div>')
        anexos_html.append("\n".join(cuerpo))

    def linea(ident, texto):
        pag = (paginas or {}).get(ident, "")
        return f'<li><a href="#{ident}">{html.escape(texto)}</a><span class="pts"></span><span>{pag}</span></li>'
    indice = ['<section class="indice"><h1>Índice</h1><ol>', '<li class="parte">Parte I. Reporte ejecutivo</li>']
    indice += [linea(i, t) for i, t in capitulos]
    indice.append('<li class="parte">Parte II. Anexos técnicos (documentos del repositorio, íntegros)</li>')
    indice += [linea(i, t) for i, t in entradas_anexos]
    indice.append("</ol></section>")

    portada = f"""<section class="portada"><div>
<div class="banda"><p class="sub">Trusted Data Lab · Proyecto Integrador · Entrega E4</p>
<h1>Observatorio Turístico Colima-Manzanillo</h1>
<p class="sub">Reporte Técnico Ejecutivo · Documentación integral, reproducción y operación del pipeline,
relatoría final y modelo de negocio</p></div>
<img src="{(DIR / 'figuras' / 'react-comercial.jpg').as_uri()}" alt="Plataforma web del observatorio">
</div><div><table class="np">
<tr><th>Integrantes</th><td>Leslie Valadez Macías (A) · Eimy Melissa Urbina Meza (B)</td></tr>
<tr><th>Materias</th><td>Ingeniería de Datos · Análisis Estadístico · Calidad en los Sistemas de Información</td></tr>
<tr><th>Repositorio</th><td><a href="{REPO}">{REPO}</a> · etiqueta <code>e4</code></td></tr>
<tr><th>Observatorio</th><td><a href="https://leslie581.github.io/tdl-turistico-colima/">leslie581.github.io/tdl-turistico-colima</a> · respaldo: <a href="https://tdl-turistico-colima.streamlit.app">tdl-turistico-colima.streamlit.app</a></td></tr>
<tr><th>Corte</th><td>4 de diciembre de 2026 (hora de la Ciudad de México) · DataTur hasta 2024-12 · DENUE al 2026-12-04</td></tr>
<tr><th>Estado del Sello TDL</th><td><b>No obtenido</b> (disponibilidad 43.75 % en 14 días frente a 95 %)</td></tr>
</table></div></section>"""

    cuerpo = portada + "\n".join(indice) + h1 + '<h1 id="parte2" style="text-align:center;padding-top:90mm;border:0">Parte II. Anexos técnicos</h1>' + "\n".join(anexos_html)
    cuerpo = _numerar(cuerpo)
    return f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Reporte Técnico Ejecutivo E4 · Observatorio Turístico Colima-Manzanillo</title><style>{CSS}</style></head><body>{cuerpo}</body></html>'


def _navegador() -> str:
    for n in NAVEGADORES:
        if Path(n).exists():
            return n
    sys.exit("No se encontró Microsoft Edge ni Google Chrome.")


def imprimir(html_path: Path, pdf_path: Path) -> None:
    import websocket  # websocket-client

    perfil = tempfile.mkdtemp(prefix="reporte-final-")
    proc = subprocess.Popen([_navegador(), "--headless=new", "--no-first-run", "--remote-debugging-port=9341", f"--user-data-dir={perfil}", "about:blank"])
    try:
        for _ in range(60):
            try:
                tabs = json.load(urllib.request.urlopen("http://127.0.0.1:9341/json"))
                break
            except OSError:
                time.sleep(0.5)
        ws = websocket.create_connection([t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"], timeout=600)
        n = [0]

        def cdp(metodo, **params):
            n[0] += 1
            ws.send(json.dumps({"id": n[0], "method": metodo, "params": params}))
            while True:
                r = json.loads(ws.recv())
                if r.get("id") == n[0]:
                    if "error" in r:
                        raise RuntimeError(r["error"])
                    return r.get("result", {})
        cdp("Page.enable")
        cdp("Page.navigate", url=html_path.resolve().as_uri())
        for _ in range(120):
            if cdp("Runtime.evaluate", expression="document.readyState", returnByValue=True)["result"]["value"] == "complete":
                break
            time.sleep(0.5)
        time.sleep(2)
        pie = ('<div style="width:100%;font-size:7.5pt;color:#5a6773;padding:0 16mm;display:flex;justify-content:space-between;font-family:Segoe UI,Arial">'
               '<span>Observatorio Turístico Colima-Manzanillo · Reporte Técnico Ejecutivo E4</span>'
               '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>')
        r = cdp("Page.printToPDF", printBackground=True, preferCSSPageSize=True, displayHeaderFooter=True,
                headerTemplate="<span></span>", footerTemplate=pie, generateDocumentOutline=True, generateTaggedPDF=True)
        pdf_path.write_bytes(base64.b64decode(r["data"]))
        ws.close()
    finally:
        proc.terminate()


def paginas_de(pdf_path: Path, html_txt: str) -> dict[str, int]:
    import pymupdf

    objetivos = {}
    for ident, texto in re.findall(r'<h1 id="([^"]+)"[^>]*>(.*?)</h1>', html_txt):
        objetivos[ident] = html.unescape(re.sub("<[^>]+>", "", texto)).strip()
    doc = pymupdf.open(pdf_path)
    resultado, desde = {}, 2
    for ident, texto in objetivos.items():
        clave = texto[:40]
        for i in range(desde, doc.page_count):
            cabeza = doc[i].get_text()[:400]
            if clave in cabeza:
                resultado[ident] = i + 1
                desde = i
                break
    return resultado


def main() -> int:
    html1 = construir_html(None)
    SALIDA_HTML.write_text(html1, encoding="utf-8")
    imprimir(SALIDA_HTML, SALIDA_PDF)
    paginas = paginas_de(SALIDA_PDF, html1)
    html2 = construir_html(paginas)
    SALIDA_HTML.write_text(html2, encoding="utf-8")
    imprimir(SALIDA_HTML, SALIDA_PDF)
    import pymupdf
    total = pymupdf.open(SALIDA_PDF).page_count
    faltan = [i for i in re.findall(r'<h1 id="([^"]+)"', html2) if i not in paginas and i != "parte2"]
    print(f"{SALIDA_PDF.relative_to(RAIZ)}: {total} páginas; índice con {len(paginas)} entradas" + (f"; sin página: {faltan}" if faltan else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
