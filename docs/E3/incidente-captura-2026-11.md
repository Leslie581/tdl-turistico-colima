# Incidente de la captura diaria, 23 al 29 de noviembre de 2026

| | |
|---|---|
| **Estado** | Corregido e integrado en `main` (PR #35 y, tras el segundo incidente del §6.3, PR #39). El flujo corre de punta a punta con ejecuciones manuales (n.º 30 y 35); **falta una ejecución programada real posterior a la corrección** que lo confirme (§6.4). Justificación técnica completa, causas raíz y proyección de recuperación: [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) |
| **Detección** | Revisión de la lista de ejecuciones de Actions durante el diagnóstico de E3 (2026-11-30). La bitácora no mostraba el problema: su última línea es del 22-nov |
| **Elaboración** | A, con asistencia de Claude Code. Sin revisión independiente |

## 1. Qué pasó
Las **siete** ejecuciones programadas del flujo `captura-diaria-denue` del 23 al 29 de noviembre (hora local) terminaron en `failure`. No se capturó DENUE en esos días y la bitácora no registró nada.

| N.º | ID de ejecución | Inicio (UTC) | Día local (UTC−6) | Resultado | Commit |
|---|---|---|---|---|---|
| 21 | 45300204521 | 2026-11-24 00:48 | 23-nov | failure | `49da2f5` |
| 22 | 45506040960 | 2026-11-24 22:59 | 24-nov | failure | `49da2f5` |
| 23 | 45713566374 | 2026-11-25 22:28 | 25-nov | failure | `49da2f5` |
| 24 | 45904030790 | 2026-11-26 22:19 | 26-nov | failure | `49da2f5` |
| 25 | 46073535171 | 2026-11-27 21:56 | 27-nov | failure | `49da2f5` |
| 26 | 46188800115 | 2026-11-28 20:54 | 28-nov | failure | `49da2f5` |
| 27 | 46311235873 | 2026-11-29 21:16 | 29-nov | failure | `49da2f5` |

Fuente: [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json), instantánea de metadatos de la API pública de Actions (consultada el 2026-11-30). La ejecución n.º 20 (22-nov, `8265e35`) fue la última exitosa. La n.º 21 figura el 24-nov en UTC porque empezó a las 00:48, pero en hora local (UTC−6) es el 23-nov: son **siete días locales consecutivos, del 23 al 29**, uno por ejecución, como muestra la vista de Actions. De las siete, se consultó el detalle de los pasos de la n.º 21 y de la n.º 27 en la API de trabajos: en ambas falló el paso 5 «Pruebas sin red» y, como consecuencia, el paso final «Fallar si la captura…». Las otras cinco comparten commit y flujo, pero **no se consultó su detalle paso a paso**.

## 2. Causa raíz
**Confirmada por reproducción, no por los registros de Actions** (la API de registros exige autenticación y no se consultó). Se reprodujo el entorno del flujo: copia limpia de `main` (`49da2f5`), entorno virtual nuevo con **solo `requirements.txt`** (lo único que instala `captura-diaria.yml`) y `python -m pytest -q -rs`:

```
ModuleNotFoundError: No module named 'geopandas'
Interrupted: 2 errors during collection
```

- `tests/test_geoespacial.py` importaba `geopandas` en el nivel superior.
- `tests/test_medicion_iso.py` importa `pipeline.medicion_iso`, que importa `pipeline.linaje` y este `pipeline.geoespacial`, que importa `geopandas`. Es la segunda falla de colección: no es evidente a primera vista y se encontró solo al ejecutar.
- `geopandas`, `shapely`, `pyproj` y `pyshp` están en `requirements-lab.txt`, no en `requirements.txt`. El CI (`ci.yml`) instala todos los archivos de requisitos, por eso **no vio el problema**. El paso «Pruebas sin red» es obligatorio y, si falla, la captura no llega a ejecutarse.
- La captura en sí no depende de `geopandas`: ni `extractores.captura_denue` ni `pipeline.verificar_e0` importan esos módulos (comprobado por búsqueda de importaciones; `verificar_e0` además corre en el entorno limpio).
- **Origen:** la etapa geoespacial y la medición ISO de E2. El propio `ci.yml` lo advertía («la captura diaria NO instala las dependencias opcionales del laboratorio»): las pruebas nuevas no siguieron el patrón de omisión que ya usan las demás pruebas del laboratorio.

## 3. Impacto
- **Siete capturas diarias de DENUE no se hicieron** (23 a 29-nov, hora local). No son recuperables: DENUE se consulta al momento. El efecto sobre el análisis es probablemente pequeño (las capturas del 21 y el 22-nov traen los mismos 134 establecimientos), pero no se midió para esos días.
- **La bitácora no refleja el incidente**: sin línea, la tasa de la bitácora sola sigue en 94.12 % (16 de 17) y la disponibilidad parecía intacta. Es una segunda falla: la medición dependía de que el extractor llegara a escribir.
- Sin pérdida ni alteración de datos existentes; el bronce y el oro no se tocaron.
- Agrava el incumplimiento ya declarado de O1 (sigue en NO CUMPLE).

## 4. Disponibilidad real (conciliada): corte intermedio del 30-nov
**Corte histórico:** las cifras de esta sección son las de la primera conciliación (24 ejecuciones); las vigentes (61.54 %, 16 de 26; 43.75 % en 14 días) están en §6.3 y en [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) §3.

Se cruzaron las 24 ejecuciones que lista la API (n.º 4 a 27) con los `github_run_id` de las 20 líneas de la bitácora, con [`pipeline/conciliacion_actions.py`](../../pipeline/conciliacion_actions.py):

| Medida | Solo bitácora | Conciliada con Actions |
|---|---|---|
| Ejecuciones válidas (sin las `omitida_duplicada`) | 17 | **24** (17 + 7 fallos sin línea) |
| Éxitos | 16 | 16 |
| Tasa global de éxito | 94.12 % (16 de 17) | **66.67 %** (16 de 24) |
| Peor ventana de 7 días (7 × 24 h desde cada ejecución válida que cabe completa) | 9 de 10 (90 %), desde el 10-nov | **0 de 7 (0 %)**, desde el 24-nov 00:48 UTC |
| Ventanas por debajo del 95 % | 1 de 16 | 8 de 17 |

Reproducible con `python -m pipeline.verificar_e0 --solo disponibilidad --informativo`. Notas:
- **La bitácora no se modificó** y los resultados históricos no se reescribieron. Los siete fallos se añaden en memoria con `origen = "actions_sin_bitacora"`.
- Una ejecución `success` de Actions sin línea de bitácora no se cuenta como éxito (no hay evidencia de captura); no hay ninguna.
- **Tres líneas de la bitácora (10-nov; ids `42729922838`, `42730477358`, `42732765759`, entre ellas el fallo inicial sin token) no aparecen en el listado de la API**, que empieza en la ejecución n.º 4. No se reconstruyen ni se descartan: siguen en la bitácora.
- La ejecución del 30-nov no existía al consultar; no se incluye. No se extrapola.
- La evidencia de E2 (`docs/E2/evidencia/iso25010.json`, corte del 22-nov) **no se recalcula**: describe la bitácora en esa fecha.

## 5. Acciones correctivas
1. **Corrección mínima:** `tests/test_geoespacial.py` y `tests/test_medicion_iso.py` se **omiten** si faltan `geopandas`, `shapely`, `pyproj` o `pyshp`. Con `TDL_EXIGIR_PRONOSTICOS=1` (que ya fija el CI) la falta es un **error**, como en el resto de pruebas del laboratorio: el CI no puede dejar de ejecutarlas. No se añadieron dependencias a `requirements.txt` ni se cambió código de producción para esto.
2. **Medición:** `verificar_e0 --solo disponibilidad` concilia con la lista de Actions. El flujo la baja con `GITHUB_TOKEN` (permiso nuevo `actions: read`, solo lectura); si la consulta falla, usa la instantánea versionada y avisa. Los fallos previos a la captura ya no desaparecen del cálculo.
3. **Prueba de regresión** (`tests/test_conciliacion_actions.py`): simula la ausencia de `geopandas` y exige que la colección omita y no falle (falla sin la corrección; comprobado). Otras ocho pruebas cubren la conciliación y la instantánea real.
4. **PSP:** defecto 37 de A y filas de tiempo con estimación retrospectiva confirmada por A (ver [`retrospectiva-psp.md`](retrospectiva-psp.md)).

## 6. Verificación
| Qué | Dónde | Resultado |
|---|---|---|
| Reproducción del fallo | Entorno limpio con solo `requirements.txt`, sobre `main` | 2 errores de colección (`geopandas`) |
| Con la corrección | Mismo entorno | 388 pruebas aprobadas, 16 omitidas (con motivo), 0 errores (antes de añadir las pruebas de conciliación) |
| Conjunto completo | Entorno de desarrollo local | Ver la descripción del PR |
| **Flujo real en GitHub** | Actions | **PENDIENTE, no verificado.** Tras integrar: lanzar `workflow_dispatch` con `solo_validar` y después una captura normal; confirmar que «Pruebas sin red» pasa, que el paso de Actions funciona con `actions: read` y que aparece la línea en la bitácora |

## 6.1 Ejecución manual fallida: causa raíz (ejecución 46564378583, `solo_validar`)
Tras integrar la corrección, A lanzó el flujo a mano con `solo_validar` activado y **la ejecución falló**: es la n.º 29 (id 46564378583), que **sigue en Actions** y figura en [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json) con la marca `solo_validar` (no es un intento de captura y no cuenta en la conciliación). Aparte, A **eliminó** de Actions una ejecución manual fallida anterior (la n.º 28 no aparece en la API): no se conocen su fecha, su causa ni sus registros, **no está en las cifras** (cota optimista) y su ausencia no es evidencia de éxito. Para la n.º 29, A descargó sus registros (cita de `capturar/6_Captura DENUE.txt`, aportada por A; el archivo no está en el repositorio):
- `SOLO_VALIDAR: true`, `FORZAR: false`, `INEGI_TOKEN` configurado, **`TDL_CONTACTO` vacío**; `token_configurado: true`, `contacto_configurado: false`.
- La validación previa (`--validar-configuracion`) terminó con código 1 por «falta TDL_CONTACTO (User-Agent identificable)». No se consultó la API ni se escribió en la bitácora.

**Causa raíz: configuración, no código.** El flujo lee `TDL_CONTACTO` de `${{ vars.TDL_CONTACTO }}` (variable de repositorio, no secreto) y la variable no estaba definida; la validación ética del extractor hizo lo que debía. Los pasos previos del flujo corregido («Pruebas sin red», conciliación) **no** fallaron en esa ejecución según la revisión de A. **Corrección:** definir la variable de repositorio `TDL_CONTACTO` (Settings → Secrets and variables → Actions → pestaña *Variables*), con un correo de contacto del equipo; no se modifica el extractor ni se desactiva la validación. Después se repite `solo_validar` y luego la captura normal; si falla, se conserva la ejecución. Hasta entonces la validación real sigue **pendiente**. **Nota no verificada:** las fichas del bronce no registran el User-Agent, así que no se puede comprobar con qué contacto se hicieron las capturas anteriores; en una captura normal la validación solo avisa y, si la variable estuvo vacía, el User-Agent llevó el texto «definir TDL_CONTACTO» (`extractores/base.py`).

## 6.2 Recuperación operativa (2026-11-30, hora local)
A configuró la variable `TDL_CONTACTO` y repitió el flujo a mano. La ejecución **n.º 30** (id 46565586546, `workflow_dispatch` sobre `main` en `0f38eac`, 2026-12-01 03:02 UTC = 30-nov 21:02 hora local) terminó en verde y fue una **captura efectiva, no `solo_validar`**: su línea en la bitácora (`github_run_id` 46565586546, commit `1c92292` del bot) dice `exito`, 134 de 134 registros frente a `Cuantificar`, `controles_fallidos` vacío y dos archivos de bronce con sus metadatos en `data/bronce/denue/2026-11-30/`. La n.º 29 (id 46564378583, 10 minutos antes) fue la validación fallida del §6.1. **Esto demuestra que el flujo corregido corre de punta a punta en GitHub con una ejecución manual; no demuestra la ejecución programada ni la alerta, y no recupera ningún día perdido**: es la captura del 30-nov, no la de los días 23 al 29. Es una sola ejecución: **la disponibilidad posterior a la reparación es 1 de 1, muestra insuficiente**, y se informa aparte de la histórica (66.67 %), sin sustituirla.

## 6.3 Segundo incidente: ejecuciones 31 y 32 (2026-11-30, hora local)
Después de la captura n.º 30 fallaron la n.º 31 (programada, 2026-12-01 03:49 UTC; el programador de GitHub la retrasó respecto de sus horarios, sin causa verificada) y la n.º 32 (manual, 03:54 UTC), ambas sobre `main` (`1c92292`). **Causa raíz (reproducida, no leída de los registros de Actions, que esta sesión no tiene):** según la API de pasos, en ambas falló **«Pruebas sin red»** y se omitieron la captura y la verificación; no es `TDL_CONTACTO` (el paso de captura ni siquiera corrió). Reproduje el estado de `main` en un entorno con solo `requirements.txt`: **3 pruebas fallan** (`test_instantanea_real_siete_fallos…`, `test_verificador_con_actions_distingue…` y `test_la_calidad_de_la_captura_concilia…`) porque fijaban cifras de `calidad/bitacora_capturas.jsonl`, que la propia captura n.º 30 modificó al añadir su línea. Es un defecto de diseño de las pruebas: **una captura exitosa rompía la siguiente**. La n.º 30 pasó porque sus pruebas corrieron antes de agregar la línea.
- **Corrección:** esas pruebas leen una copia congelada ([`tests/fixtures/captura_corte_2026-11-30/`](../../tests/fixtures/captura_corte_2026-11-30)) y la evidencia de E2 se contrasta con la bitácora a su corte. **Comprobado:** con una línea más en la bitácora la suite completa (entorno con solo `requirements.txt`) sigue pasando. Hasta que esa corrección llegue a `main`, **toda ejecución de `main` seguirá fallando**.
- **Alerta:** el trabajo `alerta` funcionó en ambas (`success`) y abrió o comentó la incidencia `captura-fallida`: primera evidencia real de que esa parte opera (el contenido de la incidencia no se verificó).
- **Conciliación:** n.º 31 y 32 se agregan como fallos sin línea de bitácora (no se sabe si la 32 era `solo_validar`; se cuenta como intento de captura). Disponibilidad conciliada: **16 de 26 = 61.54 %** acumulada; últimos 14 días locales (17 a 30-nov): 7 de 16 = 43.75 %; posterior a la reparación (desde la integración de la corrección, 30-nov 22:00 UTC): **1 de 3**, muestra insuficiente. La histórica no se modifica.

## 6.4 Reparación en `main` y validación (2026-12-01 UTC)
El PR #39 (pruebas independientes de la bitácora viva) se integró en `main` (`05ce697`). Después: **n.º 33** (id 46579222395, manual, verde): validación con `solo_validar` según A; no dejó línea en la bitácora (consistente) y no cuenta como captura. **n.º 35** (id 46579417733, manual, verde, `solo_validar` desactivado): ejecución normal sobre `main` corregido; **«Pruebas sin red» pasó** y el flujo completo terminó, pero su línea en la bitácora es `omitida_duplicada` (ya existía la captura del 30-nov, no consultó la API), que O1 no cuenta. La n.º 34 no aparece en la API (causa desconocida). **Conclusión honesta:** el flujo corregido corre de punta a punta sobre `main` y las pruebas ya no bloquean las capturas, pero **todavía no hay una ejecución programada ni una captura nueva posterior a la corrección** que lo demuestre en condiciones de operación. Métricas (sin cambios porque la 33 y la 35 no son intentos de captura válidos): conciliada **61.54 %** (16 de 26); 14 días **43.75 %** (7 de 16); posterior a la reparación **1 de 3**. Bronce y oro: la n.º 35 no agregó bronce; el oro regenerado con `pipeline.ejecutar` salió idéntico (solo `fecha_proceso_utc`), y `verificar_oro` pasa.

## 7. Lo que no se resuelve aquí
- La alerta por incidencia (`alerta`, issue `captura-fallida`) ya existe y operó en las ejecuciones n.º 31 y 32 (§6.3); falta verificar el contenido de la incidencia y que cubra un fallo de la ejecución programada que no llegue a ejecutarse (p. ej. un retraso o una omisión del programador de GitHub).
- Proyección de recuperación (escenario, **no** un resultado): [`calidad/proyeccion_recuperacion.json`](../../calidad/proyeccion_recuperacion.json), explicada en [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) §9 y §10.
- La consulta de la API trae hasta 100 ejecuciones; con una captura diaria alcanza unos tres meses.
- No se recuperan las siete capturas perdidas.
