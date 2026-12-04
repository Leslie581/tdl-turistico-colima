# Entrega E4 · Observatorio de Ocupación Hotelera de Colima — Manzanillo
Equipo: Leslie Valadez Macías (integrante A, `Leslie581`) y Eimy Melissa Urbina Meza (integrante B, `eimymuz`) · Etiqueta: `e4` (pendiente: no creada; se crea solo con autorización y con el CI en verde) · Plataforma web: https://leslie581.github.io/tdl-turistico-colima/ · Respaldo (Streamlit): https://tdl-turistico-colima.streamlit.app

**Estado al 2026-12-03, versión publicada:** código del PR #47 (`d1815f2`), desplegado el 2026-12-03 a las 11:18 (hora de la Ciudad de México). **Corte de las métricas dinámicas** (disponibilidad y Sello): captura del 2026-12-03 de las 09:51 (ejecución 47143508684), publicada por `actualizar-datos` 47160432505; DataTur hasta 2024-12; DENUE al 2026-12-03. Repositorio: https://github.com/Leslie581/tdl-turistico-colima · Demo Day: 2026-12-02 · Entrega: 2026-12-04 · Plantilla: PDF del Proyecto Integrador (p. 33) y «E4 — Demo Day y reporte final» (pp. 21–22, 28). Esta ficha enlaza solo lo que existe en `main`; lo demás figura como **pendiente**, sin enlace. No contiene calificaciones ni estimaciones de calificación.

## Resumen en tres líneas
1. **Hecho:** cadena automática captura → calidad → oro → AGEB → datos web → publicación (verde el 3-dic: `actualizar-datos` 47160432505 y `web` 47160775699); plataforma React y Streamlit con las mismas cifras; tres hallazgos validados y reporte de inteligencia de 2 páginas; reporte técnico, relatoría (sin reflexiones), modelo de negocio, contenido de diapositivas y guiones de video actualizados al 3-dic.
2. **Pendiente:** las dos reflexiones y la conformidad; el PSP de E4 con duraciones confirmadas; el archivo de diapositivas; la grabación de los dos videos; la revisión de B del reporte técnico y del de inteligencia; la aprobación de la corrección de `agebs` y su comprobación con una ejecución automática con oro nuevo; la integración del rediseño de interfaz de B (rama `feature/e4-ux-paneles-eimy`, implementado localmente, **no publicado**) y, después, el manual y las capturas definitivas; el cierre de los issues #37 y #43; la etiqueta `e4`.
3. **Límites declarados:** el Sello TDL **no está obtenido** (43.75 % en 14 días frente a 95 %; 65.52 % acumulada; 4 de 6 desde la reparación; la fecha 2026-12-14 es un escenario); no hay cliente real ni precio validado; el pronóstico es **histórico, con datos hasta 2024** (autorizado por el profesor); la optimización del pipeline completo fue de 2.2 %; el MANOVA no detecta diferencia entre tipos de centro.

