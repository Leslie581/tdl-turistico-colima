# Entrega E3 · Observatorio de Ocupación Hotelera de Colima — Manzanillo

Equipo: Leslie Valadez Macías (integrante A, `Leslie581`) y Eimy Melissa Urbina Meza (integrante B, `eimymuz`) · Etiqueta: `e3` (**pendiente: no está creada**) · Tablero: https://tdl-turistico-colima.streamlit.app
Repositorio: https://github.com/Leslie581/tdl-turistico-colima · Corte: **2026-11-30** · Rama de entrega: `feature/e3-integracion` (PR pendiente de integrar en `main`). **El trabajo de E3 fue de A con Claude Code, salvo la revisión estadística de B (PR #36, aprobada por A); no hay conformidad registrada de A ni de B sobre el conjunto.**

## Resumen en tres líneas
1. Análisis multivariado de 19 centros de playa (171 observaciones, 7 variables): Mardia rechaza la normalidad, PCA con PC1 42.7 % y PC2 25.4 %, MANOVA sin diferencia detectable entre los tres tipos (Wilks p = 0.150), y mapa PC1–PC2 en el tablero.
2. Auditoría cerrada sin críticos abiertos (1 cerrado, 2 con limitación, 1 abierto), privacidad RNF-PRI-03 aplicada a los productos vigentes, modelos de proceso autoevaluados con brechas, retrospectiva PSP con 43 defectos de A y 26 de B, y licencia y datasheet del dataset.
3. **No se cumple todo:** la disponibilidad de la captura es de 50 % en 14 días (66.67 % acumulada conciliada) tras siete fallos del 23 al 29-nov, por lo que el criterio del Sello no se cumple; la optimización del pipeline completo es pequeña (2.2 %; la regla optimizada mejora 92.8 % aislada); la corrección de la captura **no está validada en GitHub**.

> Esta ficha enlaza evidencias que existen en el repositorio. Lo que no se pudo comprobar o no está hecho figura como tal en «Pendientes y limitaciones».

