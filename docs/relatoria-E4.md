# Relatoría final E0 a E4 · Observatorio de Ocupación Hotelera de Colima — Manzanillo
Leslie Valadez Macías (A) y Eimy Melissa Urbina Meza (B) · 2026-11-09 a 2026-12-04 · Hora de la Ciudad de México. Integra las relatorías de etapa ([E1](relatoria-E1.md), [E2](relatoria-E2.md), [E3](relatoria-E3.md)) y la ficha de [E0](E0/ENTREGA.md). **Conformidad de A y B con esta relatoría: pendiente** (no registrada). Las reflexiones individuales (§6) las escribe cada integrante.

## 1. ¿Qué nos propusimos?
Responder, con datos oficiales y verificables, **cómo ha evolucionado la ocupación hotelera de Manzanillo entre 2016 y 2024, qué patrón estacional tiene y con qué error puede pronosticarse** ([propuesta](E0/propuesta.md) §2), para propietarios, gerentes e inversionistas hoteleros, con una asociación o una dependencia de turismo como clientes alternativos. Criterios de éxito: datos que viajan de bronce a oro sin intervención y con puerta de calidad; análisis estadístico con supuestos declarados; un tablero público; y el Sello TDL, que exige 95 % de disponibilidad de la captura.

## 2. ¿Qué hicimos? La historia de E0 a E4
| Etapa | Fechas | Qué se logró | Tiempo registrado |
|---|---|---|---|
| **E0** Propuesta | 9 al 12-nov | Pregunta central, fuentes (DataTur Base70 y DENUE), captura diaria en Actions, encuesta y entrevista (registro parcial), migración desde el prototipo | Ver la [ficha de E0](E0/ENTREGA.md) |
| **E1** Pipeline y pronóstico | 12 y 13-nov | Bronce, plata y oro con puerta de calidad y cuarentena; pronóstico elegido por RMSE con Ljung-Box (SARIMA) frente a tres alternativas; tablero en Streamlit | A: 960 min (retrospectivos); B: ver [relatoría E1](relatoria-E1.md) |
| **E2** Geoespacial y experimentos | 21 al 23-nov | Oferta del DENUE por AGEB sin coordenadas; experimento 2³, diseño 3×2, comparación 2⁴ frente a 2⁴⁻¹ y confirmación; auditoría cruzada | A: 533 min (retrospectivos); B: 118 min |
| **E3** Multivariado, calidad y Sello | 24-nov al 1-dic | PCA y MANOVA por centro (n = 19); privacidad RNF-PRI-03 con supresión complementaria; optimización medida; MoProSoft, CMMI y PSP; reparación de la captura; solicitud del Sello | A: 410 min (retrospectivos); B: 162 min |
| **E4** Demo Day y entrega final | 1 al 4-dic | Cadena automática captura → calidad → plata y oro → AGEB → datos web → publicación, validada en GitHub; tres hallazgos validados y reporte de inteligencia de 2 páginas; plataforma web en React con 25 de 27 preguntas de negocio respondidas con datos reales y una más en parte; reporte técnico, pitch, modelo de negocio y materiales de los videos | Pendiente: PSP de E4 confirmado por cada integrante ([`calidad/e4/`](../calidad/e4/README.md)) |

**E4 en detalle.** El 1-dic se integraron seis líneas de trabajo en el PR #42 (automatización, datos para la web, React, entregables, piloto DENUE y publicación automática). El 2-dic la ejecución #4 de `actualizar-datos` terminó en verde y disparó el despliegue de la plataforma en GitHub Pages (demostración académica, no alojamiento comercial). Después se añadieron, con datos reales y cálculos reproducibles, la ocupación por categoría de hotel, la descomposición estacional con meses atípicos, el tamaño, tipo e incorporación al directorio de los establecimientos, el peso de la playa frente a las ciudades y los destinos de perfil parecido. Streamlit se conservó como tablero de respaldo. El DENUE ampliado se ejecutó el 2-dic (agencias, restaurantes, recreación, transporte y cultura por AGEB, y conteos de los 10 municipios de Colima) con sus controles en verde; antes de publicar se detectó y corrigió un riesgo de reconstrucción de celdas protegidas entre dos archivos. Se añadió además un escenario de estrés rotulado como tal.

