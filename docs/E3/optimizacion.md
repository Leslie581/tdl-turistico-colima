# Optimización de la obtención de datos: antes y después (E3)

Ingeniería de Datos, rúbrica E3: aplicar la combinación ganadora del experimento de E2 (o las recomendaciones) y medir la mejora en tiempo, errores y calidad. Código: [`pipeline/plata_denue.py`](../../pipeline/plata_denue.py) (`analizar_rapido`); medición: [`laboratorio/optimizacion/medir.py`](../../laboratorio/optimizacion/medir.py); resultados crudos: [`laboratorio/optimizacion/resultados/`](../../laboratorio/optimizacion/resultados/); pruebas: [`tests/test_optimizacion_e3.py`](../../tests/test_optimizacion_e3.py).

## Resumen honesto
- Se aplicó lo que **sí es aplicable** de la combinación ganadora: el analizador `orjson` (con respaldo a `json`). Los otros dos factores no se aplican al pipeline real y se explica por qué (§2).
- **No se midió una mejora estadísticamente distinguible del ruido**: en el pipeline real la mediana pasó de 1.505 s a 1.444 s (4.1 %, p = 0.68) y en la carga de 16 copias de 5.568 s a 5.330 s (4.3 %, p = 0.87). La mejora del experimento de E2 (36.8 %) **no se reproduce** con este cambio aislado, porque venía de combinar procesos, orjson y parquet sobre una tarea que escribe y relee el archivo, y aquí solo cambia un analizador que pesa unos pocos puntos porcentuales del tiempo (§5).
- Errores y calidad: 0 errores en 60 mediciones (15 por versión y escenario) y salidas **idénticas byte a byte** antes y después.
- Una **segunda optimización** (§8, `r_e05_privacidad`) sí dio una mejora distinguible del ruido: 92.8 % en la regla aislada y 2.2 % (pequeña) en el pipeline completo, también con 0 errores y salidas idénticas.

**Las tres dimensiones de un vistazo** (cifras de `resultados/resumen.json` y `resultados/segunda_optimizacion/resumen.json`; medianas de 15 repeticiones por versión):

| Dimensión | Primera optimización (`orjson`) | Segunda optimización (`r_e05_privacidad`) |
|---|---|---|
| **Tiempo** (pipeline completo, mediana antes → después) | 1.505 s → 1.444 s (4.1 %, p = 0.684: no distinguible del ruido) | 1.270 s → 1.243 s (2.2 %, p = 0.0037) |
| **Errores** (mediciones fallidas) | 0 de 30 por escenario (15 antes y 15 después) | 0 de 90 mediciones |
| **Calidad** (filas válidas, cuarentena, lotes rechazados, SHA-256 de salidas) | Idénticas antes y después; una sola salida distinta por versión | Idénticas antes y después; una sola salida distinta por versión |

## 1. Qué eran T1 y T8 en el arnés
Definidos en [`arnes.py`](../../laboratorio/experimento/arnes.py) y [`confirmacion.py`](../../laboratorio/experimento/confirmacion.py). La tarea del arnés es bronce → plata de DENUE, **más escribir la plata en el formato elegido y releerla**.

| | Procesos | Analizador | Formato de salida |
|---|---|---|---|
| T1 (línea base de E1) | 1 (secuencial) | `json` (biblioteca estándar) | CSV |
| T8 (ganador, confirmado: 36.8 %, p = 0.0143) | 4 (`ProcessPoolExecutor`, `spawn`) | `orjson` | Parquet (pyarrow) |

El diseño 3×2 de E2 ([`dos_factores_3x2.md`](../E2/dos_factores_3x2.md)) encontró interacción carga × procesos (p = 0.0002): 4 procesos son más lentos con 1× y 5× la carga y empatan con 10× (140 capturas). La recomendación de E2 es, por tanto, procesos condicionados al volumen.

