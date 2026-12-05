# Revisión estadística del reporte técnico ejecutivo (integrante B)

Revisión de B (Eimy, `eimymuz`) de [`docs/reporte-final.pdf`](../reporte-final.pdf) en la rama `docs/e4-cierre-final` (`33462b3`), con asistencia de Claude Code. Cada cifra se cotejó contra los resultados versionados de E1 a E4 (`laboratorio/*/resultados/*.json`) y sus documentos. Las páginas son las del PDF; la fuente editable es [`reporte-final/reporte-final.md`](../reporte-final/reporte-final.md). Esta revisión no cambia ningún resultado: las correcciones son de redacción.

## 1. Errores encontrados (corregir antes de la entrega)

| # | Página y sección | Dice | Evidencia | Corrección propuesta |
|---|---|---|---|---|
| R1 | p. 11, §7, viñeta del factorial 2³ | «supuestos sin indicios en contra (Shapiro-Wilk p = 0.994)» | `laboratorio/experimento/resultados/anova/resumen.json`: Brown-Forsythe por nivel de procesos **p = 0.0008** (varianza 3.61 con 1 proceso y 0.58 con 4). [`docs/E2/anova_2x3.md`](../E2/anova_2x3.md) §4 y §5 documentan la heterogeneidad y las alternativas | «normalidad sin indicios en contra (Shapiro-Wilk p = 0.994, con poca potencia por 7 gl), pero la varianza difiere entre los niveles de procesos (Brown-Forsythe p = 0.0008); E2 la trató con log(t), MCP y permutación dentro de bloques (`anova_2x3.md` §5), y la permutación tampoco detecta efectos (p ≥ 0.13)» |
| R2 | p. 12, §8, primera oración | «Unidad de análisis: 19 centros de playa (5, 7 y 7 por tipo), no las 171 filas centro-año, que serían pseudorreplicación. Siete variables.» | [`docs/E3/multivariado.md`](../E3/multivariado.md) §1: la unidad del PCA es **centro-año (171 observaciones)** con 7 variables; la MANOVA principal usa las **medias de los 19 centros** con **4 respuestas** (`manova.json`: ocupación, estadía, llegadas por 100 cuartos y % de no residentes) | «PCA sobre 171 centro-año (19 centros × 9 años) con 7 variables estandarizadas. La MANOVA principal compara las medias de los 19 centros (5, 7 y 7 por subtipo) en 4 respuestas, porque usar las 171 filas sería pseudorreplicación» |
| R3 | p. 12, §8 | «Mardia rechaza la normalidad multivariada» | `mardia.json` y `multivariado.md` §2: se rechaza en las 171 filas (7 y 4 variables), pero **no** en los residuos de las medias por centro (n = 19; asimetría p = 0.63, curtosis p = 0.21), que es el conjunto de la MANOVA principal, con muy poca potencia | «Mardia rechaza la normalidad en las 171 filas centro-año; en los residuos de las 19 medias no se rechaza, con muy poca potencia. La M de Box no es fiable con 5 a 7 centros por grupo; por eso la conclusión se confirma con permutación (p = 0.151)» |
| R4 | p. 8, §5, y p. 23, §16, criterio 3 | «cobertura medida en el clon limpio de B: 87 %» | [`docs/E3/evidencia/reproducibilidad-clon-limpio-b.md`](../E3/evidencia/reproducibilidad-clon-limpio-b.md): 87 % es la cobertura de `pipeline` y `extractores` en el commit `59b9ae0` (30-nov); el CI mide más paquetes (umbral 75 %) | «87 % de `pipeline` y `extractores` en el clon limpio de B (commit `59b9ae0`, 30-nov); el CI exige 75 % sobre todos los paquetes medidos» |

## 2. Cifras verificadas sin observaciones