## 3. ¿Qué decidimos y por qué?
Las decisiones de cada etapa, con su alternativa descartada y su fuente, están en [`docs/E4/relatoria-final-estructura.md`](E4/relatoria-final-estructura.md) §2. Las de mayor peso:
1. **Alcance honesto desde E0:** ocupación y estacionalidad, sin tarifas ni rentabilidad, porque no hay fuente de precios.
2. **Elegir el pronóstico con un criterio fijado antes de comparar (E1):** RMSE con Ljung-Box. El modelo elegido casi no supera al ingenuo estacional (2.64 frente a 2.75 puntos) y así se reporta.
3. **No forzar la disponibilidad (E2 y E3):** se conservó el dictamen NO CUMPLE y no se diluyeron fallos con ejecuciones manuales.
4. **Unidad estadística correcta (E3):** MANOVA con 19 centros y permutación; con 171 filas habría sido pseudorreplicación.
5. **Privacidad por diseño (E2 a E4):** ningún producto publica coordenadas, claves ni celdas de 1 o 2 establecimientos; en E4 la exportación falla si una celda protegida pudiera reconstruirse.
6. **Dos plataformas (E4):** Streamlit como tablero oficial y respaldo; React como evolución propia, sin servidor, alimentada por los mismos datos.

## 4. ¿Qué salió mal y cómo lo corregimos?
El cronograma completo, con números de defecto de cada registro, está en [`docs/E4/relatoria-final-estructura.md`](E4/relatoria-final-estructura.md) §3. Los hechos más costosos:
- **Siete capturas perdidas (23 al 29-nov, defecto 37 de A):** pruebas que importaban una librería que la captura no instala. Se corrigió y se concilió la disponibilidad con el historial de Actions; las capturas no se recuperan.
- **Pruebas atadas a datos vivos (defectos 44 y 45 de A):** cada captura exitosa rompía la siguiente; se congelaron las entradas de prueba.
- **Disponibilidad:** 43.75 % en 14 días frente a 95 %; el Sello TDL **no está obtenido**. La recuperación al 2026-12-14 es solo un escenario.
- **E4:** la captura no actualizaba el oro mensual ni el agregado por AGEB y los datos web no estaban en la cadena; se resolvió con el flujo `actualizar-datos`. Su numeración como defectos queda para el PSP de E4.

## 5. ¿Qué aprendimos de cada materia?
**Ingeniería de Datos.** Un sistema automático solo es confiable si se mide desde fuera: la bitácora decía 94 % y el cruce con Actions mostró 61.54 %. Automatizar la cadena completa exigió serializar los flujos que escriben y evitar que los commits del bot disparen otros flujos.
**Análisis Estadístico.** Contar filas no es contar unidades independientes; «no se detecta diferencia» no es «son iguales»; y un pronóstico con buen error puede no superar a una referencia simple. En E4, la fuerza de la estacionalidad de Manzanillo es 0.27 con los meses de COVID y 0.84 sin ellos: el periodo analizado cambia la conclusión.
**Calidad en los Sistemas de Información.** Los objetivos de calidad sirven cuando se publican también los que no se cumplen; la trazabilidad (hashes, linaje, contrato de datos) permitió detectar y explicar cada fallo.

## 6. Reflexiones individuales
### Reflexión de A (Leslie Valadez Macías)
*Pendiente: la escribe A en primera persona, sobre las tres materias, con un ejemplo concreto del proyecto (guía en [`relatoria-final-estructura.md`](E4/relatoria-final-estructura.md) §4).*

### Reflexión de B (Eimy Melissa Urbina Meza)
*Pendiente: la escribe B en primera persona, sobre las tres materias, con un ejemplo concreto del proyecto.*

## 7. Resultado final frente al objetivo
| Objetivo | Resultado |
|---|---|
| Datos de bronce a oro sin intervención | **Cumple** desde el 2-dic (cadena automática validada en GitHub) |
| Pronóstico con error medido | **Cumple**, con la ventaja sobre el ingenuo declarada como pequeña |
| Tablero público | **Cumple**: Streamlit y la plataforma React |
| Sello TDL | **No obtenido** (disponibilidad 43.75 % en 14 días) |
| Cliente real y precio validado | **Sin evidencia**; el modelo de negocio usa hipótesis rotuladas |

## 8. Evidencias
[`docs/E4/ENTREGA.md`](E4/ENTREGA.md) · [`reporte-tecnico.md`](E4/reporte-tecnico.md) · [`reporte-inteligencia.md`](E4/reporte-inteligencia.md) · [`hallazgos.md`](E4/hallazgos.md) · [`automatizacion-flujos.md`](E4/automatizacion-flujos.md) · [`web-plataforma.md`](E4/web-plataforma.md) · [`cobertura-preguntas-negocio.md`](E4/cobertura-preguntas-negocio.md) · relatorías de etapa y fichas de entrega de E0 a E3.

*Uso de IA generativa:* Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación y verificaciones; no cuenta como revisión independiente. Las reflexiones individuales no se redactan con IA.
