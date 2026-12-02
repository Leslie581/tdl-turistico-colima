# Cobertura de las 27 preguntas de negocio en la plataforma React

Revisión al 2026-12-02 de qué responde hoy [la plataforma web](web-plataforma.md) (8 secciones) frente a las 27 preguntas definidas en [`propuesta-evolucion-e4.md`](propuesta-evolucion-e4.md). Es una mejora de la línea B: no sustituye ningún requisito del PDF. Criterio: **Responde** = hay una visualización o cifra rotulada que contesta la pregunta; **Parcial** = contesta una parte; **Falta con datos que ya tenemos** = se puede calcular sin otra fuente; **Requiere otra fuente o el piloto** = hoy no se puede contestar sin inventar. Verificado contra los títulos y el código de las páginas; el detalle de cada gráfica se confirma en la revisión visual.

| # | Pregunta (resumen) | Estado | Dónde / qué falta |
|---|---|---|---|
| 1 | Ocupación de los próximos 12 meses y su margen | Responde | Pronósticos (rotulado «pronóstico histórico generado con datos hasta 2024») |
| 2 | Temporada baja y su profundidad | Responde | Demanda (perfil mensual, calendario de calor) |
| 3 | Manzanillo frente a otros destinos de playa | Responde | Panorama y Comparador (ranking y percentil) |
| 4 | Recuperación tras el COVID frente al resto | Responde | Comparador (recuperación frente a 2019) y Panorama |
| 5 | Destinos parecidos a Manzanillo | Responde (exploratorio) | Comparador: los 5 centros de playa más cercanos en el plano PC1-PC2 del multivariado; con 19 centros es orientativo |
| 6 | Dependencia de demanda extranjera | Responde | Demanda (% de no residentes) |
| 7 | Crecimiento de la oferta frente a la demanda | Responde | Demanda (cuartos disponibles y ocupados) y Panorama |
| 8 | Duración de la estancia | Responde | Demanda |
| 9 | Meses que concentran las llegadas | Responde | Demanda |
| 10 | Incertidumbre y calidad de pronósticos pasados | Responde | Pronósticos (MAE y comparación con la referencia) |
| 11 | Dónde se concentra la oferta de hospedaje | Responde | Territorio (mapa por AGEB, con rangos por privacidad) |
| 12 | Concentración en pocas AGEB | Responde | Territorio (HHI y Gini) |
| 13 | Tamaños de establecimiento (estrato) | Responde | Territorio: distribución por estrato, con intervalos donde hay celdas protegidas (RNF-PRI-03) |
| 14 | Tipos de alojamiento (clase de actividad) | Responde | Territorio: distribución por clase SCIAN y cruce clase × estrato con rangos |
| 15 | Cuándo se incorporaron al directorio los establecimientos actuales | Responde, con reserva | Territorio: periodos de `Fecha_Alta`, que es la **incorporación al DENUE** (no la apertura); sesgo de supervivencia declarado |
| 16 | Cuartos reales en la oferta DENUE | No responde: sin fuente adecuada | El DENUE no registra cuartos y DataTur los publica agregados por destino y solo de los hoteles que reportan, sin forma de asignarlos a establecimientos. Se necesitaría un padrón de hospedaje con cuartos por establecimiento (por ejemplo, de la Secretaría de Turismo del estado) con licencia de uso; no se encontró uno abierto |
| 17 | Precio promedio y relación con la ocupación | No responde: sin fuente adecuada | Ninguna fuente abierta que usamos publica tarifas por destino. El índice de precios de «hoteles» del INPC (INEGI) mide variación de precios, no tarifas, y solo en las ciudades de su muestra: no sustituye a una tarifa promedio. Se necesitaría un convenio con hoteles o una fuente comercial |
| 18 | Oferta complementaria | Responde | Ecosistema (ejecución 46972414678, 2-dic): 1,680 establecimientos de restaurantes y preparación de alimentos en 126 AGEB; agencias y operadores de viajes 12 a 13; recreación 4 a 5 y transporte turístico 4 a 5 (solo total municipal: su desglose por AGEB no se puede proteger); cultura y patrimonio 0 |
| 19 | Zonas con alojamiento y sin servicios | Responde | Ecosistema: 39 de 41 AGEB con hospedaje tienen algún servicio turístico registrado y 2 no tienen ninguno de los grupos capturados; filtro por grupo en el mapa. Recreación y transporte no entran al cruce por AGEB por privacidad |
| 20 | Concentración frente a otros territorios | Responde (estado de Colima) | Territorio (ejecución 46972849220): Manzanillo frente a los otros 9 municipios en hospedaje (134, lugar 1 de 10), restaurantes, recreación, transporte, cultura y viajes. La comparación con destinos de otros estados exigiría capturar sus municipios |
| 21 | Estacionalidad, tendencia y ruido | Responde | Demanda: descomposición STL con índices de fuerza (0 a 1, no porcentajes de varianza) para Manzanillo y Colima |
| 22 | Mes anómalo | Responde | Demanda: meses cuyo z robusto del residuo supera 3.5 en valor absoluto; marca de revisión sin causa atribuida |
| 23 | Subtipos de playa: ¿se distinguen? | Responde | Laboratorio (MANOVA sin diferencia detectable, con su límite) |
| 24 | Confiabilidad y frescura de los datos | Responde | Transparencia (calidad, disponibilidad real, corte) |
| 25 | Efecto de un evento como el COVID | Responde como ESCENARIO | Pronósticos: escenario de estrés por analogía histórica (perfil 2020-2021 frente a 2019 aplicado a 2024); rotulado ESCENARIO, no pronóstico |
| 26 | Ocupación por categoría de hotel | Responde | Demanda: ocupación y peso en la oferta de 2 a 5 estrellas de Manzanillo y Colima, solo años completos |
| 27 | Playa frente a ciudades en el tiempo | Responde | Comparador: peso de playa en cuartos y llegadas por año, solo con destinos de año completo |

