# Simulación de evaluación de la rúbrica E3 contra el PDF

Corte 2026-12-01 (UTC). Auditoría estricta hecha leyendo el **contenido** de cada archivo, no su existencia. **No es una calificación oficial ni una revisión del equipo docente**: es una estimación **conservadora** del equipo (elaborada con Claude Code, sin intervención de B). Fuente: PDF del Proyecto Integrador, «E3 — Mapa multivariado y sello» (pp. 19–21), «Rúbrica E3» (pp. 27–28), «La relatoría que ustedes escriben» (pp. 5–6) y «Cómo se entrega» (p. 12). Cada materia vale 100: 90 de criterios propios y 10 de la relatoría (p. 22). La tabla de la rúbrica se extrae desordenada del PDF; el reparto de puntos usado es el de la matriz del equipo ([`matriz_cumplimiento.md`](matriz_cumplimiento.md)).

**Escala (p. 22):** Excelente 95-100, Notable 85-94, Bueno 75-84, Suficiente 70-74. Las puntuaciones son estimaciones propias; los niveles intermedios los asigna el docente.

## 1. Análisis Estadístico (unidad 5)
| Criterio (máx.) | Requisito textual del PDF | Evidencia exacta | Comprobado en esta revisión | Estado | Posible penalización | Estimado |
|---|---|---|---|---|---|---|
| Matriz y normalidad (15) | «al menos cinco variables numéricas» con covarianzas y correlaciones; «prueba de Mardia o Henze-Zirkler y gráfica Q-Q de distancias de Mahalanobis» (p. 20) | [`multivariado.md`](multivariado.md) §1–2; `laboratorio/multivariado/resultados/` (`matriz_multivariada.csv`: 171 filas, 7 variables; `covarianzas.csv`; `correlaciones.csv`; `mardia.json`; `figuras/02_qq_mahalanobis.png`) | **Recalculé** Mardia con numpy desde la matriz: A = 577.26, b2p = 73.96, igual que `mardia.json` | CUMPLE | Normalidad rechazada (es el resultado, no un incumplimiento); relaciones mecánicas entre variables | 15 |
| Componentes principales (35) | «estandarización, gráfica de sedimentación, varianza explicada, cargas interpretadas y biplot»; nombre de negocio por componente | [`multivariado.md`](multivariado.md) §3; `pca_varianza.csv`, `pca_cargas.csv`, `figuras/03_sedimentacion.png`, `figuras/04_biplot_pc1_pc2.png` | **Recalculé** valores propios de la matriz de correlaciones: 2.989, 1.778, 1.079 (42.7 %, 25.4 %, 15.4 %), coinciden | CUMPLE | PC3 apenas pasa Kaiser (1.08) y se apoya en una variable; IC de cargas anchos (declarado) | 34 |
| MANOVA (25) | «lambda de Wilks y traza de Pillai, y por qué no es lo mismo que correr varios ANOVA» sobre los grupos de E0 | [`multivariado.md`](multivariado.md) §4 y §8; `manova.json` | **Recalculé** con n = 19 (7/7/5): Wilks 0.4338, Pillai 0.6401, igual que `manova.json` | CUMPLE | M de Box no confiable con 5/7/7 (declarado); potencia baja; resultado sin diferencia detectable (p = 0.15) | 23 |
| Mapa en el tablero (15) | «los datos proyectados en los dos primeros componentes, publicado en el tablero con una interpretación para el cliente» | Pestaña «Mapa multivariado» (`tablero/streamlit_app.py`, líneas 97 y 232); [`tablero-verificacion.md`](tablero-verificacion.md) | Código y pestaña presentes. **No verificado:** el tablero público (la última comprobación, 2026-11-30 23:26, mostró un `ModuleNotFoundError` ya corregido en el repositorio; requiere integrar en `main` y reiniciar) | PARCIAL | Si el docente abre la URL pública sin reinicio, verá un error o una versión obsoleta; no hay capturas del tablero en el repositorio | 10 |
| Relatoría (10) | máximo dos páginas, seis preguntas en orden, específica, honesta, verificable (pp. 5–6) | [`docs/relatoria-E3.md`](../relatoria-E3.md) | Ver sección 4 | CUMPLE con reservas | Conformidad de A y B pendiente; sin capturas | 8 |
| **Suma** |  |  |  |  |  | **90 / 100** |

