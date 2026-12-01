# Demostración en vivo del lazo de datos (E4, Demo Day 2-dic-2026)

Lazo: **captura DENUE → verificación → plata → oro → publicación → tablero**, con puertas de calidad, privacidad y trazabilidad.
Dos flujos de GitHub Actions, encadenados:

| Flujo | Qué hace | Archivo |
|---|---|---|
| `captura-diaria-denue` | Captura DENUE, verifica, escribe `calidad/bitacora_capturas.jsonl` y `data/bronce/denue/` | `.github/workflows/captura-diaria.yml` (sin cambios) |
| `actualizar-datos` (nuevo) | Regenera plata y oro (`python -m pipeline.publicar --geoespacial no`, que envuelve a `pipeline.ejecutar`), aplica la puerta de calidad y confirma solo lo que cambió | `.github/workflows/actualizar-datos.yml` |

`actualizar-datos` se dispara solo cuando la captura termina con `success`, o a mano. Su commit lleva `[skip ci]` y no es disparador de nada: no hay bucle.

## Estado de la validación (honesto)

* **Probado sin red** (`tests/test_publicar.py`, `tests/test_actualizar_datos_workflow.py`): sobre copias temporales con bronce sintético: una captura nueva válida actualiza el oro con cambios mínimos; un bronce corrupto falla la puerta y deja `data/oro` y `data/plata` idénticos byte a byte; reejecutar sin datos nuevos no cambia nada; el cargador del tablero lee los valores nuevos. El YAML se prueba estructuralmente (permisos, SHA, concurrencia, `[skip ci]`, sin secretos en claro).
* **Medido en local** (equipo de desarrollo, Windows, datos reales del repositorio en una copia): `python -m pipeline.publicar` tarda **1.8 s** y resultó `publicado` sin cambios en archivos versionados de oro. Es solo el cómputo; no incluye checkout, instalación de dependencias ni el arranque del ejecutor de GitHub.
* **NO probado**: ninguna ejecución real de `actualizar-datos` en GitHub (llave de despliegue en este flujo, `workflow_run`, empuje con rebase, creación de la incidencia, actualización en caliente de Streamlit Cloud). Eso se valida con el ensayo de abajo, antes del Demo Day.
* Los tiempos de cada paso en GitHub **no están medidos**: anótelos en el ensayo (columna «Medido») y no cite otros. La duración de la captura queda en la bitácora (`duracion_s`).

## Qué se ve y qué no

* **Visible en el tablero:** pestaña **Fuentes y datos → «Calidad de la captura»** lee la bitácora en vivo (última captura, disponibilidad). Es lo que cambia tras cada captura.
* La pestaña **Mapa de oferta** usa el agregado por AGEB, que regenera el trabajo `agebs` (ver «Agregado AGEB»): su fecha de referencia avanza con la captura una vez que ese trabajo termina.
* Una captura DENUE nueva cambia `manzanillo_oferta_hospedaje.csv` (contexto, ya con privacidad RNF-PRI-03) pero **no** el oro mensual de ocupación (viene de DataTur, congelado a 2024-12). No prometa en la demo que cambia la gráfica de ocupación.
* `data/plata/` está en `.gitignore` (se regenera siempre desde el bronce): se recalcula en el ejecutor pero no se versiona. Lo que se publica es `data/oro/` y los resúmenes de `data/cuarentena/`.

## Lista de verificación, 10 minutos antes

1. Settings → Secrets and variables → Actions: existen el secreto `INEGI_TOKEN` y `CAPTURA_DEPLOY_KEY`, y la variable `TDL_CONTACTO`. (Comprobación segura: ejecutar `captura-diaria-denue` con `solo_validar = true`; no captura ni escribe en la bitácora.)
2. Settings → Deploy keys: la llave de `CAPTURA_DEPLOY_KEY` está activa con *Allow write access*; Settings → Rules: es excepción del ruleset de `main`.
3. Actions → `captura-diaria-denue`: la última ejecución está en verde y no hay incidencia abierta con etiqueta `captura-fallida` ni `publicacion-fallida`.
4. `git log origin/main -3`: sin commits pendientes de otro integrante; `main` actualizado.
5. El tablero de Streamlit Cloud carga (abrir la URL pública, pestaña **Fuentes y datos**, bloque «Calidad de la captura» visible). Dejarlo abierto en una pestaña.
6. Tener abiertas tres pestañas: Actions, el tablero y la bitácora (`calidad/bitacora_capturas.jsonl` en GitHub).
7. Apuntar la hora de la última línea de la bitácora para distinguir la nueva.
8. Video de respaldo y terminal con el entorno listo (ver más abajo).

