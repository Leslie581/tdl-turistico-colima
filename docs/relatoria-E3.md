# Relatoría E3 · Observatorio de Ocupación Hotelera de Colima — Manzanillo

Equipo: Leslie Valadez Macías (A) y Eimy Melissa Urbina Meza (B) · Periodo documentado: 2026-11-24 a 2026-11-30 (entrega: 2026-11-30) · **Estado: revisión final; conformidad de A y de B pendiente.**
Horas de la Ciudad de México (UTC−6). **El trabajo de E3 que figura aquí lo hizo A con Claude Code, salvo la revisión estadística de B del PR #36 (reproducibilidad numérica de la MANOVA, supuestos de M de Box y autorización del profesor sobre el histórico), aprobada por A; B registra 162 min de E3 en su PSP (11 filas, entre horarios cronometrados y 122 min estimados retrospectivamente y confirmados por ella, asistidos por Claude Code) y los defectos 27 a 29; declaró su conformidad con el multivariado y la decisión de privacidad residual y ejecutó una verificación de reproducibilidad independiente desde un clon limpio.** Los tiempos de A son estimaciones retrospectivas confirmadas por A (300 min el 30-nov), no cronometraje; no incluyen la ejecución autónoma de los agentes.

## 1. Qué nos propusimos
Cerrar el ciclo: análisis multivariado de los centros de playa (matriz, normalidad, PCA, MANOVA y mapa en el tablero), cerrar la auditoría cruzada, autoevaluar el proceso (MoProSoft, CMMI, retrospectiva PSP, tendencia), optimizar la obtención de datos con medición, publicar el dataset con licencia y datasheet, y solicitar el Sello TDL.

## 2. Qué hicimos
| Qué | Resultado | Evidencia |
|---|---|---|
| Reparación de la captura diaria | Causa: dos módulos de prueba importaban `geopandas`, que la captura no instala; 7 ejecuciones fallidas (23 a 29-nov) sin línea en la bitácora. Corregido, con conciliación contra Actions, alerta automática y captura de respaldo | [`incidente-captura-2026-11.md`](E3/incidente-captura-2026-11.md) |
| Multivariado | 171 observaciones centro-año de 19 centros de playa (grupos 5/7/7), 7 variables. Mardia rechaza la normalidad; PCA: PC1 42.7 %, PC2 25.4 %, PC3 15.4 %; MANOVA sobre medias por centro: Wilks 0.434 (p = 0.150), Pillai 0.640 (p = 0.156), **sin diferencia detectable entre tipos** | [`multivariado.md`](E3/multivariado.md), pestaña «Mapa multivariado» del tablero |
| Cierre de auditoría | 4 hallazgos recibidos: 1 cerrado, 2 cerrados con limitación, 1 abierto (O1); 0 críticos | [`cierre-auditoria.md`](E3/cierre-auditoria.md) |
| Privacidad RNF-PRI-03 | Supresión con complementaria en la oferta municipal (105 de 330 celdas) y en el agregado AGEB; diccionario con las 12 columnas AGEB; etapa geoespacial en `pipeline.ejecutar` | [`decision-privacidad-residual.md`](E3/decision-privacidad-residual.md) |
| Modelos de proceso | MoProSoft: capacidad 1 en los seis procesos; CMMI: capacidad 2 solo en CM, VER y parte de MA | [`modelos-proceso.md`](E3/modelos-proceso.md) |
| Retrospectiva PSP | 43 defectos de A y 26 de B; exactitud de estimaciones no calculable (0 pares estimado/real) | [`retrospectiva-psp.md`](E3/retrospectiva-psp.md) |
| Tendencia | DataOps y observabilidad de datos, aplicadas al incidente | [`tendencias.md`](E3/tendencias.md) |
| Optimización | `orjson` opcional medido con 15 repeticiones alternadas, salidas idénticas byte a byte y 0 errores: 1.505 → 1.444 s (p = 0.68), **sin mejora distinguible del ruido**. Segunda optimización integrada (`r_e05_privacidad`: cada clave se normaliza una vez): regla aislada 0.354 → 0.026 s (92.8 %, p = 0.0001) y pipeline completo 1.270 → 1.243 s (2.2 %, p = 0.0037), salidas idénticas byte a byte; su rama pasó el CI (n.º 164) tras fallos intermitentes previos que no se lograron atribuir | [`optimizacion.md`](E3/optimizacion.md) |
| Dataset | CC BY 4.0 para los datos y MIT para el código; datasheet | [`LICENCIA-DATOS.md`](../LICENCIA-DATOS.md), [`datasheet.md`](E3/datasheet.md) |
| Sello TDL | Cinco criterios cumplen; **disponibilidad no (50 % en 14 días)** | [`solicitud-sello-tdl.md`](E3/solicitud-sello-tdl.md) |