## 2. Calidad en los Sistemas de Información (unidad 4, temas 4.3 a 4.7)
| Criterio (máx.) | Requisito textual del PDF | Evidencia exacta | Comprobado en esta revisión | Estado | Posible penalización | Estimado |
|---|---|---|---|---|---|---|
| Cierre de auditoría (30) | «cada hallazgo recibido con su acción correctiva, su evidencia y su estado. Ningún hallazgo crítico puede quedar abierto» | [`cierre-auditoria.md`](cierre-auditoria.md) (4 hallazgos recibidos, 5 internos, 3 observaciones) | La auditoría recibida no clasificó críticos; AC-E2-03 cerrado, AC-E2-01 y 04 cerrados con limitación, **AC-E2-02 (mayor, disponibilidad) abierto**; el equipo auditor no ha revalidado | PARCIAL | «Todos los hallazgos con acción y evidencia»: hay un mayor abierto, sin revalidación del auditor; no es solucionable hoy | 28 |
| Modelos de proceso (25) | «autoevaluación contra MoProSoft y las áreas de práctica de CMMI [...] con el nivel que alcanzan y lo que les falta. Una tabla comparativa de ISO 9001, MoProSoft, SPICE, CMMI y PSP/TSP» | [`modelos-proceso.md`](modelos-proceso.md) §1 (seis procesos, capacidad 1), §2 (CMMI v1.3, CM/VER/MA en 2), §3 (tabla de cinco columnas), §4 (brechas) | Leí las cinco secciones y la tabla; contenido aplicado al equipo, con evidencia por práctica | CUMPLE | Fuentes de pago no consultadas; ISO 9001 y PSP/TSP descritos de memoria (declarado) | 23 |
| Retrospectiva PSP (25) | «exactitud de sus estimaciones de tiempo, defectos inyectados y eliminados por fase, rendimiento de las revisiones y cómo cambiaron de E0 a E3» con sus registros | [`retrospectiva-psp.md`](retrospectiva-psp.md) §1–5; `calidad/retrospectiva_psp_e3.json` | **Recalculé** de los CSV: A 83 filas de tiempo y 49 defectos; B 75 filas y 29 defectos; E3 de A = 75+40+35+25+45+45+35 = 300 min; E3 de B = 40 medidos + 122 estimados = 162 min | PARCIAL | **Exactitud de estimaciones no calculable** (0 pares estimado-antes/real): un componente pedido falta y no es subsanable con datos honestos; el tiempo de A es 100 % retrospectivo; siete actividades de A pendientes de confirmación ([`psp-pendiente-confirmacion.md`](psp-pendiente-confirmacion.md)) | 19 |
| Tendencias (10) | «una página sobre una tendencia actual aplicada a su observatorio» | [`tendencias.md`](tendencias.md) (DataOps y observabilidad; 552 palabras con tablas y referencias) | Leí el texto: aplicado al incidente real, con límites y referencias | CUMPLE | Una de las tres fuentes se citó sin abrirla (declarado) | 10 |
| Relatoría (10) | ídem | ídem | Sección 4 | CUMPLE con reservas | ídem | 8 |
| **Suma** |  |  |  |  |  | **88 / 100** |

