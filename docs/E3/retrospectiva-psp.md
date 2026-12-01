# Retrospectiva PSP, E0 a E3

Corte: **2026-11-30** · Datos: los registros individuales de [`calidad/`](../../calidad/README.md) (`tiempo-integrante-{a,b}.csv`, `tiempo-mejoras-e1-integrante-a.csv`, `defectos-integrante-{a,b}.csv`), leídos sin modificarlos por [`calidad/retrospectiva_psp.py`](../../calidad/retrospectiva_psp.py). Resultado completo y determinista: [`calidad/retrospectiva_psp_e3.json`](../../calidad/retrospectiva_psp_e3.json) (regenerar con `python calidad/retrospectiva_psp.py --escribir`; pruebas en [`tests/test_retrospectiva_psp.py`](../../tests/test_retrospectiva_psp.py)).
Etapa de cada fila: por su etiqueta (`[PROTOTIPO]` y `[DEFINITIVO]` = E0; `[E1]`, `[MEJORA E1]`, `[E2]`, `[E3]`); sin etiqueta, por fecha (hasta 2026-11-11, E0; después, E1).

## 0. Lo que estos datos pueden y no pueden decir
- **El tiempo de A es 100 % estimado retrospectivo** (las 84 filas de A carecen de inicio y fin reales y dicen `[ESTIMADO RETROSPECTIVO POR LESLIE]`): **no son mediciones**. Los 300 min de E3 (2026-11-30) son una distribución retrospectiva propuesta y confirmada por A; **no incluyen el tiempo de ejecución autónoma de los agentes de Claude Code**.
- **El tiempo de B es medido** (inicio y fin) en E1 y E2, salvo E0 (633 min estimados), 45 min de revisión conjunta (aproximados) y 122 min de E3 estimados retrospectivamente por Eimy (además de 40 medidos). Casi todas sus filas son sesiones asistidas por Claude Code: no es esfuerzo humano exclusivo ni comparable con el de A.
- **Exactitud de estimaciones: no calculable.** Ninguna fila tiene a la vez una estimación hecha **antes** y un tiempo medido (el script busca esos pares y encuentra 0). Decir un «error de estimación» sería inventarlo.
- Muestras pequeñas: 43 defectos de A y 29 de B en todo el proyecto; las proporciones no son estadísticamente concluyentes.
- No hay fase de compilación ni líneas de código asociadas a cada defecto: **no se calcula el rendimiento (yield) PSP clásico ni la densidad por KLOC**. Se informa la proporción de defectos eliminados en revisión frente a pruebas, y la densidad por hora **solo como indicador** (tiempo estimado en A).
- A **no registró minutos de corrección en E2** (los defectos 29 a 36, de E2, siguen sin minutos; los 37 a 43, de E3, tienen 110 min de corrección **estimados retrospectivamente por A**, incluidos dentro de los 300 min de E3 y no sumados otra vez: 45, 15, 10, 10, 15, 5 y 10); los 440 min de los defectos 1 a 28 son estimaciones retrospectivas.

## 1. Tiempo por etapa
| Persona | Etapa | Filas | Fechas de las filas | Minutos | Tipo de tiempo |
|---|---|---|---|---|---|
| A | E0 | 12 | 2026-11-08 a 11-09 | 750 | estimado retrospectivo |
| A | E1 (con mejoras) | 45 | 11-12 a 11-15 | 960 | estimado retrospectivo |
| A | E2 | 20 | 11-22 a 11-23 | 533 | estimado retrospectivo |
| A | E3 | 7 | 11-30 | 300 | estimado retrospectivo (P0 75, P1 40, P2 35, P3 25, P4 45, P5 y P6 45, P7 35) |
| B | E0 | 9 | 11-09 | 633 | estimado retrospectivo |
| B | E1 | 23 | 11-12 a 11-13 | 118 | medido (asistido) |
| B | E2 | 32 | 11-21 a 11-23 | 73 + 45 | 73 medidos y 45 aproximados |
| B | E3 | 11 | 11-30 | 40 + 122 = 162 | 40 medidos (asistidos) y 122 estimados retrospectivamente por Eimy (150 min confirmados más 12 medidos de la verificación desde un clon limpio); por fase: revisión 107, código 22, pruebas 30, documentación 3 |

Las cifras de A coinciden con `calidad/README.md` (750, 960, 533). La fecha de cada fila de A en E1 es la del commit, no la de la sesión.

## 2. Exactitud de las estimaciones
**No calculable** (0 pares estimado-real; ver §0). Es el hallazgo principal de PSP: en cuatro etapas no se estimó antes de trabajar, así que no hay ciclo de mejora de estimaciones (planeación frente a registro, PSP1). Acción vigente desde el README de calidad: registrar estimación previa e `inicio`/`fin` reales; aún no hay una fila que lo cumpla.

## 3. Defectos inyectados y eliminados por fase
Totales de todo el proyecto (el desglose por etapa está en el JSON).

| Fase | A inyectados | A eliminados | B inyectados | B eliminados |
|---|---|---|---|---|
| diseño | 5 | 0 | 1 | 0 |
| código | 19 | 5 | 10 | 0 |
| revisión | 0 | **21** | 0 | **13** |
| pruebas | 6 | **17** | 11 | **15** |
| documentación | 13 | 0 | 7 | 1 |
| **Total** | **43** | **43** | **29** | **29** |

Por tipo PSP: en A dominan `documentacion` (en E1: 9 de 17) y `funcion` (5 de 11 en E0). En B, `verificacion` es el tipo más frecuente en E2 (5 de 12) y las 11 inyecciones en la fase pruebas son errores de las propias pruebas.

## 4. Rendimiento de las revisiones
Proporción de defectos eliminados en **revisión** frente a la suma de revisión y pruebas (aproximación al rendimiento de la revisión; sin compilación):

