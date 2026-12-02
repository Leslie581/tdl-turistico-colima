# Contrato de datos del sitio web (`web/public/data/`)

Versión del esquema: **1.4.0** (rama `feature/e4-datos-web`). Productor: `python -m pipeline.exportar_web`
(`pipeline/exportar_web.py`, indicadores en `pipeline/indicadores.py`). Consumidor: la aplicación React estática (solo lectura; sin servidor).

## 0. Reglas generales (valen para todos los archivos)

- **Codificación**: UTF-8, sin BOM; JSON compacto (`separators=(",",":")`), llaves ordenadas alfabéticamente, un salto de línea final. Mismos datos de entrada => mismos bytes (determinista; ninguna hora actual).
- **Nulos**: `null` JSON. Nunca `NaN`, `Infinity` ni cadenas vacías como nulo. Cada campo indica si admite `null`.
- **Redondeo fijo**: porcentajes y puntos porcentuales a 2 decimales; razones (estadía) a 3; índices a 4; puntajes/cargas a 4; coordenadas de polígonos a 5. Los conteos son enteros.
- **Periodos**: texto `AAAA-MM`. Años: entero. Los arreglos de series están **alineados** con `periodos` (mismo índice = mismo mes).
- **Observado vs pronóstico**: todo valor observado proviene de DataTur Base70 (SECTUR, CC BY 4.0) o DENUE (INEGI). Todo valor de pronóstico vive en una llave cuyo nombre empieza con `pronostico` o `proyeccion` y lleva `"tipo": "pronostico_historico"`. **El pronóstico 2025-2027 es un pronóstico histórico generado con datos hasta 2024-12; no es una predicción hecha en diciembre de 2026 ni un dato observado.** La interfaz debe rotularlo así (trazo discontinuo + franja de incertidumbre).
- **Histórico autorizado**: 2016-01 a 2024-12 (autorizado por el profesor). Después de 2024-12 no hay observaciones.
- **Categorías de hotel**: solo 2 a 5 estrellas. Se excluye «1 estrella» (solo existe de 2016-01 a 2017-09: no es comparable en toda la serie) y «sin categoría» (28 filas). Igual que el oro de Manzanillo.
- **Agregación**: siempre ponderada: suma de numeradores / suma de denominadores. Nunca promedio de porcentajes. `ocupacion_pct = 100 * (ocupados residentes + no residentes) / cuartos disponibles`.
- **Privacidad (RNF-PRI-03)**: ningún archivo contiene `latitud`, `longitud`, `clee`, nombres ni direcciones de establecimientos. Las celdas AGEB con menos de 3 establecimientos (y las complementarias) salen **solo como rango**, sin conteo, personal ni densidad.
- **Tamaño**: objetivo < 1 MB por archivo (se verifica en pruebas; los que excedan se documentan en `meta.json > tamanos`).
- **Cambios de esquema**: se incrementa `esquema_version` (semver). Campos nuevos = menor; renombrar/eliminar = mayor.

Todos los archivos (salvo el GeoJSON) tienen en la raíz `"archivo"` (su nombre) y `"esquema_version"`.

## 1. `meta.json`

| Campo | Tipo | Descripción |
|---|---|---|
| `archivo`, `esquema_version` | str | `"meta.json"`, `"1.0.0"` |
| `generado_utc` | str ISO 8601 `AAAA-MM-DDT00:00:00Z` | **Fecha de corte de los datos** (la más reciente de las entradas versionadas: referencia de la oferta DENUE), no la hora de ejecución. |
| `corte` | obj | `{datatur_hasta: "2024-12", denue_referencia: "AAAA-MM-DD", calidad_corte: "AAAA-MM-DD"}` |
| `fuentes` | lista de obj | `{id, nombre, licencia, url, atribucion}` (DataTur CC BY 4.0; DENUE libre uso INEGI; Marco Geoestadístico 2020 INEGI) |
| `limites` | lista de str | Limitaciones que la interfaz debe mostrar (fuera de 2016-2024 no hay observación; residentes/no residentes solo aproximan nacional/extranjero; cambio de marco 2017; COVID 2020-03 a 2021-06; SECTUR puede revisar cifras; 1 valor faltante; la oferta DENUE no mide ocupación; el Sello TDL no está obtenido). |
| `definiciones` | obj | texto de cada indicador (clave = nombre del campo) |
| `entradas` | obj | `{ruta_relativa: sha256}` de los archivos de entrada usados |
| `salidas` | obj | `{archivo: {sha256, bytes}}` de los demás archivos de `web/public/data/` (no incluye a `meta.json`) |
| `tamanos` | obj | `{archivo: bytes}` y `excede_1mb: [archivo,...]` |

