# Disponibilidad de la captura y criterio del Sello TDL: justificación técnica

Corte de los datos reales: **2026-11-30, hora local de Colima (UTC−6)**. Este documento está escrito para leerse completo sin contexto previo. Conclusión en una línea: **el criterio «Disponibilidad medida de la captura, 95 % en los últimos 14 días» NO CUMPLE hoy** (43.75 % en esos 14 días). Las causas están identificadas y corregidas, pero **la corrección todavía no está confirmada por una ejecución programada real**, y la fecha en que el criterio podría cumplirse (2026-12-14) es una **proyección condicionada, no un resultado**.

Documentos y datos relacionados: [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) (cronología del incidente), [`calidad/bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) (sin modificar), [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json) (instantánea de las ejecuciones reales de GitHub Actions), [`calidad/proyeccion_recuperacion.json`](../../calidad/proyeccion_recuperacion.json) (tabla de la sección 9), [`pipeline/proyeccion_recuperacion.py`](../../pipeline/proyeccion_recuperacion.py) y [`pipeline/conciliacion_actions.py`](../../pipeline/conciliacion_actions.py).

## 1. Objetivo original

| Fuente | Texto | Alcance |
|---|---|---|
| PDF del profesor, tabla del Sello TDL (E3) | «Disponibilidad medida de la captura: 95 % en los últimos 14 días» | Una sola cifra sobre una ventana de 14 días. El PDF no define la fórmula, la unidad ni qué cuenta como ejecución |
| PDF, entrega E0 | «tres objetivos de calidad medibles (ejemplo: disponibilidad de la captura de al menos 95 %)» | El 95 % es un **ejemplo**; el objetivo lo fija el equipo |
| PDF, entrega E1 | «tasa de éxito por ejecución, MTBF, MTTR y disponibilidad», con `A = MTBF / (MTBF + MTTR)` | Disponibilidad por tiempo |
| **O1** del equipo ([`calidad/objetivos.md`](../../calidad/objetivos.md), fijado en E0) | Éxitos / (éxitos + fallos) ≥ 95 % en cualquier ventana de 7 días; se excluyen las omitidas por duplicado | Tasa de éxito por ejecución, por ventanas de 7 días |

O1 es el objetivo propio del equipo; el criterio del Sello pide 95 % en 14 días. Este documento aplica **la misma definición histórica de O1** (por ejecución, sin omitidas ni validaciones) a una ventana de 14 días, sin cambiar fórmulas ni umbrales después de ver los resultados (regla 6 de [`docs/E1/fiabilidad.md`](../E1/fiabilidad.md)).

## 2. Fórmula y metodología de medición

**Ejecución válida.** Una ejecución de captura (programada `schedule` o manual `workflow_dispatch`) cuyo resultado es `exito` o `fallo`. **No cuentan:** las `omitida_duplicada` (ya existía la captura de la fecha y no se consultó la API), las validaciones previas `solo_validar` (no intentan capturar), las canceladas, saltadas o en curso, y las ejecuciones que no aparecen en Actions (n.º 28 y 34, ver sección 4).

**Conciliación con Actions.** La bitácora la escribe solo el extractor; un fallo anterior a él (por ejemplo en «Pruebas sin red») no deja línea. Por eso se cruzan los `github_run_id` de la bitácora con la lista real de ejecuciones del flujo: cada ejecución terminada en `failure` sin línea se cuenta como `fallo` (`origen = "actions_sin_bitacora"`). Una ejecución `success` sin línea **no** se cuenta como éxito (no hay evidencia de captura). La bitácora nunca se modifica.

**Tres lecturas** (el texto del PDF permite las tres; se calcularon todas):

| Lectura | Definición | Resultado al 30-nov (14 días locales, 17 al 30-nov) |
|---|---|---|
| Por ejecución (la de O1 y la oficial de este documento) | éxitos / (éxitos + fallos) | **7 de 16 = 43.75 %** |
| Por días | días locales con al menos una captura exitosa / 14 | 7 de 14 = 50 % (éxitos los días 17 a 22 y 30; ninguno del 23 al 29) |
| Por tiempo (`A = MTBF/(MTBF+MTTR)`) | Requiere MTBF (≥ 2 incidentes) y MTTR (incidentes cerrados) | **No estimable**: el incidente actual sigue sin cierre estable. Como cota, el servicio estuvo caído al menos 5.97 días de los 14 (desde el 24-nov 00:48 UTC), así que `A` por tiempo ≤ 57 % |

Ninguna lectura alcanza 95 %: el resultado no depende de la elección, porque el incidente ocupa por sí solo la mitad de la ventana.

**Regla de la ventana móvil de 14 días (la que usa la proyección de la sección 9).** Día local = fecha en UTC−6 del inicio de la ejecución. La ventana del día D abarca los **14 días locales completos D−13 a D** y se evalúa al terminar el día D, con la captura de ese día ya registrada. La tasa es éxitos / (éxitos + fallos) de las ejecuciones válidas de esos 14 días; cumple si es ≥ 95 %. Aritmética a mano: con una ejecución válida por día hay 14 en la ventana, y 13/14 = 92.86 % < 95 %, así que **un solo fallo en la ventana la incumple**; un fallo ocurrido el día F impide el cumplimiento hasta el día F + 14.

## 3. Resultado real y periodo evaluado

Cifras vigentes (instantánea de Actions consultada el 2026-12-01 UTC; 26 ejecuciones válidas):

| Medida | Resultado | Cumple |
|---|---|---|
| Disponibilidad **histórica**, conciliada, acumulada | **61.54 %** (16 de 26) | No |
| Ventana de **14 días** locales (17 al 30-nov) | **43.75 %** (7 de 16) | No |
| **Posterior a la reparación** (desde la integración de la corrección, 2026-11-30 22:00 UTC; medida aparte) | **1 de 3** (n.º 30 éxito; n.º 31 y 32 fallos) | Muestra insuficiente |

La disponibilidad posterior a la reparación **se informa aparte y no sustituye ni modifica a la histórica**. Los cortes anteriores se conservan como evidencia de cómo cambió la medición, no se reescriben:

| Corte | Medición | Resultado |
|---|---|---|
| E2, 22-nov | Bitácora sola | 93.75 % (15 de 16) |
| 30-nov, bitácora sola | Bitácora sola (omite siete fallos sin línea) | 94.12 % (16 de 17): **ya no es válida** como medida de disponibilidad |
| 30-nov, primera conciliación | Con Actions, ejecuciones n.º 4 a 27 | 66.67 % (16 de 24); últimos 14 días 50 % (7 de 14) |
| 30-nov noche, **vigente** | Con Actions, incluye n.º 31 y 32 | **61.54 %** (16 de 26); últimos 14 días **43.75 %** |

**Cota optimista.** La n.º 28 (ejecución manual fallida eliminada de Actions) y la n.º 34 (ausente de la API) no están en las cifras. Si alguna fue un fallo de captura, las cifras reales serían peores; su ausencia no es evidencia de éxito.

## 4. Evidencia de las fallas

Historial íntegro de las ejecuciones n.º 21 a 35 del flujo `captura-diaria-denue` (día local = UTC−6):

| N.º | ID | Inicio UTC | Día local | Evento | Resultado en Actions | Clasificación | Motivo |
|---|---|---|---|---|---|---|---|
| 21 | 45300204521 | 2026-11-24 00:48 | 23-nov | schedule | failure | **Fallo** (sin línea de bitácora) | Pruebas sin red: import de `geopandas` |
| 22 | 45506040960 | 2026-11-24 22:59 | 24-nov | schedule | failure | **Fallo** (sin línea) | Ídem (comparte commit `49da2f5`) |
| 23 | 45713566374 | 2026-11-25 22:28 | 25-nov | schedule | failure | **Fallo** (sin línea) | Ídem |
| 24 | 45904030790 | 2026-11-26 22:19 | 26-nov | schedule | failure | **Fallo** (sin línea) | Ídem |
| 25 | 46073535171 | 2026-11-27 21:56 | 27-nov | schedule | failure | **Fallo** (sin línea) | Ídem |
| 26 | 46188800115 | 2026-11-28 20:54 | 28-nov | schedule | failure | **Fallo** (sin línea) | Ídem |
| 27 | 46311235873 | 2026-11-29 21:16 | 29-nov | schedule | failure | **Fallo** (sin línea) | Ídem |
| 28 | desconocido | desconocido | desconocido | manual | **eliminada de Actions por A** | **Desconocida, no cuenta** | Una ejecución manual fallida; no se conocen su fecha ni su causa |
| 29 | 46564378583 | 2026-12-01 02:52 | 30-nov | workflow_dispatch | failure | **Validación `solo_validar`, no cuenta** | `TDL_CONTACTO` vacío; no intentó capturar |
| 30 | 46565586546 | 2026-12-01 03:02 | 30-nov | workflow_dispatch | success | **Éxito** (con línea: 134 de 134) | Captura manual efectiva del 30-nov |
| 31 | 46571314239 | 2026-12-01 03:49 | 30-nov | schedule | failure | **Fallo** (sin línea) | Pruebas fijadas a la bitácora viva |
| 32 | 46571852926 | 2026-12-01 03:54 | 30-nov | workflow_dispatch | failure | **Fallo** (sin línea) | Ídem (no hay evidencia de que fuera `solo_validar`) |
| 33 | 46579222395 | 2026-12-01 04:55 | 30-nov | workflow_dispatch | success | **Validación `solo_validar`, no cuenta** | Según A; no dejó línea |
| 34 | no aparece en la API | desconocido | desconocido | desconocido | desconocido | **Desconocida, no cuenta** | Causa desconocida |
| 35 | 46579417733 | 2026-12-01 04:57 | 30-nov | workflow_dispatch | success | **Omitida por duplicado, no cuenta** | Ejecución normal sobre `main` corregido; línea `omitida_duplicada` (ya existía la captura del 30-nov) |

Las ejecuciones n.º 1 a 3 (10-nov, con línea en la bitácora) tampoco aparecen en la API y se conservan tal como están. Las n.º 4 a 20 fueron exitosas (con línea). Detalle de cada una en [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json) y cronología en [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md). Solo se consultó el detalle de pasos de las n.º 21, 27, 31 y 32; las demás se infieren por compartir commit y flujo.

## 5. Causas raíz

1. **Import de `geopandas` en las pruebas del flujo (n.º 21 a 27).** El flujo solo instala `requirements.txt`; `tests/test_geoespacial.py` y `tests/test_medicion_iso.py` (esta última por `pipeline.medicion_iso` → `pipeline.linaje` → `pipeline.geoespacial`) importaban `geopandas`, que vive en `requirements-lab.txt`. «Pruebas sin red» fallaba en la colección y la captura nunca corría. El CI no lo vio porque instala todos los requisitos. Reproducido en un entorno limpio, no leído de los registros de Actions.
2. **`TDL_CONTACTO` vacío en la validación n.º 29.** La variable de repositorio no estaba definida y la validación ética del extractor (falta de User-Agent identificable) hizo lo que debía. Causa de configuración, no de código. Fuente: registros descargados por A, no versionados.
3. **Pruebas fijadas a la bitácora viva (n.º 31 y 32).** Tres pruebas comparaban cifras fijas de `calidad/bitacora_capturas.jsonl`; la captura n.º 30 añadió su línea y las pruebas de las ejecuciones siguientes fallaron: **una captura exitosa rompía la siguiente**. Reproducido; la n.º 30 pasó porque sus pruebas corrieron antes de añadir la línea.
4. **Limitación de la medición: los fallos sin línea de bitácora.** La bitácora la escribe solo el extractor, así que cualquier fallo previo a él era invisible: la tasa de la bitácora sola siguió en 93.75 % mientras había siete días sin captura. No es una causa del fallo, sino la causa de que no se viera; se corrigió con la conciliación.

Además, una **causa no determinada**: el programador de GitHub retrasó la ejecución programada n.º 31 respecto de sus horarios, sin causa verificada.

## 6. Acciones correctivas implementadas

| Acción | Dónde | Estado |
|---|---|---|
| Pruebas geoespaciales y de medición ISO omiten si faltan las bibliotecas del laboratorio (error si `TDL_EXIGIR_PRONOSTICOS=1`, como en el CI) | PR #35 (`feature/e3-captura-fiabilidad`), integrado en `main` | Hecho |
| Conciliación de la disponibilidad con la lista de ejecuciones de Actions (`pipeline/conciliacion_actions.py`, permiso `actions: read`, instantánea versionada de respaldo) | PR #35 | Hecho |
| Trabajo `alerta` del flujo: abre o actualiza la incidencia `captura-fallida` cuando la captura falla, con permiso mínimo `issues: write` separado | PR #35 | Hecho; operó en n.º 31 y 32 |
| Segunda captura diaria de respaldo (13:17 local; se omite si ya hay captura) | `captura-diaria.yml` (PR #35) | Hecho; ver nota en la sección 8 |
| Puntualidad con los dos horarios programados (la tarde no cuenta como retraso de la mañana), commit `c518823` | `pipeline/fiabilidad.py` | Hecho |
| Validación previa `solo_validar`, marcada en la conciliación; métrica posterior a la reparación aparte (commit `51eae2e`) | `pipeline/conciliacion_actions.py`, `medicion_iso.py` | Hecho |
| Variable de repositorio `TDL_CONTACTO` definida por A | Configuración de GitHub | Hecho (n.º 30 en verde) |
| Pruebas independientes de la bitácora viva: leen una copia congelada en `tests/fixtures/captura_corte_2026-11-30/` (commits `9b5e49a`, `2e82d91`), **PR #39** integrado en `main` (`05ce697`) | `tests/` | Hecho |
| Proyección de recuperación determinista y su tabla en el tablero | `pipeline/proyeccion_recuperacion.py`, tablero | Hecho (esta entrega) |

No se tomó ninguna acción que altere la métrica: no se eliminó ni reclasificó ningún fallo, no se cambió la ventana ni la fórmula, no se inventaron capturas ni se contaron ejecuciones manuales redundantes (la captura se omite si ya existe; una ejecución así no es válida). Inflar con manuales exigiría unas 126 ejecuciones exitosas adicionales y no produciría ejecuciones válidas: sería manipular el indicador.

## 7. Pruebas que lo demuestran y cómo se verificó

| Prueba | Qué demuestra |
|---|---|
| `test_conciliacion_actions.py::test_la_captura_diaria_no_se_bloquea_sin_las_librerias_geoespaciales` | La colección de pruebas del flujo omite, no falla, sin `geopandas` (falla sin la corrección; comprobado) |
| `test_un_fallo_sin_linea_en_la_bitacora_cuenta_como_fallo_y_no_se_modifica_la_entrada`, `test_exito_sin_linea_no_se_cuenta_como_exito_y_cancelada_o_en_curso_no_cuentan`, `test_solo_cuentan_schedule_y_workflow_dispatch`, `test_una_ejecucion_registrada_no_se_duplica`, `test_una_validacion_previa_fallida_no_cuenta_como_intento_de_captura` | Las reglas de la conciliación (sección 2) |
| `test_instantanea_real_siete_fallos_del_23_al_29_de_noviembre`, `test_verificador_con_actions_distingue_la_tasa_de_la_bitacora_sola` | Los siete fallos reales y la diferencia con la bitácora sola, sobre la copia congelada |
| `test_el_flujo_tiene_alerta_automatica_con_permiso_minimo` | El trabajo `alerta` existe con solo `issues: write` |
| `test_workflow.py::test_hay_captura_de_respaldo_el_mismo_dia` | El flujo tiene el segundo horario |
| `test_fiabilidad.py::test_puntualidad_con_dos_horarios_no_cuenta_la_tarde_como_retraso_de_la_manana` | La corrección de la puntualidad |
| `test_medicion_iso.py::test_indicador_posterior_a_la_correccion_es_complementario_y_no_cambia_el_historico` | La medida posterior a la reparación no toca la histórica |
| `test_tablero_cargador.py::test_la_calidad_de_la_captura_concilia_con_actions_y_no_usa_la_hora_actual`; `test_tablero_app.py::test_el_bloque_de_calidad_de_la_captura_...` | El tablero muestra lo que dicen las fuentes, recalculado de forma independiente, sin cifras fijas |
| `test_proyeccion_recuperacion.py` (12 pruebas) | Aritmética de la ventana (13/14 = 92.86 %, 14/14 cumple), regla F + 14, marcado REAL/ESCENARIO, tabla real congelada, variantes, CLI determinista y coincidencia del JSON versionado con su regeneración |
| `test_tablero_app.py::test_el_bloque_de_proyeccion_...` y `test_tablero_cargador.py::test_la_proyeccion_de_recuperacion_...` | El tablero rotula REAL vs ESCENARIO y «no es un resultado»; el cargador tolera el archivo ausente o inválido |

**Cómo se verificó.** Las causas 1 y 3 se reprodujeron en un entorno virtual limpio con solo `requirements.txt` (la causa 1: 2 errores de colección; la 3: 3 pruebas fallando) y la suite completa pasó después de la corrección, también con una línea más en la bitácora. Se repitieron 15 veces seguidas las pruebas del flujo, la conciliación y la fiabilidad: 0 fallos. En GitHub, la n.º 35 pasó «Pruebas sin red» sobre `main` corregido. Estas pruebas locales **no sustituyen** la medición, que ocurre sobre ejecuciones reales de GitHub. Las pruebas que usan datos reales los leen de copias congeladas, así que una captura nueva no las rompe.

## 8. Mecanismos preventivos y alertas

- **Alerta por incidencia (funcionó).** El trabajo `alerta` se ejecutó con éxito en las n.º 31 y 32 y abrió o comentó la incidencia `captura-fallida`: primera evidencia real de que opera. No se verificó el contenido de la incidencia.
- **Conciliación en la verificación diaria.** `verificar_e0 --solo disponibilidad` concilia con Actions; un fallo previo a la captura ya no desaparece del cálculo.
- **Pruebas independientes de la bitácora viva y entorno mínimo.** Una captura exitosa ya no puede romper la siguiente.
- **Captura de respaldo.** Recupera el día si la de la mañana falló; si ya hay captura, se omite sin consultar la API (`omitida_duplicada`). No eleva la tasa histórica ni sirve para inflarla; sube la cobertura de días.
- **Lo que falta:** (a) una ejecución **programada** real posterior a la corrección que confirme que el flujo completo corre sin intervención; (b) verificar el contenido de la incidencia; (c) una alerta para el caso en que la ejecución programada **no se lance** (el programador de GitHub retrasa u omite ejecuciones, y `alerta` solo reacciona a un fallo); (d) la API lista hasta 100 ejecuciones, suficiente para unos tres meses; (e) la efectividad del respaldo no está probada en operación.

## 9. Proyección diaria de recuperación

**ESCENARIO (explícito):** una captura programada exitosa por día, sin fallos, desde el 2026-12-01 (una ejecución válida por día). Regla de la ventana en la sección 2. Datos y regeneración: [`calidad/proyeccion_recuperacion.json`](../../calidad/proyeccion_recuperacion.json) con `python -m pipeline.proyeccion_recuperacion`. **Las filas ESCENARIO no son mediciones; son aritmética sobre capturas que aún no han ocurrido.**

| Fecha | Tipo | Ejecuciones válidas en la ventana | Éxitos | Fallos | Tasa | ¿≥ 95 %? |
|---|---|---|---|---|---|---|
| 2026-11-30 | **REAL** | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-01 | ESCENARIO | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-02 | ESCENARIO | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-03 | ESCENARIO | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-04 | ESCENARIO | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-05 | ESCENARIO | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-06 | ESCENARIO | 16 | 7 | 9 | 43.75 % | No |
| 2026-12-07 | ESCENARIO | 16 | 8 | 8 | 50.00 % | No |
| 2026-12-08 | ESCENARIO | 16 | 9 | 7 | 56.25 % | No |
| 2026-12-09 | ESCENARIO | 16 | 10 | 6 | 62.50 % | No |
| 2026-12-10 | ESCENARIO | 16 | 11 | 5 | 68.75 % | No |
| 2026-12-11 | ESCENARIO | 16 | 12 | 4 | 75.00 % | No |
| 2026-12-12 | ESCENARIO | 16 | 13 | 3 | 81.25 % | No |
| 2026-12-13 | ESCENARIO | 16 | 14 | 2 | 87.50 % | No |
| 2026-12-14 | ESCENARIO | 14 | 14 | 0 | 100.00 % | **Sí** |

Lectura: del 1 al 6-dic la ventana todavía contiene los nueve fallos reales (siete del 23 al 29-nov y los dos del 30-nov), así que cada éxito nuevo solo reemplaza a un éxito viejo que sale de la ventana (la tasa no cambia); desde el 7-dic van saliendo los fallos. El 13-dic quedan en la ventana (30-nov a 13-dic) dos fallos, los de las ejecuciones n.º 31 y 32: 14 de 16 = 87.5 %. El 14-dic la ventana (1 al 14-dic) ya no contiene ningún fallo: 14 de 14.

## 10. Fecha estimada de cumplimiento, con condiciones explícitas

**Fecha más temprana: 2026-12-14**, evaluada al terminar el día local con su captura ya registrada, bajo **todas** estas condiciones:

1. Hay una ejecución válida exitosa por día local del 1 al 14-dic (la programada de la mañana; la de respaldo se omite si esa ya capturó y no suma).
2. Ninguna ejecución válida falla del 1 al 14-dic.
3. La ventana se evalúa con 14 días locales completos (1 al 14-dic), porque el último fallo real es el del **30-nov (hora local)**, las ejecuciones n.º 31 y 32 (03:49 y 03:54 UTC del 1-dic). Un fallo el día F impide el cumplimiento hasta F + 14; 30-nov + 14 = 14-dic.
4. Se mantienen las reglas de ejecución válida de la sección 2.

**Qué la retrasaría** (cada fallo reinicia la cuenta de 14 días):

| Variante | Fecha |
|---|---|
| Escenario base | 2026-12-14 |
| Con la captura de respaldo (se omite si la de la mañana capturó: no suma ejecuciones válidas) | 2026-12-14 |
| Un fallo el 1-dic (única ejecución del día) | **2026-12-15** (cada día de retraso del primer fallo mueve la fecha un día; un fallo el día F → F + 14) |
| Un fallo el 1-dic de la captura de la mañana, recuperado por el respaldo (el fallo sigue contando) | 2026-12-15 |
| Sin contar las ejecuciones manuales (sensibilidad: n.º 30 y 32; la ventana real al corte pasa a 6 de 14 = 42.86 %) | 2026-12-14 (el último fallo, la n.º 31, es programado) |
| Cualquier día sin ejecución válida (por ejemplo, si el programador no lanza la ejecución) | No retrasa por sí mismo (la tasa es por ejecución), pero reduce las ejecuciones en la ventana; un solo fallo con menos de 20 ejecuciones válidas en la ventana siempre incumple |

Con una ejecución diaria, 95 % no admite ningún fallo en la ventana. Contar ejecuciones manuales adicionales no la adelanta: DENUE se omite si ya hay captura de la fecha, así que no producen ejecuciones válidas. La fecha cae después de la entrega de E3 y del Demo Day.

## 11. Riesgos residuales y seguimiento

- **La proyección NO es un resultado.** El criterio está **NO CUMPLE** en la solicitud del Sello (43.75 % en los últimos 14 días) y no se solicita aprobación del Sello sobre él. La fecha del 14-dic solo describe qué ocurriría si se cumplen las condiciones de la sección 10.
- **La corrección aún necesita una ejecución programada real.** Hay capturas manuales exitosas (n.º 30) y una ejecución manual en verde sobre `main` corregido (n.º 35, omitida por duplicado), pero **ninguna ejecución programada posterior a la corrección** ha capturado. Es el seguimiento más importante: la n.º 31 programada falló justo por el defecto del punto 3.
- **Cota optimista.** Las ejecuciones n.º 28 (eliminada) y 34 (ausente) no están en las cifras; si fueron fallos de captura, la disponibilidad real es menor y el último fallo podría ser posterior.
- **Dependencia del programador de GitHub**, que retrasa u omite ejecuciones; `alerta` solo reacciona a un fallo, no a una ejecución que no ocurre. No hay alerta de ausencia.
- **Causas no verificadas con los registros de Actions** (esta sesión no los tiene): las causas 1 y 3 se reprodujeron, no se leyeron de los registros; la causa 2 viene de los registros descargados por A.
- **Las capturas perdidas del 23 al 29-nov no se recuperan:** la API de DENUE devuelve el estado actual; los cortes oficiales de INEGI no son capturas diarias. Contarlos sería inventar capturas.
- **Seguimiento:** regenerar la proyección con `python -m pipeline.proyeccion_recuperacion --corte AAAA-MM-DD` conforme haya capturas reales (la tabla se congela en el corte; las ejecuciones posteriores se ignoran), comparar la fila REAL con la observada, y actualizar este documento si un fallo desplaza la fecha. Nada de esto se declara cumplido hasta que la ventana de 14 días real llegue a 95 % con ejecuciones programadas.
