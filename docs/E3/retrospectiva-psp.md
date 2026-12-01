# Retrospectiva PSP, E0 a E3

Corte: **2026-11-30** · Datos: los registros individuales de [`calidad/`](../../calidad/README.md) (`tiempo-integrante-{a,b}.csv`, `tiempo-mejoras-e1-integrante-a.csv`, `defectos-integrante-{a,b}.csv`), leídos sin modificarlos por [`calidad/retrospectiva_psp.py`](../../calidad/retrospectiva_psp.py). Resultado completo y determinista: [`calidad/retrospectiva_psp_e3.json`](../../calidad/retrospectiva_psp_e3.json) (regenerar con `python calidad/retrospectiva_psp.py --escribir`; pruebas en [`tests/test_retrospectiva_psp.py`](../../tests/test_retrospectiva_psp.py)).
Etapa de cada fila: por su etiqueta (`[PROTOTIPO]` y `[DEFINITIVO]` = E0; `[E1]`, `[MEJORA E1]`, `[E2]`, `[E3]`); sin etiqueta, por fecha (hasta 2026-11-11, E0; después, E1).

## 0. Lo que estos datos pueden y no pueden decir
- **Tiempo medido frente a estimación retrospectiva.** El tiempo de **B** es en su mayor parte **medido** (inicio y fin; minutos = fin − inicio − interrupción): E1 y E2 más 40 min de E3, aunque casi todas sus filas son sesiones asistidas por Claude Code (minutos de sesión con la herramienta, no esfuerzo humano exclusivo). El resto de B es estimado: E0 (633 min), 45 min aproximados de la revisión conjunta de E2 y 122 min de E3 estimados retrospectivamente por Eimy. El tiempo de **A es 100 % estimado retrospectivo** (ninguna de sus filas tiene inicio y fin reales): **no son mediciones**, por mucho que A los haya confirmado. Los 300 min de E3 (2026-11-30) son una distribución retrospectiva propuesta y confirmada por A; **no incluyen el tiempo de ejecución autónoma de los agentes de Claude Code**. Por eso los tiempos de A y B **no son comparables**.
- **A confirmó 410 min de E3** (91 filas de tiempo, todas con marca de estimación retrospectiva): 300 min (P0 a P7, confirmados el 2026-11-30) más 110 min de siete actividades posteriores (diagnóstico de capturas fallidas 20, configuración de GitHub y permisos 10, revisión del PR #38 15, gestión del PR #39 y CI 20, validación de las ejecuciones 33 y 35 15, revisión y reinicio del tablero 10, auditoría final de documentación 20), confirmadas por A y registradas en [`psp-pendiente-confirmacion.md`](psp-pendiente-confirmacion.md). Los 110 min de corrección de los defectos 37 a 43 están **incluidos** en los 300 y no se suman.
- **Exactitud de estimaciones: no calculable (0 pares).** Ver §2: ninguna fila tiene a la vez una estimación hecha **antes** del trabajo y un tiempo medido. Decir un «error de estimación» sería inventarlo.
- Muestras pequeñas: 49 defectos de A y 29 de B en todo el proyecto; las proporciones no son estadísticamente concluyentes.
- No hay fase de compilación ni líneas de código asociadas a cada defecto: **no se calcula el rendimiento (yield) PSP clásico ni la densidad por KLOC**. Se informa la proporción de defectos eliminados en revisión frente a pruebas, y la densidad por hora **solo como indicador** (tiempo estimado en A).
- A **no registró minutos de corrección en E2** (los defectos 29 a 36 siguen sin minutos). De E3: los defectos 37 a 43 tienen 110 min de corrección **estimados retrospectivamente por A**, incluidos dentro de los 300 min de E3 y **no sumados otra vez** (45, 15, 10, 10, 15, 5 y 10), y los defectos 44 a 49 tienen 85 min (25, 15, 5, 15, 10 y 15), estimados retrospectivamente por A el 2026-12-01 e **incluidos en los 410 min de E3, no sumados**. Los 440 min de los defectos 1 a 28 son estimaciones retrospectivas. Total de minutos de corrección de A con dato: 635, todos estimados; los de E3 (37 a 49) son 195, dentro de los 410 de tiempo de E3.

## 1. Tiempo por etapa
| Persona | Etapa | Filas | Fechas de las filas | Minutos | Tipo de tiempo |
|---|---|---|---|---|---|
| A | E0 | 12 | 2026-11-08 a 11-09 | 750 | estimado retrospectivo |
| A | E1 (con mejoras) | 45 | 11-12 a 11-15 | 960 | estimado retrospectivo |
| A | E2 | 20 | 11-22 a 11-23 | 533 | estimado retrospectivo |
| A | E3 | 14 | 11-30 | 410 | estimado retrospectivo (P0 75, P1 40, P2 35, P3 25, P4 45, P5 y P6 45, P7 35 = 300; más 20, 10, 15, 20, 15, 10 y 20 = 110, ver [`psp-pendiente-confirmacion.md`](psp-pendiente-confirmacion.md)) |
| B | E0 | 9 | 11-09 | 633 | estimado retrospectivo |
| B | E1 | 23 | 11-12 a 11-13 | 118 | medido (asistido) |
| B | E2 | 32 | 11-21 a 11-23 | 73 + 45 | 73 medidos y 45 aproximados |
| B | E3 | 11 | 11-30 | 40 + 122 = 162 | 40 medidos (asistidos) y 122 estimados retrospectivamente por Eimy (150 min confirmados más 12 medidos de la verificación desde un clon limpio); por fase: revisión 107, código 22, pruebas 30, documentación 3 |

Las cifras de A coinciden con `calidad/README.md` (750, 960, 533). La fecha de cada fila de A en E1 es la del commit, no la de la sesión.

## 2. Exactitud de las estimaciones
**No calculable: 0 pares estimado-antes/real-medido.** Para medir la exactitud hacen falta filas con **ambos** datos, y la estimación debe ser **anterior** al trabajo. Los registros no los tienen, por dos razones verificables en los CSV:
- **A:** ninguna fila tiene `inicio` y `fin`; todas sus filas son estimaciones hechas **después** de trabajar (retrospectivas), así que no hay tiempo medido contra el cual comparar.
- **B:** las filas medidas (E1, E2 y 40 min de E3) no traen `minutos_estimados`. Las filas de E3 de B que dicen «30 min estimados menos 6 medidos» son estimaciones retrospectivas del resto de una actividad, hechas después de medir; no son una estimación previa y **no se emparejan** (hacerlo daría un «error» que no existe).

Es el hallazgo principal de PSP: en cuatro etapas no se estimó antes de trabajar, así que no hay ciclo de mejora de estimaciones (planeación frente a registro, PSP1). **Qué lo permitiría:** una fila de tiempo con `minutos_estimados` escrito **antes** de empezar (con fecha de la estimación en el commit del plan) y `inicio`/`fin` reales al terminar; la plantilla ya admite ambas columnas en la misma fila y `calidad/retrospectiva_psp.py` calcularía entonces el error relativo sin cambios. Aún no hay una fila que lo cumpla.

## 3. Defectos inyectados y eliminados por fase
Totales de todo el proyecto (el desglose por etapa está en el JSON).

| Fase | A inyectados | A eliminados | B inyectados | B eliminados |
|---|---|---|---|---|
| diseño | 6 | 0 | 1 | 0 |
| código | 22 | 5 | 10 | 0 |
| revisión | 0 | **21** | 0 | **13** |
| pruebas | 8 | **23** | 11 | **15** |
| documentación | 13 | 0 | 7 | 1 |
| **Total** | **49** | **49** | **29** | **29** |

Por tipo PSP: en A dominan `documentacion` (en E1: 9 de 17) y `funcion` (5 de 11 en E0); en E3 destaca `verificacion` (4 de 13: pruebas que fijaban cifras de archivos vivos) y `entorno` (3 de 13). En B, `verificacion` es el tipo más frecuente en E2 (5 de 12) y las 11 inyecciones en la fase pruebas son errores de las propias pruebas.

## 4. Rendimiento de las revisiones
Proporción de defectos eliminados en **revisión** frente a la suma de revisión y pruebas (aproximación al rendimiento de la revisión; sin compilación):

| Etapa | A: revisión / (revisión + pruebas) | B |
|---|---|---|
| E0 | 3 de 10 = 0.30 | sin defectos registrados |
| E1 | 12 de 17 = 0.71 | 7 de 14 = 0.50 |
| E2 | 4 de 7 = 0.57 | 3 de 11 = 0.27 |
| E3 | 2 de 10 = 0.20 (los defectos 44 a 49 los halló el CI o una ejecución real, no la revisión) | 3 de 3 = 1.00 (n pequeña; los tres hallados en la revisión independiente del multivariado de A) |
| **Total** | **21 de 44 = 0.48** | **13 de 28 = 0.46** |

Lectura: en E1 A pasó de encontrar casi todo en pruebas (E0) a encontrar la mayoría en revisión, pero buena parte de esos defectos de revisión son de **documentación** (cifras desactualizadas) encontradas por las Auditorías 5 y 8 de B, es decir, **revisión independiente de la otra integrante**, no autorrevisión. La caída en E2 coincide con que B registra más errores que atrapan sus propias pruebas.
**Densidad por hora (solo indicativa):** A: 0.88 (E0), 1.06 (E1), 0.90 (E2), 1.90 (E3: 13 defectos en 410 min) defectos por hora **de tiempo estimado**. B: 7.1 (E1), 6.1 (E2) por hora de sesión asistida, y 1.1 en E3 (3 defectos en 162 min de tiempo mixto: 40 medidos y 122 estimados). **No son comparables entre personas** (tiempo estimado frente a minutos de sesión con la herramienta) y B no tiene registro de defectos en E0.

## 5. Tendencia E0 → E3
| Etapa | A: defectos | A: dónde se eliminaron | A: min de corrección | B: defectos | B: min de corrección |
|---|---|---|---|---|---|
| E0 | 11 (2026-11-08 a 11-09) | pruebas 7, revisión 3, código 1 | 235 (estimados) | 0 | — |
| E1 | 17 (11-12 a 11-13) | revisión 12, pruebas 5 | 205 (estimados) | 14 (11-12 a 11-13) | 24 |
| E2 | 8 (11-22 a 11-23) | revisión 4, pruebas 3, código 1 | sin minutos | 12 (11-21 a 11-22) | 12 (11 de 12 con minutos) |
| E3 | 13 (11-30; el 37 y el 44 llegaron a ejecuciones reales de la captura, el 46 fue una validación manual fallida y el 45 un CI en rojo; el 38 a 43 y 47 a 49 se hallaron durante el desarrollo) | revisión 2, código 3, pruebas 8 | 110 (estimados; defectos 37 a 43, incluidos en los 300 min) y 6 defectos (44 a 49) sin minutos | 3 (11-30; 27 a 29, hallados por B en su revisión del multivariado de A) | sin desglose (incluidos en los 5 min de la fila de corrección) |

**Qué cambió, con evidencia:**
- **E0 → E1:** los defectos de A pasan de errores de código/entorno hallados al ejecutar a **errores de documentación** (cifras y recuentos), y se mecaniza su detección: `tests/test_requerimientos.py` (defecto 18) y `tests/test_documentos_e1.py` (que detectó el enlace roto del defecto 25 de B). En E0, los defectos 5, 6 y 7 de A se eliminaron en revisión antes del primer push (el 5, según su descripción, en revisión independiente).
- **E1 → E2:** menos defectos (8) y de más peso (defectos 35 y 36: una evaluación de confidencialidad que omitió un archivo con 28 de 88 celdas de oferta con menos de 3 establecimientos, y una afirmación de ética de datos falsa porque el bronce se redistribuye). Los halló la auditoría interna final, **no el CI**: el proceso detecta bien errores de código y de cifras, peor errores de **criterio**.
- **E2 → E3:** el defecto 37 (abajo) no lo detectó ninguna prueba previa a la fusión ni el CI. **El mismo patrón se repitió**: pruebas que fijan cifras de archivos vivos (defectos 41, 44 y 45) rompieron el CI o la captura cada vez que la captura diaria cambió un archivo; los defectos 44 a 49 se registraron después del corte de los 110 min, a partir de commits y de las ejecuciones de Actions, y por eso no tienen minutos. La causa común es de **diseño de pruebas** (depender de estado vivo), no de falta de pruebas.
- **Sin cambio:** ninguna etapa tiene estimación previa; los minutos de corrección de A se dejaron de registrar.

### 5.1 Defecto 37 (incidente de captura de E3), tal como está en el registro de A
Fecha 2026-11-30, tipo `verificacion`, introducido en **pruebas**, eliminado en **revisión**, minutos de corrección **45** (estimación retrospectiva de A). Resumen: `tests/test_geoespacial.py` y `tests/test_medicion_iso.py` importaban `geopandas` (solo está en `requirements-lab.txt`) y la captura diaria solo instala `requirements.txt`; su paso obligatorio de pruebas fallaba en la colección y **7 capturas programadas (23 a 29-nov, hora local) fallaron sin dejar línea en la bitácora**. Lo introdujeron los PR de E2 de la etapa geoespacial; el CI no lo vio porque instala todos los requisitos. Detalle y causa raíz: [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md).
Dos notas para leerlo bien: (1) la fase «revisión» del registro significa que lo encontró una revisión humana de la lista de ejecuciones de Actions, **siete días después** de introducirse: es un defecto que **escapó** a todas las pruebas automatizadas; (2) su costo de corrección es solo una estimación retrospectiva (45 min), no una medición, y su impacto sí está medido: 7 capturas perdidas y una disponibilidad conciliada que hoy es de 61.54 % (16 de 26, tras las ejecuciones n.º 31 y 32) frente al 95 % del objetivo O1 (NO CUMPLE).

## 6. Qué haría distinto el equipo (acciones, no promesas)
1. Registrar la estimación **antes** de cada bloque y el inicio y fin reales; si no, la retrospectiva de E4 volverá a decir «no calculable».
2. Los minutos de los defectos 29 a 36 (E2) siguen sin registrarse; los de 37 a 43 (110 min), los de 44 a 49 (85 min) y el tiempo de las filas de E3 (410 min, de los que 300 y 110 se confirmaron en dos momentos) están confirmados por A como estimaciones retrospectivas ([`psp-pendiente-confirmacion.md`](psp-pendiente-confirmacion.md)).
3. Agregar al CI una comprobación con solo `requirements.txt` (el defecto 37 es una clase de defecto, «entorno de ejecución distinto del de pruebas», que se repetirá) y una regla de revisión: ninguna prueba fija cifras de archivos que la captura diaria modifica (defectos 41, 44 y 45).
4. Revisión por la otra integrante antes de fusionar, también para los cambios de A en E3; es la práctica que más defectos atrapó en E1.