Cronología (30-nov, A, estimación retrospectiva): P0 captura 75 min · P1 privacidad y auditoría 40 · P2 multivariado y mapa 35 · P3 modelos, PSP y tendencia 25 · P4 optimización 45 · P5 y P6 datasheet, licencias y Sello 45 · P7 relatoría y ENTREGA 35 = **300 min**. B: sin tiempo registrado en E3.

## 3. Qué decidimos y por qué
1. **No manipular la disponibilidad.** Con siete fallos en la ventana, 95 % es imposible hoy; diluirlos con ejecuciones manuales, cambiar la definición o contar cortes del directorio como capturas perdidas habría sido falsear el indicador. Se conserva la evidencia y se reporta NO CUMPLE.
2. **MANOVA a nivel de centro.** Los años del mismo centro no son independientes; con las 171 filas el resultado (p ≈ 10⁻¹³) es pseudorreplicación y se declara inválido. Con 19 centros no hay diferencia detectable y la potencia es baja.
3. **Privacidad residual:** se aplica la supresión a los productos vigentes; el bronce publicado conserva CLEE y coordenadas (datos públicos del INEGI) y no se reescribe. Decisión pendiente del equipo: dejar de guardar coordenadas en capturas nuevas.

## 4. Qué salió mal y cómo lo corregimos
- **La captura diaria dejó de funcionar siete días** sin que nadie lo notara: la bitácora no registra lo que falla antes del extractor y el CI instalaba más dependencias que el flujo. Ahora se concilia con Actions y hay alerta; **falta validarlo en GitHub**.
- **Defectos de A en E3 (37 a 43):** el defecto 37 llegó a producción; los otros seis se hallaron durante el desarrollo (supresión complementaria, `personal_min_total` que revelaba el conteo, import perezoso, pruebas con cifras vivas, recuento de requerimientos, documentos desactualizados). Sin minutos de corrección medidos.
- **Supuestos que no se cumplen:** normalidad multivariada, homogeneidad de covarianzas (M de Box no confiable con 5/7/7 centros) y dependencia entre años.
- **Pendiente:** O1 histórico y RNF-PRI-03 sobre lo ya publicado siguen sin cumplirse del todo; la revisión de B; la respuesta del equipo auditor (no consta).

## 5. Qué aprendimos
**Ingeniería de Datos.** Una prueba que importa una librería opcional puede detener la captura; el entorno del CI debe parecerse al del flujo. La mejora de 36.8 % de E2 no se trasladó al pipeline real (volumen bajo, plata en CSV por contrato): el perfilado encontró el cuello real (una regla de calidad que repetía un cálculo unas 46 000 veces), y arreglarlo sí se midió, aunque pesa poco en el total.
**Análisis Estadístico.** Con 19 centros y siete variables, una prueba de normalidad rechaza casi cualquier cosa y la MANOVA casi no tiene potencia: contar filas no es contar unidades independientes.
**Calidad.** Medir la disponibilidad solo con lo que el propio sistema registra oculta justo sus peores fallos; hay que cruzarla con una fuente externa. La retrospectiva PSP no pudo medir la exactitud de las estimaciones porque no hay estimación previa y tiempo real.

## 6. Evidencias
Commits: `ed98c15` (laboratorio multivariado), `d9d2254` (pestaña «Mapa multivariado»), `8a2c91c` (optimización antes y después), `3b433d6` (licencia MIT, captura de respaldo, disponibilidad), `594fdb9` (solicitud del Sello), `c96785b` y `fb4feb4` (revisión de B, PR #36). Gráficas: [Q-Q de Mahalanobis](../laboratorio/multivariado/resultados/figuras/02_qq_mahalanobis.png), [sedimentación](../laboratorio/multivariado/resultados/figuras/03_sedimentacion.png), [biplot](../laboratorio/multivariado/resultados/figuras/04_biplot_pc1_pc2.png). Registros: [`defectos-integrante-a.csv`](../calidad/defectos-integrante-a.csv) (37 a 43) y [`tiempo-integrante-a.csv`](../calidad/tiempo-integrante-a.csv). No hay capturas de pantalla del tablero en el repositorio. · [`matriz_cumplimiento.md`](E3/matriz_cumplimiento.md) · [`ENTREGA.md`](E3/ENTREGA.md) · PR de la rama `feature/e3-captura-fiabilidad` y de `feature/e3-integracion` · CI de GitHub en verde sobre la rama de integración (ejecución n.º 143) · Sello: [`solicitud-sello-tdl.md`](E3/solicitud-sello-tdl.md).

## Uso de IA generativa
Claude Code (Anthropic): código, pruebas, análisis, documentación y verificaciones de E3, incluidos agentes en paralelo. No cuenta como revisión independiente.
