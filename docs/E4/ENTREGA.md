# Entrega E4 · Observatorio Turístico Colima-Manzanillo
Equipo: Leslie Valadez Macías (integrante A, `Leslie581`) y Eimy Melissa Urbina Meza (integrante B, `eimymuz`) · Etiqueta: `e4` (**pendiente**: se crea solo con autorización, conformidad de ambas y CI en verde) · Demo Day: 2026-12-02 · Reporte final: 2026-12-04.

**Corte:** 2026-12-04 (hora de la Ciudad de México). Versión publicada: rediseño de B (PR #49, `636f105`) con la corrección de `agebs` (PR #48), actualizada por la cadena automática del 4-dic; métricas dinámicas con la captura programada del 2026-12-04 de las 15:28 (ejecución 47428923010); DataTur hasta 2024-12; DENUE al 2026-12-04. Esta ficha enlaza solo archivos del repositorio o sitios públicos; lo que no existe figura como **pendiente**, sin enlace. No contiene calificaciones ni estimaciones de calificación. Control requisito por requisito: [`matriz-cumplimiento.md`](matriz-cumplimiento.md).

## Paquete de entrega (enlaces directos)
| Entregable | Archivo o enlace | Estado |
|---|---|---|
| **Reporte Técnico Ejecutivo** (ruta exigida) | [`docs/reporte-final.pdf`](../reporte-final.pdf) · fuente editable y regeneración: [`docs/reporte-final/`](../reporte-final/README.md) | Generado; integra la relatoría y el modelo de negocio. Se regenera al recibir las reflexiones |
| Reporte técnico (Markdown) | [`reporte-tecnico.md`](reporte-tecnico.md) | Actualizado al 4-dic |
| Reporte de inteligencia (2 páginas) | [`evidencia/reporte-inteligencia.pdf`](evidencia/reporte-inteligencia.pdf) · [`reporte-inteligencia.md`](reporte-inteligencia.md) · [`hallazgos.md`](hallazgos.md) | Completo |
| Relatoría final E0 a E4 | [`docs/relatoria-E4.md`](../relatoria-E4.md) | Reflexiones de A y B incorporadas (§6); conformidad de A y de B registradas el 2026-12-04 (§8) |
| Modelo de negocio | [`modelo-negocio.md`](modelo-negocio.md) | Completo con supuestos rotulados; sin cliente ni precio validado |
| Registros PSP de E4 | [`calidad/e4/`](../../calidad/e4/README.md) · propuesta de distribución: [`psp-e4-propuesta.md`](psp-e4-propuesta.md) | A: 720 min (20 actividades) y 6 defectos (85 min, dentro del total) registrados como estimación retrospectiva de Leslie; sin minutos de Demo Day. B: 360 min (12 actividades, incluido su Demo Day confirmado) y 7 defectos dentro del rediseño. **Equipo: 1,080 min (18 h) de esfuerzo sumado, no tiempo transcurrido; 13 defectos** |
| Dataset publicado, licencia y ficha técnica | [`data/oro/`](../../data/oro) · [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md) · [`datasheet.md`](../E3/datasheet.md) | Publicado (CC BY 4.0 de origen) |
| Observatorio (plataforma web) | <https://leslie581.github.io/tdl-turistico-colima/> | Publicado (paneles Comercial y Analítico; modo claro y oscuro) |
| Tablero de respaldo (Streamlit) | <https://tdl-turistico-colima.streamlit.app> | Publicado; mismo cálculo del Sello |
| Manual de usuario | [`evidencia/manual-usuario.pdf`](evidencia/manual-usuario.pdf) | Versión del 4-dic (mejora propia; no la pide el PDF) |
| Presentación (pitch) | Contenido: [`diapositivas-contenido.md`](diapositivas-contenido.md) · guion: [`pitch-guion.md`](pitch-guion.md) · archivo: [`evidencia/diapositivas-e4.pdf`](evidencia/diapositivas-e4.pdf) · fuente editable: [`presentacion/`](presentacion/README.md) | Hecho: 10 diapositivas, 7:00 con la demo; ensayo pendiente |
| Video de respaldo de la demo (plan B) | [Video en Google Drive](https://drive.google.com/file/d/1dnmzn2Nro73nvpRuVXh_2faSabZgh1de/view?usp=sharing) · guion: [`plan-videos.md`](plan-videos.md) §2 | Grabado y publicado (2:15, ejecuciones reales del 4-dic) |
| Video de portafolio (2 min) | [Carpeta en Google Drive](https://drive.google.com/drive/folders/1FQXISFDDemhhKf6BcweL9BCrYsHMdS2z?usp=drive_link) · guion: [`plan-videos.md`](plan-videos.md) §3 | Grabado y publicado (2:00, sobre las 10 diapositivas) |
| Preparación de preguntas cruzadas | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Lista |
| Evidencias de cierre | [`evidencia/cadena-2026-12-04.md`](evidencia/cadena-2026-12-04.md) · [`evidencia/simulacion-agebs-2026-12-04.md`](evidencia/simulacion-agebs-2026-12-04.md) · [`evidencia/diagnostico-capturas-2026-12-04.md`](evidencia/diagnostico-capturas-2026-12-04.md) · [`evidencia/comentarios-issues.md`](evidencia/comentarios-issues.md) | Verificadas con la API pública de GitHub |

## Rúbrica de E4 (PDF p. 28; una calificación para las tres materias)
| Criterio (puntos) | Evidencia principal | Estado |
|---|---|---|
| Pitch (20): tres preguntas del cliente con evidencia y en tiempo | [`diapositivas-contenido.md`](diapositivas-contenido.md), [`pitch-guion.md`](pitch-guion.md) | Se evalúa en la sesión del Demo Day; el repositorio no registra la presentación. Diapositivas: [`evidencia/diapositivas-e4.pdf`](evidencia/diapositivas-e4.pdf) |
| Demo en vivo (20): datos que llegan, pasan la puerta de calidad y actualizan el tablero | [`demo-en-vivo.md`](demo-en-vivo.md), [`automatizacion-flujos.md`](automatizacion-flujos.md) §8, [`evidencia/cadena-2026-12-04.md`](evidencia/cadena-2026-12-04.md); plan B: [`plan-videos.md`](plan-videos.md) §2 | Cadena validada en producción el 4-dic; video de respaldo pendiente |
| Reporte de inteligencia (20): tres hallazgos con incertidumbre | [`evidencia/reporte-inteligencia.pdf`](evidencia/reporte-inteligencia.pdf) | Completo |
| Reporte técnico y relatoría final (20): un tercero podría reproducir y operar | [`docs/reporte-final.pdf`](../reporte-final.pdf) caps. 17 a 20; [`README.md`](../../README.md); [`docs/relatoria-E4.md`](../relatoria-E4.md) | Completo salvo la reflexión de B y la conformidad; reproducción verificada por B, sin tercero ajeno |
| Preguntas cruzadas (10): ambas responden cualquier materia | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Se evalúa en la sesión |
| Modelo de negocio (10): cliente, precio y costo de operación | [`modelo-negocio.md`](modelo-negocio.md) | Síntesis en §0 (cliente, necesidad, valor, precio, costos actuales y futuros, sostenibilidad, interés frente a ventas); supuestos rotulados; sin ventas ni precio aceptado |
| Bono Sello TDL (+5) | [`docs/reporte-final.pdf`](../reporte-final.pdf) cap. 16; [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md) | **No obtenido**: disponibilidad 43.75 % en 14 días frente a 95 % |
| Bono cliente real (+5) | [`modelo-negocio.md`](modelo-negocio.md) §1 y §6 | **No acreditado**: interés de la persona entrevistada en E0 tras ver una demo; sin carta ni video |

## Ingeniería de Datos
| Requisito | Evidencia | Nota |
|---|---|---|
| Arquitectura, fuentes y limpieza (reporte técnico) | [`docs/reporte-final.pdf`](../reporte-final.pdf) caps. 2 a 4 y anexos B a E; [`docs/fuentes/README.md`](../fuentes/README.md); [`pipeline.md`](../E1/pipeline.md); [`contrato_datos.md`](../E1/contrato_datos.md) | Bronce con hash, plata, oro, cuarentena con motivo |
| Captura automática y demo | [`captura-diaria.yml`](../../.github/workflows/captura-diaria.yml), [`actualizar-datos.yml`](../../.github/workflows/actualizar-datos.yml), [`web.yml`](../../.github/workflows/web.yml), [`bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) | Validada en producción con oro nuevo: captura [47428923010](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47428923010) → `actualizar-datos` [47429270427](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429270427) → `web` [47429576803](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429576803) |
| Reproducción y operación por un tercero | [`docs/reporte-final.pdf`](../reporte-final.pdf) caps. 17 a 19; [`README.md`](../../README.md); [`reproducibilidad-clon-limpio-b.md`](../E3/evidencia/reproducibilidad-clon-limpio-b.md) | Comandos reales del CI; sin tercero ajeno que lo haya hecho |
| Dataset y optimización | [`datasheet.md`](../E3/datasheet.md), [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md), [`optimizacion.md`](../E3/optimizacion.md) | Mejora del proceso completo: 2.2 % |
| Plataforma | [`web-plataforma.md`](web-plataforma.md), [`web/CONTRATO.md`](../../web/CONTRATO.md), [`evidencia/manual-usuario.pdf`](evidencia/manual-usuario.pdf) | Mejora propia; contrato 1.4.0 |

## Análisis Estadístico
| Requisito | Evidencia | Nota |
|---|---|---|
| Reporte de inteligencia: tres hallazgos con incertidumbre | [`evidencia/reporte-inteligencia.pdf`](evidencia/reporte-inteligencia.pdf), [`hallazgos.md`](hallazgos.md) | 54.7 % y lugar 30 de 63; +8.3 pp con 2.6 pp por menor oferta; septiembre 43.3 % |
| Cómo sabemos que es cierto: supuestos de cada análisis | [`docs/reporte-final.pdf`](../reporte-final.pdf) caps. 6 a 8 y anexos F a J; [`pronostico.md`](../E1/pronostico.md); [`anova_2x3.md`](../E2/anova_2x3.md); [`multivariado.md`](../E3/multivariado.md) | El pronóstico casi no supera al ingenuo; MANOVA sin diferencia detectable (n = 19) |
| Laboratorio reproducible | [`laboratorio/`](../../laboratorio) | `python -m laboratorio.hallazgos.calcular`, `python -m laboratorio.pronosticos.ejecutar --fuente oro` |
| Preguntas cruzadas | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Guía cruzada |

## Calidad en los Sistemas de Información
| Requisito | Evidencia | Nota |
|---|---|---|
| Sistema de calidad, CI y pruebas | [`docs/reporte-final.pdf`](../reporte-final.pdf) caps. 5 y 9 a 12; [`plan_sqa.md`](../E1/plan_sqa.md); [`ci.yml`](../../.github/workflows/ci.yml); [`iso25010.md`](../E2/iso25010.md); [`iso25012.md`](../E2/iso25012.md) | 723 pruebas de Python en verde al corte |
| Sello TDL: estado de los seis criterios | [`docs/reporte-final.pdf`](../reporte-final.pdf) cap. 16; [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md); [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md) | **No obtenido**; 43.75 % en 14 días (7 de 16), 66.67 % acumulada (20 de 30), 5 de 7 desde la reparación; el 14-dic es un escenario |
| Auditoría y defectos | [`cierre-auditoria.md`](../E3/cierre-auditoria.md); [`calidad/e4/`](../../calidad/e4/README.md) | 0 críticos; AC-E2-02 (mayor) abierto |
| Modelos de proceso y PSP | [`modelos-proceso.md`](../E3/modelos-proceso.md), [`retrospectiva-psp.md`](../E3/retrospectiva-psp.md), [`psp-e4-propuesta.md`](psp-e4-propuesta.md) | PSP de E4: A 720 min, B 360 min; equipo 1,080 min (esfuerzo sumado) |
| Modelo de negocio | [`modelo-negocio.md`](modelo-negocio.md) | $0 de infraestructura; escenario de 650 a 1,733 MXN por cliente al mes (supuestos) |

## Relatoría
Relatoría final: [`docs/relatoria-E4.md`](../relatoria-E4.md) (también Anexo X del reporte final). Relatorías de etapa: [`relatoria-E1.md`](../relatoria-E1.md), [`relatoria-E2.md`](../relatoria-E2.md), [`relatoria-E3.md`](../relatoria-E3.md). **Reflexiones y conformidad de A y B incorporadas.**

## Issues
- **#37** (`captura-fallida`): cerrado con el comentario de resolución.
- **#43** (`publicacion-fallida`): corregido en el PR #48 y comprobado en producción el 4-dic; comentario de cierre preparado en [`evidencia/comentarios-issues.md`](evidencia/comentarios-issues.md). **Pendiente de cerrar** en GitHub.
- Issues de docentes sobre E3: ninguno (consulta a la API pública del 2026-12-03).

## Uso de IA generativa
Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación, capturas de pantalla y la integración del reporte final; no cuenta como revisión independiente. Las reflexiones individuales no se redactan con IA. Lo que no pueda explicarse en la defensa no cuenta (PDF p. 8).

## Pendientes antes de la etiqueta `e4`
Cierre del issue #43; CI en verde en `main` tras fusionar `docs/e4-cierre-final`.