## Guion (≈ 4 a 5 min; anotar los tiempos reales en el ensayo)

| # | Acción | Qué debe verse | Medido |
|---|---|---|---|
| 1 | Actions → **captura-diaria-denue** → *Run workflow* (rama `main`; marque `forzar` solo si ya hay captura de hoy: si no, el extractor responde `omitida_duplicada` y no consulta la API) | Paso «Captura DENUE» en verde; en «Resumen de la ejecución» la tabla de pasos y la última línea JSON de la bitácora | ____ |
| 2 | Paso «Guardar bitácora» | Commit «captura DENUE <run> [skip ci]» empujado por `github-actions[bot]` | ____ |
| 3 | Al terminar con éxito, aparece solo la ejecución **actualizar-datos** (disparador `workflow_run`). (Alternativa si no encadena: *Run workflow* manual de `actualizar-datos`) | Se inicia sin intervención | ____ |
| 4 | Paso «Regenerar plata y oro con puerta de calidad» y el **resumen** del trabajo | Tabla «Leídos / Aceptados / Rechazados» por fuente (DataTur y DENUE), con `leídos = aceptados + rechazados`; línea «Privacidad RNF-PRI-03: sin conteos exactos menores a 3»; la corrida de datos (`e1-…`) | ____ |
| 5 | Paso «Confirmar y publicar» | Si hubo datos nuevos: `git diff --cached --stat` con archivos de `data/oro` / `data/cuarentena` y commit «datos: plata y oro regenerados … [skip ci]». Si no: «sin cambios» y no hay commit (no duplica) | ____ |
| 6 | Repositorio → `calidad/bitacora_capturas.jsonl` | **Línea nueva** con `resultado`, `duracion_s`, `github_run_id` de la captura | n/a |
| 7 | Tablero (Streamlit Cloud actualiza en caliente al detectar el push a `main`) → recargar → **Fuentes y datos → Calidad de la captura** | La captura nueva en el bloque; la disponibilidad recalculada. Si no aparece, esperar y recargar (la actualización de Streamlit Cloud no es instantánea; no está medida) | ____ |
| 7b | Trabajo **agebs** (aparece tras `actualizar`) → paso «Regenerar el agregado por AGEB»; luego el tablero → **Mapa de oferta** | Resumen con la puerta; commit «agregado por AGEB regenerado … [skip ci]»; «Fecha de referencia» del mapa = fecha de la última captura | ____ |
| 8 | Contraste (opcional): *Artifacts* → `evidencia-actualizacion-<run>` → `publicacion.json` | JSON de la puerta con las mismas cifras | n/a |

Qué confirma el éxito: ambos flujos en verde; commit del bot de `actualizar-datos` (o «sin cambios»); línea nueva en la bitácora; bloque del tablero con la captura nueva; ninguna incidencia abierta.

## Si la puerta de calidad falla (también es un buen momento de la demo)

El flujo termina en **rojo**, `data/plata`, `data/oro` y `data/cuarentena` no se modifican (se conserva la última publicación válida) y el trabajo `alerta` abre una incidencia `publicacion-fallida`. El resumen indica la regla y el motivo. Esto es el comportamiento diseñado, no un fallo del sistema; el tablero sigue mostrando la última publicación válida.

## Si algo falla durante la demo

1. **Actions no responde o tarda:** mostrar el mismo cálculo en local (Windows, desde la carpeta del repositorio):
   `.venv\Scripts\python.exe -X utf8 -m pipeline.publicar` (equivale al paso del flujo; imprime la puerta de calidad y la lista de archivos cambiados). Después `git status --short` para mostrar qué cambió. No confirme ni empuje durante la demo.
2. **Falla la captura (token, red de INEGI):** la bitácora registra el fallo y se abre la incidencia `captura-fallida`; es parte de la honestidad sobre la disponibilidad (el tablero la muestra). Pasar a la ejecución local o al video.
3. **El tablero no refleja el cambio:** recargar con Ctrl+F5; si no, «Manage app → Reboot» (si el equipo tiene acceso) o mostrar el commit y el video.
4. **Cualquier otra falla:** reproducir el **video de respaldo** (abajo) y continuar con el discurso; no depurar en vivo.

## Grabar el video de respaldo (Windows)