**Resumen final (2026-12-02, esquema web 1.3.0):** **25 de 27 responden** con datos reales: 22 de DataTur y del DENUE de hospedaje (la 25 como escenario), y 18, 19 y 20 con el DENUE ampliado. **2 no se pueden responder con fuentes abiertas** (16, cuartos por establecimiento; 17, tarifas). Las preguntas 13 a 15 y 18 a 20 son del DENUE (municipio de Manzanillo o municipios de Colima); 21, 22, 25 y 26 son de DataTur para Manzanillo y Colima (destinos, no el estado completo).

## Indicadores nuevos calculables con las variables reales (sin otra fuente)
1. Contribución de la oferta a la variación de ocupación (ya calculada para Manzanillo: 2.6 de 8.3 puntos); extenderla a los 64 destinos.
2. Índice de estacionalidad y descomposición para los 64 destinos del Comparador (hoy solo Manzanillo y Colima).
3. Ocupación por categoría para los demás destinos, mostrando su cobertura de categorías.
4. Estrato por AGEB (exige revisar RNF-PRI-03 con celdas más pequeñas).

## Prioridad por usuario (para elegir qué construir primero)
- **Empresarios hoteleros:** 2, 6, 8, 9, 21 y 22 (calendario, mercado, anomalías).
- **Autoridades de turismo:** 3, 4, 11, 12, 27 (posición, recuperación, territorio).
- **Inversionistas:** 3, 5, 7, 14, 26 (comparables, saturación, tipos y categorías).
- **Asociaciones del sector:** 1, 2, 13, 24 (planeación, tamaño de empresas, confianza).

Cada observación, pronóstico, estimación y escenario conserva su rótulo (observado, pronóstico histórico, estimación, escenario) y ninguna de estas ampliaciones elimina registros ni cambia resultados estadísticos válidos.