## 3. Ingeniería de Datos (unidad 4, tema 4.2)
| Criterio (máx.) | Requisito textual del PDF | Evidencia exacta | Comprobado en esta revisión | Estado | Posible penalización | Estimado |
|---|---|---|---|---|---|---|
| Optimización medida (50) | «apliquen la combinación ganadora de su experimento (o las recomendaciones de la auditoría) y midan la mejora en tiempo, errores y calidad, antes y después» | [`optimizacion.md`](optimizacion.md); `laboratorio/optimizacion/resultados/resumen.json` y `segunda_optimizacion/`; [`medir.py`](../../laboratorio/optimizacion/medir.py) | Leí el resumen: 15 repeticiones alternadas, salidas idénticas, 0 errores en 150 mediciones; `orjson` 1.505 → 1.444 s (p = 0.684); segunda optimización 1.270 → 1.243 s (−2.2 %, p = 0.0037) | PARCIAL | Mide antes y después en las tres dimensiones, pero la mejora es pequeña o no distinguible del ruido; la combinación ganadora completa (procesos, Parquet) no se aplicó y se justifica; equipo personal, no el runner | 46 |
| Dataset publicado (40) | «licencia abierta y una ficha técnica (datasheet): motivación, composición, proceso de captura, preprocesamiento, usos recomendados y no recomendados» | [`datasheet.md`](datasheet.md) §1–7; [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md) (CC BY 4.0); [`LICENSE`](../../LICENSE) (MIT); `data/oro/` | Las siete secciones existen y cubren los seis elementos pedidos; licencia presente | CUMPLE | «Publicado» = repositorio público, sin DOI ni repositorio de datos aparte; sin DOI (el diccionario ya cubre también el GeoJSON) | 38 |
| Relatoría (10) | ídem | ídem | Sección 4 | CUMPLE con reservas | ídem | 8 |
| **Suma** |  |  |  |  |  | **92 / 100** |

## 4. Relatoría de etapa (10 puntos en cada materia; se califica una vez)
| Requisito del PDF (pp. 5–6) | Resultado | Estado |
|---|---|---|
| Máximo dos páginas | **Verificado con renderizado:** `python calidad/relatoria_a_pdf.py` convierte `docs/relatoria-E3.md` a PDF A4 (márgenes de 2 cm, cuerpo de 10.5 pt, tablas de 9 pt) con Edge headless y cuenta **2 páginas** ([`evidencia/relatoria-E3.pdf`](evidencia/relatoria-E3.pdf)); `pdftotext` confirma las seis preguntas y la nota de IA en ellas | CUMPLE |
| Seis preguntas, en orden y con sus títulos | `## 1. ¿Qué nos propusimos?` a `## 6. Evidencias`, más una nota de uso de IA al final | CUMPLE |
| 1. Objetivo en una o dos frases medibles | Dos frases con resultado contra los seis criterios del Sello | CUMPLE |
| 2. Cronología con fechas, quién y cuánto tiempo | Tabla con 10 filas; los 410 min de A (300 + 110) y 162 min de B cuadran con los CSV; toda la cronología de A cae en el 30-nov (estimación retrospectiva, declarada) | CUMPLE con reserva |
| 3. Decisiones con alternativas descartadas | Tres decisiones, cada una con lo descartado | CUMPLE |
| 4. Defectos más caros con su número | Defectos 37, 44 a 47, 38 a 43, 48 y 49 de A y 27 a 29 de B; existen en los CSV con esa fecha y descripción | CUMPLE |
| 5. Un párrafo por materia con ejemplo concreto | Tres párrafos con ejemplos propios | CUMPLE |
| 6. Enlaces a commits, notebooks, gráficas y capturas | Documentos, notebook, dos gráficas y tres commits (verificados con `git cat-file`); **sin capturas de pantalla del tablero** | PARCIAL |
| Específica, honesta, verificable | Cifras con fecha y número, fallos incluidos, límites declarados; conformidad de A y B pendiente | CUMPLE con reservas |