## 2. `destinos.json`

`{"destinos": [ ... ]}` ordenado por `nombre` (orden Unicode con `str.casefold`).

| Campo | Tipo | Nulo | Descripción |
|---|---|---|---|
| `id` | str | no | identificador estable (`slug` ASCII en minúsculas del nombre; único) |
| `nombre` | str | no | nombre del centro en DataTur |
| `tipo` | str | no | `"Ciudades"` o `"Centros de Playa"` |
| `subtipo` | str | no | uno de 6 subtipos (p. ej. `Integralmente Planeados`, `Tradicionales`, `Otros`, ...) |
| `meses_cobertura` | int | no | meses con al menos un registro 2-5 estrellas (96 a 108) |
| `periodo_inicio`, `periodo_fin` | str | no | primer y último mes con dato |
| `anios_completos` | lista de int | no | años con los 12 meses (solo esos entran al ranking del año) |
| `es_manzanillo` | bool | no | |

## 3. `series_destinos.json` (observado)

```
{ "periodos": ["2016-01", ... "2024-12"],               // 108 meses
  "bandera_codigos": {"0":"completo","1":"sin_registro_del_mes","2":"turistas_noche_faltante"},
  "series": { "<id>": {
      "ocupacion_pct": [..108], "cuartos_disponibles": [..], "cuartos_ocupados": [..],
      "pct_no_residentes": [..], "estadia_promedio": [..], "llegadas_turistas": [..],
      "n_categorias": [..], "bandera": [..] } } }
```
- Unidades: `ocupacion_pct`, `pct_no_residentes` en %; `cuartos_*` cuartos-noche/mes; `estadia_promedio` noches (turistas-noche / llegadas); `llegadas_turistas` personas/mes.
- **Nulos**: todos los valores son `null` cuando `bandera = 1` (el destino no tiene registro ese mes: sin imputar). `estadia_promedio` es `null` cuando `bandera = 2` (falta turistas-noche; 1 caso conocido; no se imputa) y el resto de campos sí tienen valor.
- `n_categorias` (2-5 estrellas presentes ese mes: 1 a 4): los conjuntos de categorías cambian entre meses; la comparabilidad entre destinos es aproximada (ver `comparador`).

## 4. `comparador.json` (observado; ranking solo entre destinos con 12 meses del año)

```
{ "anios": [2016..2024],
  "reglas": { ... texto: ranking del año solo entre destinos con los 12 meses; ... },
  "destinos": { "<id>": {
      "ocupacion_pct": [9 por año, null si el destino no tiene los 12 meses],
      "meses_con_dato": [9],
      "ranking": [9, null si no comparable], "n_ranking": [9], "percentil": [9, 0-100],
      "ranking_playa": [9], "n_ranking_playa": [9],           // solo entre «Centros de Playa»
      "cambio_2019_2024_pp": num|null,
      "meses_a_recuperar": int|null, "recuperado": bool|null,
      "amplitud_estacional_pp": num|null, "cv_estacional_pct": num|null,
      "crecimiento_cuartos_pct_2016_2024": num|null,
      "pct_no_residentes_2024": num|null } },
  "resumen_nacional": { "mediana_cambio_2019_2024_pp": ..., "n_destinos_cambio": ..., "mediana_ocupacion_2024": ... } }
```
- `percentil`: porcentaje de destinos comparables del año con ocupación **menor o igual** (0 a 100; 100 = mejor).
- `cambio_2019_2024_pp`: ocupación 2024 - ocupación 2019 (puntos porcentuales; ambos años deben tener 12 meses).
- `meses_a_recuperar`: meses desde 2020-03 hasta el primer mes cuya ocupación móvil de 12 meses (ponderada) alcanza la ocupación 2019; `null` si no la alcanza hasta 2024-12 (`recuperado=false`).
- `amplitud_estacional_pp` y `cv_estacional_pct`: sobre el perfil mensual promedio de 2022-2024 (ponderado por año) — máximo menos mínimo, y desviación estándar/media de los 12 valores. Requiere los 3 años completos.
- `crecimiento_cuartos_pct_2016_2024`: `100*(cuartos disponibles 2024 / 2016 - 1)`; requiere ambos años completos.

