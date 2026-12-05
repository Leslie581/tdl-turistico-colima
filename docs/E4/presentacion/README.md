# Diapositivas del pitch de E4 (fuente editable)

| Archivo | Qué es |
|---|---|
| [`diapositivas-e4.pptx`](diapositivas-e4.pptx) | Presentación editable (PowerPoint): 10 diapositivas, gráficas nativas editables y notas del orador con el tiempo y la voz de cada una |
| [`construir.js`](construir.js) | Constructor: lee los datos reales del repositorio y escribe el `.pptx` |
| [`img/`](img) | Foto de la bahía (convertida a JPEG desde `web/public/img/`, CC BY-SA 4.0; atribución en [`web/public/img/ATRIBUCION.md`](../../../web/public/img/ATRIBUCION.md)) y recorte de la captura de Pronósticos |
| [`../evidencia/diapositivas-e4.pdf`](../evidencia/diapositivas-e4.pdf) | PDF de entrega, exportado con PowerPoint |

## De dónde sale cada cifra
| Diapositiva | Dato | Archivo |
|---|---|---|
| 4 | Ocupación 2024 de los 19 destinos de playa; lugar de Manzanillo | `web/public/data/comparador.json` |
| 5 | 2019, 2024 con la oferta de 2019 y 2024 observado | `laboratorio/hallazgos/resultados/hallazgos.json` (`h2_recuperacion`) |
| 6 | Perfil mensual 2022-2024 y su promedio | `laboratorio/hallazgos/resultados/hallazgos.json` (`h3_estacionalidad`) |
| 7 | RMSE 2.64 frente a 2.75; MANOVA con n = 19 | [`docs/E1/pronostico.md`](../../E1/pronostico.md), [`docs/E3/multivariado.md`](../../E3/multivariado.md) |
| 9 | Costos y precio hipotético | [`modelo-negocio.md`](../modelo-negocio.md) §0, §4 y §5 |
| 10 | Criterios del Sello y disponibilidad (corte 2026-12-04) | `web/public/data/calidad.json` (`criterios_sello`, `disponibilidad`, `seguimiento_sello`) |

Las capturas de pantalla son del sitio publicado (ver [`docs/reporte-final/README.md`](../../reporte-final/README.md)).

## Cómo regenerar
Requisitos: Node.js 18 o posterior, `pptxgenjs` (incluye `jszip`) y Microsoft PowerPoint para el PDF.

```powershell
npm install --prefix $env:TEMP\deck pptxgenjs
$env:NODE_PATH = "$env:TEMP\deck\node_modules"; node docs/E4/presentacion/construir.js
```

Exportar el PDF: abrir `diapositivas-e4.pptx` en PowerPoint y elegir Archivo › Exportar › PDF, con destino `docs/E4/evidencia/diapositivas-e4.pdf`. Si se edita el `.pptx` a mano, volver a ejecutar el constructor sobrescribe esos cambios: editar entonces `construir.js`.