| Etapa | A: revisión / (revisión + pruebas) | B |
|---|---|---|
| E0 | 3 de 10 = 0.30 | sin defectos registrados |
| E1 | 12 de 17 = 0.71 | 7 de 14 = 0.50 |
| E2 | 4 de 7 = 0.57 | 3 de 11 = 0.27 |
| E3 | 2 de 4 = 0.50 (n pequeña) | 3 de 3 = 1.00 (n pequeña; los tres hallados en la revisión independiente del multivariado de A) |
| **Total** | **21 de 38 = 0.55** | **13 de 28 = 0.46** |

Lectura: en E1 A pasó de encontrar casi todo en pruebas (E0) a encontrar la mayoría en revisión, pero buena parte de esos defectos de revisión son de **documentación** (cifras desactualizadas) encontradas por las Auditorías 5 y 8 de B, es decir, **revisión independiente de la otra integrante**, no autorrevisión. La caída en E2 coincide con que B registra más errores que atrapan sus propias pruebas.
**Densidad por hora (solo indicativa):** A: 0.88 (E0), 1.06 (E1), 0.90 (E2), 1.40 (E3: 7 defectos en 300 min) defectos por hora **de tiempo estimado**. B: 7.1 (E1), 6.1 (E2) por hora de sesión asistida, y 1.1 en E3 (3 defectos en 162 min de tiempo mixto: 40 medidos y 122 estimados). **No son comparables entre personas** (tiempo estimado frente a minutos de sesión con la herramienta) y B no tiene registro de defectos en E0.

## 5. Tendencia E0 → E3
| Etapa | A: defectos | A: dónde se eliminaron | A: min de corrección | B: defectos | B: min de corrección |
|---|---|---|---|---|---|
| E0 | 11 (2026-11-08 a 11-09) | pruebas 7, revisión 3, código 1 | 235 (estimados) | 0 | — |
| E1 | 17 (11-12 a 11-13) | revisión 12, pruebas 5 | 205 (estimados) | 14 (11-12 a 11-13) | 24 |
| E2 | 8 (11-22 a 11-23) | revisión 4, pruebas 3, código 1 | sin minutos | 12 (11-21 a 11-22) | 12 (11 de 12 con minutos) |
| E3 | 7 (11-30; el 37 llegó a producción y 38 a 43 se hallaron durante el desarrollo) | revisión 2, código 3, pruebas 2 | 110 (estimados) | 3 (11-30; 27 a 29, hallados por B en su revisión del multivariado de A) | sin desglose (incluidos en los 5 min de la fila de corrección) |

**Qué cambió, con evidencia:**
- **E0 → E1:** los defectos de A pasan de errores de código/entorno hallados al ejecutar a **errores de documentación** (cifras y recuentos), y se mecaniza su detección: `tests/test_requerimientos.py` (defecto 18) y `tests/test_documentos_e1.py` (que detectó el enlace roto del defecto 25 de B). En E0, los defectos 5, 6 y 7 de A se eliminaron en revisión antes del primer push (el 5, según su descripción, en revisión independiente).
- **E1 → E2:** menos defectos (8) y de más peso (defectos 35 y 36: una evaluación de confidencialidad que omitió un archivo con 28 de 88 celdas de oferta con menos de 3 establecimientos, y una afirmación de ética de datos falsa porque el bronce se redistribuye). Los halló la auditoría interna final, **no el CI**: el proceso detecta bien errores de código y de cifras, peor errores de **criterio**.
- **E2 → E3:** el defecto 37 (abajo) no lo detectó ninguna prueba previa a la fusión ni el CI.
- **Sin cambio:** ninguna etapa tiene estimación previa; los minutos de corrección de A se dejaron de registrar.

### 5.1 Defecto 37 (incidente de captura de E3), tal como está en el registro de A
Fecha 2026-11-30, tipo `verificacion`, introducido en **pruebas**, eliminado en **revisión**, minutos de corrección **45** (estimación retrospectiva de A). Resumen: `tests/test_geoespacial.py` y `tests/test_medicion_iso.py` importaban `geopandas` (solo está en `requirements-lab.txt`) y la captura diaria solo instala `requirements.txt`; su paso obligatorio de pruebas fallaba en la colección y **7 capturas programadas (23 a 29-nov, hora local) fallaron sin dejar línea en la bitácora**. Lo introdujeron los PR de E2 de la etapa geoespacial; el CI no lo vio porque instala todos los requisitos. Detalle y causa raíz: [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md).
Dos notas para leerlo bien: (1) la fase «revisión» del registro significa que lo encontró una revisión humana de la lista de ejecuciones de Actions, **siete días después** de introducirse: es un defecto que **escapó** a todas las pruebas automatizadas; (2) su costo no está medido (sin minutos de corrección ni de tiempo, fila pendiente) y su impacto sí lo está: 7 capturas perdidas y disponibilidad conciliada de 65.22 % frente al 95 % del objetivo O1 (NO CUMPLE).

## 6. Qué haría distinto el equipo (acciones, no promesas)
1. Registrar la estimación **antes** de cada bloque y el inicio y fin reales; si no, la retrospectiva de E4 volverá a decir «no calculable».
2. Los minutos de los defectos 29 a 36 (E2) siguen sin registrarse; los de 37 a 43 (110 min) y el tiempo de las filas de E3 (300 min) ya están confirmados por A como estimaciones retrospectivas.
3. Agregar al CI una comprobación con solo `requirements.txt` (el defecto 37 es una clase de defecto, «entorno de ejecución distinto del de pruebas», que se repetirá).
4. Revisión por la otra integrante antes de fusionar, también para los cambios de A en E3; es la práctica que más defectos atrapó en E1.