## 5. `pronostico_manzanillo.json`

| Campo | Descripción |
|---|---|
| `aviso` | texto fijo: pronóstico histórico generado con datos hasta 2024-12; no es predicción actual ni dato observado |
| `modelo` | `{especificacion: "SARIMA(1,1,1)(0,1,1)12 + d_covid", elegido_por: "E1 (menor error de prueba 2024 y diagnósticos)", entrenado_con: "2016-01..2023-12"}` |
| `observado` | `{periodos, ocupacion_pct}` 2016-01..2024-12 (oro de Manzanillo) |
| `retrospectiva_2024` | `{tipo:"pronostico_historico", periodos(12), observado, media, li, ls}` — modelo entrenado hasta 2023-12 contra el 2024 observado; IP 95 % gaussiano |
| `proyeccion_2025_2027` | `{tipo:"pronostico_historico", entrenado_con:"2016-01..2024-12", periodos(36), media, li_gauss, ls_gauss, media_bootstrap, li_bootstrap, ls_bootstrap}` (IP 95 %) |
| `errores_modelos_2024` | lista `{familia, especificacion, mae, rmse, mape, sesgo_medio, cobertura_ip95, elegido}`; unidades pp (MAE, RMSE, sesgo) y % (MAPE) |

## 6. `estacionalidad_manzanillo.json`

`perfil_mensual` (12): `{mes, nombre, media_pct, media_sin_covid_pct, indice}` donde `indice = media del mes / media de los 12 meses` (sobre el perfil sin COVID); `matriz_anio_mes`: `{anios:[2016..2024], valores:[[12]...]}` ocupación % (observado); `indice_estacional_stl`/`aditivo` de E1 (12 valores, pp); `amplitud_pp`, `mes_pico`, `mes_valle`, `periodo_perfil`.

## 7. `oferta_ageb.geojson` y `oferta_resumen.json`

GeoJSON `FeatureCollection` (EPSG:4326, polígonos de AGEB del Marco Geoestadístico 2020, coordenadas a 5 decimales). `properties` por AGEB: `cvegeo` (str), `tipo_ageb` (`urbana`/`rural`), `area_km2` (num), `rango` (str: `"0"`, `"1-2"`, `"3-5"`, `"6-10"`, `"11 o más"`), `n_establecimientos` (int | **null si la celda está suprimida**), `establecimientos_por_km2` (num | **null si suprimida**), `suprimida` (bool). **No hay coordenadas de establecimientos, CLEE, nombres ni personal.**

`oferta_resumen.json`: `fecha_referencia`, `total_establecimientos` (134), `agebs`, `agebs_con_establecimientos`, `agebs_suprimidas`, `conteo_por_rango`, `concentracion` = `{hhi, gini, n_agebs_base, establecimientos_base, establecimientos_excluidos_por_supresion (rango), aviso}` calculados **solo sobre celdas no suprimidas**, y `limitaciones`. `hhi` en escala 0-10000 sobre participaciones; `gini` 0-1 entre AGEB con establecimientos no suprimidos. No mide cuartos ni ocupación.

## 8. `multivariado.json`

Fuente: `laboratorio/multivariado/resultados/` (19 centros de playa; 171 observaciones centro-año 2016-2024; 7 variables). Campos: `variables` (clave -> descripción), `varianza` (`[{componente, valor_propio, varianza_explicada, varianza_acumulada, ic95_inf, ic95_sup}]` PC1-PC2 o más), `cargas` (`[{variable, PC1, PC2}]` con IC bootstrap 95 %), `puntajes_centros` (`[{centro, grupo, PC1, PC2}]`), `puntajes_centro_anio` (`[{centro, grupo, anio, PC1, PC2}]`), `manova` (resultados, nota de supuestos: Box M, Mardia, tamaño; el análisis válido usa medias por centro n=19; **sin diferencia detectable entre grupos**, potencia baja), `supuestos`, `aviso`.

