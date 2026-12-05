# Automatización de flujos (E4): de la captura al tablero y a la plataforma React

Estado: **implementado y probado de forma estructural y local; sin ejecución real en GitHub** (ver sección 6). GitHub Pages es el alojamiento de la **demostración académica**, no definitivo para un servicio comercial. El Sello TDL no está obtenido.

## 1. Cadena automática

```
captura-diaria-denue (07:17 y 13:17 hora local, o a mano)  ->  bronce DENUE + bitácora
   └─ al terminar con éxito ─> actualizar-datos
        1. actualizar : puerta de calidad -> plata -> oro -> commit de data/oro y data/cuarentena [skip ci]
        2. agebs      : (punta de main) agregado por AGEB (geopandas fijado) -> commit de 2 archivos de data/oro [skip ci]
        3. web-datos  : pipeline.exportar_web -> web/public/data/ (19 archivos, contrato 1.4.0) -> commit [skip ci]
        4. alerta     : abre/actualiza la incidencia «publicacion-fallida» si 1, 2 o 3 fallan
   └─ al terminar con éxito en main ─> web (solo si la variable PAGES_AUTO = true)
        construir (lint, pruebas, build, humo, audit) -> desplegar a GitHub Pages
Streamlit Cloud: se actualiza solo al cambiar main (lee data/oro y los resúmenes versionados).
```

Si una etapa falla, las siguientes no corren y **se conserva la última publicación válida**: `pipeline.publicar` revierte plata/oro; `web-datos` escribe primero en un directorio temporal y solo reemplaza `web/public/data/` si el exportador y todos sus validadores pasan (y restaura lo versionado si algo falla después); `web` no despliega si falla el build o la prueba de humo, de modo que Pages sigue mostrando el sitio anterior.

Decisiones de `web-datos`:
- Instala solo `requirements.txt`: `pipeline.exportar_web` **no importa geopandas** (probado exportando con geopandas, shapely, pyproj, scipy y statsmodels bloqueados: los mismos archivos que los versionados). El paso «Exportar y validar» exige exactamente el conjunto del contrato (`pipeline.exportar_web.ARCHIVOS`), sin un número fijo: la ejecución #7 (2-dic) falló porque el flujo aún exigía 12 archivos cuando el contrato ya tenía 19.
- Es determinista y no depende de la hora actual: `corte` y `generado_utc` salen de `calidad/proyeccion_recuperacion.json`. El trabajo exporta dos veces y exige `diff -r` vacío; sin cambios no hay commit.
- No consulta la API de Actions: `calidad.json` usa el corte fijo y descarta ejecuciones posteriores a él, y la API solo devuelve las últimas ejecuciones (se perderían las anteriores). La instantánea versionada `calidad/ejecuciones_actions.json` es la fuente correcta; no se añadió `--actions` ni el permiso `actions: read`.
- Hace checkout de la punta actual de la rama (`ref: github.ref_name`), porque `actualizar` y `agebs` acaban de confirmar `data/oro`.

## 2. Matriz de interacciones

| Flujo | Disparador | Concurrencia | Permisos del token | Escribe en |
|---|---|---|---|---|
| `captura-diaria-denue` | cron 13:17 y 19:17 UTC; manual | grupo `captura-denue`, sin cancelar | `contents: read`, `actions: read`; `issues: write` solo en su alerta | `data/bronce/denue/**`, `calidad/bitacora_capturas.jsonl` (por llave de despliegue) |
| `actualizar-datos` | `workflow_run` de la captura (éxito); manual | **el mismo** `captura-denue`, sin cancelar | `contents: read`; `issues: write` solo en `alerta` | `data/oro/**`, `data/cuarentena/**` (`actualizar`); `data/oro/manzanillo_oferta_ageb.{csv,meta.json}` (`agebs`); `web/public/data/**` (`web-datos`) |
| `web` | PR y push con `web/**`; `workflow_run` de `actualizar-datos` (éxito, rama main, con `PAGES_AUTO`); manual | `web-<ref>` cancela el anterior; los despliegues automáticos usan `web-despliegue-auto` y no se cancelan | `contents: read`; `pages: write` e `id-token: write` solo en `desplegar` | nada en el repositorio (publica en Pages) |
| `piloto-denue-ampliado` | solo manual | `piloto-denue-ampliado` | `contents: read` | solo un artefacto (nada en el repositorio) |
| `ci` | push y PR | `ci-<ref>` | `contents: read` | nada |

