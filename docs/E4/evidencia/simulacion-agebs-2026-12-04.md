# Validación aislada de la corrección de `agebs` (PR #48) · 2026-12-04

> **Actualización del 2026-12-04:** la corrección quedó comprobada además en producción, con oro nuevo, en la cadena automática del 4-dic; ver [`cadena-2026-12-04.md`](cadena-2026-12-04.md).

**Qué es:** simulación local, sin GitHub ni datos de producción, de los trabajos `actualizar` y `agebs` de `actualizar-datos.yml` (pasos copiados del workflow vigente en `main` 636f105), con un repositorio de origen local en el estado del disparo real del 3-dic (`a08d473`, captura 47143508684), día en que `actualizar` sí produjo oro nuevo. Script: `simular_agebs.py`.

**No sustituye** la comprobación en GitHub Actions con una ejecución automática real; sirve para saber si la corrección funciona antes de que ocurra.

| Trabajo | Checkout | Archivos modificados antes del commit | Resultado |
|---|---|---|---|
| `actualizar` | commit del disparo `a08d473` | `manzanillo_ocupacion_mensual.meta.json`, `manzanillo_oferta_hospedaje.csv`, `.meta.json` (oro nuevo) | commit `ab364a0` y push correctos (código 0) |
| `agebs` comportamiento anterior | commit del disparo `a08d473` | los 3 anteriores + los 2 del agregado | commit local del agregado y la guarda lo detiene con `::error::` (código 1), sin descartar nada y sin push. Antes del PR #48 este punto era el `git pull --rebase` con «You have unstaged changes» |
| `agebs` corregido (PR #48) | punta de `main` `ab364a0` | solo `manzanillo_oferta_ageb.csv` y su `.meta.json` | commit `8ae4469`, pull y push correctos (código 0) |

Historial final del origen simulado: `a08d473` captura → `ab364a0` plata y oro → `8ae4469` agregado por AGEB.