Duración objetivo: **2 a 3 min** del lazo completo (los tiempos de espera se pueden acelerar en edición; avise en pantalla que se aceleraron).

1. Ensayo previo en una ejecución real (para que haya algo que mostrar). Cierre notificaciones (Asistente de concentración) y oculte secretos en pantalla.
2. Herramientas conocidas de Windows 11: **Herramienta Recortes** (`Win + Shift + S`, modo video con el botón de grabadora) o **Xbox Game Bar** (`Win + G` → Capturar → grabar; solo graba la ventana de una aplicación) o **Clipchamp** para recortar/acelerar. Cualquiera sirve; use la que ya tenga instalada y verifique el audio con una prueba de 10 s.
3. Pasos a grabar, en este orden: (a) *Run workflow* de `captura-diaria-denue`; (b) la ejecución en verde y su resumen; (c) `actualizar-datos` con la tabla de la puerta de calidad; (d) el commit del bot; (e) la línea nueva de la bitácora; (f) el tablero en **Fuentes y datos → Calidad de la captura**.
4. Opcional: una segunda toma corta con la puerta fallando en local (copie el repositorio a otra carpeta y estropee un archivo de `data/bronce/denue/`), para mostrar que el oro no cambia. No lo haga en el repositorio real.
5. Guarde el video fuera del repositorio (no lo versione) y una copia en un USB o nube; ábralo antes de la demo para comprobar que reproduce.

## Agregado AGEB (segundo trabajo `agebs`)

`data/oro/manzanillo_oferta_ageb.*` necesita geopandas, shapely, pyproj, pyshp y pyogrio. El trabajo `agebs` de `actualizar-datos.yml` instala **solo** esas cinco, con las versiones exactas extraídas de `requirements-lab.txt` (no instala statsmodels ni el resto del laboratorio), y ejecuta `python -m pipeline.publicar --geoespacial si` (referencia: la captura de bronce más reciente; aplica RNF-PRI-03 con supresión complementaria). La captura diaria sigue sin esas librerías.

* Corre solo si el primer trabajo terminó en `success` (publicó o no hubo cambios); nunca tras una puerta fallida.
* Aislamiento: si la etapa falla, `pipeline.publicar` restaura `data/oro` (idéntico byte a byte), el trabajo termina en rojo y se abre la incidencia `publicacion-fallida`; el último agregado válido se conserva. Si pasa y cambia, confirma solo `manzanillo_oferta_ageb.csv` y su `.meta.json` con `[skip ci]`; sin cambios, no hay commit.
* Local (Windows, `.venv`, datos reales en copia): geopandas 1.2.0, pyshp, shapely, pyproj y pyogrio importan bien; `--geoespacial si` regenera el agregado y la ficha **idénticos byte a byte** a los versionados y reejecutar da `sin_cambios`. La etapa usa pyshp (GDAL no es necesario).
* Probado sin red con copias temporales (`tests/test_publicar_agebs.py`): regeneración válida, falla que deja el oro idéntico, idempotencia, y `cargar_mapa_oferta` lee la referencia nueva mientras el aviso de frescura aparece y desaparece. **No probado en GitHub**: instalación de las cinco librerías en `ubuntu-latest` (se resuelven sus dependencias con pip) y el empuje del segundo trabajo.

### Qué cambia ahora en el tablero tras el flujo completo

1. **Fuentes y datos → Calidad de la captura** (bitácora y disponibilidad).
2. **Mapa de oferta**: la «Fecha de referencia» pasa a la captura de bronce más reciente, cambian los rangos por AGEB y desaparece el aviso de frescura si lo había.
Resultado que confirma el éxito del segundo trabajo: ejecución `agebs` en verde, commit «agregado por AGEB regenerado … [skip ci]» (o «sin cambios»), y en el tablero la fecha de referencia del mapa igual a la fecha de la última captura. Pendiente de validar por el usuario en GitHub.

## Riesgos conocidos

* `actualizar-datos` y la captura comparten el grupo de concurrencia sin cancelar la ejecución en curso; GitHub conserva a lo sumo una ejecución en cola por grupo, así que dos disparos seguidos pueden descartar el intermedio. Para la demo, espere a que termine uno antes de lanzar otro.
* Si la captura es `omitida_duplicada` (ya existe la de hoy), `actualizar-datos` corre y termina «sin cambios»: es lo esperado.
* La llave de despliegue es la excepción del ruleset de `main`; un cambio en esa configuración haría fallar el empuje (el flujo fallaría en el paso de confirmar, sin dañar datos).