Conflictos analizados:
- **Rutas de escritura disjuntas.** Captura: `data/bronce/denue`, `calidad/`. Actualización: `data/oro`, `data/cuarentena`, `web/public/data`. Nadie más escribe allí; `web` y `piloto` no confirman nada.
- **Captura y actualización nunca solapan** (mismo grupo, sin cancelar): una captura en curso termina antes; si llegan dos disparos, GitHub mantiene uno en curso y uno pendiente (un tercero reemplaza al pendiente), y como `actualizar-datos` lee el bronce versionado, ejecutar una vez tras la última captura es suficiente.
- **Dos `actualizar-datos` simultáneos** (disparo manual durante el automático): se serializan por el grupo; el segundo no encuentra cambios y no confirma. Los tres commits usan `git pull --rebase` antes del `push`, nunca `--force`.
- **Sin bucles:** los commits del bot llevan `[skip ci]` (no disparan `ci` ni `web` por `push`) y `actualizar-datos` no escucha `push`. `web` solo escucha `workflow_run` de `actualizar-datos`, que no se dispara a sí mismo.
- **`web` y `web-datos`:** el despliegue automático se dispara cuando `actualizar-datos` ya terminó, es decir, después del commit de `web-datos`; construye desde la punta de main. Un push de PR sobre `web/**` no cancela un despliegue automático en curso (grupos distintos), y dos despliegues automáticos consecutivos se encolan.
- **Piloto ampliado:** manual, solo lectura y con su propio grupo; no interfiere con ningún otro flujo.
- Caso límite a verificar en la primera ejecución real: si todos los trabajos de `actualizar-datos` quedan omitidos, GitHub puede registrar el flujo como «success» y `web` reconstruiría Pages con el mismo contenido (inocuo).
- Si `agebs` falla, `web-datos` no corre y React sigue con la última publicación válida mientras Streamlit ya pudo recibir `data/oro` del paso 1; la incidencia lo avisa.

## 3. Secretos, variables, permisos y llaves (solo nombres)

| Nombre | Tipo | Usado por | Estado conocido |
|---|---|---|---|
| `INEGI_TOKEN` | secreto | captura-diaria, piloto-denue-ampliado | **Existe**: la captura n.º 30 en verde lo demuestra |
| `CAPTURA_DEPLOY_KEY` | secreto (llave de despliegue con escritura; excepción del ruleset de main) | captura-diaria; `actualizar`, `agebs` y `web-datos` de actualizar-datos | **Existe**: lo demuestra la captura n.º 30 (empuja a main). Su uso desde `actualizar-datos` no se ha ejecutado aún |
| `TDL_CONTACTO` | variable de repositorio | captura-diaria, piloto-denue-ampliado | **Existe**: lo demuestra la captura n.º 30 |
| `PAGES_AUTO` | variable de repositorio (`true` activa el despliegue automático) | web | No se puede comprobar desde fuera; **el usuario debe crearla** |
| GitHub Pages (fuente «GitHub Actions») y entorno `github-pages` | configuración del repositorio | web (`desplegar`) | No se puede comprobar desde fuera; **el usuario debe habilitarlo** |
| `GITHUB_TOKEN` | automático | alertas (`issues: write`), despliegue (`pages: write`, `id-token: write`), captura (`actions: read`) | Automático; los permisos se declaran por trabajo |

Si el ruleset de main bloquea el empuje de la llave de despliegue, `web-datos` fallará con el mismo síntoma que ya habría tenido `actualizar`.

## 4. Pasos exactos para el usuario

1. **Habilitar Pages:** repositorio > Settings > Pages > Build and deployment > Source: **GitHub Actions**.
2. **Crear la variable:** Settings > Secrets and variables > Actions > pestaña *Variables* > New repository variable: nombre `PAGES_AUTO`, valor `true`. (Para pausar el despliegue automático: borrarla o poner otro valor.)
3. **Ejecutar la cadena:** Actions > `actualizar-datos` > Run workflow (rama main).
4. **Qué confirma cada trabajo:**
   - `actualizar` en verde: puerta de calidad superada; en el resumen, `hay_cambios` indica si se confirmó `data/oro`. Rojo: no se modificó nada y se abre la incidencia `publicacion-fallida`.
   - `agebs` en verde: agregado por AGEB al día (artefacto `evidencia-agebs-<run>` con la frescura).
   - `web-datos` en verde: los 17 archivos se exportaron, validaron y fueron idénticos en dos exportaciones; si hubo cambio, aparece el commit «datos(web): JSON de la plataforma regenerados … [skip ci]» en main; si no, el paso informa «sin cambios». Artefacto `evidencia-web-datos-<run>`.
   - `alerta` omitido: nada falló.
   - Flujo `web` (se lanza solo al terminar): `construir` y `desplegar` en verde; `desplegar` muestra la URL `https://<usuario>.github.io/tdl-turistico-colima/`.