## 9. `experimento.json`

Resumen de E2 (`laboratorio/experimento/resultados/`: ANOVA 2^3 y 3x2, confirmación) y de la optimización (`laboratorio/optimizacion/resultados/resumen.json`): `experimento` (diseños, efectos significativos, sensibilidad, confirmación) y `optimizacion` (tiempos antes/después). Los valores son los de los `resumen.json` fuente, sin recalcular; `aviso` con el alcance (mediciones en un equipo, no en Actions).

## 10. `calidad.json`

`disponibilidad` (`{reglas, ventana_14_dias, acumulada, criterio, estado}` desde `calidad/proyeccion_recuperacion.json` y `pipeline.conciliacion_actions`); `proyeccion` (`{etiqueta: "ESCENARIO", filas: [{fecha, tipo: "REAL"|"ESCENARIO", ...}], advertencia}`: **ESCENARIO no es una medición**); `frescura` (por capa: última fecha, antigüedad en días a la fecha de corte); `linaje` (`{capa: {entrada -> sha256}}`); `sello_tdl`: siempre `{"obtenido": false, "nota": "..."}`. **No declara el Sello.**

## 11. `ecosistema.json`

Mientras no existan datos reales del piloto DENUE: `{"archivo":"ecosistema.json","esquema_version":"1.1.0","disponible":false,"motivo":"..."}`. La interfaz debe mostrar el motivo, no cifras.

## 12. `categorias_hotel.json` (observado; añadido en 1.1.0)

`{anios:[2016..2024], categorias:["2 estrellas".."5 estrellas"], destinos:{"manzanillo"|"colima": {nombre, categorias:{"<cat>": {ocupacion_pct[9], participacion_cuartos_pct[9], cuartos_disponibles_anual[9], meses_con_dato[9]}}, meses_con_dato_destino[9], ocupacion_total_pct[9]}}, notas}`.
- `ocupacion_pct` = 100 x suma(ocupados residentes + no residentes) / suma(disponibles) de la categoría y el año (cociente de sumas). Solo se publica un año si la categoría tiene los 12 meses (`meses_con_dato = 12`); si no, `null` (no se imputa). `participacion_cuartos_pct` = cuartos disponibles de la categoría / cuartos disponibles del destino en el año (2 a 5 estrellas).
- Validador: si las cuatro categorías están completas en un año, las participaciones suman 100 y la ocupación ponderada por cuartos recompone `ocupacion_total_pct`.
- DataTur no reporta todas las categorías todos los años (en Colima, 2 y 5 estrellas solo en los primeros años): la interfaz debe mostrar esa cobertura.

## 13. `descomposicion.json` (observado, análisis; añadido en 1.1.0)

Productor: `python -m laboratorio.descomposicion.calcular` (STL robusta, período 12, la misma llamada que E1). `{periodos[108], metodo, umbral_z_robusto: 3.5, ventana_covid:{inicio, fin}, destinos:{"manzanillo"|"colima": {nombre, observado[108], tendencia[108], estacional[108], residuo[108], fuerza_tendencia, fuerza_estacional, fuerza_estacional_sin_covid, desviacion_residuo_pp, anomalias[{periodo, observado_pct, esperado_pct, residuo_pp, z_robusto, sentido, en_ventana_covid}], n_categorias[108]}}, lectura}`.
- `observado = tendencia + estacional + residuo` (validado con tolerancia de redondeo). Unidades: puntos porcentuales de ocupación.
- `fuerza_*` = max(0, 1 - Var(residuo) / Var(componente + residuo)): índice de 0 a 1 que **no** es un porcentaje de la varianza y no suma 100 %. `fuerza_estacional_sin_covid` usa solo los meses fuera de la ventana COVID.
- `anomalias`: meses con |z robusto| del residuo (mediana y MAD, constante 0.6745) mayor que 3.5. Son marcas de revisión: **no se atribuye causa**; `en_ventana_covid` es solo una comparación de fechas.
- `n_categorias` permite avisar cuándo cambió la composición de categorías que reportan.

