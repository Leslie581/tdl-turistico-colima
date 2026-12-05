# Diagnóstico: capturas programadas del 2026-12-04

Consulta de solo lectura a la API pública de GitHub, 2026-12-04 21:01 UTC (15:01 en la Ciudad de México). No se lanzó ninguna ejecución.

| Comprobación | Resultado |
|---|---|
| Cron vigente en `main` (`636f105`) | `17 13 * * *` y `17 19 * * *` (07:17 y 13:17 hora local). Sin cambios desde `3b433d6` (2026-11-30) |
| Estado del workflow `captura-diaria.yml` | `active` |
| Rama predeterminada | `main`; último push 2026-12-04 14:02 UTC; repositorio no archivado |
| Ejecuciones de `captura-diaria-denue` creadas el 4-dic | **Ninguna**, de ningún tipo de evento. La última es la n.º 43 (`schedule`, 2026-12-03 20:10 UTC, success) |
| Ejecuciones en cola, en curso, en espera o pendientes en el repositorio | 0 |
| Otras ejecuciones del 4-dic | `ci` y `web` (push, pull_request y workflow_dispatch) se registraron con normalidad |
| Cambios recientes en disparadores, condiciones, concurrencia o duplicados | Ninguno en `captura-diaria.yml` ni en `extractores/captura_denue.py` desde el 30-nov. Los PR #48 y #49 no los tocan |

## Conclusión
No se encontró una causa dentro del proyecto. La concurrencia (`captura-denue`, sin cancelación) dejaría una ejecución en espera, y el control de duplicados se aplica dentro del trabajo y dejaría una ejecución `omitida_duplicada`. Ninguno de los dos casos aparece: GitHub no ha creado ningún evento `schedule` para este workflow el 4-dic.

Los retrasos de `schedule` observados en este repositorio han llegado a 16 h, así que no se puede afirmar todavía que las capturas del día se perdieron. Hasta el corte de esta consulta, no hay ninguna registrada.

No se propone ningún cambio de código ni de horarios.
