# Análisis multivariado de E3: matriz, normalidad, PCA, MANOVA y mapa

Estado: **revisado por B (Eimy) y conforme** (2026-11-30): revisión estadística con correcciones en el PR #36 y conformidad de B con el documento completo (ver abajo). Código: `laboratorio/multivariado/` (`python -m laboratorio.multivariado`). Resultados versionados y deterministas: `laboratorio/multivariado/resultados/` (CSV, JSON y `figuras/*.png`). Pruebas: `tests/test_multivariado.py`, `tests/test_tablero_*.py`. El tablero solo **lee** esos archivos (pestaña «Mapa multivariado»).

## 1. Unidad de análisis y matriz
- **Unidad: centro-año.** Los 19 centros de playa de Base70 (`tipo_centro = Centros de Playa`) por 9 años (2016-2024) = **171 observaciones**, como fijó E0 (`docs/E0/propuesta.md`, fila E3). Se eligió centro-año y no centro (n = 19) porque la matriz de 7 variables necesita más observaciones que variables y porque da 9 puntos por centro; el costo es la dependencia entre los años de un mismo centro (§5).
- **Grupos de E0:** subtipo de centro: Integralmente Planeados (5 centros, 45 obs.), Tradicionales (7, 63) y Otros (7, 63).
- **Siete variables**, todas calculadas con los conteos reales de Base70 (sumas de 12 meses y de las categorías de 2 a 5 estrellas; razones sobre sumas, no promedios de porcentajes): ocupación %, estadía (turistas-noche por llegada), llegadas por 100 cuartos-noche disponibles, % de cuartos ocupados por no residentes, densidad (turistas-noche por cuarto ocupado), tamaño de la oferta (log10 de cuartos-noche disponibles) y estacionalidad (coeficiente de variación de la ocupación mensual).
- La lectura pasa por las reglas de la capa plata (`pipeline.plata_datatur`) con verificación de SHA-256. Un centro-año con un mes de turistas-noche faltante se excluiría; no hubo ninguno entre los 171. Los años 2020 y 2021 (COVID) **se conservan**.
- Matrices: `covarianzas.csv`, `correlaciones.csv` (7 x 7), `matriz_multivariada.csv` (171 filas) y `figuras/01_correlaciones.png`. Hay relaciones mecánicas entre variables (densidad, estadía y llegadas comparten términos), por lo que algunas correlaciones altas no son hallazgos independientes.

## 2. Normalidad multivariada (Mardia)
Prueba de Mardia (asimetría y curtosis multivariadas; Mardia 1970 y 1974, ver Referencias), implementada con numpy/scipy (`estadistica.mardia`) y verificada en `test_multivariado.py`: con p = 1 coincide con la asimetría al cuadrado y la curtosis de scipy, es invariante a transformaciones afines y detecta colas pesadas simuladas. Se contrastó además (2026-11-30) con una implementación independiente (doble suma de productos de Mahalanobis y `scipy.spatial.distance.cdist`; está en el notebook `notebooks/multivariado_e3.ipynb`): las cifras de la tabla coinciden. No se usó Henze-Zirkler. Las distancias de Mahalanobis (1936) usan la covarianza de máxima verosimilitud.

| Conjunto | Asimetría (A, gl, p) | Curtosis (z, p) | Decisión al 5 % |
|---|---|---|---|
| 7 variables, 171 centro-año | 577.3, 84 gl, p < 1e-70 | 6.38, p = 1.7e-10 | **Se rechaza la normalidad** |
| 4 respuestas, 171 centro-año | 145.9, 20 gl, p < 1e-20 | -0.37, p = 0.71 | Se rechaza (por asimetría) |
| Residuos de las medias por centro (4 variables, n = 19) | 17.4, 20 gl, p = 0.63 | -1.25, p = 0.21 | No se rechaza, con muy poca potencia |

Gráfica Q-Q de distancias de Mahalanobis al cuadrado contra chi-cuadrada(7): `figuras/02_qq_mahalanobis.png` (datos en `qq_mahalanobis.csv`); la cola superior se separa de la línea, de acuerdo con la prueba. **Consecuencia:** todo p basado en normalidad es aproximado; por eso la comparación de grupos se confirma con permutaciones.