## 14. `oferta_perfil.json` (observado; añadido en 1.1.0)

Municipio de Manzanillo (DENUE), `fecha_referencia`, `total_establecimientos`, `por_estrato[{estrato, minimo, maximo, exacto}]`, `por_clase[{clase, scian, minimo, maximo, exacto}]`, `cruce_clase_estrato[{clase, scian, estrato, establecimientos|null, rango|null}]` e `incorporacion_al_directorio{periodos[{periodo, desde, hasta, establecimientos, pct}], anio_con_mas_altas, campo, significado, limitaciones}`.
- **Privacidad (RNF-PRI-03):** las celdas con 1 o 2 establecimientos salen solo como `rango`; los totales por estrato o clase son intervalos derivados de la tabla ya protegida del oro (`minimo`/`maximo`, `exacto` si ninguna celda suprimida interviene). El total solo se usa si, con él, cada celda suprimida admite al menos 2 valores (fuerza bruta en el exportador); si no, la exportación falla y se conserva la publicación anterior.
- `incorporacion_al_directorio`: usa `Fecha_Alta` del DENUE, que es la **fecha de incorporación al directorio** (diccionario de datos del INEGI), no la de apertura. Periodos fijos; todo periodo con 1 o 2 registros se fusiona con el vecino. Declara el sesgo de supervivencia (solo establecimientos vigentes).
- No contiene claves, nombres, domicilios ni coordenadas.

## 15. `playa_ciudades.json` (observado; añadido en 1.1.0) y `multivariado.json > parecidos_a_manzanillo`

`playa_ciudades.json`: `{anios, grupos:{"Centros de Playa"|"Ciudades": {n_destinos[9], cuartos_disponibles[9], llegadas_turistas[9], ocupacion_pct[9]}}, peso_playa_pct:{cuartos_disponibles[9], llegadas_turistas[9]}, notas}`. Cada año suma solo destinos con los 12 meses (`n_destinos`); el peso es la participación de playa en la suma de playa y ciudades de DataTur, no el total nacional.

`multivariado.json` añade `parecidos_a_manzanillo`: los 5 centros de playa más cercanos a Manzanillo en el plano PC1-PC2 (`{centro, grupo, distancia}`); es exploratorio, no una prueba de similitud.

## 16. `ecosistema.json` con datos del piloto (añadido en 1.2.0)

Si existen `data/ampliado/ecosistema_turistico_ageb.csv` y `data/ampliado/procedencia.json` (SHA-256 verificado): `{disponible: true, piloto: true, municipio, fecha_referencia, procedencia{flujo, github_run_id, ejecucion, sha256_csv, controles}, clases[{scian, clase, establecimientos|null, minimo, maximo, nivel, agebs_con_presencia, motivo_sin_total}], agebs_con_servicios[{cvegeo, cve_ageb, rango_hospedaje, clases}], cruce_hospedaje{agebs_con_hospedaje, con_hospedaje_y_agencia, con_hospedaje_sin_agencia, con_agencia_sin_hospedaje}, limitaciones, pendiente_pregunta_19}`. Sin esos archivos sigue `{disponible: false, motivo}`.
- Un total por clase se publica solo si, con él, cada celda suprimida de la clase admite al menos 2 valores; si no, `establecimientos = null` y `motivo_sin_total`. Las celdas con 1 o 2 establecimientos solo indican presencia por AGEB.

## 17. `escenario_estres.json` (ESCENARIO; añadido en 1.2.0)

`{tipo: "ESCENARIO", ventana_analoga, metodo, destinos{"manzanillo"|"colima": {nombre, trayectoria[16 × {mes_del_choque, mes_calendario, analogo, razon_frente_a_2019, base_2024_pct, escenario_pct, cuartos_noche_ocupados_perdidos}], minimo_pct, meses_bajo_la_mitad_de_la_base, cuartos_noche_ocupados_perdidos_16_meses, pct_de_los_ocupados_de_2024_primeros_12_meses, cuartos_disponibles_2024}}, limitaciones}`.
- Analogía histórica: razón de la ocupación de cada mes de 2020-03 a 2021-06 frente al mismo mes de 2019, aplicada al mismo mes de 2024. **No es un pronóstico**: no estima si ni cuándo ocurrirá un choque. La interfaz lo rotula siempre «ESCENARIO».