5. **Comprobar React:** abrir esa URL, ir a «Transparencia» y verificar el corte y la fecha de generación (`meta.json`/`calidad.json`), y que las 8 secciones cargan. Si cambió algún dato, el commit de `web-datos` lo muestra en `web/public/data/`.
6. **Comprobar Streamlit:** abrir el tablero tras el commit de `data/oro` (Streamlit Cloud redespliega al cambiar main) y comparar la cifra de la oferta/frescura con `data/oro/manzanillo_oferta_ageb.meta.json`.
7. Despliegue manual sin `PAGES_AUTO`: Actions > `web` > Run workflow > marcar `desplegar`.

## 5. Verificación local realizada

`npm ci`, `npm run lint`, `npm test` (51 pruebas), `npm run build` y `npm run smoke` pasan. Con `vite preview` sirviendo `dist/` bajo la base `/tdl-turistico-colima/`, las 8 secciones cargan sin errores de consola ni solicitudes 4xx, el mapa de MapLibre y su worker funcionan, y recargar en `#/territorio` no da 404 (rutas por hash; todo `fetch` usa `import.meta.env.BASE_URL`). Corrección real: el favicon usaba `./favicon.svg` (relativo) y ahora usa `%BASE_URL%favicon.svg`.

## 6. Lo que no se puede probar sin ejecutar en GitHub

Que `workflow_run` encadene realmente ambos flujos; que `CAPTURA_DEPLOY_KEY` pueda empujar desde `web-datos`; la sintaxis de expresiones (`needs.web-datos.result`, `vars.PAGES_AUTO`) en el evaluador de Actions; el comportamiento de `workflow_run` cuando todos los trabajos se omiten; el entorno `github-pages` y la URL pública; y que Streamlit Cloud redespliegue al llegar el commit.