## Análisis Estadístico para Ciencia de Datos
| Criterio de la rúbrica E3 | Evidencia | Estado | Nota del equipo |
|---|---|---|---|
| **Matriz y normalidad multivariada**: ≥ 5 variables, covarianzas y correlaciones, Mardia, Q-Q de Mahalanobis | [`multivariado.md`](multivariado.md) §1–2, [`matriz_multivariada.csv`](../../laboratorio/multivariado/resultados/matriz_multivariada.csv), [`covarianzas.csv`](../../laboratorio/multivariado/resultados/covarianzas.csv), [`correlaciones.csv`](../../laboratorio/multivariado/resultados/correlaciones.csv), [`mardia.json`](../../laboratorio/multivariado/resultados/mardia.json), [`qq_mahalanobis.csv`](../../laboratorio/multivariado/resultados/qq_mahalanobis.csv) | Cumple, con supuesto violado | 7 variables, 171 filas; Mardia rechaza la normalidad (se declara) |
| **Componentes principales**: estandarización, sedimentación, varianza, cargas, biplot, componentes nombrados | [`multivariado.md`](multivariado.md) §3, [`pca_varianza.csv`](../../laboratorio/multivariado/resultados/pca_varianza.csv), [`pca_cargas.csv`](../../laboratorio/multivariado/resultados/pca_cargas.csv), figuras en [`figuras/`](../../laboratorio/multivariado/resultados/figuras) | Cumple | PC1 «Escala y estancia larga», PC2 «Rotación de llegadas y estabilidad estacional», PC3 «Densidad de ocupación por cuarto»; los intervalos bootstrap de las cargas son anchos |
| **MANOVA**: Wilks y Pillai, supuestos, diferencia con varios ANOVA | [`multivariado.md`](multivariado.md) §4, [`manova.json`](../../laboratorio/multivariado/resultados/manova.json) | Cumple, con limitaciones | Sobre medias por centro (n = 19) por la dependencia entre años: Wilks 0.434 (p = 0.150), Pillai 0.640 (p = 0.156); la versión con 171 filas se declara inválida (pseudorreplicación). M de Box no confiable con 5/7/7 centros |
| **Mapa en el tablero** con interpretación | Pestaña «Mapa multivariado» de [`tablero/streamlit_app.py`](../../tablero/streamlit_app.py) | Cumple (verificado en el CI) | Interpretación para el cliente e incertidumbre; sin revisión de B |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica E3 | Evidencia | Estado | Nota del equipo |
|---|---|---|---|
| **Cierre de auditoría**: cada hallazgo con acción, evidencia y estado; cero críticos abiertos | [`cierre-auditoria.md`](cierre-auditoria.md), [`decision-privacidad-residual.md`](decision-privacidad-residual.md) | Cumple, con un mayor abierto | AC-E2-03 cerrado; AC-E2-01 y AC-E2-04 cerrados con limitación; **AC-E2-02 abierto** (O1). El equipo auditor no ha revalidado (no consta) |
| **Modelos de proceso**: MoProSoft, CMMI y comparativa | [`modelos-proceso.md`](modelos-proceso.md) | Cumple | Autoevaluación honesta: capacidad 1 en los seis procesos de MoProSoft; CMMI en 2 solo en CM, VER y parte de MA. Fuentes de pago no consultadas, marcado en el documento |
| **Retrospectiva PSP** con sus datos | [`retrospectiva-psp.md`](retrospectiva-psp.md), [`retrospectiva_psp_e3.json`](../../calidad/retrospectiva_psp_e3.json) | Cumple, con limitaciones | La exactitud de estimaciones no es calculable (0 pares estimado/real); los tiempos de A son estimaciones retrospectivas |
| **Tendencias** | [`tendencias.md`](tendencias.md) | Cumple | DataOps y observabilidad de datos, aplicadas al incidente de captura |
| **Solicitud del Sello TDL** con evidencia de cada criterio | [`solicitud-sello-tdl.md`](solicitud-sello-tdl.md), [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) | **Parcial**: 5 de 6 criterios; disponibilidad NO CUMPLE | Se solicita revisión sabiendo que el criterio 1 está abierto |
| **Registros PSP** de ambas integrantes | [`tiempo-integrante-a.csv`](../../calidad/tiempo-integrante-a.csv), [`defectos-integrante-a.csv`](../../calidad/defectos-integrante-a.csv), [`tiempo-integrante-b.csv`](../../calidad/tiempo-integrante-b.csv), [`defectos-integrante-b.csv`](../../calidad/defectos-integrante-b.csv) | Cumple, con filas pendientes | Siete filas de A de E3 (300 min, estimación retrospectiva confirmada por A, sin la ejecución autónoma de los agentes); defectos 37 a 43 de A con 110 min de corrección (estimación retrospectiva incluida en los 300, no sumada) y 29 a 36 sin minutos; B con 3 filas de E3 (28 min cronometrados, asistidos por Claude Code) y los defectos 27 a 29 en su PSP; su conformidad con el multivariado y la privacidad residual consta en sus commits (rama `feature/e3-psp-revision-eimy`), sin conformidad registrada sobre el resto de E3 |