| Sección (página) | Afirmación | Evidencia |
|---|---|---|
| §6 (p. 9) | SARIMA(1,1,1)(0,1,1)₁₂ + COVID; RMSE 2.64 frente a 2.75 del ingenuo estacional; no gana en MAE (2.38 frente a 2.20) ni en MAPE (4.36 frente a 4.01) | [`docs/E1/pronostico.md`](../E1/pronostico.md) §4, tabla de modelos |
| §6 (p. 9) | 83 residuos (2017-02 a 2023-12); Ljung-Box p = 0.273 y 0.685; ARCH-LM p = 0.976; Levene p = 0.505; Jarque-Bera p < 0.001 por 2020-04, 2017-04 y 2021-07 | `pronostico.md` §5; `laboratorio/pronosticos/resultados/resumen.json` |
| §6 (p. 9) | Fuerza estacional STL de 0.27 con todos los meses y 0.84 sin COVID | `laboratorio/descomposicion/resultados/descomposicion.json`; plataforma, sección Demanda |
| §7 (p. 11) | 2³: R² = 0.555, ningún término significativo; umbral de 2.42 s y efecto detectable con 80 % de potencia de 3.34 s; AB p = 0.39; semilla de aleatorización 20261113 | `anova/resumen.json`; [`docs/E1/ruta_experimento_e2.md`](../E1/ruta_experimento_e2.md) |
| §7 (p. 11) | Confirmación: 3.854 s, mejora de 36.8 %, IC 95 % [0.51, 7.19] s, Welch unilateral p = 0.0143 | `confirmacion/resumen.json` |
| §7 (p. 11) | 3×2: interacción p = 0.0002, η² parcial = 0.67; 4 procesos son más lentos con carga 1× y 5× y empatan con 10× | [`docs/E2/dos_factores_3x2.md`](../E2/dos_factores_3x2.md) §6 |
| §8 (p. 12) | PC1 42.7 %, PC2 25.4 %, PC3 15.4 %; Wilks 0.434 (p = 0.150); permutación p = 0.151; la lectura «no se detecta diferencia, lo que no prueba igualdad» | `multivariado.md` §3 y §4; `manova.json` |
| §14 (p. 18) y Anexo T | H1: 54.7 %, lugar 30 de 63 (IC del lugar 24 a 32), 3.2 pp bajo la mediana de playa (57.9 %). H2: +8.3 pp (8.27 sin redondear), 2.6 pp atribuibles a la menor oferta (54.7 − 52.1). H3: septiembre 43.3 %, 9.4 pp bajo el promedio | `laboratorio/hallazgos/resultados/hallazgos.json` |

## 3. Observaciones menores (opcionales)
- **§14, H2 (p. 18):** con los valores redondeados que muestra la plataforma (46.5 % y 54.7 %), la resta da 8.2; el 8.3 sale de valores sin redondear (8.27). Conviene una nota al pie para que no parezca un error en la defensa.
- **§14, H3 y Panorama:** el pico del perfil 2022-2024 es diciembre (`hallazgos.json`, `mes_pico = 12`); julio es el pico del perfil sin COVID. La plataforma ya los distingue (PR #49); si el reporte menciona el pico, debe decir de qué perfil es.
- **§24 y PSP de E4:** el Kit no tiene una fase para la presentación del Demo Day; las dos integrantes usan `presentacion`. Para la retrospectiva hay que decidir una sola convención.

## 4. Correspondencia entre resultados, gráficas, notebooks y documentos
- Las cifras de §6 a §8 y §14 coinciden con los JSON versionados y con los documentos de E1 a E3 citados en cada fila, salvo R1 a R4.
- Las figuras de la plataforma del reporte (pronóstico, Sello, territorio, paneles) corresponden a la versión del PR #49.
- `notebooks/multivariado_e3.ipynb` recalcula Mardia, PCA y la MANOVA a partir de `matriz_multivariada.csv` y una prueba lo ejecuta (`multivariado.md` §9). No se volvió a ejecutar en esta revisión.