## 3. Componentes principales
PCA sobre variables **estandarizadas** (matriz de correlaciones, porque las variables tienen unidades y escalas muy distintas; Jolliffe 2002; Johnson y Wichern 2007; el signo de cada componente se fija con la mayor carga positiva). Verificada contra una descomposición SVD independiente de los datos estandarizados (mismos valores propios y cargas, salvo el signo arbitrario). Sedimentación: `figuras/03_sedimentacion.png`; biplot: `figuras/04_biplot_pc1_pc2.png`; valores en `pca_varianza.csv` y `pca_cargas.csv` (con intervalos del 95 % por remuestreo bootstrap de **centros completos**, 1,000 réplicas; Efron 1979; así se respeta la dependencia entre los años de un centro).

| Componente | Valor propio | Varianza | Acumulada | IC 95 % de la varianza |
|---|---|---|---|---|
| PC1 | 2.99 | 42.7 % | 42.7 % | 32.7 a 52.5 % |
| PC2 | 1.78 | 25.4 % | 68.1 % | 22.1 a 32.0 % |
| PC3 | 1.08 | 15.4 % | 83.5 % | 11.6 a 19.6 % |
| PC4 a PC7 | < 1 | 16.5 % juntos | 100 % | n. a. |

Se retienen **3 componentes** (criterio de Kaiser 1960, valor propio > 1, que con variables estandarizadas equivale a explicar más que una variable original; 83.5 %; es una regla práctica, no una prueba: PC3 apenas supera el umbral con 1.08, así que la retención de un tercer componente es discutible). Nombres de negocio, justificados con las cargas reales (mayores a 0.5 en valor absoluto):
- **PC1 «Escala y estancia larga»:** estadía +0.94, ocupación +0.81, tamaño +0.74, % no residentes +0.68, llegadas/100 cuartos -0.50. Alto = destino grande, de estadías largas y ocupado, con mucho turista no residente.
- **PC2 «Rotación de llegadas y estabilidad estacional»:** llegadas/100 cuartos +0.78, estacionalidad -0.78 (ocupación +0.49, densidad +0.44). Alto = muchas llegadas por cuarto y año parejo; bajo = temporada marcada.
- **PC3 «Densidad de ocupación por cuarto»:** densidad +0.80 (estacionalidad +0.44, tamaño +0.37). Es el menos nítido: lo sostiene una sola variable.

**Incertidumbre.** Los intervalos de las cargas son anchos (p. ej. la carga de la estadía en PC2 va de -0.57 a 0.04 y la de % no residentes en PC1, de 0.20 a 0.88): los nombres son una lectura razonable, no una estructura firme. Con solo 19 centros, un centro como Riviera Maya o Los Cabos mueve visiblemente los ejes.

## 4. MANOVA de los grupos de E0
Estadísticos: lambda de Wilks (Wilks 1932; F de Rao) y traza de Pillai (Pillai 1955; F aproximada), ambos verificados contra `statsmodels` (`MANOVA.mv_test`; coinciden en valor, F y p tanto con n = 19 como sin 2020-2021). Se prefiere Pillai como cifra principal por ser la más robusta ante violaciones de supuestos (Johnson y Wichern 2007; Hair et al. 2019). Respuestas (las de E0): ocupación, estadía, llegadas por 100 cuartos y % no residentes. **Por qué no son cuatro ANOVA:** cada ANOVA ignora que las respuestas están correlacionadas (entre medias por centro: estadía con ocupación 0.84, con llegadas -0.76) y que probar cuatro veces infla el error tipo I (hay que ajustar, p. ej. Bonferroni); la MANOVA hace **una** prueba conjunta y puede ver diferencias en una combinación de respuestas que ninguna por separado muestra (verificado con datos simulados en `test_varios_anova_no_son_una_manova...`). Con 3 grupos la MANOVA tiene solo 2 dimensiones discriminantes.