## Ingeniería de Datos
| Criterio de la rúbrica E4 | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| **Demo en vivo**: datos que llegan, pasan la puerta de calidad y actualizan el tablero (PDF p. 22) | [`pitch-guion.md`](pitch-guion.md) §4 y §5, [`captura-diaria.yml`](../../.github/workflows/captura-diaria.yml), [`pipeline/`](../../pipeline), [`tablero/streamlit_app.py`](../../tablero/streamlit_app.py), [`bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) | [`demo-en-vivo.md`](demo-en-vivo.md), [`automatizacion-flujos.md`](automatizacion-flujos.md), [`actualizar-datos.yml`](../../.github/workflows/actualizar-datos.yml). Validado el 2-dic (#4) y de nuevo el 3-dic (47160432505 → `web` 47160775699). Las ejecuciones automáticas 1, 5 y 9 (1 al 3-dic, días con oro nuevo) fallaron en `agebs` (checkout del commit del disparo) y la web se publicó con una ejecución posterior; corrección y prueba de regresión preparadas ([`automatizacion-flujos.md`](automatizacion-flujos.md) §8) |
| **Plan B**: video grabado del flujo completo (p. 34) | [`plan-videos.md`](plan-videos.md) | Guion definitivo en [`plan-videos.md`](plan-videos.md); **grabación pendiente** (enlace: pendiente) |
| **Fuentes y dataset**: de dónde salen los datos (primera pregunta del cliente) | [`docs/fuentes/README.md`](../fuentes/README.md), [`datasheet.md`](../E3/datasheet.md), [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md), [`data/oro/`](../../data/oro) | Sin cambios respecto de E3; datos CC BY 4.0 |
| **Optimización medida** | [`optimizacion.md`](../E3/optimizacion.md) | Pequeña en el pipeline completo (2.2 %); no se presenta como logro mayor |
| **Reporte técnico: arquitectura, fuentes y limpieza** | [`reporte-tecnico-estructura.md`](reporte-tecnico-estructura.md) (índice) | [`reporte-tecnico.md`](reporte-tecnico.md) actualizado con la versión publicada del 3-dic; **pendiente** la revisión de B |

## Análisis Estadístico
| Criterio de la rúbrica E4 | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| **Reporte de inteligencia de 2 páginas**: tres hallazgos claros, con incertidumbre comunicada (pp. 22, 28) | [`reporte-inteligencia-esquema.md`](reporte-inteligencia-esquema.md) | [`reporte-inteligencia.md`](reporte-inteligencia.md) (PDF de 2 páginas en [`evidencia/`](evidencia/reporte-inteligencia.pdf)) con tres hallazgos validados ([`hallazgos.md`](hallazgos.md)). Pendiente: revisión final de B |
| **Cómo sabemos que es cierto** (segunda pregunta del cliente): pronóstico con intervalos, supuestos y límites | [`pronostico.md`](../E1/pronostico.md), [`multivariado.md`](../E3/multivariado.md), [`anova_2x3.md`](../E2/anova_2x3.md) | El modelo elegido por RMSE no supera a la referencia ingenua en MAE ni MAPE; MANOVA sin diferencia detectable (n = 19, potencia baja); M de Box no confiable |
| **Preguntas cruzadas** sobre estadística y defensa individual (p. 23) | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) §2 y §4 | Guía de estudio cruzada lista; el estudio es de cada integrante |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica E4 | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| **Pitch** de 7 minutos (con demo) y 5 de preguntas cruzadas (pp. 22, 34) | [`pitch-guion.md`](pitch-guion.md), [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Contenido definitivo en [`diapositivas-contenido.md`](diapositivas-contenido.md); **archivo de diapositivas pendiente** (enlace: pendiente) |
| **Por qué se puede confiar** (tercera pregunta): calidad, auditoría, Sello | [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md), [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md), [`cierre-auditoria.md`](../E3/cierre-auditoria.md) | **Sello no obtenido.** 4 de 6 criterios cumplen, reproducibilidad parcial (sin tercero ajeno), disponibilidad no cumple (corte 2026-12-03). AC-E2-02 abierto |
| **Modelo de negocio**: quién paga, cuánto y por qué, con costo de operar (p. 22) | [`modelo-negocio.md`](modelo-negocio.md) | Costos actuales ($0 de infraestructura, tiempo humano por medir), costos futuros por cotizar y escenario de precio con supuestos rotulados; sin cliente ni precio validado (1 de 9 pagaría sin condiciones en la encuesta de E0) |
| **Relatoría final** E0 a E4 con una reflexión de cada integrante (p. 22) | [`relatoria-E4.md`](../relatoria-E4.md), [`relatoria-final-estructura.md`](relatoria-final-estructura.md) | Historia de E0 a E4, decisiones, defectos y resultado final redactados; **pendientes las dos reflexiones individuales y la conformidad** (las escribe cada integrante) |
| **Bono: cliente real** (carta o video; p. 28) | Plan en [`modelo-negocio.md`](modelo-negocio.md) §6 | **Sin evidencia.** No se fabrica; no se declara |
| **Registros PSP** (E4 separado) | [`calidad/README.md`](../../calidad/README.md) | Actividades y defectos con evidencia recuperados; **duraciones por confirmar** por cada integrante |
| **Requisitos oficiales y mejoras propias** | [`requisitos-oficiales-vs-mejoras.md`](requisitos-oficiales-vs-mejoras.md) | Lista interna de requisitos y evidencia; las mejoras (React, comparador de 64 destinos, DENUE ampliado, flujo automatizado) no sustituyen ningún requisito |

## Relatoría de etapa
La relatoría final está en [`relatoria-E4.md`](../relatoria-E4.md), con las reflexiones individuales pendientes; su estructura y cronogramas, en [`relatoria-final-estructura.md`](relatoria-final-estructura.md). Relatorías de etapa existentes: [`relatoria-E1.md`](../relatoria-E1.md), [`relatoria-E2.md`](../relatoria-E2.md), [`relatoria-E3.md`](../relatoria-E3.md). Conformidad de A y B: pendiente (no registrada).

## Issues de la entrega anterior
Consulta a la API pública de GitHub el 2026-12-03:
- **Issues de docentes sobre E3:** ninguno.
- **Issue #37** (`captura-fallida`, abierto por el bot el 2026-12-01 por la ejecución n.º 29): la captura programada volvió a terminar en verde (última: 47143508684, 2026-12-03). Comentario de resolución preparado; se cierra con ese enlace.
- **Issue #43** (`publicacion-fallida`, abierto por el bot el 2026-12-01 y actualizado por la ejecución 47144022002 del 3-dic): `actualizar-datos` 47160432505 publicó todo en verde; la causa del fallo de `agebs` está diagnosticada y corregida (pendiente de aprobación). Se cierra cuando la corrección esté en `main`.
- Hallazgos de la auditoría cruzada recibida: AC-E2-01, AC-E2-03 y AC-E2-04 atendidos; **AC-E2-02 (disponibilidad) abierto**. Detalle en [`docs/E3/ENTREGA.md`](../E3/ENTREGA.md) y [`cierre-auditoria.md`](../E3/cierre-auditoria.md).

## Uso de IA generativa
Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación y verificaciones, incluidos los documentos de esta carpeta; no cuenta como revisión independiente. Las reflexiones individuales no se redactan con IA. Lo que no pueda explicarse en la defensa no cuenta (PDF p. 8).

## Pendientes y limitaciones
- **Disponibilidad (corte 2026-12-03):** NO CUMPLE; 2026-12-14 solo bajo el escenario de una captura programada exitosa por día desde el 4-dic. Detalle en [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md).
- **Piloto de DENUE ampliado y plataforma web:** son mejoras propias, no requisitos del PDF; la plataforma responde 25 de 27 preguntas de negocio con datos reales, la 16 en parte (Anuario de Colima 2022) y la 17 queda pendiente (sin fuente oficial de tarifas); el DENUE ampliado (ejecuciones 46972414678 y 46972849220) alimenta «Ecosistema económico» y la comparación de los 10 municipios de Colima. Prioridades y estado: [`prioridades-e4.md`](prioridades-e4.md) y [`cobertura-preguntas-negocio.md`](cobertura-preguntas-negocio.md).
- **Cliente real y precio:** sin validar.
- **Reproducibilidad por un tercero ajeno al equipo:** no existe; la revisión independiente la hizo B ([evidencia](../E3/evidencia/reproducibilidad-clon-limpio-b.md)).
- **Etiqueta `e4`:** no creada; requiere autorización y CI en verde en `main`.