## 2. Qué se aplicó y qué no (trazabilidad a E2)
| Factor de T8 | Decisión | Motivo |
|---|---|---|
| Analizador `orjson` | **Aplicado**, opcional | `analizar_rapido` usa `orjson` si está instalado y `json` si no, y ante cualquier fallo de `orjson` vuelve a `json`, que decide el veredicto (BOM, JSON inválido, NaN, sustitutos sueltos). `orjson` no se agrega a `requirements.txt`: la captura diaria (`captura-diaria.yml`) sigue funcionando con solo ese archivo. |
| Procesos = 4 | **No aplicado** | La carga real es de 14 a 15 capturas (el 1× del 3×2), donde E2 mostró que 4 procesos empeoran el tiempo; el empate aparece desde 140 capturas. El pipeline queda secuencial. Si el volumen llegara a ese orden, la decisión sería paralelizar `procesar_capturas`; hoy no hay evidencia para hacerlo. |
| Formato Parquet | **No aplicado** | La plata y el oro son CSV por contrato de datos (`docs/E1/contrato_datos.md`), los hashes de CSV se verifican en CI (`verificar_oro`) y `pyarrow` no está en `requirements.txt`. Cambiar el formato cambiaría el contrato, no solo el rendimiento. Parquet solo tendría sentido como caché intermedia opcional. |

Por defecto el analizador del arnés (`analizar_json`, nivel `json`) **no cambia**: el experimento de E2 sigue siendo reproducible.

## 3. Método de medición
`python -m laboratorio.optimizacion.medir --repeticiones 15` (el script exige al menos 10).
- **Antes**: código del commit `49da2f5` (último de E2 en `main`), extraído con `git archive` a una carpeta temporal. **Después**: commit `5118b3f` (ya integrado en el historial de la entrega; `codigo_sin_confirmar = false` en el resumen: se midió código confirmado).
- Cada medición corre en un **proceso nuevo** de Python sobre una copia temporal del bronce (mismos bytes de entrada para ambos); 15 repeticiones por escenario con orden alternado (antes/después y después/antes) y una pareja de calentamiento no registrada. Se mide solo el cálculo (`perf_counter`), sin importar bibliotecas.
- **Escenario `pipeline_completo`**: `pipeline.ejecutar.ejecutar` completo (bronce → plata → oro, puerta de calidad, escritura) con las 15 capturas reales. **Escenario `tramo_carga16`**: tramo bronce → plata de DENUE sobre 16 copias (240 capturas), la carga sintética del experimento de E2 (no es dato analítico).
- Estadística sin SciPy: prueba de permutación por cambio de signo sobre las diferencias pareadas (exacta, 2¹⁵ combinaciones), dz de Cohen pareado e IC95 % bootstrap de la mediana de las diferencias.
- **Equipo**: Windows 11 (10.0.26200) **personal** (no es el runner de GitHub Actions), AMD Ryzen 7 7445HS, 12 hilos lógicos, 15.3 GB de RAM; Python 3.13.15, pandas 3.0.5, numpy 2.5.3, pandera 0.36.0, orjson 3.13.0; pyarrow no instalado. No se controlaron OneDrive, la corriente ni otras aplicaciones: el ruido es alto (la desviación estándar de los tiempos va de 0.25 a 1.25 s sobre medianas de 1.4 a 5.6 s) y los valores absolutos no se extrapolan a otra máquina.

## 4. Resultados (15 repeticiones por versión, cifras de `resultados/resumen.json`)
**Tiempo (s)**
| Escenario | Versión | Mediana | p90 | Rango |
|---|---|---|---|---|
| pipeline_completo | antes | 1.505 | 1.766 | 1.318 a 2.506 |
| pipeline_completo | después | 1.444 | 1.964 | 1.365 a 2.088 |
| tramo_carga16 | antes | 5.568 | 6.257 | 4.848 a 6.656 |
| tramo_carga16 | después | 5.330 | 6.980 | 4.793 a 9.470 |

