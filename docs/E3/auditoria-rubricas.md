# Auditoría de la rúbrica E3 contra el PDF del profesor

Corte 2026-11-30, rama `feature/e3-integracion`. Auditoría del equipo (A con Claude Code), **no una calificación ni una revisión independiente**. Texto fuente: secciones «E3 — Mapa multivariado y sello», «Qué construyen en…», tabla del Sello, «La relatoría que ustedes escriben» y «Rúbrica E3» del PDF.

## 0. Cómo leer la rúbrica (duda declarada)
La tabla «Rúbrica E3» sale desordenada al extraer el texto. Las cifras que aparecen son 15, 35, 25, 15, 30, 25, 25, 10 (Estadística y Calidad) y 50, 40, 10 (Ingeniería de Datos y relatoría). Como cada materia vale 90 más 10 de relatoría («90 puntos de sus criterios propios más 10 de la relatoría»), el reparto consistente es: **Estadística 15 + 25 + 25 + 25 = 90, Calidad 35 + 15 + 30 + 10 = 90, Ingeniería de Datos 50 + 40 = 90**. La suma es segura; **qué cifra corresponde a qué criterio dentro de Estadística y de Calidad no es seguro** (se tomó el orden de lectura). La matriz previa tenía mapa = 10 y modelos = 25, que no suman 90 (Estadística 75, Calidad 100); se corrigió en `matriz_cumplimiento.md`.

## 1. Análisis Estadístico (rúbrica E3; «Excelente» e «Insuficiente» citados del PDF)
| Requisito (cita del PDF) | Estado | Evidencia verificada | Falta |
|---|---|---|---|
| «al menos cinco variables numéricas por unidad de análisis», covarianzas y correlaciones | CUMPLE | `matriz_multivariada.csv`: 171 filas, 7 variables numéricas (más centro, grupo, año); `covarianzas.csv`, `correlaciones.csv` | — |
| «prueba de Mardia o Henze-Zirkler y gráfica Q-Q de distancias de Mahalanobis» | CUMPLE | `mardia.json`: A = 577.3, p asimetría 1e-74, `rechaza_normalidad_5pct: true`; `qq_mahalanobis.csv`, `figuras/02_qq_mahalanobis.png` | Normalidad rechazada y declarada (no es incumplimiento: lo pedido es la verificación) |
| PCA: «estandarización, gráfica de sedimentación, varianza explicada, cargas interpretadas y biplot»; «Cada componente recibe un nombre de negocio» | CUMPLE | `pca_varianza.csv`: PC1 0.42697, PC2 0.25403, PC3 0.15416; `figuras/03_sedimentacion.png`, `04_biplot_pc1_pc2.png`; tres componentes nombrados en `multivariado.md` §3 | Intervalos de cargas anchos (declarado) |
| MANOVA «lambda de Wilks y traza de Pillai, y por qué no es lo mismo que correr varios ANOVA» | CUMPLE | `manova.json`: Wilks 0.4338 (p 0.1499), Pillai 0.6401 (p 0.1562), n = 19; versión de 171 filas marcada «NO_VALIDO»; `multivariado.md` §4 explica la diferencia | Revisada por B: correcciones en el PR #36 y conformidad con el documento completo el 2026-11-30; M de Box no confiable con 5/7/7 (`tamano_suficiente: false`) |
| «El mapa… publicado en el tablero con una interpretación para el cliente» | PARCIAL (no verificable aquí) | Pestaña «Mapa multivariado» en `tablero/streamlit_app.py` (línea 77 y 212); prueba en el CI | No pude abrir el tablero en línea para confirmar que el despliegue publicado ya contiene la pestaña; depende de integrar en `main` |
| Teoría/«Notebooks reproducibles» (componente 3 del observatorio, sección 3 del PDF) | PARCIAL | El multivariado es un paquete Python (`laboratorio/multivariado/`) y `multivariado.md` §7, no un notebook | Es de la descripción general del observatorio, no un criterio puntuado de E3; no se creó notebook |

