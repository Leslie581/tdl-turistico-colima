# Disponibilidad de la captura y criterio del Sello TDL

Corte: 2026-11-30. Datos: [`calidad/bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) (sin modificar) y [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json) (ejecuciones reales de Actions). Incidente: [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md).

## 1. Qué exige cada documento
| Fuente | Texto | Qué mide |
|---|---|---|
| PDF del profesor, E0 (pág. 15) | «tres objetivos de calidad medibles (ejemplo: disponibilidad de la captura de al menos 95 %)» | El PDF pone el 95 % como **ejemplo** y deja el objetivo al equipo |
| PDF, E1 (pág. 16) | «tasa de éxito por ejecución, MTBF, MTTR y disponibilidad. Compárenlas contra el objetivo que fijaron en E0»; la definición de la unidad de Calidad es `A = MTBF / (MTBF + MTTR)` | Disponibilidad por tiempo, con la bitácora del 6 al 13 de noviembre |
| PDF, Sello TDL (E3) | «Disponibilidad medida de la captura: **95 % en los últimos 14 días**» | Una sola cifra sobre una ventana de 14 días; el PDF no fija la fórmula |
| Objetivo O1 del equipo ([`calidad/objetivos.md`](../../calidad/objetivos.md)) | Éxitos / (éxitos + fallos) ≥ 95 % en **cualquier ventana de 7 días**; se excluyen las omitidas por duplicado | Tasa de éxito por ejecución, por ventanas |
| Plan SQA ([`docs/E1/plan_sqa.md`](../E1/plan_sqa.md)) y [`docs/E1/fiabilidad.md`](../E1/fiabilidad.md) | Tasa, MTBF, MTTR y A con definiciones fijadas antes de ver resultados; mínimo interno de 2 incidentes para el MTBF | Metodología implementada en `pipeline/fiabilidad.py` |

## 2. Las tres medidas, con los datos reales
| Medida | Definición | Resultado al 30-nov |
|---|---|---|
| **Tasa de éxito acumulada** | Éxitos / válidas, toda la serie, conciliada con Actions | **66.67 %** (16 de 24). Solo bitácora: 94.12 % (16 de 17), que ya no es válida porque omite siete fallos |
| **Tasa de éxito, últimos 14 días** | Mismas ejecuciones, días locales del 17 al 30-nov (los últimos 14 con ejecuciones; la del 30-nov no existía al consultar) | **50 %** (7 de 14; éxitos del 17 al 22 y el 30-nov, fallos del 23 al 29). Con los 14 días terminados el 30-nov (17 a 30, 13 ejecuciones) serían 6 de 13 = 46 % |
| **Disponibilidad `A = MTBF/(MTBF+MTTR)`** | Requiere MTBF (≥ 2 incidentes) y MTTR (incidentes cerrados) | **No estimable**: hay 2 incidentes (10-nov y el actual), pero el actual **sigue abierto** (sin éxito posterior), así que no entra en el MTTR. Como cota: el servicio lleva caído al menos 5.97 días de los últimos 14 (desde el 24-nov 00:48 UTC), así que la disponibilidad por tiempo en esa ventana es **a lo sumo 57 %** (8.03/14). La estimación exploratoria de E1 (A = 0.9992) quedó **obsoleta** |

## 3. ¿Se puede llegar hoy al 95 %?
**No, con una solución técnicamente válida.** Razonamiento:
1. Con una captura al día, una ventana de 14 días trae 14 ejecuciones. Para ≥ 95 % no puede haber **ni un solo fallo**: 13 de 14 es 92.9 %. Los siete fallos del 23 al 29-nov están dentro de cualquier ventana de 14 días que termine entre el 30-nov y el 6-dic. Es matemáticamente imposible hoy.
2. **Inflar con ejecuciones manuales** (`workflow_dispatch`) para diluir los fallos exigiría unas 126 ejecuciones exitosas adicionales (para 133 de 140 = 95 %). Además DENUE se omite si ya existe la captura de la fecha (`omitida_duplicada`, que O1 excluye): no producirían ejecuciones válidas. Sería manipular el indicador, y no se hace.
3. **Cambiar la definición** (otra ventana, otra fórmula, excluir el incidente) contradice la regla del propio proyecto de no ajustar fórmulas ni umbrales después de ver los resultados ([`fiabilidad.md`](../E1/fiabilidad.md), regla 6). No se hace.
4. **Eliminar o reclasificar las siete ejecuciones, alterar fechas, inventar capturas** o contar capturas manuales como días históricos recuperados: descartado. Las capturas perdidas no son recuperables (DENUE se consulta al momento).

**Primera fecha posible, condicionada.** Si la corrección se integra hoy y las capturas programadas del 1 al 14 de diciembre son todas exitosas, la ventana de 14 días del 1 al 14-dic daría 14 de 14 (100 %), y la del 2 al 15-dic también, pues cada ventana se mide con sus propias ejecuciones. Es una **proyección condicionada, no un resultado**: depende de que el flujo corrija lo observado y de que se valide en GitHub. Queda después de la fecha de entrega de E3 y del Demo Day; no se afirma que se cumplirá.

## 4. Decisión
- El criterio **«Disponibilidad medida de la captura ≥ 95 % en 14 días»** figura en la solicitud del Sello como **NO CUMPLE** al 30-nov-2026 (50 % en los 14 días, con evidencia). La solicitud entrega la evidencia de los otros cinco criterios y declara este como abierto con la fecha mínima condicionada. No se solicita aprobación del Sello sobre este criterio.
- Para que la medición futura sea honesta, la verificación diaria incluye la conciliación con Actions y una alerta automática ante fallos (`captura-diaria.yml`, trabajo `alerta`).
- Pendiente de validar en GitHub: que el flujo corregido pase «Pruebas sin red», que el paso de Actions con `actions: read` funcione, y que la alerta abra la incidencia.

> **Actualización (2026-12-01 UTC):** las ejecuciones n.º 31 y 32 fallaron (pruebas fijadas a la bitácora viva, [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6.3). Disponibilidad conciliada vigente: **61.54 %** (16 de 26); últimos 14 días **43.75 %** (7 de 16); posterior a la reparación **1 de 3**. Las cifras de abajo son las del corte previo.

> **Limitación (2026-11-30):** una ejecución manual fallida del flujo corregido fue eliminada por A de Actions y no está en las cifras de arriba; las cifras son una cota optimista. Ver [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6.1.

## 5. Investigación adicional (2026-11-30)
**Definición literal.** El PDF (tabla del Sello) solo dice «Disponibilidad medida de la captura — 95 % en los últimos 14 días». No define fórmula, unidad ni qué cuenta como ejecución. El PDF de E0 pone «disponibilidad de la captura de al menos 95 %» como **ejemplo** de objetivo; el de E1 pide «tasa de éxito por ejecución, MTBF, MTTR y disponibilidad», con la fórmula `A = MTBF/(MTBF+MTTR)` en la teoría de la unidad 3. El Kit de arranque **no está en el repositorio** y no se pudo revisar; lo que el equipo conserva de él es lo que se cita en `calidad/objetivos.md`. Nuestro SQA y O1 (por ejecución, ventana de 7 días) los fijó el equipo en E0 y E1.

**¿Por ejecución, por tiempo o por días?** El texto permite las tres lecturas; ninguna la prohíbe. Se calcularon las tres sobre los últimos 14 días y **ninguna alcanza 95 %**:

| Lectura | Resultado |
|---|---|
| Por ejecución (tasa de éxito, O1) | 7 de 14 = 50 % |
| Por días con captura exitosa | 7 de 14 días locales = 50 % |
| Por tiempo operativo (`A` por tiempo observado) | El incidente dura desde el 24-nov 00:48 UTC; incluso si se repara hoy, más de 7 de los 14 días estuvo caído: a lo sumo ≈ 57 % |
El resultado no depende de la lectura, porque el incidente ocupa por sí solo la mitad de la ventana.

**Recuperar fechas perdidas con históricos oficiales.** No sirve para este criterio. La API de DENUE devuelve el estado **actual** del directorio, así que una consulta hoy no es la captura del 23-nov. INEGI publica ediciones del DENUE (la documentación menciona quince desde 2010) y una descarga masiva, pero son cortes del directorio, no capturas diarias: podrían enriquecer el análisis como fuente nueva, no convertirse en ejecuciones de los días perdidos. Contarlas sería inventar capturas, y el equipo decidió no añadir fuentes en E3. No se verificó el contenido de esos archivos.

**Frecuencia y reintentos.** Se evaluó con el límite documentado en [`denue.md`](../fuentes/denue.md): 2–3 solicitudes por ejecución con pausa ≥ 1.5 s, sin cuota publicada.
- *Reintentos dentro de la ejecución:* no se implementan. Cada intento fallido escribe su propia línea de `fallo`, así que empeorarían la tasa; y la falla de noviembre era determinista (colección de pruebas), no transitoria.
- *Segunda captura diaria de respaldo (implementada, hacia adelante):* nuevo horario 19:17 UTC (13:17 local) en `captura-diaria.yml`. Si la de la mañana falla, la de respaldo recupera el día; si ya existe, el extractor la omite sin consultar la API (`omitida_duplicada`, que O1 no cuenta). Sube la cobertura de días (RF-01), no cambia la definición ni los resultados pasados, y añade como máximo 3 solicitudes diarias. **No eleva la tasa histórica** y, por la regla de duplicados, no sirve para inflarla.
- *Alertas:* ya implementadas (trabajo `alerta`).

**Pruebas intensivas locales.** Para el criterio no aportan evidencia: la disponibilidad se mide sobre ejecuciones reales en GitHub, no en local. Sí se midió la estabilidad de lo que bloqueó la captura: 15 repeticiones seguidas de las pruebas del flujo de captura, la conciliación y la fiabilidad (118 pruebas cada una): **0 fallos en 15**, y el entorno limpio con solo `requirements.txt` recolecta sin errores. Demuestra que la causa de noviembre no reaparece en local; no sustituye la validación en GitHub.

**Histórico y posterior a la reparación (separados).**
- *Disponibilidad histórica:* 66.67 % acumulada (16 de 24); 50 % en los últimos 14 días; O1 NO CUMPLE. No se modifica.
- *Fiabilidad posterior a la reparación (medida aparte):* desde la integración de la corrección (2026-11-30 22:00 UTC) hay **1 ejecución válida, exitosa** (captura manual n.º 30, 134 de 134; ver [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6.2): 1 de 1, **muestra insuficiente**. No hay ejecuciones programadas posteriores ni ventanas completas. No recupera días perdidos ni modifica la métrica histórica.

**Conclusión.** No existe una alternativa válida que alcance 95 % hoy sin cambiar la metodología a posteriori, eliminar evidencia o inventar capturas, y no se implementó ninguna de esas. El criterio queda NO CUMPLE en la solicitud del Sello (apartado 4).