**Contraste pareado** (diferencia = antes − después; positiva = el después es más rápido)
| Escenario | Mejora de la mediana | Mediana de las diferencias (IC95 %) | dz | p (permutación, bilateral) | Pares con el después más rápido |
|---|---|---|---|---|---|
| pipeline_completo | 4.1 % | −0.047 s (−0.113 a 0.119) | −0.11 | 0.684 | 6 de 15 |
| tramo_carga16 | 4.3 % | 0.150 s (−0.111 a 0.417) | −0.07 | 0.873 | 10 de 15 |

Lectura: los intervalos incluyen el cero, los p son altos y el tamaño de efecto es despreciable (la media del después es incluso mayor en ambos escenarios). **No se puede afirmar mejora ni empeoramiento**; las medianas 4 % menores son compatibles con ruido. Una medición intermedia (12 repeticiones, con una guarda de regex contra enteros largos que luego se eliminó, ver §6) sí mostró un empeoramiento del 12 % en `tramo_carga16` (p = 0.002): fue ese resultado el que llevó a retirar la guarda; se conserva en el historial de git (commit anterior), no en los resultados vigentes.

**Errores**: 0 de 15 mediciones fallidas por versión y escenario (excepciones, ejecuciones con `estado` distinto de `ok` o lotes rechazados).

**Calidad** (idéntica antes y después en ambos escenarios): plata DATATUR 31,145 filas de 31,147 leídas (2 en cuarentena por R-D06, 1 marca R-D07); plata DENUE 1,876 filas (2,010 aceptadas antes de conservar la última captura de cada día; 134 reemplazadas); oro mensual 108 filas; 0 lotes rechazados. En `tramo_carga16`: 240 capturas, 32,160 filas válidas, 0 registros en cuarentena, 0 lotes rechazados.

**Igualdad de salidas**: el SHA-256 de cada archivo de `data/plata` y `data/oro` (y del CSV de plata del tramo) es el mismo en las 15 mediciones de cada versión y escenario (una sola salida distinta por versión, `identicas_antes_y_despues = true`). Además, al cierre de E3 se ejecutó `python -m pipeline.ejecutar --geoespacial no` sobre el bronce versionado (16 capturas DENUE en 15 fechas, 2,144 registros leídos): los seis CSV de oro que dependen del bronce y de Base70 (`diccionario_datos`, `dim_geografia`, `dim_tiempo`, `dim_ubicacion_denue`, `manzanillo_ocupacion_mensual` y `manzanillo_oferta_hospedaje`) salieron idénticos byte a byte a los versionados, y solo cambió `fecha_proceso_utc` de las fichas. (En la medición de §4 el bronce tenía 15 capturas y 2,010 registros; las cifras de calidad de §4 corresponden a esa copia y no se recalcularon.) El agregado por AGEB (`manzanillo_oferta_ageb.csv` y los polígonos) no se regenera con `--geoespacial no`; ver [`datasheet.md`](datasheet.md) §7.

## 5. Por qué el efecto es pequeño (perfil real)
Un perfil (`cProfile`) de `procesar_capturas` con 15 capturas (0.63 s) muestra que lo más caro es `reglas_denue.aplicar` (0.19 s), la conversión a texto de pandas, `r_e05_privacidad` (0.08 s) y la validación pandera (0.07 s); el análisis JSON no figura entre los principales. Microbenchmark sobre una captura de 96 KB: `json` 0.85 ms, `orjson` 0.43 ms, es decir, 0.4 ms ahorrados de unos 42 ms por captura (0.63 s entre 15 capturas), es decir, cerca del 1 %. Este microbenchmark no tiene archivo de resultados en el repositorio: es una cifra de apoyo, no una medición versionada. En E2 el beneficio de T8 venía sobre todo de que Parquet y los 4 procesos aliviaban la escritura, la lectura y el análisis de una carga de 224 capturas.