## Ingeniería de Datos
| Criterio de la rúbrica E3 | Evidencia | Estado | Nota del equipo |
|---|---|---|---|
| **Optimización medida** antes y después en tiempo, errores y calidad | [`optimizacion.md`](optimizacion.md), [`resultados/`](../../laboratorio/optimizacion/resultados), [`medir.py`](../../laboratorio/optimizacion/medir.py) | Cumple en la medición; **mejora no demostrada** | 15 repeticiones alternadas, proceso nuevo, salidas idénticas byte a byte, 0 errores: `orjson` opcional, 1.505 → 1.444 s, p = 0.68 (no distinguible del ruido); la mejora del 36.8 % de E2 no se traslada (volumen bajo, plata en CSV por contrato). Segunda optimización integrada (`r_e05_privacidad`, normaliza cada clave una vez): regla aislada 0.354 → 0.026 s (−92.8 %, p = 0.0001), pipeline completo 1.270 → 1.243 s (−2.2 %, p = 0.0037), salidas idénticas; su CI pasó (n.º 164) tras fallos intermitentes cuya causa no se identificó. Equipo personal, no el runner |
| **Dataset publicado** con licencia abierta y datasheet | [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md), [`LICENSE`](../../LICENSE), [`datasheet.md`](datasheet.md), [`data/oro/`](../../data/oro) | Cumple | CC BY 4.0 para los datos (compatible con DataTur CC BY 4.0 y los términos del INEGI) y MIT para el código; «publicado» = en el repositorio público, sin DOI ni repositorio de datos aparte |
| **Privacidad y diccionario** (cierre de la auditoría) | [`diccionario_datos.csv`](../../data/oro/diccionario_datos.csv), [`etica-datos.md`](../etica-datos.md), [`evidencia/iso25012.json`](evidencia/iso25012.json) | Cumple, con limitación | 0 celdas con conteo exacto menor a 3 en los productos vigentes; el bronce y el historial de Git conservan los conteos |

## Relatoría de etapa
[`docs/relatoria-E3.md`](../relatoria-E3.md) (máximo dos páginas). **Conformidad de A y B: pendiente.**

## Validación real en GitHub (pendiente)
**Validado en GitHub el 30-nov (ejecución manual n.º 30, en verde, captura efectiva de 134 de 134 con línea en la bitácora y bronce con metadatos):** «Pruebas sin red» con solo `requirements.txt` y el flujo completo. **Sin ejecutar todavía:** una ejecución *programada* posterior a la reparación; el trabajo `alerta` ante un fallo real; la captura de respaldo de las 13:17 hora local (omisión sin duplicar); y la lectura de la lista de Actions con `actions: read` (el paso es auxiliar y no se comprobó su salida en esa ejecución). Instrucciones en [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6. El CI (`ci.yml`) sí corrió en verde sobre la rama de integración (ejecución n.º 143).

## Actualización (2026-11-30, noche): ejecuciones 31 y 32 fallidas
Fallaron en «Pruebas sin red» por pruebas fijadas a la bitácora viva (la captura n.º 30 la modificó). Corregido con una copia congelada ([`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6.3); **la corrección debe llegar a `main` para que las capturas vuelvan a correr**. Disponibilidad conciliada actual: 61.54 % (16 de 26); 14 días: 43.75 % (7 de 16); posterior a la reparación: 1 de 3. Las cifras de 66.67 % y 50 % de las demás fichas son las del corte previo a esas dos ejecuciones.

## Pendientes y limitaciones
- **Ejecución manual eliminada (n.º 28):** A eliminó de Actions una ejecución manual fallida; no hay fecha, causa ni registros. No se cuenta en la conciliación (cota optimista) y su ausencia no es evidencia de éxito. La validación n.º 29 falló por `TDL_CONTACTO` vacío (corregido como variable de repositorio) y la captura manual n.º 30 terminó en verde ([`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6.1 y §6.2).
- **Disponibilidad:** NO CUMPLE (50 % en 14 días; 66.67 % acumulada conciliada); el Sello solo podría cumplirse con una ventana de 14 días sin fallos posterior a la reparación.
- **Revisión de B:** su revisión registrada es la estadística del PR #36 (MANOVA entre plataformas, M de Box, autorización del profesor). El resto de entregables de E3 no tiene revisión suya; no se simula.
- **Privacidad residual:** decisión del equipo sobre dejar de guardar coordenadas en capturas nuevas ([`decision-privacidad-residual.md`](decision-privacidad-residual.md)).
- **Tablero local:** `streamlit` no se instaló bien en el equipo de A; sus pruebas se validaron en el CI de GitHub.
- **Minutos de corrección** de los defectos 29 a 36 de A (E2): sin registrar; los de 37 a 43 (110 min) y el tiempo de E3 (300 min) son estimaciones retrospectivas de A. B registró 28 min de E3 y sus defectos 27 a 29.
- **Etiqueta `e3`:** no creada; se publicará solo tras la verificación integral y la integración en `main`.