## 2. Calidad
| Requisito | Estado | Evidencia | Falta |
|---|---|---|---|
| Cierre de auditoría: «Ningún hallazgo crítico puede quedar abierto» | CUMPLE (con mayor abierto) | `cierre-auditoria.md`: 0 críticos; AC-E2-02 (mayor) abierto; el equipo auditor no ha revalidado | El «Excelente» pide «Todos los hallazgos con acción y evidencia»: hay un mayor abierto y un menor de seguimiento, por lo que el máximo no se alcanza |
| MoProSoft y áreas CMMI «con el nivel que alcanzan y lo que les falta» | CUMPLE | `modelos-proceso.md` §1–2 y §4 (capacidad 1 en seis procesos; CMMI 2 solo en CM, VER y parte de MA) | Fuentes de pago no consultadas (declarado) |
| «Tabla comparativa de ISO 9001, MoProSoft, SPICE…, CMMI y PSP/TSP» | CUMPLE | `modelos-proceso.md` §3, tabla con las cinco columnas | ISO 9001 y PSP/TSP descritos de memoria, no verificados (declarado) |
| Retrospectiva PSP: «exactitud de sus estimaciones de tiempo, defectos inyectados y eliminados por fase, rendimiento de las revisiones… de E0 a E3» | PARCIAL | `retrospectiva-psp.md` §1–5 tiene tiempos por etapa, defectos por fase, revisiones y tendencia; §2: exactitud de estimaciones no calculable (0 pares estimado/real); tiempos de A son estimaciones retrospectivas; B con 162 min en E3 (40 medidos y 122 estimados retrospectivamente por Eimy) y 3 defectos | Un componente pedido (exactitud) no se pudo calcular; no es subsanable con datos honestos |
| «Tendencias: una página sobre una tendencia actual aplicada» | PARCIAL | `tendencias.md`: DataOps y observabilidad aplicadas al incidente real | 848 palabras: excede «una página» |
| «Solicitud del Sello TDL con la evidencia de cada criterio de la tabla» | CUMPLE (la solicitud) | `solicitud-sello-tdl.md` cubre los seis criterios con evidencia | El resultado del Sello es NO CUMPLE en disponibilidad (ver §4) |

## 3. Ingeniería de Datos
| Requisito | Estado | Evidencia | Falta |
|---|---|---|---|
| «apliquen la combinación ganadora de su experimento… y midan la mejora en tiempo, errores y calidad, antes y después» | PARCIAL | `optimizacion.md`: 15 repeticiones alternadas, salidas idénticas, 0 errores; 1.505 → 1.444 s, p = 0.684 (`resultados/resumen.json`); se aplicó solo `orjson` opcional, no la combinación completa | La mejora no es distinguible del ruido; la segunda optimización no está integrada (CI fallido). El «Excelente» pide mejora medida: hay medición, no mejora |
| «Dataset publicado con licencia abierta y una ficha técnica (datasheet): motivación, composición, proceso de captura, preprocesamiento, usos recomendados y no recomendados» | CUMPLE | `datasheet.md` §1 motivación, §2 composición, §3 recolección, §4 preprocesamiento, §5 usos; `LICENCIA-DATOS.md` (CC BY 4.0), `LICENSE` (MIT) | «Publicado» = repositorio público, sin repositorio de datos aparte |

## 4. Sello TDL (seis criterios de la tabla del PDF)
| Criterio | Umbral | Estado | Verificación |
|---|---|---|---|
| Disponibilidad medida de la captura | 95 % en 14 días | **NO CUMPLE** | `calidad/ejecuciones_actions.json` y bitácora: 24 ejecuciones válidas conciliadas (16 éxitos, 8 fallos); 14 días locales del 17 al 30-nov: 7 de 14 = 50 %; acumulada 16/24 = 66.67 %. Actualizado el 2026-12-01 tras la captura manual n.º 30. No solucionable hoy |
| Completitud capa oro | 95 % | CUMPLE | `evidencia/iso25012.json` (según el equipo; no regenerado en esta auditoría) |
| Cobertura de pruebas | 60 % | CUMPLE | 86.85 % declarado en un clon limpio; no re-ejecuté la suite |
| Secretos expuestos | 0 | CUMPLE (declarado) | gitleaks en el CI; no re-ejecutado |
| Críticos de auditoría abiertos | 0 | CUMPLE | `cierre-auditoria.md` |
| Reproducibilidad | un tercero clona y obtiene lo mismo | PARCIAL | El clon limpio lo hizo A, no un tercero (declarado en la solicitud) |