## 5. Sello TDL (seis criterios, p. 20–21)
| Criterio | Umbral del PDF | Evidencia y cifra | Comprobado en esta revisión | Estado | Posible penalización |
|---|---|---|---|---|---|
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | **43.75 %** (7 de 16); **61.54 %** acumulada conciliada (16 de 26); **1 de 3** posterior a la reparación. [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) (11 secciones) | **Recalculé** con `python -m pipeline.verificar_e0 --solo disponibilidad`: 26 ejecuciones, 16 éxitos, 0.6154 | **NO CUMPLE** | No solucionable hoy; la proyección al 2026-12-14 es un escenario, no un resultado |
| Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas no nulas, 108 de 108 periodos ([`evidencia/iso25012.json`](evidencia/iso25012.json)) | Leí el JSON | CUMPLE | La actualidad (hueco máximo de 8 días y rezago de DataTur de 23 meses) está marcada como no cumplida en el mismo archivo; el PDF pide completitud |
| Cobertura de pruebas automáticas | 60 % | 87 % de `pipeline` y `extractores`, 628 pruebas (verificación de B, Python 3.14.3); CI exige 75 % | Mi corrida de la suite completa se cortó a los 580 s con el 76 % de las pruebas y 0 fallos (2 omitidas); **no obtuve el porcentaje de cobertura propio**: la cifra es la de B | CUMPLE | Depende de que las pruebas del tablero corran con Streamlit |
| Secretos expuestos | 0 | `gitleaks` 8.30.1 en el CI sobre todo el historial ([`ci.yml`](../../.github/workflows/ci.yml)) | Verifiqué que el trabajo y su comando existen; **no re-ejecuté `gitleaks`** | CUMPLE (no verificado por mí) | — |
| Hallazgos críticos de auditoría abiertos | 0 | [`cierre-auditoria.md`](cierre-auditoria.md): 0 críticos | Leí el cierre | CUMPLE | Un mayor abierto no afecta este criterio |
| Reproducibilidad | «Un tercero clona el repositorio y obtiene los mismos resultados» | Clon limpio de A y revisión independiente **dentro del equipo** de B ([`evidencia/reproducibilidad-clon-limpio-b.md`](evidencia/reproducibilidad-clon-limpio-b.md): 628 pruebas, 87 %, Python 3.14.3) | Leí el informe | PARCIAL | B es parte del equipo; **no existe verificación por un tercero ajeno** y no es solucionable por el equipo |

**Resultado: el Sello NO está obtenido** (cuatro criterios cumplen, uno parcial, uno no cumple). Ver [`solicitud-sello-tdl.md`](solicitud-sello-tdl.md).

## 6. Lo que el PDF asigna a E4 y no se evalúa aquí
Demo Day del 2 de diciembre (pitch de 7 minutos, demo en vivo, reporte de inteligencia, preguntas cruzadas, modelo de negocio), reporte técnico final y relatoría completa del 4 de diciembre, y los bonos «Sello TDL obtenido» y «cliente real» (rúbrica E4, p. 28). En E3 solo se pide la **evidencia** del Sello, no su obtención. El bono por el Sello exige los seis criterios cumplidos, lo que hoy no ocurre. La defensa individual (factor 1.0, 0.8 o 0.5) se aplica en el Demo Day para E2, E3 y E4 (p. 22) y no está simulada aquí.

## 7. Verificaciones propias de esta revisión
- Enlaces relativos de `README.md`, `docs/**/*.md` y `calidad/*.md` contra `git ls-files`, incluidas las anclas: 0 rotos tras las correcciones.
- Recálculo de Mardia, PCA y MANOVA con numpy desde `matriz_multivariada.csv`; recálculo de minutos y defectos de A y B desde los CSV; recálculo de la disponibilidad con `verificar_e0`.
- Pruebas: `ruff check .` sin hallazgos; `test_documentos_e1.py`, `test_calidad_plantillas.py`, `test_retrospectiva_psp.py` y `test_requerimientos.py` (38 pruebas) pasan; la suite completa avanzó hasta el 76 % sin fallos antes de cortarse por tiempo. La cobertura citada es la de B.
- **No verificado:** tablero público, ejecución programada posterior a la reparación, contenido de la incidencia `captura-fallida`, `gitleaks`.

## 8. Resumen y explicación de cada descuento (actualizado 2026-12-01)
Estimaciones **del equipo**, no calificación oficial. El PDF fija los niveles pero no un porcentaje mínimo de mejora ni un tamaño de efecto: **ningún descuento se basa en la magnitud de un resultado**; cada uno responde a un requisito textual del PDF cuya evidencia falta o es parcial.

| Materia | Estimado | Nivel (p. 22) |
|---|---|---|
| Análisis Estadístico | **90** | Notable |
| Calidad en los Sistemas de Información | **88** | Notable |
| Ingeniería de Datos | **92** | Notable |

