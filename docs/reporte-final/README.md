# Fuente del Reporte Técnico Ejecutivo de E4

Genera [`docs/reporte-final.pdf`](../reporte-final.pdf), la ruta exigida por el docente para la entrega E4.

| Archivo | Qué es |
|---|---|
| [`reporte-final.md`](reporte-final.md) | Parte I (reporte ejecutivo, capítulos 1 a 26). Fuente editable |
| [`construir.py`](construir.py) | Constructor: añade portada e índice paginado, incluye íntegros los documentos de la Parte II (lista `ANEXOS`), numera tablas y figuras, convierte los enlaces relativos en enlaces al repositorio y paginación al pie |
| [`figuras/`](figuras) | Diagrama de arquitectura (SVG editable) y capturas de la plataforma React y de Streamlit |

## Cómo regenerar el PDF
Requisitos: Python 3.13, Microsoft Edge o Google Chrome, y las bibliotecas `markdown-it-py` (ya fijada en `requirements-dev.txt`), `websocket-client` y `pymupdf`.

```powershell
python -m pip install -r requirements-dev.txt websocket-client pymupdf
python docs/reporte-final/construir.py
```

El constructor imprime dos veces con el navegador sin ventana (protocolo de depuración): la primera localiza la página de cada capítulo y anexo, y la segunda escribe el índice con esas páginas. El HTML intermedio se escribe en la carpeta temporal del sistema (contiene rutas locales) y no se versiona. Al terminar muestra el número de páginas y si algún capítulo quedó sin página en el índice.

## Cuándo regenerarlo
- Al incorporar las reflexiones individuales (capítulo 23 de `reporte-final.md` y §6 de `docs/relatoria-E4.md`, que es el Anexo X).
- Si cambia cualquier documento incluido como anexo: el PDF los toma tal como estén en el repositorio.
- Las cifras dinámicas (disponibilidad, Sello) del capítulo 16 tienen corte fijo al 2026-12-04; no se actualizan solas.

## Capturas de pantalla
Las capturas de la plataforma se tomaron del sitio publicado el 2026-12-04 con el navegador sin ventana; las de Pronósticos e Inteligencia territorial provienen de la revisión del 3-dic (mismos datos). La de Streamlit es del tablero del repositorio ejecutado en local (`python -m streamlit run tablero/streamlit_app.py`) con los datos del 4-dic.