## 5. Relatoría de etapa (10 puntos en cada materia)
PDF: máximo dos páginas; seis preguntas en orden; «específica (fechas, números y nombres), honesta y verificable».
| Pregunta del PDF | Estado | Observación |
|---|---|---|
| Orden y presencia de las seis secciones | CUMPLE | `docs/relatoria-E3.md` §1 a §6 en el mismo orden, más una nota de uso de IA |
| 1. Objetivo «en una o dos frases medibles» | PARCIAL | Una frase larga con muchas tareas; pocas metas medibles (el Sello solo se nombra como «solicitar») |
| 2. «cronología con fechas… quién… cuánto tiempo» | PARCIAL | Tiempos por paquete con la suma 300 min (verificada contra `tiempo-integrante-a.csv`: siete filas E3 = 300); las fechas reales del periodo (23 a 29-nov incidente) están, pero toda la cronología de trabajo cae en el 30-nov; B sin tiempos (declarado) |
| 3. Decisiones «con las alternativas que descartaron» | CUMPLE | Las decisiones 1 y 2 nombran lo descartado; la 3 es más breve |
| 4. Defectos «ligados a su número en el registro» | PARCIAL | Se citan 37 a 43; los demás problemas (captura, supuestos) no llevan número |
| 5. «Un párrafo por materia, con un ejemplo concreto» | CUMPLE | Tres párrafos con ejemplos propios |
| 6. «Enlaces a commits, notebooks, gráficas y capturas» | CORREGIDO | Faltaban commits y gráficas; se añadieron seis commits, tres figuras y los CSV; **no hay capturas del tablero ni notebooks en el repositorio** |
| Extensión «máximo dos páginas» | PARCIAL | 1,031 palabras con dos tablas y listas (antes de añadir los enlaces): en el límite; no se pudo medir en páginas. Se recomienda convertirla a PDF y contar antes de entregar |

Enlaces: se verificó con un script que todos los enlaces relativos de `ENTREGA.md`, `relatoria-E3.md`, `matriz_cumplimiento.md` y `solicitud-sello-tdl.md` apuntan a archivos existentes (cero rotos). Las URL externas (tablero y repositorio) no se probaron.

## 6. Coherencia de cifras con los datos
| Afirmación | Dato | Resultado |
|---|---|---|
| 171 observaciones, 19 centros, 5/7/7, 7 variables | `resumen.json`, `matriz_multivariada.csv` | Coincide |
| PC1 42.7 %, PC2 25.4 %, PC3 15.4 % | `pca_varianza.csv` | Coincide |
| Wilks 0.434 (p 0.150), Pillai 0.640 (p 0.156); 171 filas Wilks 0.619, Pillai 0.418 | `manova.json` | Coincide |
| 300 min de A en E3 | suma de las siete filas `[E3]` = 300 | Coincide |
| 110 min en defectos 37 a 43 | 45 + 15 + 10 + 10 + 15 + 5 + 10 = 110; 29 a 36 sin minutos | Coincide |
| 43 defectos de A, 29 de B | 43 y 29 filas | Coincide |
| 1.505 → 1.444 s, p = 0.68 | `resumen.json`: 1.5053 s, p = 0.6844 | Coincide |
| 105 de 330 celdas suprimidas | `cierre-auditoria.md`, `datasheet.md` | Coincide entre documentos (no recontado en el CSV) |
| 50 % (7/14) y 66.67 % | `ejecuciones_actions.json` | Coincide |

Sin contradicciones numéricas. Diferencias menores de conteo: la relatoría y `ENTREGA.md` resumen «4 hallazgos recibidos (1 cerrado, 2 con limitación, 1 abierto)», mientras `cierre-auditoria.md` suma además hallazgos de la auditoría interna y un menor de seguimiento abierto; no se contradicen, pero conviene aclarar que son dos listas.

## 7. Lo que el PDF asigna a E4 y no se evalúa aquí
Demo Day (2 de diciembre, 7 minutos), reporte técnico final y relatoría completa (4 de diciembre), reporte de inteligencia, preguntas cruzadas, modelo de negocio y los bonos «Sello TDL obtenido» y «cliente real». En E3 solo se pide la **evidencia** del Sello, no su obtención; el bono de E4 exige «todos los criterios del sello cumplidos», lo que hoy no ocurre por la disponibilidad.

## 8. Brechas
- **Corregidas (documentales):** puntos de la rúbrica en `matriz_cumplimiento.md`; evidencias de la sección 6 de la relatoría.
- **No solucionables hoy:** disponibilidad 95 % (requiere 14 días sin fallos posteriores a la reparación); exactitud de las estimaciones PSP (sin pares estimado/real); tiempos de B en E3; mejora de optimización distinguible del ruido; hallazgo AC-E2-02 y revalidación del equipo auditor; reproducibilidad por un tercero; capturas de pantalla del tablero.
- **Recomendado antes de entregar:** medir la extensión de la relatoría en páginas; acortar `tendencias.md` a una página si el profesor lo exige; confirmar que el tablero publicado ya muestra la pestaña del mapa.
