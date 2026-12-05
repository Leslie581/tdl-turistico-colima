# Comentarios de resolución para los issues #37 y #43 (para publicar en GitHub)

Verificados con la API pública de GitHub el 2026-12-03. Pegar cada texto como comentario en su issue y cerrarlo con «Close with comment» cuando se cumpla la condición indicada.

---

## Issue #37 · «Captura diaria fallida» (`captura-fallida`)

**Recomendación: cerrar ya.** La causa está corregida en `main` y la captura lleva cinco ejecuciones seguidas en verde.

> **Resuelto.** Las ejecuciones fallidas que registra este issue (29, 31, 32 y 37 de `captura-diaria-denue`, del 30-nov al 1-dic) se debieron a pruebas que importaban una librería que la captura no instala y a pruebas atadas a la bitácora viva (defectos 37, 44 y 45 de A). Se corrigieron en los PR #35 y #39.
>
> Desde la última falla registrada, todas las ejecuciones de la captura terminaron en verde:
> - n.º 38 · https://github.com/Leslie581/tdl-turistico-colima/actions/runs/46731012793 (1-dic, manual)
> - n.º 39 · https://github.com/Leslie581/tdl-turistico-colima/actions/runs/46778599941 (2-dic, manual)
> - n.º 40 · https://github.com/Leslie581/tdl-turistico-colima/actions/runs/46874635371 (2-dic, programada)
> - n.º 41 · https://github.com/Leslie581/tdl-turistico-colima/actions/runs/46916815498 (2-dic, programada)
> - n.º 42 · https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47143508684 (3-dic, programada)
>
> Las capturas perdidas del 23 al 29-nov no se recuperan: siguen contando en la disponibilidad (43.75 % en 14 días al 3-dic, frente a 95 %; el Sello TDL no está obtenido). Detalle: `docs/E3/incidente-captura-2026-11.md` y `docs/E3/disponibilidad-y-sello.md`. Si vuelve a fallar una captura, el flujo reabre o actualiza este tipo de issue automáticamente.

---

## Issue #43 · «Actualización de datos fallida (puerta de calidad)» (`publicacion-fallida`)

**Recomendación: cerrar solo cuando la corrección esté en `main` y una ejecución automática con oro nuevo (un commit «datos: plata y oro regenerados» en el mismo run) termine en verde en `agebs` y `web-datos`.** La ejecución 11 (https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47193695064) pasó sin la corrección porque no hubo oro nuevo: no sirve como comprobación. Antes de eso, publicar solo el primer bloque como comentario, sin cerrar.

**Comentario 1 (publicar ahora, sin cerrar):**

> **Causa diagnosticada.** Las ejecuciones 1 (https://github.com/Leslie581/tdl-turistico-colima/actions/runs/46731432829), 5 (https://github.com/Leslie581/tdl-turistico-colima/actions/runs/46875159352) y 9 (https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47144022002) fallaron en el mismo paso de `agebs`, «Confirmar y publicar el agregado si cambió», con `error: cannot pull with rebase: You have unstaged changes`. En los tres casos `actualizar` acababa de confirmar cambios de oro (`3a4ef2e`, `f5174d7`, `154cf78`).
>
> `agebs` hacía checkout del commit que disparó el flujo, no de la punta de `main`. Como `pipeline.publicar --geoespacial si` reconstruye plata y oro completos, regeneraba los cambios que `actualizar` ya había confirmado; el trabajo solo agrega los dos archivos del agregado y los demás quedaban sin confirmar. Se reprodujo en un clon: desde `a08d473` quedan modificados 5 archivos de `data/oro`; desde la punta `154cf78`, solo los 2 del agregado.
>
> La ejecución 7 (https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47042287092) es otro defecto (`web-datos` exigía exactamente 12 archivos), corregido en el PR #46.
>
> En cada caso se conservó la última publicación válida y una ejecución posterior publicó todo; la más reciente es https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47160432505 (3-dic, verde en `actualizar`, `agebs` y `web-datos`).

**Comentario 2 (publicar y cerrar con «Close with comment»; condición cumplida el 2026-12-04):**

> **Corregido en https://github.com/Leslie581/tdl-turistico-colima/pull/48 y comprobado en producción.** `agebs` ahora parte de la punta de la rama (`ref: github.ref_name`, igual que `web-datos`) y, en `actualizar` y `agebs`, una guarda detiene el trabajo sin descartar nada si queda algún archivo versionado modificado antes del `git pull --rebase`. Prueba de regresión en `tests/test_actualizar_datos_workflow.py`; documentación en `docs/E4/automatizacion-flujos.md` §8.
>
> Comprobación con oro nuevo, cadena automática del 4-dic:
> - Captura programada n.º 44 (`schedule`, 21:28 UTC): https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47428923010
> - `actualizar-datos` n.º 12: https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429270427 — `actualizar` confirmó oro nuevo (`7a0903f`), `agebs` confirmó y publicó el agregado (`317e14a`) sin error en el `pull`, `web-datos` publicó los JSON (`50e9390`); los tres en verde.
> - `web` n.º 48 (despliegue): https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429576803
>
> La ejecución siguiente (`actualizar-datos` n.º 13, https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47463844186) también terminó en verde, sin oro nuevo (captura duplicada omitida).