| Criterio | Pts | Descuento | Requisito exacto del PDF y evidencia que falta | ¿Solucionable? |
|---|---|---|---|---|
| PCA | −1 | 34/35 | «cargas interpretadas y biplot»: el biplot y las cargas están y se interpretan; se descuenta 1 porque los intervalos bootstrap de las cargas son anchos y PC3 apenas supera el criterio de Kaiser (1.08); es incertidumbre declarada, no una falta | No (propiedad de los datos) |
| MANOVA | −2 | 23/25 | «supuestos» de la MANOVA: la normalidad multivariada se rechaza y la M de Box no es confiable con 5/7/7 centros; la inferencia principal usa permutación entre centros. El supuesto de homogeneidad de covarianzas no se pudo verificar con validez | No (tamaño de muestra de E0) |
| Mapa en el tablero | −5 | 10/15 | «publicado en el tablero con una interpretación para el cliente»: la pestaña existe y se verificó con Streamlit real en local, pero el tablero **público** no se pudo abrir desde aquí (falla una importación en la nube hasta integrar en `main` y reiniciar) y el repositorio no contiene capturas de pantalla | Parcial: tras el merge y el reinicio, obtener las capturas ([`tablero-verificacion.md`](tablero-verificacion.md)) |
| Relatoría (cada materia) | −2 | 8/10 | «específica, honesta y verificable» y «enlaces a commits, notebooks, gráficas y capturas»: cumple las seis preguntas y **mide 2 páginas** ([`evidencia/relatoria-E3.pdf`](evidencia/relatoria-E3.pdf), `python calidad/relatoria_a_pdf.py`); faltan capturas del tablero y la conformidad de A y B | Parcial (capturas tras el reinicio; conformidad: [`conformidad.md`](conformidad.md)) |
| Cierre de auditoría | −2 | 28/30 | «cada hallazgo con su acción, evidencia y estado; ningún crítico abierto»: todos tienen acción, evidencia y estado y no hay críticos; se descuenta 2 porque AC-E2-02 (mayor, disponibilidad) sigue abierto y el equipo auditor no ha revalidado | No (14 días de capturas sin fallo; la revalidación no depende del equipo) |
| Modelos de proceso | −2 | 23/25 | «tabla comparativa de ISO 9001, MoProSoft, SPICE, CMMI y PSP/TSP»: completa, con referencias; se descuenta 2 porque no se pudo consultar el texto de pago de las normas y varios nombres de niveles de MoProSoft no están verificados (marcado en el documento) | No (acceso a las normas) |
| Retrospectiva PSP | −6 | 19/25 | «exactitud de sus estimaciones de tiempo»: **no es calculable**: no existe ninguna estimación hecha antes de medir el tiempo (0 pares). Los otros tres elementos (defectos inyectados y eliminados por fase, rendimiento de las revisiones, evolución E0 a E3) están completos con los CSV | No sin inventar datos; **sí hacia adelante**: registrar `minutos_estimados` antes del trabajo en E4 |
| Optimización | −4 | 46/50 | «apliquen la combinación ganadora (o las recomendaciones de la auditoría) y midan la mejora en tiempo, errores y calidad»: se midió en las tres dimensiones antes y después ([`optimizacion.md`](optimizacion.md) §4, §8 y §9), con `orjson` y la regla `r_e05_privacidad` aplicadas y las recomendaciones de la auditoría medidas en calidad; se descuenta 4 porque la combinación ganadora completa (procesos y Parquet) no se aplicó (justificado: no aplica al volumen real ni al contrato de datos). **No** se descuenta por la magnitud de la mejora | No (la justificación es la decisión técnica) |
| Dataset publicado | −2 | 38/40 | «licencia abierta y una ficha técnica (datasheet)»: licencia y datasheet completos y diccionario completo (incluido el GeoJSON); se descuenta 2 porque «publicado» es el repositorio público, sin DOI ni repositorio de datos aparte | Parcial (publicar una versión con DOI es una decisión del equipo) |

**Sello TDL:** no obtenido (ver sección 5): disponibilidad NO CUMPLE y reproducibilidad PARCIAL (no existe un tercero ajeno al equipo); el bono de E4 por el Sello exige los seis criterios.
