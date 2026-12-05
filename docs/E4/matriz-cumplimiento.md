# Matriz de cumplimiento de E4

Corte: 2026-12-04 · rama `docs/e4-cierre-final`. Fuente de verdad: el PDF oficial del Proyecto Integrador (páginas citadas), más las instrucciones adicionales del docente para E4 (etiqueta `e4` con la presentación y pitch, y el reporte técnico ejecutivo en `docs/reporte-final.pdf`), que lo complementan sin sustituirlo. **Estados:** Cumple (evidencia verificable en el repositorio o en un sitio público), Parcial, Pendiente, No aplica. No se declara cumplimiento sin evidencia. Las páginas «RF p. N» son del [`docs/reporte-final.pdf`](../reporte-final.pdf) (162 páginas). A = Leslie; B = Eimy.

## 1. Entregables de E4 (PDF pp. 21, 22, 28 y 34; instrucciones del docente)
| Pág. | Criterio oficial | Archivo y ruta | Sección o página | Estado | Evidencia verificable | Acción pendiente (responsable) |
|---|---|---|---|---|---|---|
| Docente | Reporte Técnico Ejecutivo en `docs/reporte-final.pdf`: reproducir y operar el pipeline, relatoría final y modelo de negocio | [`docs/reporte-final.pdf`](../reporte-final.pdf); fuente [`docs/reporte-final/`](../reporte-final/README.md) | Caps. 1 a 26 (RF pp. 3 a 34); anexos A a Y (RF pp. 35 a 162) | Parcial | PDF con texto seleccionable, índice paginado, marcadores, tablas y figuras numeradas, enlaces al repositorio | Regenerar con las reflexiones (A, tras recibirlas) |
| 22, 28 | Reporte técnico: arquitectura, fuentes, limpieza, análisis con supuestos, calidad, auditoría, lecciones | `docs/reporte-final.pdf`; [`reporte-tecnico.md`](reporte-tecnico.md) | RF caps. 2 a 11 (pp. 5 a 15) | Cumple | Cada análisis con supuestos y su anexo íntegro | Revisión de B (B) |
| 28 | «Un tercero podría reproducir y operar el observatorio» | `docs/reporte-final.pdf`; [`README.md`](../../README.md) | RF caps. 17 a 19 (pp. 25 a 27) | Parcial | Comandos reales del CI; clon limpio de B ([evidencia](../E3/evidencia/reproducibilidad-clon-limpio-b.md)) | Sin tercero ajeno; se declara (—) |
| 22, 28 | Relatoría final E0 a E4 con una reflexión de cada integrante | [`docs/relatoria-E4.md`](../relatoria-E4.md); RF Anexo X | §1 a §9; RF p. 158 | Cumple | Historia, decisiones, defectos numerados, las dos reflexiones y la conformidad de ambas (§8) | — |
| 22, 28 | Reporte de inteligencia de 2 páginas: tres hallazgos con incertidumbre y recomendaciones | [`evidencia/reporte-inteligencia.pdf`](evidencia/reporte-inteligencia.pdf) | 2 páginas | Cumple | Intervalos de 95 % en [`hallazgos.md`](hallazgos.md) | — |
| 22, 28 | Modelo de negocio: quién paga, cuánto y por qué, con el costo de operar | [`modelo-negocio.md`](modelo-negocio.md); RF cap. 21 | §0 a §7; RF p. 29 | Cumple | Síntesis §0 con las ocho distinciones; costos actuales, futuros y escenario con fórmula; supuestos rotulados; interés sin ventas | Validar precio con clientes (fuera del plazo) |
| 22, 34 | Pitch de 7 min con demo y 5 min de preguntas cruzadas, en las tres preguntas del cliente | [`diapositivas-contenido.md`](diapositivas-contenido.md), [`pitch-guion.md`](pitch-guion.md) | 8 diapositivas, 7:00 | Parcial | Contenido y guion; la presentación se evalúa en sesión | Archivo `evidencia/diapositivas-e4.pdf` (A y B) |
| 22, 28 | Demo en vivo: datos que llegan, pasan la puerta de calidad y actualizan el tablero | [`automatizacion-flujos.md`](automatizacion-flujos.md) §8; [`evidencia/cadena-2026-12-04.md`](evidencia/cadena-2026-12-04.md); RF cap. 20 | RF p. 28 | Cumple | Ejecuciones 47428923010 → 47429270427 → 47429576803 en verde con oro nuevo | — |
| 34 | Plan B obligatorio: video del flujo completo | [`plan-videos.md`](plan-videos.md) §2 | [Video](https://drive.google.com/file/d/1dnmzn2Nro73nvpRuVXh_2faSabZgh1de/view?usp=sharing) | Cumple | 2:15 con las ejecuciones reales del 4-dic | — |
| 22 | Video de 2 minutos para el portafolio | [`plan-videos.md`](plan-videos.md) §3 | [Carpeta](https://drive.google.com/drive/folders/1FQXISFDDemhhKf6BcweL9BCrYsHMdS2z?usp=drive_link) | Cumple | 2:00 sobre las 10 diapositivas | Verificar que la carpeta sea pública |
| 23, 28 | Preguntas cruzadas: ambas responden cualquier materia (defensa individual) | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | §2 y §4 | Cumple (material) | Guía cruzada | Estudio individual (A y B) |
| 28 | Bono Sello TDL (+5): todos los criterios cumplidos | RF cap. 16; [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md) | RF p. 23 | No obtenido | Disponibilidad 43.75 % (7 de 16) frente a 95 % | No se declara (—) |
| 28 | Bono cliente real (+5): carta o video de alguien del sector | [`modelo-negocio.md`](modelo-negocio.md) §1 y §6 | §6 | No acreditado | Interés tras ver una demo; sin carta ni video | Solo si llega una carta o video auténtico (A y B) |
| 21 | Umbrales del Sello: completitud ≥ 95 %, cobertura ≥ 60 %, 0 secretos, 0 críticos, reproducibilidad por un tercero | RF cap. 16; [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md) | RF p. 23 | Parcial | 100 %; 87 %; 0; 0; reproducibilidad parcial | — |
| 21 | Temas de E3/E4: Mahalanobis, normal multivariada, MANOVA, PCA; MoProSoft, CMMI, PSP/TSP, SPICE y tendencias; optimización; documentación de datasets y licencias; presentación de resultados | [`multivariado.md`](../E3/multivariado.md), [`modelos-proceso.md`](../E3/modelos-proceso.md), [`tendencias.md`](../E3/tendencias.md), [`optimizacion.md`](../E3/optimizacion.md), [`datasheet.md`](../E3/datasheet.md) | RF caps. 8, 12, 13 y anexos J, R, S | Cumple | Documentos entregados en E3 e integrados | — |
| 12 | Ficha `docs/E4/ENTREGA.md` con tres apartados por materia y enlaces directos | [`ENTREGA.md`](ENTREGA.md) | Apartados por materia | Cumple | Enlaces solo a archivos del repositorio o sitios públicos | — |
| 8, 12 | Etiqueta `e4` antes de las 23:59 del día de entrega y registro en el formulario | — | — | Pendiente | — | Crear la etiqueta con autorización, CI en verde y conformidad; registrar el enlace (A) |
| 13 | Ningún issue abierto sin respuesta | Issues #37 y #43; [`evidencia/comentarios-issues.md`](evidencia/comentarios-issues.md) | — | Parcial | #37 cerrado; #43 con condición de cierre cumplida | Publicar el comentario 2 y cerrar #43 (A) |
| 21 | Registros PSP/TSP de E4 | [`calidad/e4/`](../../calidad/e4/README.md), [`psp-e4-propuesta.md`](psp-e4-propuesta.md) | — | Cumple | A: 20 actividades (720 min) y 6 defectos (85 min dentro del total); B: 12 actividades (360 min) y 7 defectos; equipo 1,080 min de esfuerzo sumado y 13 defectos | — |
| 8 | Uso de IA generativa declarado | [`ENTREGA.md`](ENTREGA.md); RF cap. 25 | RF p. 33 | Cumple | Herramienta y uso declarados | — |

## 2. Contenidos exigidos por el docente para el reporte final
| Contenido | Dónde (RF) | Estado |
|---|---|---|
| Portada, identificación, índice y resumen ejecutivo | pp. 1 a 3 | Cumple |
| Fundamentación, problemática, objetivos y preguntas de negocio | cap. 1 (p. 4); Anexos A y Y | Cumple |
| Arquitectura y diagrama del flujo de datos | cap. 2 (p. 5), Figura 1; Anexo C | Cumple |
| Fuentes, licencias, ética y legalidad | cap. 3 (p. 6); Anexos B y S | Cumple |
| Captura, limpieza, integración, capas, diccionario y linaje | cap. 4 (p. 7); Anexos C, D y E | Cumple |
| Puertas de calidad, CI y supuestos estadísticos | cap. 5 (p. 8) | Cumple |
| Series de tiempo, pronóstico, selección de modelos y residuos | cap. 6 (p. 9); Anexo F | Cumple |
| Diseño de experimentos, ANOVA, interacciones y confirmación | cap. 7 (p. 11); Anexos G, H e I | Cumple |
| PCA, MANOVA, supuestos e interpretación de negocio | cap. 8 (p. 12); Anexo J | Cumple |
| SQA, IEEE 730, ISO/IEC 25010 y 25012 | cap. 9 (p. 13); Anexos K, L y M | Cumple |
| Seguridad, respaldo y privacidad | cap. 10 (p. 14); Anexo N | Cumple |
| Auditoría cruzada, hallazgos y correcciones | cap. 11 (p. 15); Anexo O | Cumple (AC-E2-02 abierto y declarado) |
| MoProSoft, CMMI, PSP y tendencias | cap. 12 (p. 16); Anexo R | Cumple; PSP de E4: A 720 min y B 360 min (1,080 min de esfuerzo sumado) |
| Optimización medida antes y después | cap. 13 (p. 17); Anexo R | Cumple |
| Seis criterios del Sello TDL | cap. 16 (p. 23); Anexo U | Cumple (estado real: no obtenido) |
| Observatorio React y Streamlit con capturas definitivas | cap. 15 (p. 19); Anexo Q | Cumple |
| Instalación reproducible, dependencias, configuración y comandos | caps. 17 y 18 (pp. 25 y 26) | Cumple |
| Operación, horarios, recuperación de fallos y mantenimiento | cap. 19 (p. 27); Anexo P | Cumple |
| Validación en producción del PR #48 | cap. 20 (p. 28) | Cumple |
| Inteligencia, incertidumbre y recomendaciones | cap. 14 (p. 18); Anexo T | Cumple |
| Modelo de negocio y sostenibilidad | cap. 21 (p. 29); Anexo V | Cumple |
| Relatoría completa de E0 a E4 | cap. 22 (p. 30); Anexos W y X | Cumple |
| Reflexiones individuales | cap. 23 (p. 31) | A y B incorporadas (textos propios, sin cambios); el PDF se regenera al cierre |
| Declaración de uso de IA | cap. 25 (p. 33) | Cumple |
| Conclusiones, limitaciones, referencias y anexos | cap. 26 (p. 34); Parte II | Cumple |

## 3. Requisitos acumulativos de E0 a E3 (PDF pp. 6 a 8)
| Pág. | Requisito | Evidencia | Estado |
|---|---|---|---|
| 6 | Captura multifuente: al menos dos fuentes, una capturando sola a diario; fuente especializada en E2 | DENUE (API, diaria) y DataTur; Marco Geoestadístico ([`geoespacial.md`](../E2/geoespacial.md)); [`captura-diaria.yml`](../../.github/workflows/captura-diaria.yml) | Cumple (disponibilidad por debajo del objetivo) |
| 6 | Almacén por capas con diccionario de datos | [`contrato_datos.md`](../E1/contrato_datos.md), [`data/oro/`](../../data/oro) | Cumple |
| 6 | Laboratorio estadístico reproducible | [`laboratorio/`](../../laboratorio) | Cumple |
| 6 | Sistema de calidad: plan SQA, defectos y tiempo, pruebas, CI, fiabilidad | [`plan_sqa.md`](../E1/plan_sqa.md), [`calidad/`](../../calidad/README.md), [`ci.yml`](../../.github/workflows/ci.yml), [`fiabilidad.md`](../E1/fiabilidad.md) | Cumple |
| 7 | Serie de al menos 36 periodos y al menos 3 grupos | 108 meses de DataTur; 3 tipos de centro de playa (19 centros) | Cumple |
| 7 | Scraping ético y cero datos personales | Solo APIs y descargas oficiales; [`etica-datos.md`](../etica-datos.md); privacidad RNF-PRI-03 | Cumple |
| 8 | Todo en GitHub y reproducible por cualquiera | Repositorio público; RF cap. 17 | Parcial (sin tercero ajeno) |
| 13 | Etiquetas `e0` a `e3` intactas | Etiquetas del repositorio | Cumple |

## 4. Validación final antes de la etiqueta `e4`
| Comprobación | Estado al corte |
|---|---|
| Archivos obligatorios presentes | Completos (videos enlazados en `ENTREGA.md`). Diapositivas: [`evidencia/diapositivas-e4.pdf`](evidencia/diapositivas-e4.pdf) |
| Enlaces y rutas válidos | Revisión automática de enlaces relativos de `ENTREGA.md` y de esta matriz: sin rotos |
| Cifras consistentes y fechadas | Corte 2026-12-04 en reporte final, ENTREGA, relatoría, reporte técnico y requisitos |
| Evidencias accesibles desde el repositorio | Evidencias de cierre copiadas a `docs/E4/evidencia/` |
| Reproducibilidad y operación documentadas | RF caps. 17 a 19 |
| Ausencia de secretos y datos personales | `gitleaks` en el CI; sin rutas locales ni datos personales en los archivos nuevos |
| Issues atendidos | #43 pendiente de cerrar |
| CI en verde | 723 pruebas locales en verde; CI de la rama al hacer push |
| Conformidad de ambas | Registrada el 2026-12-04 (relatoría §8) |
