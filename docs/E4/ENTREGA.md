# Entrega E4 · Observatorio de Ocupación Hotelera de Colima — Manzanillo
Equipo: Leslie Valadez Macías (integrante A, `Leslie581`) y Eimy Melissa Urbina Meza (integrante B, `eimymuz`) · Etiqueta: `e4` (pendiente: no creada; se crea solo con autorización y con el CI en verde) · Tablero: https://tdl-turistico-colima.streamlit.app

**Estado: BORRADOR al 2026-12-02 (actualizado tras el esquema web 1.1.0).** Repositorio: https://github.com/Leslie581/tdl-turistico-colima · Demo Day: 2026-12-02 · Entrega: 2026-12-04 · Plantilla: PDF del Proyecto Integrador (p. 33) y «E4 — Demo Day y reporte final» (pp. 21–22, 28). Esta ficha enlaza solo lo que existe en `main`; lo demás figura como **pendiente**, sin enlace. No contiene calificaciones ni estimaciones de calificación.

## Resumen en tres líneas
1. **Hecho:** flujo automático `actualizar-datos` validado en GitHub (ejecución #4) con publicación de la plataforma web; los tres hallazgos validados y el reporte de inteligencia de 2 páginas ([`hallazgos.md`](hallazgos.md), [`reporte-inteligencia.md`](reporte-inteligencia.md)); reporte técnico consolidado ([`reporte-tecnico.md`](reporte-tecnico.md)); guion del pitch, contenido de las diapositivas, banco de preguntas cruzadas, modelo de negocio con costos y precios como hipótesis, plan de videos y esquema de la relatoría final ([`docs/E4/`](.)).
2. **Pendiente:** la relatoría final con las reflexiones de cada integrante, la revisión de B del reporte técnico, el diseño de las diapositivas, el video de respaldo y el de 2 minutos, el ensayo de la demo en vivo, los datos reales del modelo de negocio, el PSP de E4 y la etiqueta `e4`.
3. **Límites declarados:** el Sello TDL **no está obtenido** (disponibilidad 43.75 % en 14 días frente a 95 %; recuperación proyectada 2026-12-14, solo escenario); no hay cliente real ni precio validado; el pronóstico es **histórico, generado con datos hasta 2024** (autorizado por el profesor), no una predicción respecto de hoy; la optimización del pipeline completo fue de 2.2 %; el MANOVA no detecta diferencia entre tipos de centro.

## Ingeniería de Datos
| Criterio de la rúbrica E4 | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| **Demo en vivo**: datos que llegan, pasan la puerta de calidad y actualizan el tablero (PDF p. 22) | [`pitch-guion.md`](pitch-guion.md) §4 y §5, [`captura-diaria.yml`](../../.github/workflows/captura-diaria.yml), [`pipeline/`](../../pipeline), [`tablero/streamlit_app.py`](../../tablero/streamlit_app.py), [`bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) | [`demo-en-vivo.md`](demo-en-vivo.md), [`automatizacion-flujos.md`](automatizacion-flujos.md), [`actualizar-datos.yml`](../../.github/workflows/actualizar-datos.yml). El flujo automático existe y se validó el 2026-12-02: la ejecución #4 de `actualizar-datos` terminó en verde y disparó `web`, que publicó la plataforma. **Pendiente:** ensayar la demo; si falla, plan B |
| **Plan B**: video grabado del flujo completo (p. 34) | [`plan-videos.md`](plan-videos.md) | Secuencia exacta en [`plan-videos.md`](plan-videos.md) §5; **grabación pendiente** |
| **Fuentes y dataset**: de dónde salen los datos (primera pregunta del cliente) | [`docs/fuentes/README.md`](../fuentes/README.md), [`datasheet.md`](../E3/datasheet.md), [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md), [`data/oro/`](../../data/oro) | Sin cambios respecto de E3; datos CC BY 4.0 |
| **Optimización medida** | [`optimizacion.md`](../E3/optimizacion.md) | Pequeña en el pipeline completo (2.2 %); no se presenta como logro mayor |
| **Reporte técnico: arquitectura, fuentes y limpieza** | [`reporte-tecnico-estructura.md`](reporte-tecnico-estructura.md) (índice) | Consolidado en [`reporte-tecnico.md`](reporte-tecnico.md) con las evidencias de E0 a E4; **pendiente** la revisión de B y las cifras finales del 4-dic |

## Análisis Estadístico
| Criterio de la rúbrica E4 | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| **Reporte de inteligencia de 2 páginas**: tres hallazgos claros, con incertidumbre comunicada (pp. 22, 28) | [`reporte-inteligencia-esquema.md`](reporte-inteligencia-esquema.md) | [`reporte-inteligencia.md`](reporte-inteligencia.md) (PDF de 2 páginas en [`evidencia/`](evidencia/reporte-inteligencia.pdf)) con tres hallazgos validados ([`hallazgos.md`](hallazgos.md)). Pendiente: revisión final de B |
| **Cómo sabemos que es cierto** (segunda pregunta del cliente): pronóstico con intervalos, supuestos y límites | [`pronostico.md`](../E1/pronostico.md), [`multivariado.md`](../E3/multivariado.md), [`anova_2x3.md`](../E2/anova_2x3.md) | El modelo elegido por RMSE no supera a la referencia ingenua en MAE ni MAPE; MANOVA sin diferencia detectable (n = 19, potencia baja); M de Box no confiable |
| **Preguntas cruzadas** sobre estadística y defensa individual (p. 23) | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) §2 y §4 | Guía de estudio cruzada lista; el estudio es de cada integrante |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica E4 | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| **Pitch** de 7 minutos (con demo) y 5 de preguntas cruzadas (pp. 22, 34) | [`pitch-guion.md`](pitch-guion.md), [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Guion con tiempos y plan B; contenido en [`diapositivas-contenido.md`](diapositivas-contenido.md); **diseño y ensayo pendientes** |
| **Por qué se puede confiar** (tercera pregunta): calidad, auditoría, Sello | [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md), [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md), [`cierre-auditoria.md`](../E3/cierre-auditoria.md) | **Sello no obtenido.** 4 de 6 criterios cumplen, reproducibilidad parcial (sin tercero ajeno), disponibilidad no cumple. AC-E2-02 abierto |
| **Modelo de negocio**: quién paga, cuánto y por qué, con costo de operar (p. 22) | [`modelo-negocio.md`](modelo-negocio.md) | Precios como hipótesis con fórmula; sin disposición de pago comprobada (solo 1 de 9 pagaría sin condiciones en la encuesta de E0); falta validar con clientes reales |
| **Relatoría final** E0 a E4 con una reflexión de cada integrante (p. 22) | [`relatoria-E4.md`](../relatoria-E4.md), [`relatoria-final-estructura.md`](relatoria-final-estructura.md) | Historia de E0 a E4, decisiones, defectos y resultado final redactados; **pendientes las dos reflexiones individuales y la conformidad** (las escribe cada integrante) |
| **Bono: cliente real** (carta o video; p. 28) | Plan en [`modelo-negocio.md`](modelo-negocio.md) §6 | **Sin evidencia.** No se fabrica; no se declara |
| **Registros PSP** (E4 separado) | [`calidad/README.md`](../../calidad/README.md) | **Pendiente:** filas de E4 solo con actividades reales confirmadas por cada integrante |
| **Requisitos oficiales y mejoras propias** | [`requisitos-oficiales-vs-mejoras.md`](requisitos-oficiales-vs-mejoras.md) | Lista interna de requisitos y evidencia; las mejoras (React, comparador de 64 destinos, DENUE ampliado, flujo automatizado) no sustituyen ningún requisito |

## Relatoría de etapa
La relatoría final está en [`relatoria-E4.md`](../relatoria-E4.md), con las reflexiones individuales pendientes; su estructura y cronogramas, en [`relatoria-final-estructura.md`](relatoria-final-estructura.md). Relatorías de etapa existentes: [`relatoria-E1.md`](../relatoria-E1.md), [`relatoria-E2.md`](../relatoria-E2.md), [`relatoria-E3.md`](../relatoria-E3.md). Conformidad de A y B: pendiente (no registrada).

## Issues de la entrega anterior
Consulta a la API pública de GitHub (`/repos/Leslie581/tdl-turistico-colima/issues?state=all`) el 2026-12-01:
- **Issues de docentes sobre E3:** ninguno; el único issue (excluyendo solicitudes de integración) es el #37.
- **Issue #37** (`captura-fallida`, abierto el 2026-12-01): alerta automática de captura fallida (ejecución n.º 29). No es un issue docente y sigue **abierto**: se cierra al confirmarse una captura programada exitosa. Commit que lo cierra: **pendiente**.
- Hallazgos de la auditoría cruzada recibida: AC-E2-01, AC-E2-03 y AC-E2-04 atendidos; **AC-E2-02 (disponibilidad) abierto**. Detalle y commits en [`docs/E3/ENTREGA.md`](../E3/ENTREGA.md) y [`cierre-auditoria.md`](../E3/cierre-auditoria.md).

## Uso de IA generativa
Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación y verificaciones, incluidos los documentos de esta carpeta; no cuenta como revisión independiente. Las reflexiones individuales no se redactan con IA. Lo que no pueda explicarse en la defensa no cuenta (PDF p. 8).

## Pendientes y limitaciones
- **Disponibilidad:** NO CUMPLE; recuperación proyectada 2026-12-14 solo con una captura programada exitosa cada día del 1 al 14-dic (escenario). Detalle en [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md).
- **Piloto de DENUE ampliado y plataforma web:** son mejoras propias, no requisitos del PDF; la plataforma responde 25 de 27 preguntas de negocio con datos reales, la 16 en parte (Anuario de Colima 2022) y la 17 queda pendiente (sin fuente oficial de tarifas); el DENUE ampliado (ejecuciones 46972414678 y 46972849220) alimenta «Ecosistema económico» y la comparación de los 10 municipios de Colima. Prioridades y estado: [`prioridades-e4.md`](prioridades-e4.md) y [`cobertura-preguntas-negocio.md`](cobertura-preguntas-negocio.md).
- **Cliente real y precio:** sin validar.
- **Reproducibilidad por un tercero ajeno al equipo:** no existe; la revisión independiente la hizo B ([evidencia](../E3/evidencia/reproducibilidad-clon-limpio-b.md)).
- **Etiqueta `e4`:** no creada; requiere autorización y CI en verde en `main`.
