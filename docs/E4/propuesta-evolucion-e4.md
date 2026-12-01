# Propuesta técnica para E4 y evolución del observatorio (diagnóstico; sin cambios en el repositorio)

Estado al 2026-12-01: `main` en `e13edc5` (PR #41, corrección del tablero, integrado); etiquetas `e0`–`e2` intactas; `e3` no verificada aquí. Nada de esto modifica `main`, instala dependencias ni migra el tablero. Las cifras de la sección B2 son **exploratorias** (cálculo de factibilidad sobre la capa plata; no están publicadas ni versionadas).

---
# A. Plan de cumplimiento oficial de E4 (PDF del Proyecto Integrador)

## A1. Requisitos exactos, evidencia existente y pendiente
| # | Requisito (PDF) | Evidencia que ya tenemos | Pendiente | Responsable propuesto | Depende de |
|---|---|---|---|---|---|
| 1 | **Pitch de 7 min + 5 min de preguntas cruzadas** de los tres docentes, organizado alrededor de las tres preguntas del cliente: de dónde salen los datos, cómo saben que es cierto y por qué se puede confiar (p. 21, p. 34: «al minuto 7 se corta») | Material de fondo: `docs/fuentes/`, `etica-datos.md`, puerta de calidad, `cierre-auditoria.md`, `modelos-proceso.md` | Guion, diapositivas, ensayo cronometrado | A: datos y confianza; B: hallazgos y estadística | A4 (hallazgos), A5 (demo) |
| 2 | **Defensa individual** (p. 23): cada integrante responde sobre su parte y la de su compañera; factor 1.0 / 0.8 / 0.5. Aplica a E2, E3 y E4 | Documentos por materia | Guía de estudio cruzada (banco de preguntas por materia y por integrante) | Ambas | Todo lo anterior |
| 3 | **Demo en vivo**: datos que llegan, pasan la puerta de calidad y actualizan el tablero (p. 21). **Plan B obligatorio**: video grabado del flujo completo (p. 34) | Captura DENUE (Actions), bitácora, puerta de calidad y cuarentena (`pipeline/`), tablero Streamlit corregido | **Falta cerrar el lazo automático captura → plata/oro → tablero** (hoy el oro se regenera a mano al cerrar cada entrega); guion de 3 min; video de respaldo | A | Decisión D3 |
| 4 | **Reporte de inteligencia de 2 páginas** para el cliente: tres hallazgos, evidencia en lenguaje claro, recomendaciones; incertidumbre comunicada (p. 21, p. 28) | Pronóstico 2025–2027 con intervalos (E1), multivariado (E3), oferta por AGEB (E2–E3) | Elegir los tres hallazgos (ver B2/B3), redactar y paginar a 2 páginas | B (hallazgos), A (oferta) | B2 |
| 5 | **Reporte técnico final** en el repositorio: arquitectura, fuentes, limpieza, análisis estadísticos con supuestos, sistema de calidad, resultados de auditoría, lecciones aprendidas | Casi todo existe disperso en `docs/E0` a `docs/E3` | Integrarlo en `docs/E4/reporte-tecnico.md` (compilación, no desarrollo nuevo) | A (arquitectura, calidad), B (estadística) | — |
| 6 | **Relatoría final** E0–E4: historia completa, relatorías de etapa y **reflexión de cada integrante sobre las tres materias** (p. 21) | `relatoria-E1.md` a `relatoria-E3.md`; E0 sin relatoría de etapa | `docs/relatoria-E4.md`. **Las reflexiones las escribe cada integrante**; no se redactan por ella ni por él | Ambas | — |
| 7 | **Modelo de negocio**: quién paga, cuánto y por qué, con el costo de operar (p. 21) | Hipótesis de cliente y encuesta E0 (10 respuestas válidas: 1 de 9 pagaría sin condiciones; barrera principal: confianza en los datos; piden pronósticos de ocupación y análisis de precios) | Cliente objetivo, precio y justificación, costos reales de operación (hosting, dominio, tiempo) | A (costos), B (precio/valor) | D4 |
| 8 | **Video de 2 min** para el portafolio | — | Guion y grabación | Ambas | A5 |
| 9 | **`docs/E4/ENTREGA.md`** (plantilla oficial: tres apartados por materia, relatoría, issues de la entrega anterior), repositorio reproducible, tablero público funcional, **issues anteriores atendidos** | Plantilla ya usada en E3; no hay issues docentes abiertos (el único es el #37, alerta automática) | Ficha de E4; cerrar #37 al confirmarse captura programada exitosa | A | Todo |
| 10 | **Etiqueta `e4`** antes de las 23:59 del 4-dic, solo con autorización | — | Crearla tras CI en verde en `main` | A | Autorización |
| 11 | **Bono del Sello TDL** (todos los criterios con evidencia) | 4 de 6 criterios cumplen; disponibilidad **no** cumple (43.75 % en 14 días; recuperación proyectada 2026-12-14, posterior a la entrega) | Nada que se pueda cumplir para el 4-dic: **no se declara** | — | — |
| 12 | **Bono de cliente real** (carta o video de alguien del sector) | `docs/E0/Entrevistas/entrevista_01.md` (entrevista de E0) | Solo si esa persona u otra del sector da una carta o un video real; **no se fabrica** | A y B (contacto) | D5 |
| 13 | **PSP de E4 separado** | Registros de E0–E3 | Filas `[E4]` en los CSV solo con actividades reales o estimaciones confirmadas | Cada integrante | — |

## A2. Orden de ejecución y dependencias
1. **Hoy (1-dic), prioridad absoluta:** (a) verificar que el tablero público arranque tras el PR #41 (Logs; reinicio si hace falta); (b) **cerrar el lazo de la demo** (A3-1); (c) elegir los tres hallazgos; (d) esqueleto del pitch y plan de la demo.
2. **Mañana, Demo Day (2-dic):** ensayo cronometrado; **grabar el video de respaldo antes de la sesión**; congelar `main` (sin merges ese día salvo emergencia); lista de verificación de 10 min previos (token y variable `TDL_CONTACTO` presentes, captura disponible, tablero cargando, copia local del tablero).
3. **3 y 4-dic:** reporte de inteligencia (2 págs.), reporte técnico (compilación), relatoría final y reflexiones, modelo de negocio, video de 2 min, `ENTREGA.md`, CI en verde, etiqueta con autorización.

## A3. Lo que falta de verdad para la demo (no es relleno)
1. **Lazo captura → calidad → tablero.** Hoy la captura de Actions escribe bronce y bitácora, pero plata y oro se regeneran a mano. Propuesta mínima: un flujo aparte `actualizar-datos` (manual y encadenado tras una captura exitosa) que ejecute `pipeline.ejecutar --geoespacial no`, imprima el resumen de la puerta de calidad (leídos, aceptados, rechazados, cuarentena), confirme el cambio en `data/oro` y deje que Streamlit Cloud actualice la app. **No** se toca la ruta de captura ni se añaden pruebas que dependan de datos vivos (lección de las ejecuciones 31 y 32). Riesgo: debe probarse hoy; si no queda estable, la demo se hace con una ejecución local del mismo comando y el video de respaldo.
2. **Qué ve el jurado:** botón «Run workflow» → registro de la puerta de calidad → línea nueva en la bitácora → tablero con la fecha de la última captura (el bloque «Calidad de la captura» ya lee la bitácora en vivo).
3. **Honestidad sobre la disponibilidad:** el pitch presenta el 43.75 % y la proyección tal como están; es parte de «por qué se puede confiar».

---
# B. Propuesta de evolución profesional (Línea B, independiente de A)

## B1. Inventario de datos y variables
| Fuente / capa | Variables (significado, unidad) | Granularidad y cobertura | Limitaciones |
|---|---|---|---|
| **DataTur Base70** (bronce → plata `datatur_base70.csv`: 31,145 filas) | `cuartos_disponibles`, `cuartos_ocupados_residentes/no_residentes` (cuartos-noche/mes); `llegada_turistas_*` (personas/mes); `turistas_noche_*` (personas-noche/mes); `centro`, `tipo_centro` (Ciudades 21,976 filas / Centros de Playa 9,169), `subtipo_centro` (6), `categoría` (1 a 5 estrellas y 28 filas «sin categoría») | **64 centros**, mensual, 2016-01 a 2024-12 (96 a 108 meses por centro), por categoría | Termina en 2024-12 (autorizado por el profesor; después, pronóstico); residentes/no residentes solo aproximan nacional/extranjero; cambio de marco 2017; COVID 2020-03 a 2021-06; SECTUR puede revisar cifras; 1 valor faltante |
| **Oro mensual Manzanillo** (`manzanillo_ocupacion_mensual.csv`, 108 × 20) | `ocupacion_pct`, cuartos disponibles/ocupados, `pct_cuartos_no_residentes`, `estadia_promedio`, `densidad_ocupacion`, `llegadas_turistas`, `turistas_noche`, banderas `d_covid`, `d_oferta_2017`, `diag_atipico_iqr` | Manzanillo, 2–5 estrellas, mensual | Solo un destino; `diag_atipico_iqr` es diagnóstico (no regresor) |
| **Oferta hospedaje** (oro, 330 × 8) | `clase_actividad`, `scian_clase`, `estrato` (personal), `establecimientos` o `rango_establecimientos` (suprimido si < 3), `personal_min_total` | Municipio 06007, 15 capturas (9 al 22-nov y 30-nov) | Mide oferta registrada, no ocupación; no hay cuartos; celdas suprimidas por RNF-PRI-03 |
| **Agregado AGEB** (oro, 154 × 12) y **polígonos** (GeoJSON, 154) | `n_establecimientos`/`rango`, `area_km2`, `establecimientos_por_km2`, `tipo_ageb` | 154 AGEB del Marco Geoestadístico 2020; referencia 2026-11-30; 22 ocultas | Solo 134 establecimientos de hospedaje; límites geoestadísticos |
| **DENUE plata** (`denue_establecimientos.csv`, 2,010 × 22; 134 establecimientos únicos) | `clee`, `scian_clase`, `estrato`, `personal_min/max`, `colonia`, `localidad`, `ageb`, `manzana`, `latitud`, `longitud`, `fecha_alta` (2010-07 a 2026-04), `tipo_asentamiento` | Diario desde 2026-11-09 (15 fechas) | **Datos por establecimiento con coordenadas**: no se publican en productos oro; `fecha_alta` no trae bajas (sesgo de supervivencia) |
| **Dimensiones** (`dim_tiempo`, `dim_geografia`, `dim_ubicacion_denue`) y **diccionario** (64 filas) | claves de calendario, geografía y colonias | — | — |
| **Resultados del laboratorio** | Pronósticos (`pronostico_modelo_elegido.csv`, intervalos, comparación de modelos 2024, ACF/PACF, ADF/KPSS); multivariado (matriz de 7 variables, PCA, MANOVA, Mardia); exploración (descriptivas por año/mes, faltantes, atípicos, transformaciones); experimento (2³, 3×2, confirmación) | Manzanillo (pronóstico), 19 centros de playa (multivariado) | Observacional; MANOVA sin diferencia detectable; potencia baja |
| **Calidad y operación** | Bitácora de capturas (jsonl), snapshot de ejecuciones de Actions (30), proyección de recuperación, métricas ISO 25010/25012, PSP | 2026-11-09 a hoy | Cifras de disponibilidad: 43.75 % en 14 días, 61.54 % acumulada |

**Hecho clave:** la capa plata ya contiene los **64 destinos** de DataTur, pero el oro solo publica Manzanillo. Un comparador de destinos es viable con datos propios sin fuentes nuevas.

## B2. Indicadores adicionales calculables con datos reales existentes (sin fuentes nuevas)
Ocupación por destino/año/subtipo; **percentil y ranking** nacional y entre destinos de playa; **recuperación post-COVID** (cambio 2019→2024 en pp y meses a recuperar el nivel previo); **estacionalidad** (índice mensual, amplitud, coeficiente de variación); **dependencia de demanda extranjera** (`pct_cuartos_no_residentes`); **intensidad turística** (llegadas por cuarto disponible, estadía); **crecimiento de la oferta de cuartos** 2016–2024; **volatilidad interanual**; **perfil de destino** (PCA ampliado a los 64 destinos); en DENUE: densidad por AGEB, concentración (HHI/Gini por AGEB y colonia), mezcla por tamaño (estrato) y por clase, **dinámica de altas** por año (`fecha_alta`, con su sesgo declarado).

**Verificación de factibilidad con cifras exploratorias (2–5 estrellas, plata; no publicadas):** ocupación 2024 de Manzanillo **54.7 %**, lugar **30 de 63** destinos (Nuevo Nayarit 75.9 %, Riviera Maya 75.7 %, Cancún 74.3 %); lugar **11 de 19** entre centros de playa (mediana 57.9 %); cambio 2019→2024 de **+8.3 pp** frente a una mediana nacional de **+1.2 pp**; cuartos disponibles de 1.23 millones (2016) a 1.58 millones (2024), **+28 %**; participación de no residentes 7.0 % en 2024; mínimo estacional en septiembre (43.4 % promedio 2022–24) y máximos en abril, diciembre y julio. Son candidatos a hallazgos, **no** hallazgos aún: faltan su cálculo versionado, sus intervalos y la verificación de la definición comparable entre destinos.

## B3. 25 preguntas de negocio
(H = se responde hoy con datos existentes; P = parcial; D = requiere datos adicionales.)
| # | Pregunta | Usuario | Variables | Cálculo | Visualización | Utilidad | ¿Hoy? |
|---|---|---|---|---|---|---|---|
| 1 | ¿Cuál será la ocupación de los próximos 12 meses y con qué margen? | Hoteleros, asociación | `ocupacion_pct` | Modelo elegido de E1 con intervalo 95 % (pronóstico, no observación) | Serie + franja | Planear personal y compras | H |
| 2 | ¿Cuándo es la temporada baja y qué tan profunda es? | Hoteleros | ocupación por mes | Índice estacional 2022–24 | Calendario de calor | Mantenimiento y promociones | H |
| 3 | ¿Cómo está Manzanillo frente a los otros destinos de playa? | Dependencia de turismo | ocupación 2024 por destino | Ranking y percentil entre 19 de playa | Barras ordenadas con Manzanillo resaltado | Posicionamiento | H |
| 4 | ¿Se recuperó mejor o peor que el resto tras el COVID? | Dependencia, inversionistas | ocupación 2019 y 2024 | Diferencia en pp; meses a recuperar | Gráfica de pendiente | Resiliencia del destino | H |
| 5 | ¿Qué destinos son «parecidos» a Manzanillo? | Inversionistas | 7 variables del multivariado | Distancia en el espacio PC1–PC2 ampliado | Mapa de componentes | Comparables de mercado | P (ampliar de 19 a 64 destinos) |
| 6 | ¿Qué tan dependiente es de demanda extranjera? | Hoteleros | % no residentes | Serie anual y comparación | Líneas | Riesgo cambiario | H |
| 7 | ¿Cuánto crece la oferta de cuartos y a qué ritmo respecto de la demanda? | Inversionistas | cuartos disponibles y ocupados | Tasas de crecimiento | Doble eje | Saturación del mercado | H |
| 8 | ¿Cuánto dura la estancia y cambia con los años? | Hoteleros, tour operadores | turistas-noche / llegadas | Serie anual | Líneas | Diseño de paquetes | H |
| 9 | ¿Qué meses concentran las llegadas? | Transporte, restaurantes | llegadas | Participación mensual | Barras | Calendario de operación | H |
| 10 | ¿Cuánta incertidumbre hay y qué tan buenos fueron los pronósticos pasados? | Todos | error 2024 por modelo | MAE, RMSE, MAPE | Barras de error | Confianza en el pronóstico | H |
| 11 | ¿Dónde se concentra la oferta de hospedaje? | Dependencia, urbanistas | AGEB y establecimientos | Conteo por AGEB, densidad | Mapa coroplético | Planeación territorial | H (con privacidad) |
| 12 | ¿Qué tan concentrada está en pocas colonias o AGEB? | Dependencia | AGEB, colonia | HHI, Gini | Curva de Lorenz | Equilibrio territorial | H |
| 13 | ¿Qué tamaños de establecimiento dominan? | Asociación | `estrato` | Distribución por estrato | Barras apiladas | Perfil empresarial | H |
| 14 | ¿Qué tipos de alojamiento hay (hoteles, cabañas, departamentos)? | Inversionistas | `clase_actividad` | Participación | Barras | Segmentación de oferta | H |
| 15 | ¿Cuándo abrieron los establecimientos actuales? | Dependencia | `fecha_alta` | Altas por año (sesgo de supervivencia declarado) | Línea | Dinámica empresarial | P |
| 16 | ¿Cuántos cuartos hay realmente en la oferta DENUE? | Todos | — | DENUE no trae cuartos | — | — | D (otra fuente) |
| 17 | ¿Qué precio promedio se cobra y cómo varía con la ocupación? | Hoteleros | tarifa | Requiere fuente de precios | — | Ingreso por cuarto (RevPAR) | D |
| 18 | ¿Qué oferta complementaria hay (restaurantes, agencias, excursiones)? | Dependencia, emprendedores | SCIAN verificados (B4) | Conteo y densidad por AGEB | Mapa por capa | Ecosistema turístico | D (ampliar DENUE) |
| 19 | ¿Hay zonas con alojamiento pero sin servicios turísticos cercanos? | Emprendedores | hospedaje + SCIAN ampliado | Cruce espacial por AGEB | Mapa de brechas | Ubicar nuevos negocios | D |
| 20 | ¿Cómo se compara la concentración turística con otros destinos? | Dependencia | `n_establecimientos` por municipio | Requiere DENUE de otros municipios | — | Benchmark territorial | D |
| 21 | ¿Qué parte de la variación mensual es estacional, tendencia o ruido? | Analistas | serie mensual | Descomposición de E1 | Componentes | Interpretar la serie | H |
| 22 | ¿Qué mes del año pasado fue anómalo? | Hoteleros | atípicos IQR | Marcas diagnósticas | Serie con puntos | Detectar eventos | H |
| 23 | ¿Los tres subtipos de playa se distinguen en su perfil? | Dependencia | multivariado | MANOVA por centro (sin diferencia detectable) | Mapa PC1–PC2 | Evitar comparar mal | H |
| 24 | ¿Qué tan confiables son los datos y cuándo se actualizaron? | Todos | métricas de calidad | Frescura, completitud, disponibilidad | Panel de salud | Confianza | H |
| 25 | ¿Qué cambia si ocurre un evento como el COVID? | Dependencia, aseguradoras | escenarios | Requiere un modelo de escenarios (no existe) | — | Gestión de riesgo | D |
| 26 | ¿Cuál es la ocupación por categoría de hotel? | Inversionistas | categoría, ocupación | Ocupación por 2–5 estrellas | Barras | Posicionamiento por estrellas | H |
| 27 | ¿Cómo evolucionó el peso de los destinos de playa frente a las ciudades? | Dependencia | `tipo_centro` | Participación en cuartos y llegadas | Áreas apiladas | Contexto nacional | H |

**Resumen:** 19 se responden hoy, 2 parcialmente y 6 requieren datos adicionales (precios, cuartos, DENUE ampliado, escenarios).

## B4. Ampliación de DENUE con códigos SCIAN verificados
Verificados en la estructura oficial SCIAN México 2018 del INEGI (<https://www.inegi.org.mx/contenidos/app/SCIAN/estructura2018.pdf>, descargada el 2026-12-01): **restaurantes y preparación de alimentos** 722511 (a la carta), 722512 (pescados y mariscos), 722513 (antojitos), 722514 (tacos y tortas), 722515 (cafeterías y similares), 722516 (autoservicio), 722517, 722518, 722519; **agencias y excursiones** 561510 (agencias de viajes), 561520 (organización de excursiones y paquetes turísticos), 561590 (otros servicios de reservaciones); **transporte turístico** 487110 (por tierra), 487210 (por agua), 487990 (otro); **cultura y patrimonio** 712111 y 712112 (museos privados y públicos), 712131 y 712132 (jardines botánicos y zoológicos), 712190 (grutas, parques naturales y otros sitios del patrimonio cultural); **recreación** 713113 y 713114 (parques acuáticos y balnearios), 713910 (campos de golf), 713930 (marinas turísticas). **Alojamiento complementario** ya dentro del subsector 721: 721120 (hoteles con casino), 721190, 721210 (campamentos y albergues), 721311, 721312.
- **Viabilidad técnica:** la URL actual de `BuscarAreaAct` ya trae niveles sector/subsector/rama/clase, así que se pueden pedir clases concretas; requiere verificar en la documentación de la API los parámetros exactos y los límites (la API no publica cuota; el extractor usa pausa ≥ 1.5 s y 2–3 solicitudes por ejecución).
- **Costos de la ampliación:** (1) **volumen**: restaurantes pueden ser decenas de veces más que los 134 de hospedaje; capturar a diario inflaría el repositorio (hoy cada captura pesa ~120 KB); **recomendación: cadencia semanal o mensual para el universo ampliado** y publicar solo agregados; (2) **privacidad**: más establecimientos individuales con coordenadas en un repositorio público; la regla RNF-PRI-03 y la supresión deben extenderse y el bronce ampliado **no** debería versionar coordenadas (decisión D6); (3) **tiempo**: cada código nuevo exige regla de calidad, contrato y prueba.
- **Plazo:** no antes del 2-dic; una sola capa piloto (p. ej. 561510 y 561520, que son pocos registros) podría entrar para el 4-dic si la decisión D6 se toma hoy; el resto, evolución posterior.

## B5. Arquitectura recomendada
**Recomendación: aplicación web estática (React + TypeScript + Vite) que lee archivos JSON/GeoJSON generados por el pipeline de Python; sin FastAPI.**
- **Por qué no FastAPI:** los datos son de solo lectura y cambian por lotes (una captura diaria y un cierre de entrega); no hay consultas dinámicas por usuario ni inferencia en línea. Un servidor añadiría costo, mantenimiento, superficie de ataque y un punto de falla justo donde ya tuvimos incidentes de disponibilidad. FastAPI solo se justificaría si aparecen consultas parametrizadas sobre millones de filas, autenticación o pronóstico bajo demanda; ninguno es requisito de E4.
- **Contrato de datos:** el pipeline añade una etapa `exportar-web` que escribe `web/data/*.json` y `*.geojson` (series, rankings, pronósticos con intervalos, multivariado, mapas con rangos suprimidos, estado de calidad, metadatos con hash y fecha de corte). Cada archivo con versión de esquema y prueba que lo valide; tamaños objetivo < 1 MB por archivo.
- **Stack:** React + TypeScript + Vite + Tailwind + shadcn/ui + **Apache ECharts** (series, barras, calor, dispersión: cubre las visualizaciones previstas) + **MapLibre GL** (mapas coropléticos de AGEB). Todas viables. **Reserva sobre MapLibre:** necesita un mapa base; el uso intensivo de los mosaicos públicos de OpenStreetMap está restringido por su política, así que se recomienda **no usar mapa base** (los polígonos AGEB bastan) o alojar mosaicos propios; no verificado aquí qué proveedor gratuito conviene.
- **Streamlit actual:** se conserva sin cambios como respaldo y ruta de la demo.
- **Pruebas:** validación de esquemas JSON en el CI de Python (ya existe) y pruebas de humo de la aplicación compilada (carga sin errores en las ocho secciones).

### Alojamiento (solo lo verificado)
| Opción | Qué ofrece | Límites verificados | Adecuación |
|---|---|---|---|
| **GitHub Pages** (mismo repositorio, despliegue con Actions) | Sitio estático gratuito en repositorio público | Sitio ≤ 1 GB; ancho de banda blando de 100 GB/mes; despliegues ≤ 10 min ([documentación de GitHub](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)) | **Recomendada**: sin cuentas nuevas, mismo CI, cero servidores |
| **Cloudflare Pages** | Estático con CDN, dominio propio | Plan gratuito: 500 compilaciones/mes, 20,000 archivos, 25 MiB por archivo, ancho de banda y peticiones estáticas sin límite ([documentación de Cloudflare](https://developers.cloudflare.com/pages/platform/limits)) | Alternativa si se quiere dominio propio y CDN |
| **Streamlit Community Cloud** (actual) | Hospeda la app Python | Actualiza en caliente sin reiniciar el proceso (causa del fallo del 1-dic, corregida) | Se mantiene como respaldo |
| **Infraestructura propia** (equipo/VPS con túnel) | Control total | No verificado aquí; **introduce el riesgo de disponibilidad** que justo medimos | No recomendada antes de E4 |
| Netlify, Vercel | Estático con previsualizaciones | **No verificado** en esta revisión | Solo si se necesita algo que Pages no da |

## B6. Navegación propuesta (con qué dato se alimenta cada sección)
1. **Panorama turístico** (resumen ejecutivo, indicadores clave, pronóstico) — hoy.
2. **Demanda y comportamiento** (estacionalidad, estadía, residentes/no residentes, COVID) — hoy.
3. **Inteligencia territorial** (mapa de AGEB con oferta, concentración) — hoy, con privacidad.
4. **Ecosistema económico turístico** (restaurantes, agencias, transporte, cultura) — requiere DENUE ampliado (B4).
5. **Comparador de destinos** (64 destinos de la plata, ranking, perfiles) — hoy con la plata; requiere publicar un oro por destino.
6. **Inteligencia predictiva** (pronóstico con intervalos, errores históricos) — hoy.
7. **Laboratorio analítico** (PCA, MANOVA, experimento, supuestos) — hoy.
8. **Transparencia y confianza** (calidad, disponibilidad, linaje, licencias, límites, Sello) — hoy; **incluye la verdad sobre el 43.75 %**.

## B7. Identidad visual (propuesta, para aprobar)
Fondos claros arena (`#F6F1E7`, `#FBF8F2`); **azul profundo** como color de texto y de estructura (`#0B2A4A`); **turquesa** como acento de datos (`#1597A5`) y un segundo acento cálido para alertas y pronóstico (`#D9822B`); neutros cálidos. Tipografía sans humanista (por ejemplo, una familia gratuita de texto y una numérica de cifras tabulares). Principios: pronósticos siempre con trazo discontinuo y franja de incertidumbre, observaciones en trazo continuo; el Sello y las limitaciones visibles, no escondidos; sin degradados decorativos ni «dashboards genéricos» de tarjetas idénticas; mapas sin mapa base ruidoso; contraste AA comprobado. Inspiración: franja costera (mar, espuma, arena), sin ilustraciones recargadas.

## B8. Visualizaciones para público no especialista
Calendario de calor de ocupación por mes y año; serie con pronóstico y franja («qué tan seguro estamos»); gráfica de pendiente 2019→2024 por destino; ranking con el destino resaltado y el resto en gris; mapa de AGEB con rangos y leyenda en palabras; mapa de componentes con «cómo leer los ejes» (ya existe en Streamlit); panel de salud de datos con semáforo y fecha; «línea del tiempo de confianza» (captura → puerta de calidad → publicación). Cada gráfica con una frase de lectura y un «límite de esta cifra».

## B9. Relaciones y hallazgos hoy poco aprovechados
Comparación Manzanillo–destinos (la plata los tiene todos); recuperación post-COVID por destino; concentración territorial de la oferta; mezcla de tamaños; tendencias de crecimiento de cuartos frente a ocupación; relación entre estadía y ocupación; evolución del peso de la demanda extranjera. Todo **por calcular y versionar**: hoy solo hay cifras exploratorias (B2).

## B10. Viabilidad por plazo
| Plazo | Entra | No entra |
|---|---|---|
| **Demo Day, 2-dic** | Tablero Streamlit corregido y verificado; lazo captura → calidad → tablero; guion y video de respaldo | Cualquier migración a React; DENUE ampliado |
| **Entrega, 4-dic** | Reportes, relatoría, modelo de negocio, video; **comparador de destinos como mejora del Streamlit** si hay tiempo; MVP estático de React solo como **vista adicional** en rama aparte, sin sustituir nada | Ampliación completa de DENUE; modelo de escenarios |
| **Evolución posterior** | React completo con las 8 secciones, `exportar-web`, DENUE ampliado semanal, comparador de 64 destinos, fuentes de precios | — |

## B11. Riesgos de migrar a React
Actualización automática de datos (hoy el oro no se regenera con cada captura: exige el lazo de A3); **reproducibilidad** (el build debe fijarse con `package-lock` y ejecutarse en el CI); **privacidad** (exportar solo agregados ya suprimidos; revisión de cada JSON); **seguridad** (dependencias de npm: auditoría con `npm audit` y fijado de versiones, igual que `pip-audit`); **demo en vivo** (un sitio estático es más estable que Streamlit, pero cualquier cambio de último minuto es riesgo); **doble mantenimiento** durante la transición; el **tiempo** disponible antes del 2-dic es insuficiente.

---
# C. Plan integrado y decisiones

## C1. Prioridades
- **Antes del Demo Day (hoy y mañana temprano):** verificación pública del tablero; lazo captura → calidad → tablero con prueba; elegir tres hallazgos; guion del pitch; video de respaldo; guía de preguntas cruzadas; lista de verificación pre-demo.
- **Para el 4-dic:** reporte de inteligencia (2 págs.), reporte técnico, relatoría final con reflexiones individuales, modelo de negocio con costos reales, video de 2 min, `ENTREGA.md`, `e4`.
- **En paralelo sin tocar lo oficial:** inventario y contrato de datos web (`web/data`), comparador de destinos sobre la plata, un piloto de DENUE ampliado limitado, prototipo estático de React en rama aparte.

## C2. Riesgos y dependencias
Tiempo (< 24 h al Demo Day); estabilidad de la captura (no se altera); un merge tardío que rompa el tablero (congelar `main`); disponibilidad del Sello (**no** se declara); reflexiones y aprobaciones personales (no se redactan por nadie); cliente real (no se inventa); el despliegue público de Streamlit se actualiza en caliente (la corrección ya está en `main`).

## C3. Decisiones que requieren su autorización
- **D1.** Confirmar que el **tablero oficial de la demo es el Streamlit** (corregido) y que React es una línea paralela sin sustituirlo.
- **D2.** Elegir los **tres hallazgos** del reporte de inteligencia entre los candidatos de B2/B3 (propongo: posición de Manzanillo entre 63 destinos y 19 de playa; recuperación post-COVID; estacionalidad y pronóstico 2025 con su margen).
- **D3.** Autorizar el flujo `actualizar-datos` (cierra el lazo de la demo) y su prueba.
- **D4.** Modelo de negocio: cliente objetivo preferido (asociación o dependencia de turismo, hoteleros individuales) y política de precios por verificar con costos reales.
- **D5.** Intentar el **bono de cliente real** solo si existe una persona del sector dispuesta (por ejemplo, la entrevistada en E0); la carta o el video debe ser real y suyo.
- **D6.** Ampliación de DENUE: piloto limitado (561510/561520) o diferirlo; **no versionar coordenadas del bronce ampliado**.
- **D7.** Herramienta para las diapositivas (PowerPoint o Google Slides por ustedes; yo preparo el guion y el contenido).
- **D8.** Reparto de responsables propuesto en A1.
- **D9.** Congelar `main` el 2-dic (sin merges salvo emergencia).

## C4. Registro PSP y uso de IA
Se abren filas `[E4]` en los CSV de cada integrante solo con actividades reales o estimaciones que cada una confirme; el PSP de B no lo toca A. El uso de IA generativa se declara en la relatoría final y en la ficha, como exige el PDF.
