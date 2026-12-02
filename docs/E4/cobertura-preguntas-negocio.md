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
| 16 | Cuartos reales en la oferta DENUE | Requiere otra fuente | DENUE no trae cuartos; se declara así |
| 17 | Precio promedio y relación con la ocupación | Requiere otra fuente | No hay tarifas |
| 18 | Oferta complementaria (restaurantes, agencias, excursiones) | Requiere el piloto | Ecosistema: `disponible:false` hasta que el piloto DENUE pase sus controles |
| 19 | Zonas con alojamiento y sin servicios | Requiere el piloto | Depende de la 18 |
| 20 | Concentración frente a otros destinos (DENUE) | Requiere otra fuente | Exige capturar otros municipios |
| 21 | Estacionalidad, tendencia y ruido | Responde | Demanda: descomposición STL con índices de fuerza (0 a 1, no porcentajes de varianza) para Manzanillo y Colima |
| 22 | Mes anómalo | Responde | Demanda: meses cuyo z robusto del residuo supera 3.5 en valor absoluto; marca de revisión sin causa atribuida |
| 23 | Subtipos de playa: ¿se distinguen? | Responde | Laboratorio (MANOVA sin diferencia detectable, con su límite) |
| 24 | Confiabilidad y frescura de los datos | Responde | Transparencia (calidad, disponibilidad real, corte) |
| 25 | Efecto de un evento como el COVID | Requiere otra fuente | No existe un modelo de escenarios |
| 26 | Ocupación por categoría de hotel | Responde | Demanda: ocupación y peso en la oferta de 2 a 5 estrellas de Manzanillo y Colima, solo años completos |
| 27 | Playa frente a ciudades en el tiempo | Responde | Comparador: peso de playa en cuartos y llegadas por año, solo con destinos de año completo |

**Resumen (2026-12-02, esquema web 1.1.0):** 21 responden (13 de la primera revisión más las preguntas 5, 13, 14, 15, 21, 22, 26 y 27), 6 no se responden: **2 dependen del piloto DENUE ampliado** (18, oferta complementaria; 19, zonas con hospedaje y sin servicios, que necesita la 18) y **4 requieren una fuente que no tenemos** (16, cuartos por establecimiento; 17, tarifas; 20, DENUE de otros municipios; 25, modelo de escenarios). Las preguntas 13, 14 y 15 son del municipio de Manzanillo según el DENUE; 26, 21 y 22 son de DataTur para Manzanillo y Colima (destinos, no el estado completo).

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