## 7. Propuesta (sin implementar): generar los JSON de la web durante el build
**Problema.** `web/public/data/` (17 archivos) se regenera con cada captura y se versiona en `main`; todo PR que toque esos archivos entra en conflicto con la cadena automática (PR #44, 2026-12-02), y resolverlo exige un commit nuevo que descarta la aprobación.

**Cambio mínimo propuesto (un PR, después de la entrega o con autorización):**
1. `web.yml`, trabajo `construir`: antes de `npm run build`, `actions/setup-python` (3.13), `pip install -r requirements.txt` y `python -m pipeline.exportar_web --salida web/public/data`. El build y el despliegue usan siempre los datos de la punta de `main`.
2. `actualizar-datos.yml`: el trabajo `web-datos` deja de confirmar archivos y solo valida la exportación (o se elimina); `web` sigue disparándose por `workflow_run`.
3. `.gitignore`: `web/public/data/*.json` y `*.geojson`; un script `npm run datos` documenta cómo generarlos en local.
4. Evidencia: el `meta.json` publicado conserva los SHA-256 de todas las entradas; para la entrega se congela una copia en `docs/E4/evidencia/datos-web/` con la etiqueta.

**Verificación hecha antes de proponerlo:**
| Condición | Resultado |
|---|---|
| Reproducible desde un clon limpio | Sí: todas las entradas del exportador están versionadas (bronce, oro, resultados del laboratorio, piloto) y la descomposición STL se lee ya calculada, así que no hace falta `statsmodels` |
| Dependencias en el build | Solo `requirements.txt` (pandas, numpy, pandera), las mismas que ya instala `web-datos` |
| Publicación automática | Se conserva: `workflow_run` de `actualizar-datos` → `web` |
| Última publicación válida | Si el exportador falla (validadores o privacidad), el build falla y Pages conserva el despliegue anterior |
| Streamlit | Sin efecto: lee `data/oro`, que sigue versionado |
| Pruebas | La prueba de «archivos versionados» se omite si la carpeta no existe; las demás usan copias temporales |
| Requisitos de E4 | Repositorio reproducible y tablero público se mantienen; se documenta el paso en el README |

**Riesgo:** el build tarda más (instalación de Python, alrededor de un minuto). **Recomendación:** implementarlo después de crear la etiqueta `e4`, para no cambiar el flujo publicado durante la entrega.

## 8. Defecto del 2026-12-03: `agebs` fallaba en el `git pull --rebase` (corregido en el PR #48 y comprobado en producción el 2026-12-04)
**Síntoma.** `actualizar-datos` 47144022002 (automática, tras la captura 47143508684): `actualizar` confirmó plata y oro (`154cf78`); `agebs` regeneró el agregado y creó su commit, pero el paso «Confirmar y publicar el agregado si cambió» terminó con `error: cannot pull with rebase: You have unstaged changes` (código 128). `web-datos` no corrió y la alerta actualizó el issue #43; la ejecución manual 47160432505 del mismo día publicó todo. **No fue un caso aislado:** el mismo paso falló en la ejecución 1 (46731432829, 1-dic) y en la 5 (46875159352, 2-dic), ambas justo después de que `actualizar` confirmara oro (`3a4ef2e`, `f5174d7`); en los tres días otra ejecución posterior publicó. Es decir, los días con datos nuevos de oro la cadena no llegaba sola a la web.

**Causa raíz.** `agebs` hacía checkout del commit del disparo (`a08d473`, la captura), no de la punta de `main`. `pipeline.publicar --geoespacial si` reconstruye plata y oro completos, así que volvía a producir los cambios que `actualizar` ya había confirmado; el trabajo solo agrega los dos archivos del agregado y los demás quedaban modificados sin confirmar. Reproducido en un clon local: desde `a08d473` quedan modificados `manzanillo_ocupacion_mensual.meta.json`, `manzanillo_oferta_hospedaje.csv` y su `.meta.json` además de los dos del agregado; desde `154cf78` solo los dos del agregado. Solo falla cuando `actualizar` confirma cambios de oro el mismo día que cambia el agregado; por eso la ejecución manual (sin cambios nuevos de oro) pasó.

**Corrección mínima.** (1) `agebs` hace checkout de `ref: github.ref_name`, igual que `web-datos`. (2) En `actualizar` y `agebs`, después del commit y antes del `pull`, una guarda exige que no quede ningún archivo versionado modificado; si queda alguno, lo lista y detiene el trabajo (abre la alerta) **sin descartarlo**, para revisar su origen. No se usa `stash`, `reset`, `checkout --`, `--autostash` ni `--force`; la puerta de calidad, la reversión de `pipeline.publicar`, la privacidad RNF-PRI-03 y la llave de despliegue no cambian.

**Riesgo en los otros trabajos.** `actualizar` confirma todo lo que `publicar --geoespacial no` puede tocar (`data/oro`, `data/cuarentena`; `data/plata` está ignorada), así que no tenía el problema; la guarda lo protege ante cambios futuros. `web-datos` ya partía de la punta y solo escribe en un directorio temporal y en `web/public/data`, que confirma completo: sin riesgo.

**Estado: comprobado en producción.** La ejecución 11 (47193695064, 3-dic 20:13 UTC) pasó sin la corrección porque `actualizar` no tuvo cambios de oro: no probaba nada. La comprobación es la cadena del 2026-12-04, disparada por la captura programada n.º 44 ([47428923010](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47428923010), `schedule`, 21:28 UTC = 15:28 hora local; 134 de 134 registros válidos): `actualizar-datos` n.º 12 ([47429270427](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429270427)) confirmó oro nuevo en `actualizar` (`7a0903f`, «datos: plata y oro regenerados tras la captura»), `agebs` partió de la punta, confirmó y publicó el agregado (`317e14a`) sin conflicto en el `git pull --rebase`, `web-datos` publicó los JSON (`50e9390`) y `web` n.º 48 ([47429576803](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429576803)) desplegó; todo en verde. La captura programada n.º 45 (47463499317, 5-dic 01:46 UTC = 4-dic 19:46 local) quedó como `omitida_duplicada` y su cadena (actualizar-datos n.º 13, `web` n.º 49) terminó en verde sin oro nuevo.

**Pruebas de regresión.** [`tests/test_actualizar_datos_workflow.py`](../../tests/test_actualizar_datos_workflow.py): `agebs` y `web-datos` parten de la punta; en `actualizar` y `agebs` la guarda va entre el commit y el `pull`, termina con error y no hay comandos que descarten cambios.