## 6. Límites y defectos hallados
- **Mejora no demostrada** (§4). El cambio es seguro y barato, pero su efecto está por debajo de la resolución de esta medición.
- **Divergencia conocida de `orjson`**: un entero sin comillas de más de 64 bits se convierte en silencio a float (la biblioteca estándar lo conserva). Se detectó al escribir las pruebas. Una guarda con expresión regular la evitaba pero costaba 2.4 ms por captura, más que el ahorro, y empeoró la medición intermedia; se retiró. La API de DENUE entrega todo como texto y no se observó el caso en las capturas reales. Queda documentado y probado como límite.
- Dos pruebas de `tests/test_dos_factores_experimento.py` fallan en esta máquina por la decodificación de la salida de PowerShell en `confirmacion.condiciones_equipo` (`UnicodeDecodeError`/`NoneType`), ya en el código de E2 y sin relación con este cambio; no se modificó.
- Ruido de la máquina (equipo personal sin condiciones controladas) y solo dos escenarios; el p90 con 15 datos es poco estable.

## 7. Recomendaciones pendientes
- Optimizar donde sí está el tiempo: `reglas_denue.r_e05_privacidad` recorre ~46,000 claves repitiendo `_normalizar_clave`; normalizar solo las claves distintas de cada captura (o `functools.lru_cache`) evitaría la mayor parte de ese costo (~0.07 s de 0.63 s). No se aplicó para no tocar las reglas de privacidad en paralelo con otro trabajo; el hash de salida lo verificaría.
- Si el volumen de capturas alcanzara el orden de 140 por corrida, repetir el 3×2 con el nuevo analizador y paralelizar entonces.

## 8. Segunda optimización: `r_e05_privacidad` (clave normalizada una vez)
**Qué y por qué.** La recomendación de §7 se aplicó: `pipeline/calidad/reglas_denue.py::r_e05_privacidad` llamaba a `_normalizar_clave` por **cada aparición de cada clave** (unas 46,000 veces con las 15 capturas, aunque las claves distintas son unas decenas). Ahora reúne las claves distintas de la captura (`set().union`) y normaliza cada una una sola vez; la normalización es una función pura de la clave, así que el veredicto no cambia. No cambia ningún contrato ni dependencia.

**Otros puntos calientes.** Tras el cambio, el perfil de `procesar_capturas` queda dominado por `reglas_denue.aplicar` (~0.2 s de ~0.7 s) y por las operaciones de texto de pandas. No se tocaron: mejorarlos exige reescribir reglas de calidad por registro y el beneficio no es tan claro ni tan libre de riesgo como el de `r_e05`.

**Equivalencia comprobada.**
- Prueba contra la implementación anterior copiada literalmente, con 300 lotes aleatorios (claves con tildes, mayúsculas, espacios, vacías, valores que no son diccionarios), con y sin infractores: mismo veredicto y mismo mensaje (`tests/test_optimizacion_e3.py`).
- Sobre las 15 capturas reales (2,010 registros): sin infractores antes y después. Sobre 63 lotes sintéticos con claves raras: el SHA-256 de la lista de veredictos es el mismo antes y después (60 lotes con infractores).
- Pipeline completo y tramo de 16 copias: el SHA-256 de cada archivo de `data/plata`, `data/oro` y `data/cuarentena` es idéntico antes y después en las 15 repeticiones; mismas cifras de calidad.

**Medición** (mismo protocolo: `python -m laboratorio.optimizacion.medir --base 1b5ff13 --repeticiones 15 --salida laboratorio/optimizacion/resultados/segunda_optimizacion`; antes = `1b5ff13`, después = `7bfe837`; proceso nuevo por medición, orden alternado, 15 repeticiones, mismo equipo personal de §3 y sin controlar OneDrive; 0 errores en 90 mediciones). Cifras de [`resultados/segunda_optimizacion/resumen.json`](../../laboratorio/optimizacion/resultados/segunda_optimizacion/resumen.json).