**Dependencia entre observaciones.** Los 9 años de un centro **no son independientes** y el factor (subtipo) es una propiedad del centro. Una MANOVA con las 171 filas trata 9 réplicas de un centro como 9 centros (pseudorreplicación): da Wilks = 0.619, Pillai = 0.418, p ≈ 1e-13, **cifra que no es válida y no se usa**. Lo que sí se reporta:

| Análisis | Wilks | Pillai | Valor p |
|---|---|---|---|
| **Medias por centro (n = 19), MANOVA clásica** | 0.434 (F(8, 26) = 1.68) | 0.640 (F(8, 28) = 1.65) | Wilks 0.150, Pillai 0.156 |
| Medias por centro, **permutación** de etiquetas entre centros (9,999) | n. a. | 0.640 | **0.151** |
| 171 obs., Pillai con **permutación entre centros** (9,999) | n. a. | 0.418 | 0.248 |
| Medias por centro sin 2020-2021 (sensibilidad) | 0.467 | 0.600 | 0.203 / 0.201 |
| ANOVA por respuesta (medias por centro) | n. a. | n. a. | 0.30, 0.49, 0.35 y 0.25 (todos 1.0 tras Bonferroni) |

La permutación de etiquetas sigue a Good (2000); el p usa (1 + #{T* ≥ T}) / (B + 1).

**Resultado: no se detecta diferencia entre los tres tipos de centro** en el perfil conjunto (con ninguna de las pruebas válidas). No se concluye que sean iguales: con 5, 7 y 7 centros la potencia es baja.

**Raíz mayor de Roy (no es la cifra principal).** `manova.json` guarda su valor (0.957 con n = 19). La aproximación F de `statsmodels` para Roy es una cota superior de la F exacta, por lo que su p (0.040) es optimista; esa p **no** se usa. Una verificación puntual con permutación de etiquetas (9,999; script independiente, no versionado) da p ≈ 0.15 para Roy, en línea con Pillai y Wilks. Se menciona para que un lector que ejecute Roy en un paquete no encuentre una contradicción.

**Supuestos.**
- *Independencia:* cumplida solo a nivel de centro (por eso el análisis principal es por centro).
- *Normalidad multivariada:* no se rechaza en los residuos de n = 19, pero la prueba casi no tiene potencia; los datos de 171 filas sí la violan. La permutación no la requiere (sí intercambiabilidad de centros bajo la nula).
- *Homogeneidad de covarianzas (M de Box 1949; Anderson 2003):* medias por centro, M = 38.7, p = 0.23, pero con 5 centros y 4 respuestas la matriz del grupo menor está en el límite (n-1 = p), así que **no es confiable**. Con las 171 filas, p = 3e-32 (indicativo: ignora la dependencia y la no normalidad, a la que M de Box es muy sensible). **No se puede afirmar que el supuesto se cumpla.**
- *Tamaño de muestra:* 5, 7 y 7 por grupo; el mínimo (5) apenas supera el número de respuestas (4). Es la limitación principal.

## 5. Mapa en el tablero
Pestaña «Mapa multivariado»: los 171 centro-año (o los 19 promedios por centro) en PC1-PC2 (68.1 % de la variación), por tipo de centro, con la interpretación para el cliente: los tipos se traslapan, no hay evidencia suficiente de perfiles distintos, los años de un centro no son independientes, los datos no son normales y COVID está incluido. Los textos salen de los archivos (varianza, valores p, nombres), no de cifras escritas a mano.

## 6. Limitaciones
- Solo 19 centros; el alcance es descriptivo y exploratorio, no causal (E3 es observacional).
- **Potencia baja:** con 5, 7 y 7 centros y 4 respuestas, una diferencia moderada puede no detectarse; «no se detecta diferencia» no equivale a «son iguales». No se calculó una potencia formal.
- **Supuestos violados o no verificables:** normalidad multivariada rechazada con las 171 filas; no verificable con n = 19; M de Box poco fiable (§4). Por eso la inferencia principal usa permutaciones.
- **Pseudorreplicación:** los 171 centro-año no son independientes; la MANOVA con todas las filas se reporta solo como contraste de por qué no se usa.
- **Tres componentes:** PC3 pasa Kaiser por poco y se apoya en una sola variable.
- **Ventana 2016-2024:** Base70 termina en 2024-12 y no se actualiza. El profesor autorizó conservar ese histórico y usar pronósticos para los periodos posteriores (autorización verbal; la fecha no quedó registrada). Por eso el multivariado usa solo años observados completos y no incluye 2025 ni cifras pronosticadas.
- La oferta de Base70 tuvo cambios de marco (contrato de datos, §1.1), que afectan la variable de tamaño; no se corrigieron.
- COVID (2020-2021) infla la estacionalidad y la variación en esos años; la sensibilidad sin COVID está en §4 (conclusión sin cambio).
- Las variables derivadas comparten términos (relaciones mecánicas); la PCA las resume, pero no son independientes.
- El análisis es un solo conjunto de datos (Base70, versión de julio de 2025; SHA-256 en `resumen.json`).
- **Revisión de B:** B (`eimymuz`) hizo una revisión estadística registrada en el PR #36 (commits `c96785b` y `fb4feb4`; según su descripción: reproducibilidad numérica de la MANOVA entre Windows y Linux, aclaración de los supuestos de la M de Box, pruebas de regresión y la autorización verbal del profesor sobre el histórico 2016–2024; se conservan las conclusiones); A aprobó ese PR. El 2026-11-30 B revisó personalmente el documento completo (matriz, Mardia, PCA, MANOVA, supuestos, mapa y limitaciones) y declaró su **conformidad** sin observaciones. Pendiente: la lectura de negocio con el cliente.

## 7. Reproducir
`python -m laboratorio.multivariado` (semilla 20261130, 9,999 permutaciones, 1,000 réplicas bootstrap). Dos ejecuciones producen los mismos bytes, incluidos los PNG con la misma versión de matplotlib; una prueba compara una corrida nueva con los resultados versionados.

**Verificación del 2026-11-30:** se ejecutó el comando dos veces en dos copias limpias del repositorio (sin la carpeta `resultados/`); los 18 archivos (CSV, JSON y PNG) fueron idénticos byte a byte entre las dos corridas y con los versionados. Los CSV y JSON se redondean a 10 cifras significativas para ser estables entre plataformas; los **PNG pueden diferir unos bytes** con otra versión de matplotlib o de sus bibliotecas de dibujo (versiones usadas en `resumen.json`), sin que cambien los datos.

## 8. Respuesta a la pregunta de E0
La pregunta de E3 en `docs/E0/propuesta.md` es: *¿los subtipos de centros de playa (integralmente planeados, tradicionales, otros) se distinguen por su perfil de ocupación y demanda?*, con unidades centro-año, respuestas ocupación, estadía, llegadas por cuarto y % no residentes, y PCA con contraste entre grupos con un método que cumpla sus supuestos (Pillai con permutaciones). E0 advirtió que la MANOVA clásica no estaba validada; por eso el análisis principal es por centro y con permutaciones.
- **Respuesta:** con los datos disponibles **no se detecta que los tres subtipos se distingan** en el perfil conjunto (Pillai 0.640, p de permutación 0.151; con las 171 filas y permutación entre centros, p = 0.248). No se afirma que sean iguales: la potencia es baja.
- **Descriptivamente** (medias de `medias_por_grupo.csv`, sin significación): los Integralmente Planeados tienen la mayor ocupación (56.6 %) y estadía (3.24 noches); los Tradicionales, la menor estadía (2.24) y la mayor rotación de llegadas (57.9 por 100 cuartos) con 24.3 % de no residentes; Otros, la menor ocupación (43.6 %) y la mayor estacionalidad (CV 30.5 %). Son patrones del conjunto de 19 centros que el contraste no logra separar del azar.
- **Manzanillo** (Tradicionales) queda en PC1 = -0.91 y PC2 = +0.56 (`pca_centros.csv`): menor escala y estancia que el promedio de los 19 centros y buena rotación de llegadas.
- Usa el histórico 2016-2024 autorizado (§6) y no pronostica ni extrapola. Los análisis de la pregunta principal de E0 (evolución, estacionalidad y pronóstico de Manzanillo) son de E1; este análisis es la comparación complementaria con otros destinos.

## 9. Notebook
Existe `notebooks/multivariado_e3.ipynb` (sin salidas guardadas; lo ejecuta una prueba): recalcula covarianzas y correlaciones, Mardia (con la verificación independiente), PCA y la MANOVA principal a partir de `matriz_multivariada.csv`, las compara con los archivos publicados y muestra las figuras. Regenerar todo el laboratorio desde Base70 sigue siendo `python -m laboratorio.multivariado`.

## Referencias
Aplicación en el texto entre paréntesis.
- Anderson, T. W. (2003). *An Introduction to Multivariate Statistical Analysis* (3.ª ed.). Wiley (matriz de covarianzas, MANOVA y M de Box; §4).
- Box, G. E. P. (1949). A general distribution theory for a class of likelihood criteria. *Biometrika*, 36(3-4), 317-346 (M de Box; §4).
- Efron, B. (1979). Bootstrap methods: another look at the jackknife. *The Annals of Statistics*, 7(1), 1-26 (bootstrap de centros; §3).
- Good, P. (2000). *Permutation Tests: A Practical Guide to Resampling Methods for Testing Hypotheses* (2.ª ed.). Springer (permutaciones; §4).
- Hair, J. F., Black, W. C., Babin, B. J. y Anderson, R. E. (2019). *Multivariate Data Analysis* (8.ª ed.). Cengage (criterios prácticos de PCA y MANOVA; §3-4).
- Johnson, R. A. y Wichern, D. W. (2007). *Applied Multivariate Statistical Analysis* (6.ª ed.). Pearson Prentice Hall (PCA, Mardia, MANOVA y robustez de Pillai; §2-4).
- Jolliffe, I. T. (2002). *Principal Component Analysis* (2.ª ed.). Springer (PCA estandarizado, retención y cargas; §3).
- Kaiser, H. F. (1960). The application of electronic computers to factor analysis. *Educational and Psychological Measurement*, 20(1), 141-151 (valor propio > 1; §3).
- Mahalanobis, P. C. (1936). On the generalised distance in statistics. *Proceedings of the National Institute of Sciences of India*, 2(1), 49-55 (distancias; §2).
- Mardia, K. V. (1970). Measures of multivariate skewness and kurtosis with applications. *Biometrika*, 57(3), 519-530 (prueba de Mardia; §2).
- Mardia, K. V. (1974). Applications of some measures of multivariate skewness and kurtosis in testing normality and robustness studies. *Sankhyā, Serie B*, 36(2), 115-128 (corrección de muestra pequeña; §2).
- Pillai, K. C. S. (1955). Some new test criteria in multivariate analysis. *The Annals of Mathematical Statistics*, 26(1), 117-121 (traza de Pillai; §4).
- Wilks, S. S. (1932). Certain generalizations in the analysis of variance. *Biometrika*, 24(3-4), 471-494 (lambda de Wilks; §4).
- Software: Virtanen, P. et al. (2020). SciPy 1.0. *Nature Methods*, 17, 261-272; Seabold, S. y Perktold, J. (2010). Statsmodels: econometric and statistical modeling with Python. *Proceedings of the 9th Python in Science Conference*, desde la p. 92 (`MANOVA` de statsmodels como verificación; versiones en `resumen.json` y `requirements-lab.txt`).

Verificación bibliográfica (2026-12-01): los datos de Mardia (1970, 1974), Pillai, Wilks, Box, Kaiser, Jolliffe, Johnson y Wichern, Anderson, Hair et al. y Good se contrastaron con catálogos y bases bibliográficas el 2026-11-30; los de Mahalanobis (1936; Proc. Natl. Inst. Sci. India 2(1), 49-55; repositorio del Indian Statistical Institute), Efron (1979; Ann. Statist. 7(1), 1-26; Project Euclid), Virtanen et al. (2020; Nature Methods 17(3), 261-272; PubMed/PMC) y Seabold y Perktold (2010; Proc. 9th Python in Science Conference, desde la p. 92; proceedings.scipy.org) se contrastaron el 2026-12-01 con las páginas de esas instituciones. El rango final de páginas de Seabold y Perktold no se confirmó. No se citan DOI.