## 18. Ecosistema por grupos y `municipios_colima.json` (añadido en 1.3.0)

`ecosistema.json` agrega `grupos[{grupo, nombre, clases, establecimientos|null, minimo, maximo, agebs_con_presencia}]`, `grupos_capturados`, `grupos_pendientes` y, en `cruce_hospedaje`, `con_hospedaje_y_servicios`, `con_hospedaje_sin_servicios`, `con_servicios_sin_hospedaje` y `por_grupo{grupo: {con_hospedaje, sin_hospedaje}}` (reemplazan a los campos de solo agencias de 1.2.0). Grupos: viajes, restaurantes, recreación, transporte y cultura. Los intervalos de grupo usan el total exacto de una clase cuando es publicable.

`municipios_colima.json`: sin datos, `{disponible: false, motivo}`; con datos (`data/ampliado/comparacion_municipios.csv` y `procedencia_municipios.json`), `{disponible: true, fecha_referencia, grupos[{grupo, nombre}], municipios[10 × {clave, nombre, es_manzanillo, grupos{grupo: {establecimientos|null, rango|null}}}], procedencia, limitaciones}`. Los valores de 1 o 2 salen como rango y **no** se publican totales por municipio ni por grupo. **Privacidad entre archivos:** si un grupo del ecosistema de Manzanillo tiene alguna clase solo como rango, el valor de Manzanillo de ese grupo se publica como el mismo intervalo (`rango` "mín a máx"), porque su total exacto permitiría recuperar la clase restando las exactas; el exportador lo valida (`validar_cruce_privacidad`).

## 19. `capacidad_alojamiento.json` y seguimiento del Sello (añadidos en 1.4.0)

`capacidad_alojamiento.json`: Anuario Estadístico y Geográfico de Colima 2022, cuadros 21.1 a 21.4 (corte 2021-12-31), desde `data/referencia/anuario_colima_2022_hospedaje.csv` y su ficha. `{fecha_corte, fecha_consulta, fuente, fuente_primaria, urls, licencia, diccionario, notas, ambitos{Manzanillo|Estado: {establecimientos, cuartos, promedio_cuartos, tipo[], categoria[]}}, participacion_manzanillo_pct, aviso_temporal, promedio_nota}`. Cada fila: `{valor, establecimientos, cuartos, promedio_cuartos|null, participacion_cuartos_pct}`. Las sumas se validan contra los totales publicados; el promedio solo con 3 o más establecimientos. No se mezcla con el DENUE de 2026.

`calidad.json` agrega `seguimiento_sello` y `criterios_sello`. El seguimiento se recalcula en cada exportación con la bitácora real: `corte` = último día local con registro (no la hora actual), `ventana_14_dias`, `posterior_a_la_reparacion`, `historia` (REAL por día), `escenario` (`fecha_estimada_95` y filas ESCENARIO con una captura exitosa por día), `ultima_captura_exitosa_utc`, `metricas_actualizadas_utc`, `horarios_programados_utc` (leídos de `captura-diaria.yml`) y `dias_sin_ejecucion_valida`. La interfaz calcula los días restantes y la próxima captura con la hora del navegador. `criterios_sello`: los seis criterios; el 1 es la medición automática y los demás vienen de `docs/E3/solicitud-sello-tdl.md`.

---
Cambios posteriores a este contrato se anotan abajo.

- 1.0.0: versión inicial.
- 1.1.0 (E4): archivos nuevos `categorias_hotel.json`, `descomposicion.json`, `oferta_perfil.json` y `playa_ciudades.json`; campo nuevo `parecidos_a_manzanillo` en `multivariado.json`. Cambio menor: solo se agregan campos y archivos.
- 1.2.0 (E4): `ecosistema.json` con los datos reales del piloto DENUE ampliado (ejecución 46936903729) y archivo nuevo `escenario_estres.json`.
- 1.3.0 (E4): ecosistema por grupos de servicios turísticos y archivo nuevo `municipios_colima.json`.
- 1.4.0 (E4): `capacidad_alojamiento.json` (Anuario de Colima 2022) y seguimiento dinámico del Sello en `calidad.json`.