| Escenario | Mediana antes → después (s) | p90 antes → después | Rango antes → después | Mejora de la mediana | dz | p (permutación) | Pares a favor |
|---|---|---|---|---|---|---|---|
| Regla aislada (20 rondas sobre 15 capturas) | 0.354 → 0.026 | 0.384 → 0.032 | 0.341–0.391 → 0.025–0.056 | 92.8 % | 22.1 | 0.0001 | 15 de 15 |
| Pipeline completo (15 capturas) | 1.270 → 1.243 | 1.426 → 1.306 | 1.248–1.555 → 1.220–1.531 | 2.2 % | 0.69 | 0.0037 | 12 de 15 |
| Tramo bronce a plata, 16 copias | 4.747 → 4.510 | 4.878 → 4.701 | 4.419–5.378 → 4.138–5.144 | 5.0 % | 0.65 | 0.0176 | 13 de 15 |

Lectura: la regla aislada mejora de forma enorme y clara (0.325 s menos en 20 rondas sobre 15 capturas, es decir, unos 16 ms menos por ronda de 15 capturas), pero en el pipeline completo el efecto es **pequeño en términos absolutos** (≈ 28 ms, 2.2 %) porque la regla pesaba una fracción pequeña del total. Es distinguible del ruido en esta tanda (p = 0.004; IC95 % de la diferencia de medianas 0.019 a 0.040 s) y en la carga de 16 copias es de 5.0 % (p = 0.018). Las medianas absolutas de esta tanda no son comparables con las de §4 (otra sesión, otra base de código, otra carga del equipo); solo se comparan antes y después dentro de la tanda.

**Defectos hallados.** Ninguno en el código. La medición se preparó primero sobre una base desactualizada (sin una de las mejoras de la rama de integración); se detectó antes de medir y se rehízo sobre `1b5ff13`.

## 9. Recomendaciones de la auditoría aplicadas, medidas antes y después (calidad y errores)
El PDF pide aplicar «la combinación ganadora de su experimento (o las recomendaciones de la auditoría)» y medir la mejora en tiempo, errores y calidad. Además de la medición de tiempo (§4 y §8), las recomendaciones de la auditoría cruzada recibida ([`cierre-auditoria.md`](cierre-auditoria.md)) se aplicaron y su efecto sobre la **calidad de los datos** se midió con el mismo medidor (`python -m pipeline.medicion_iso 25012`) en el corte de E2 y en el de E3. Fuentes: [`docs/E2/evidencia/iso25012.json`](../E2/evidencia/iso25012.json) (antes) y [`evidencia/iso25012.json`](evidencia/iso25012.json) (después).

| Medida de calidad (ISO/IEC 25012) | Antes (E2, 2026-11-22) | Después (E3, 2026-12-01) | Recomendación aplicada |
|---|---|---|---|
| Oferta municipal: celdas publicadas con 1 o 2 establecimientos y conteo exacto | **28 de 88** (31.8 %) | **0 de 330**; 105 celdas suprimidas se publican como rango | AC-E2-01: supresión con complementaria (commit `ca6f0c8`) |
| Columnas del agregado AGEB documentadas en el diccionario | **0 de 12** | **12 de 12** | AC-E2-03: diccionario ampliado (`ca6f0c8`) |
| AGEB con 1 o 2 establecimientos y conteo exacto | 0 | 0 (con supresión complementaria nueva en el agregado) | AC-E2-01 (`eef2be0`) |
| Antigüedad del mapa de oferta frente a la última captura | sin control | aviso automático si pasa de 7 días (`pipeline/frescura.py`) | AC-E2-04 (`eef2be0`) |

**Errores.** En las 150 mediciones de tiempo (60 de la primera tanda y 90 de la segunda) hubo **0 errores** antes y después, y las salidas (plata, oro, cuarentena) tienen SHA-256 idénticos: ninguna optimización cambió resultados. Los fallos de captura de noviembre (7 ejecuciones del 23 al 29-nov y las n.º 31 y 32) no se atribuyen a ninguna optimización; se tratan en [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md).

**Alcance de la afirmación.** Estas mejoras de calidad no son aceleraciones de la captura; son mejoras medidas de los productos que la captura alimenta, y se presentan como la aplicación de las recomendaciones de la auditoría que el PDF admite como alternativa. La magnitud de la mejora de tiempo (§4 y §8) se informa tal como se midió; el PDF no fija un porcentaje mínimo.
