<!-- Fuente editable de docs/reporte-final.pdf. Se regenera con: python docs/reporte-final/construir.py (ver README.md de esta carpeta). -->

# Resumen ejecutivo

El **Observatorio Turístico Colima-Manzanillo** responde con datos oficiales y verificables una pregunta de negocio concreta: cómo ha evolucionado la ocupación hotelera de Manzanillo, qué patrón estacional tiene y con qué error puede pronosticarse, para que hoteleros, asociaciones y dependencias de turismo planeen personal, compras y promociones.

- **Qué se construyó.** Un pipeline automático (captura diaria del DENUE → puerta de calidad → capas bronce, plata y oro → agregado por AGEB → datos web → publicación) que opera sin intervención en GitHub Actions; una plataforma web pública en React con dos paneles (Comercial y Analítico) y modo claro y oscuro; un tablero de respaldo en Streamlit con el mismo cálculo del Sello; laboratorio estadístico reproducible; y un sistema de calidad con CI, pruebas, auditoría cruzada y registros PSP.
- **Tres hallazgos validados** (datos observados hasta 2024): Manzanillo ocupó 54.7 de cada 100 cuartos en 2024, lugar 30 de 63 destinos; su ocupación subió 8.3 puntos desde 2019, pero 2.6 de ellos se deben a una menor oferta de cuartos; septiembre es el mes bajo (43.3 %). Cada uno con su intervalo de 95 % (Anexo T).
- **Validación en producción.** La cadena completa se comprobó con oro nuevo el 2026-12-04: captura programada 47428923010 → `actualizar-datos` 47429270427 (con la corrección de `agebs` del PR #48) → despliegue `web` 47429576803, todo en verde (§20).
- **Estado del Sello TDL: no obtenido.** Cinco de seis criterios cumplen o cumplen en parte; la disponibilidad de la captura es de 43.75 % en 14 días (7 de 16) frente a 95 %, por siete capturas perdidas del 23 al 29 de noviembre por un defecto propio ya corregido. La fecha 2026-12-14 es un escenario, no un resultado (§16).
- **Modelo de negocio.** Hoy la infraestructura cuesta $0 (servicios gratuitos); el costo real es el tiempo humano. Hay interés exploratorio de una persona del sector que vio una versión demo, sin carta, video, venta ni precio validado (§21).
- **Límites declarados.** Sin tarifas ni cuartos por establecimiento; DataTur termina en 2024 (autorizado por el profesor) y lo posterior es pronóstico histórico; la reproducibilidad la verificó una integrante en otro equipo, no un tercero ajeno.

**Cómo leer este documento.** La Parte I (capítulos 1 a 26) es el reporte ejecutivo: resume cada tema con sus cifras y remite al anexo que contiene el documento técnico completo. La Parte II (anexos A a Y) reproduce íntegros los documentos técnicos validados durante E0 a E4, tal como están en el repositorio. Los enlaces llevan al repositorio público en GitHub.

Tabla: Identificación del proyecto

| Campo | Valor |
|---|---|
| Proyecto | Observatorio Turístico Colima-Manzanillo (Trusted Data Lab, Proyecto Integrador) |
| Integrantes | Leslie Valadez Macías (A, `Leslie581`; Ingeniería de Datos y Calidad) y Eimy Melissa Urbina Meza (B, `eimymuz`; Análisis Estadístico) |
| Materias | Ingeniería de Datos · Análisis Estadístico · Calidad en los Sistemas de Información |
| Repositorio | <https://github.com/Leslie581/tdl-turistico-colima> (etiqueta de entrega `e4`) |
| Plataforma web | <https://leslie581.github.io/tdl-turistico-colima/> |
| Tablero de respaldo | <https://tdl-turistico-colima.streamlit.app> |
| Corte de este reporte | 2026-12-04 · `main` `7ec9a8f` · DataTur hasta 2024-12 · DENUE al 2026-12-04 |

# 1. Fundamentación, problemática y objetivos

**Problemática.** Las cifras turísticas públicas de Colima existen, pero están dispersas (Secretaría de Turismo, INEGI, Gobierno del Estado), con cambios de marco (2017), la ruptura del COVID (2020-03 a 2021-06) y sin una medida de su confiabilidad. Un gerente que quiere saber si un mes fue «bueno» no tiene una referencia comparable ni un pronóstico con su margen de error.

**Pregunta central (E0).** ¿Cómo ha evolucionado la ocupación hotelera de Manzanillo entre 2016 y 2024, qué patrón estacional tiene y con qué error puede pronosticarse la de los siguientes 12 meses, de modo que propietarios, administradores, gerentes e inversionistas hoteleros cuenten con una referencia confiable del mercado local? Es descriptiva y predictiva; no causal ni de precios.

**Objetivos.** (1) Construir un pipeline reproducible con puerta de calidad sobre fuentes oficiales; (2) pronosticar la ocupación con su incertidumbre y compararla con una referencia simple; (3) contrastar destinos y grupos con métodos multivariados que cumplan sus supuestos; (4) operar un sistema de calidad medible (CI, auditoría, PSP, ISO/IEC 25010 y 25012) y publicar un observatorio que se actualice solo.

**Preguntas analíticas por etapa.** E1: pronóstico de 12 meses con intervalo; E2: experimento controlado sobre el propio extractor (ruta de ingeniería); E3: ¿los subtipos de centros de playa se distinguen por su perfil de ocupación y demanda? (PCA y MANOVA). **Preguntas de negocio (E4):** de 27, 25 se responden con datos reales (la 25 como escenario de estrés), la 16 en parte y la 17 queda pendiente por falta de una fuente oficial de tarifas ([`cobertura-preguntas-negocio.md`](../E4/cobertura-preguntas-negocio.md)). Propuesta completa: Anexo A.

# 2. Arquitectura y flujo de datos

![Figura: Arquitectura y flujo de datos del observatorio. Fuentes oficiales, captura automática, puerta de calidad, capas bronce/plata/oro, flujo actualizar-datos y publicación en GitHub Pages y Streamlit.](figuras/arquitectura.svg)

Capas **bronce** (copia intacta de cada respuesta con su hash SHA-256), **plata** (limpia y tipada; no se versiona, se regenera) y **oro** (agregados publicados). Tres flujos de GitHub Actions encadenados: `captura-diaria-denue` (programado y manual) → `actualizar-datos` (trabajos `actualizar`, `agebs`, `web-datos`, `alerta`; disparado por `workflow_run`) → `web` (compila y despliega React a GitHub Pages). La captura y la actualización comparten el grupo de concurrencia `captura-denue` sin cancelación, para que nunca escriban a la vez. Si una puerta falla, `pipeline.publicar` restaura plata, oro y cuarentena y se conserva la última publicación válida; el trabajo `alerta` abre o actualiza un issue. Detalle: Anexo C (pipeline), Anexo P (automatización) y Anexo Q (plataforma web).

# 3. Fuentes, licencias, ética y legalidad

Tabla: Fuentes de datos

| Fuente | Institución | Cobertura | Acceso y licencia |
|---|---|---|---|
| DataTur Base70 | SECTUR | 64 destinos, mensual, 2016–2024 | Descarga pública; CC BY 4.0. Histórico hasta 2024 autorizado por el profesor |
| DENUE | INEGI | Establecimientos de hospedaje y servicios de Manzanillo y Colima (134 de hospedaje en Manzanillo) | API con token gratuito (no versionado); términos de libre uso del INEGI |
| Marco Geoestadístico | INEGI | AGEB urbanas de Manzanillo | Términos de libre uso del INEGI |
| Anuario Estadístico y Geográfico de Colima 2022 | INEGI y Gobierno del Estado | Cuartos por municipio, tipo y categoría (corte 2021) | Términos de libre uso |

Ética y privacidad: no se publican establecimientos individuales en los agregados; las celdas con menos de tres establecimientos se publican como rango con supresión complementaria (RNF-PRI-03); el riesgo residual del bronce se aceptó y documentó. Licencia del dataset publicado: [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md); código bajo MIT. Detalle: Anexo B (fuentes, ética y licencias) y Anexo S (ficha técnica del dataset).

# 4. Captura, limpieza, integración, capas, diccionario y linaje

Reglas por fila con identificador (R-D01 a R-D08 para DataTur, R-E01 a R-E07 para DENUE), cuarentena con motivo y la exigencia `leídos = aceptados + rechazados`. Los faltantes se marcan y no se imputan; los atípicos llevan marcas diagnósticas y no se eliminan. El **contrato de datos** (Anexo D) es el diccionario: columnas, tipos, unidades, reglas y derivaciones de cada capa. El **linaje** se conserva con el hash SHA-256 de cada archivo de bronce, el registro de procedencia y la columna de origen en plata y oro; la plataforma muestra el linaje con sus huellas en la sección Transparencia. Transformaciones: Anexo E. **Límite:** las reglas con 0 rechazos reales solo se probaron con datos sintéticos.

# 5. Puertas de calidad, CI y supuestos estadísticos

- **Puerta de calidad** en cada ejecución del pipeline: si no deja una salida confiable, termina con código 2 y no publica.
- **CI** (`ci.yml`) en cada push y pull request: `ruff`, `pytest` con cobertura mínima de 75 %, `pip-audit` de dependencias, `gitleaks` (secretos), bloqueo del tablero y, para la web, `eslint`, `vitest`, compilación y prueba de humo. Al corte: **723 pruebas de Python** pasan (6 omitidas) en el entorno del proyecto; cobertura de `pipeline` y `extractores` medida por B en un clon limpio el 2026-11-30: 87 %.
- **Supuestos estadísticos** junto a cada resultado (capítulos 6 a 8): normalidad, homocedasticidad, independencia, autocorrelación de residuos, potencia y tamaño de muestra.

# 6. Series de tiempo, pronóstico, selección de modelos y residuos

Se compararon los cuatro modelos obligatorios (SES, Holt, Holt-Winters y SARIMA) con un criterio fijado **antes** de comparar: menor RMSE en 2024 (entrenando con 2016–2023), residuos sin autocorrelación (Ljung-Box al 5 % en los rezagos 12 y 24) y, en empate, menor MAE y menos parámetros. **Elegido: SARIMA(1,1,1)(0,1,1)₁₂ con indicadora de COVID**, con RMSE de 2.64 puntos frente a 2.75 del método ingenuo estacional; no lo supera en MAE ni MAPE, y así se reporta.

Tabla: Diagnóstico de residuos del modelo elegido (83 residuos de entrenamiento, 2017-02 a 2023-12)

| Prueba | Resultado | Lectura |
|---|---|---|
| Ljung-Box (rezagos 12 y 24) | p = 0.273 y 0.685 | Sin autocorrelación remanente |
| ARCH-LM (12 rezagos) | p = 0.976 | Sin heterocedasticidad condicional |
| Levene, primera frente a segunda mitad | p = 0.505 | Varianza estable |
| Jarque-Bera | p < 0.001 | No normales (2020-04, 2017-04, 2021-07); los intervalos se complementan con bootstrap |

La descomposición STL de E4 da una fuerza estacional de 0.27 con todos los meses y 0.84 sin los de COVID: el periodo analizado cambia la conclusión. **El pronóstico es histórico, generado con datos hasta 2024; no es una predicción respecto de hoy.** Detalle: Anexo F.

![Figura: Pronóstico histórico en la plataforma web, con su franja de incertidumbre y el rótulo de datos hasta 2024 (captura del 3 de diciembre).](figuras/react-pronostico.jpg)

# 7. Diseño de experimentos, ANOVA, interacciones y confirmación

Experimento controlado sobre el propio extractor (ruta de ingeniería; nunca sobre un sitio ajeno).

- **Factorial 2³** (procesos 1/4, analizador json/orjson, formato CSV/Parquet), 8 tratamientos × 2 réplicas en dos bloques (16 corridas, semilla 20261113): R² = 0.555 y **ningún término significativo al 5 %**; normalidad de residuos sin indicios en contra (Shapiro-Wilk p = 0.994), pero **varianzas heterogéneas según el número de procesos** (Brown-Forsythe p = 0.0008: varianza 3.61 con 1 proceso frente a 0.58 con 4). En E2 se trató comparando el modelo principal con log(tiempo), 1/tiempo, mínimos cuadrados ponderados con varianza por nivel de procesos y permutación dentro de bloques (20,000): ningún término es significativo al 5 % con ningún método (la permutación no supone normalidad, aunque la heterogeneidad debilita su supuesto de intercambiabilidad). El diseño solo detecta efectos mayores de 2.42 s, y para 80 % de potencia harían falta 3.34 s: no tenía potencia para efectos del tamaño observado. Las líneas de la interacción AB se cruzan, pero p = 0.39.
- **Confirmación** preestablecida (12 corridas, T1 frente a T8): diferencia de 3.854 s (mejora de 36.8 %), IC 95 % [0.51, 7.19] s, Welch unilateral p = 0.0143.
- **Diseño de dos factores 3×2** (carga × procesos, 24 corridas): la carga y los procesos **interactúan** (p = 0.0002, η² parcial = 0.67); 4 procesos empeoran el tiempo con cargas bajas y empatan con 10×. Robusto con log(t), HC3 y bloqueo de la deriva temporal.
- Comparación teórica de un 2⁴ completo frente a un 2⁴⁻¹ fraccionado (matrices sin mediciones).

Detalle: Anexo G (experimento y ANOVA 2³ con confirmación), Anexo H (3×2) y Anexo I (completo frente a fraccionado).

# 8. PCA, MANOVA, supuestos e interpretación de negocio

Dos unidades de análisis distintas: el **PCA** usa las **171 observaciones centro-año** (19 centros de playa × 9 años, siete variables estandarizadas), y la **MANOVA** usa las **medias de los 19 centros** (5, 7 y 7 por tipo) con **cuatro respuestas** (ocupación, estadía, llegadas por cuarto y % de no residentes), porque hacerla con las 171 filas sería pseudorreplicación. PCA: PC1 42.7 %, PC2 25.4 %, PC3 15.4 %. MANOVA por tipo de centro: Wilks 0.434 (p = 0.150), permutación p = 0.151. Mardia **rechaza** la normalidad multivariada en las 171 observaciones (7 variables y 4 respuestas) pero **no la rechaza** en los residuos de las 19 medias (asimetría p = 0.63, curtosis p = 0.21, con muy poca potencia); la M de Box es poco fiable, por eso se reporta también la prueba por permutación. **Interpretación de negocio:** no se detecta diferencia entre los tipos de centro de playa; eso no prueba que sean iguales (potencia baja con 19 centros), así que un hotelero no debe elegir su referencia solo por el tipo de centro, sino por el perfil observado (comparador de la plataforma). Detalle: Anexo J.

# 9. Sistema SQA, IEEE 730, ISO/IEC 25010 y 25012

- **Plan SQA** con la estructura de IEEE 730 adaptada: propósito y alcance, roles, estándares y métricas, revisiones y auditorías, pruebas, reporte de problemas y acciones correctivas, herramientas, control de versiones y riesgos; cada control se marca implementado, parcial o pendiente (Anexo K).
- **ISO/IEC 25010** (producto): una métrica por cada una de las ocho características, medida con `pipeline/medicion_iso.py` y calificada por nivel de evidencia (comprobada, parcial, no evaluada) (Anexo L).
- **ISO/IEC 25012** (datos, sobre la capa oro): completitud, exactitud, consistencia, credibilidad, actualidad y demás; completitud de 100 % de las celdas y 108 de 108 periodos de DataTur (Anexo M).

# 10. Seguridad, respaldo y privacidad

`gitleaks` sin hallazgos en el historial y automático en el CI; `pip-audit` de dependencias en el CI; el token del INEGI vive solo como secreto del repositorio y en `.env` local (nunca versionado); la captura empuja con una llave de despliegue de alcance mínimo (`CAPTURA_DEPLOY_KEY`) y el token de Actions solo lee; el bronce es el respaldo inmutable con hash y se puede reconstruir plata y oro desde él; privacidad por agregación y supresión (capítulo 3). Detalle: Anexo N.

# 11. Auditoría cruzada, hallazgos y correcciones

Auditoría cruzada recibida y realizada en E2, con seguimiento en E3: **0 hallazgos críticos abiertos**; abiertos 1 mayor (AC-E2-02, disponibilidad) y 1 menor (INT-E2-04); cerrados AC-E2-03, INT-E2-01 e INT-E2-03; cerrados con limitación AC-E2-01, AC-E2-04, INT-E2-02 e INT-E2-05. El equipo auditor no ha revalidado ni respondido. Detalle: Anexo O.

# 12. MoProSoft, CMMI, PSP y tendencias

Autoevaluación (no EvalProSoft ni SCAMPI) de MoProSoft y CMMI para un equipo de dos personas, declarando lo que no aplica; retrospectiva PSP de E0 a E3 con la distinción entre tiempo medido (mayormente B) y estimación retrospectiva (A); tendencia aplicada: **DataOps y observabilidad de datos** (frescura, volumen, distribución, esquema y linaje), elegida porque el incidente más caro fue una falla silenciosa. **PSP de E4:** actividades y defectos con evidencia recuperados en [`calidad/e4/`](../../calidad/e4/README.md); las duraciones las confirma cada integrante (pendiente, capítulo 24). Detalle: Anexo R (modelos de proceso, tendencias y retrospectiva PSP).

# 13. Optimización medida antes y después

Se midió con 15 repeticiones por versión: una regla aislada bajó su tiempo 92.8 %, pero la mejora del proceso completo fue de **2.2 %**. Es pequeña y se declara así. Detalle: Anexo R, sección de optimización ([`optimizacion.md`](../E3/optimizacion.md)).

# 14. Resultados de inteligencia, incertidumbre y recomendaciones

Tabla: Hallazgos del reporte de inteligencia (datos observados hasta 2024)

| Hallazgo | Cifra y margen | Recomendación | Lo que no se puede afirmar |
|---|---|---|---|
| Manzanillo a media tabla | 54.7 % en 2024; lugar 30 de 63 (margen 24 a 32); 3.2 puntos bajo la mediana de playa | Fijar metas contra destinos de playa comparables, no contra el promedio nacional | Desempeño de un hotel individual |
| Recuperación con menos oferta | +8.3 puntos desde 2019; 2.6 por menor oferta de cuartos | Leer la ocupación junto con la oferta antes de invertir o ampliar | Que haya más turistas en la misma proporción |
| Septiembre, el mes bajo | 43.3 %, 9.4 puntos bajo el promedio | Planear personal, mantenimiento y promociones para septiembre | Causas del valle; tarifas |

El reporte de inteligencia de dos páginas es un entregable independiente ([`reporte-inteligencia.pdf`](../E4/evidencia/reporte-inteligencia.pdf)); aquí se reproduce como Anexo T junto con la validación de los hallazgos.

# 15. El observatorio: plataforma web y tablero de respaldo

La plataforma React es la vista principal: ocho secciones (Panorama o Resumen ejecutivo, Demanda, Comparador de 63 destinos, Inteligencia territorial, Ecosistema económico, Pronósticos, Laboratorio analítico y Transparencia), dos paneles (Comercial, lectura ejecutiva; Analítico, exploración completa con metodología) y modo claro y oscuro. Lee 19 archivos JSON con el contrato 1.4.0 ([`web/CONTRATO.md`](../../web/CONTRATO.md)). El tablero de Streamlit es el respaldo y usa el mismo cálculo del Sello (`pipeline/sello.py`), por lo que ambos muestran la misma cifra. Manual de usuario: [`manual-usuario.pdf`](../E4/evidencia/manual-usuario.pdf). Detalle técnico: Anexo Q.

![Figura: Plataforma web publicada, panel Comercial en modo claro (4 de diciembre de 2026).](figuras/react-comercial.jpg)

![Figura: Panel Analítico: nombres técnicos de las secciones e inclusión del Laboratorio analítico.](figuras/react-analitico.jpg)

![Figura: Modo oscuro de la misma pantalla.](figuras/react-oscuro.jpg)

![Figura: «Oportunidades que sugieren los datos» (solo en el panel Comercial): cada tarjeta parte de un dato observado y se rotula como interpretación.](figuras/react-oportunidades.jpg)

![Figura: Inteligencia territorial: oferta de hospedaje agregada por AGEB, sin establecimientos individuales (captura del 3 de diciembre).](figuras/react-territorio.jpg)

![Figura: Tablero de respaldo en Streamlit (versión del repositorio al 4 de diciembre de 2026, ejecutado en local).](figuras/streamlit.jpg)

# 16. Estado real de los seis criterios del Sello TDL

Tabla: Criterios del Sello TDL al corte del 2026-12-04 (misma cifra en la web y en Streamlit)

| # | Criterio | Umbral | Medición | Estado |
|---|---|---|---|---|
| 1 | Disponibilidad medida de la captura | 95 % en los últimos 14 días | 43.75 % (7 de 16, del 21-nov al 4-dic); 66.67 % acumulada (20 de 30); 5 de 7 desde la reparación | **No cumple** |
| 2 | Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas no nulas | Cumple |
| 3 | Cobertura de pruebas automáticas | 60 % | 87 % de `pipeline` y `extractores`, medido por B en un clon limpio el 2026-11-30; el CI exige 75 % | Cumple |
| 4 | Secretos expuestos | 0 | 0 hallazgos de gitleaks en el CI | Cumple |
| 5 | Hallazgos críticos de auditoría abiertos | 0 | 0 críticos; un mayor (AC-E2-02) abierto | Cumple |
| 6 | Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Verificada por B, no por un tercero ajeno | Parcial |

**El Sello TDL no está obtenido.** Bajo el escenario de una captura programada exitosa por día sin fallos, la ventana llegaría a 95 % el 2026-12-14: es un escenario, no una garantía. Detalle: Anexo U.

![Figura: Seguimiento del Sello en la plataforma (corte del 4 de diciembre de 2026).](figuras/react-sello.jpg)

![Figura: Evolución diaria de la disponibilidad real y escenario rotulado frente al objetivo de 95 %.](figuras/react-sello-evolucion.jpg)

# 17. Instalación reproducible desde un repositorio recién clonado

Requisitos: Git, **Python 3.13** y, para la plataforma web, **Node.js 22 o superior** (el CI usa Node 24). Los comandos son los del CI. En Linux o macOS se usa `.venv/bin/python` en lugar de `.\.venv\Scripts\python.exe`.

```
git clone https://github.com/Leslie581/tdl-turistico-colima
cd tdl-turistico-colima
git checkout e4
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-lab.txt -r requirements-dev.txt -r tablero/requirements.txt
```

Tabla: Archivos de dependencias (versiones fijadas)

| Archivo | Contenido |
|---|---|
| `requirements.txt` | Pipeline y captura (pandas, requests y demás), versiones exactas |
| `requirements-lab.txt` | Laboratorio estadístico y geoespacial (statsmodels, scipy, matplotlib, geopandas…) |
| `requirements-dev.txt` | ruff, pip-audit y herramientas del CI |
| `tablero/requirements.txt` y `tablero/requirements.lock.txt` | Streamlit; el segundo con hashes (`pip install --require-hashes`) |
| `web/package.json` y `web/package-lock.json` | React, Vite y TypeScript (`npm ci`) |

# 18. Operación: comandos reales

Tabla: Comandos de operación (los mismos que ejecutan los flujos de GitHub Actions)

| Propósito | Comando |
|---|---|
| Pipeline completo bronce → plata → oro | `python -m pipeline.ejecutar` |
| Publicar con puerta de calidad y restauración | `python -m pipeline.publicar --geoespacial no` (o `si` para el agregado por AGEB) |
| Verificar el oro versionado | `python -m pipeline.verificar_oro` |
| Verificar integridad, histórico y privacidad | `python -m pipeline.verificar_e0 --solo historico --solo integridad --solo privacidad --exigir-datos` |
| Exportar los JSON de la plataforma | `python -m pipeline.exportar_web --salida web/public/data` |
| Captura real del DENUE (requiere `INEGI_TOKEN` y `TDL_CONTACTO` en `.env`) | `python -m extractores.captura_denue` (repetirla el mismo día no consulta la API; `--forzar` la repite) |
| Laboratorio: pronósticos y hallazgos | `python -m laboratorio.pronosticos.ejecutar --fuente oro` · `python -m laboratorio.hallazgos.calcular` |
| Calidad | `python -m ruff check .` · `python -m pytest -q` (con `--cov` y `--cov-fail-under=75` como en el CI) |
| Tablero de respaldo (<http://localhost:8501>) | `python -m streamlit run tablero/streamlit_app.py` |
| Plataforma web | `npm --prefix web ci` · `npm --prefix web run build` · `npm --prefix web test` · `npm --prefix web run preview` |

Configuración: solo `INEGI_TOKEN` y `TDL_CONTACTO` (plantilla en `.env.example`); `.env` nunca se versiona. En GitHub: secretos `INEGI_TOKEN`, `TDL_CONTACTO` y `CAPTURA_DEPLOY_KEY`; variable `PAGES_AUTO` para el despliegue automático. Nota: volver a ejecutar el laboratorio en otro equipo cambia resultados en el 5.º o 6.º decimal (tolerancia declarada 1e-2). Más detalle: [`README.md`](../../README.md) y Anexo C.

# 19. Automatización, horarios, recuperación de fallos y mantenimiento

Tabla: Flujos de GitHub Actions

| Flujo | Disparador | Qué hace |
|---|---|---|
| `captura-diaria-denue` | Programado a las 13:17 y 19:17 UTC (07:17 y 13:17 hora de Colima, UTC-6) y manual | Captura el DENUE a bronce y bitácora; una segunda captura el mismo día queda `omitida_duplicada` |
| `actualizar-datos` | Al terminar la captura (`workflow_run`) y manual | `actualizar` (plata y oro), `agebs` (agregado por AGEB), `web-datos` (JSON), `alerta` (issue si falla) |
| `web` | Tras `actualizar-datos` (con `PAGES_AUTO`) y manual | Compila React y despliega a GitHub Pages; un push a `main` solo compila |
| `ci` | Push y pull request | Pruebas, cobertura, auditoría de dependencias, secretos y web |

**Recuperación.** Ninguna puerta publica datos que no pasaron; `pipeline.publicar` restaura el estado anterior si algo falla y la plataforma conserva la última versión válida; el trabajo `alerta` abre o actualiza un issue con la ejecución fallida; una captura perdida no se recupera ni se rellena (cuenta en la disponibilidad). **Retrasos de GitHub:** los eventos programados se han registrado con retrasos de 2.5 h hasta 16 h y algunos días no se crean; por eso existe la captura de respaldo de las 13:17. **Mantenimiento:** dependencias fijadas y auditadas en el CI; el contrato de datos versionado (cambios incompatibles se acuerdan antes); los incidentes se documentan con número de defecto. Detalle: Anexo P.

# 20. Validación en producción del PR #48

Del 1 al 3 de diciembre, los días con oro nuevo, el trabajo `agebs` falló en `git pull --rebase` porque partía del commit que disparó el flujo y regeneraba el oro que `actualizar` ya había confirmado (ejecuciones 46731432829, 46875159352 y 47144022002). El PR #48 hizo que `agebs` parta de la punta de la rama (`ref: github.ref_name`) y agregó una guarda que detiene el trabajo, sin descartar nada, si queda un archivo versionado modificado; tiene prueba de regresión en [`tests/test_actualizar_datos_workflow.py`](../../tests/test_actualizar_datos_workflow.py).

Tabla: Cadena automática del 2026-12-04 que comprueba la corrección con oro nuevo

| Ejecución | Evento | Resultado | Commits |
|---|---|---|---|
| Captura n.º 44 · [47428923010](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47428923010) | `schedule`, 21:28 UTC (15:28 local) | Éxito; 134 de 134 registros válidos | `a6b69fe` (bronce) |
| `actualizar-datos` n.º 12 · [47429270427](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429270427) | `workflow_run` | `actualizar`, `agebs` y `web-datos` en verde | `7a0903f` plata y oro (oro nuevo), `317e14a` AGEB, `50e9390` JSON |
| `web` n.º 48 · [47429576803](https://github.com/Leslie581/tdl-turistico-colima/actions/runs/47429576803) | `workflow_run` | Compilación y despliegue en verde | — |

La siguiente captura programada (n.º 45, 47463499317) quedó como `omitida_duplicada` y su cadena terminó en verde sin oro nuevo. Evidencia: [`cadena-2026-12-04.md`](../E4/evidencia/cadena-2026-12-04.md) y Anexo P §8.

# 21. Modelo de negocio y sostenibilidad

- **Quién pagaría (hipótesis H1):** asociaciones hoteleras y dependencias de turismo, por convenio o suscripción a un reporte del destino; los datos abiertos se mantienen como beneficio de transparencia.
- **Costo de operar:** hoy $0 en infraestructura (GitHub Actions, GitHub Pages, Streamlit Community Cloud, APIs abiertas); el costo real es el tiempo humano. Para un servicio comercial habría que cotizar alojamiento y dominio (Pages es hosting académico).
- **Precio:** escenario ilustrativo con supuestos rotulados (10 h/mes, 150 a 400 MXN/h, margen 30 %, 3 clientes): de 650 a 1,733 MXN por cliente al mes. **No hay precio validado.**
- **Evidencia de demanda:** encuesta de E0 (1 de 9 pagaría sin condiciones; 3 con condiciones); la persona entrevistada en E0 vio una versión demo y manifestó interés en darle seguimiento, sin compromiso de pago, carta ni video.
- **Sostenibilidad:** operación automática y gratuita; el riesgo principal es la disponibilidad de la captura (programación de GitHub) y la dependencia del tiempo voluntario del equipo.

Detalle: Anexo V.

# 22. Relatoría de E0 a E4

Tabla: Resumen por etapa

| Etapa | Qué se logró | Evidencia |
|---|---|---|
| E0 | Pregunta, fuentes, captura inicial, calidad base, validación con usuarios | [`E0/ENTREGA.md`](../E0/ENTREGA.md), Anexo A |
| E1 | Pipeline con contrato de datos, pronóstico, plan SQA, seguridad, tablero | [`relatoria-E1.md`](../relatoria-E1.md), Anexo W |
| E2 | Experimento controlado, ISO/IEC 25010 y 25012, geoespacial, auditoría cruzada | [`relatoria-E2.md`](../relatoria-E2.md), Anexo W |
| E3 | Multivariado, optimización, modelos de proceso, disponibilidad y solicitud del Sello | [`relatoria-E3.md`](../relatoria-E3.md), Anexo W |
| E4 | Cadena automática completa validada en producción, plataforma React, hallazgos, modelo de negocio | [`relatoria-E4.md`](../relatoria-E4.md), Anexo X |

La relatoría final de E4 (Anexo X) integra las etapas con sus decisiones, defectos numerados y aprendizajes por materia; es también un entregable independiente.

# 23. Reflexiones individuales

Cada integrante escribe su reflexión en primera persona, sin IA; se incorporan sin cambios aquí y en la relatoría final (§6). No se redactan en nombre de nadie.

**Leslie Valadez Macías (A).** *Texto proporcionado por Leslie el 2026-12-04.*

Al inicio del proyecto imaginaba que desarrollaríamos algo útil y funcional, pero no esperaba que la obtención de los datos fuera tan complicada. Las indicaciones del proyecto establecían un enfoque muy específico; sin embargo, conforme avanzamos, encontramos la oportunidad de aprovechar la información para realizar más análisis y responder otras preguntas de interés para el sector turístico, sin perder el enfoque de nuestra variable principal.

Algo que me pareció increíble durante este proyecto fue comprender cómo podemos obtener datos, procesarlos y convertirlos en información valiosa que puede influir en la dirección de un negocio y en sus decisiones futuras. También comprendí que las tres materias están relacionadas entre sí, ya que no basta con obtener los datos y realizar análisis estadísticos, sino que debemos garantizar su calidad, confiabilidad y seguridad para que los resultados realmente sean útiles.

Una de las mayores dificultades fue mantener funcionando las capturas diarias y la automatización del pipeline. Durante el desarrollo se presentaron problemas con las ejecuciones programadas de GitHub Actions, las dependencias, la integración de cambios y la publicación de los datos. Esto me permitió comprender que desarrollar un sistema funcional no es lo mismo que mantenerlo funcionando constantemente. También aprendí la importancia de identificar las causas de los errores, documentarlos y comprobar que las soluciones funcionen en condiciones reales.

Aunque no conseguimos el Sello TDL, considero que fue una experiencia importante para comprender que la calidad no se demuestra únicamente con el resultado final, sino con la constancia y el seguimiento durante todo el desarrollo. Corregir un problema no elimina los errores anteriores, pero sí nos permite aprender de ellos y mejorar nuestros procesos.

Me siento satisfecha con la información que logramos obtener, aunque una de nuestras limitaciones fue no contar con datos más recientes de algunas fuentes. Sin embargo, de lo que más orgullosa me siento es de los análisis realizados y de cómo logramos presentarlos mediante un observatorio que permite consultar e interpretar la información desde diferentes perspectivas.

También considero que el trabajo en equipo fue fundamental. Aprendí a coordinar actividades, revisar cambios, integrar diferentes aportaciones y tomar decisiones considerando tanto el funcionamiento técnico como las necesidades de los posibles usuarios.

Si volviera a comenzar el proyecto, dedicaría más tiempo desde las primeras etapas a investigar la disponibilidad de las fuentes, establecer mecanismos de monitoreo y prevenir problemas de automatización. También buscaría desde el principio que el observatorio fuera más funcional y aprovechara mejor la información disponible, sin limitarlo únicamente al cumplimiento de los requisitos académicos.

Finalmente, este proyecto me permitió comprender que la ingeniería de datos, el análisis estadístico y la calidad de los sistemas de información pueden complementarse para desarrollar soluciones con un valor real. Más allá de entregar un proyecto escolar, me satisface haber participado en la construcción de un producto funcional que tiene posibilidades de seguir creciendo y ser utilizado por personas del sector turístico.

**Eimy Melissa Urbina Meza (B).** *Texto proporcionado por Eimy el 2026-12-04.*

Durante el desarrollo de este proyecto pude comprender cómo los conocimientos adquiridos en diferentes materias pueden complementarse para resolver una problemática real. Al principio, cada etapa parecía tener objetivos independientes, pero conforme avanzamos entendí que la obtención de datos, el análisis estadístico y la calidad son partes de un mismo proceso.

Uno de mis principales aprendizajes fue la aplicación de los métodos estadísticos en un contexto real. Trabajar con series de tiempo, diseños de experimentos y análisis multivariados me permitió comprender mejor su utilidad, más allá de resolver ejercicios en clase. También aprendí que no basta con obtener resultados numéricos, sino que es necesario interpretar lo que representan, comprobar los supuestos y reconocer las limitaciones de cada análisis.

En Ingeniería de Datos comprendí la importancia de contar con información organizada, actualizada y confiable. Cada resultado que mostramos en el observatorio depende del tratamiento previo de los datos, por lo que cualquier error durante ese proceso puede afectar las conclusiones.

Respecto a la calidad de los sistemas de información, aprendí que las pruebas, las auditorías y la documentación son necesarias durante todo el desarrollo. Los problemas que se presentaron con la automatización y el cumplimiento del Sello TDL nos permitieron identificar aspectos que debíamos mejorar y comprender la importancia de prevenir errores, en lugar de únicamente corregirlos cuando aparecen.

Una de mis principales aportaciones durante la etapa final fue el rediseño de la plataforma. Busqué que la información pudiera ser comprendida tanto por personas interesadas en conocer el comportamiento del sector turístico como por usuarios que necesitaran realizar análisis más detallados. La separación entre el panel Comercial y el Analítico permitió presentar los mismos datos de diferentes maneras, dependiendo de las necesidades del usuario.

También aprendí que la presentación de los resultados es tan importante como su procesamiento. Una gráfica puede contener información correcta, pero si sus etiquetas, explicaciones o elementos visuales no son claros, puede generar interpretaciones equivocadas.

El trabajo en equipo nos permitió complementar nuestras habilidades, distribuir responsabilidades y revisar mutuamente nuestras aportaciones. Considero que esto fue fundamental para mejorar el resultado final y detectar errores que podían pasar desapercibidos.

Si volviera a realizar este proyecto, buscaría definir desde las primeras etapas cómo se presentarían los resultados al usuario final, establecer controles de calidad más frecuentes y dedicar mayor atención a la interpretación y comunicación de los análisis.

Finalmente, considero que este proyecto fue una oportunidad para aplicar nuestros conocimientos en el desarrollo de un producto funcional. Me satisface que el resultado no se limitara a cumplir con una actividad académica, sino que se convirtiera en una herramienta con potencial para apoyar la toma de decisiones dentro del sector turístico.

# 24. Registros PSP de E4

Actividades y defectos con evidencia (fechas, PR y ejecuciones), con duraciones confirmadas por cada integrante como estimación retrospectiva rotulada. **A (Leslie):** 720 min (12 h) registrados en 20 actividades (1-dic 180, 2-dic 240, 3-dic 120, 4-dic 180), sin minutos de Demo Day. Seis defectos con 85 min de corrección dentro de esos tiempos, sin sumarse (el de `agebs`, capítulo 20, es el 1); dos defectos candidatos quedan sin registrar por falta de evidencia de participación humana. **B (Eimy):** 360 min en 12 actividades (incluye su participación en el Demo Day del 2-dic, 20 min, confirmada por ella) y 7 defectos cuya corrección va dentro de las 2 h del rediseño. **Equipo: 1,080 min (18 h) de esfuerzo humano estimado sumado entre las dos, no tiempo transcurrido; 13 defectos.** Los registros de E0 a E3 no se modifican. Ver [`calidad/e4/`](../../calidad/e4/README.md) y la retrospectiva de E0 a E3 (Anexo R).

# 25. Declaración de uso de IA generativa

Se usó Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación, capturas de pantalla y verificaciones, incluida la integración de este reporte a partir de los documentos del repositorio. Su uso no cuenta como revisión independiente; toda cifra proviene de archivos o ejecuciones verificables del repositorio. Las reflexiones individuales no se redactan con IA. El tiempo de ejecución autónoma de los agentes no se cuenta como tiempo humano en el PSP.

# 26. Conclusiones, limitaciones y trabajo futuro

**Conclusiones.** El observatorio responde su pregunta central con datos oficiales y su incertidumbre: Manzanillo está a media tabla, se recuperó con ayuda de una menor oferta y tiene un valle predecible en septiembre. El sistema se actualiza solo y la cadena completa quedó validada en producción. La calidad se mide y se muestra, incluida la que no se cumple: el Sello TDL no está obtenido por la disponibilidad de la captura.

**Limitaciones.** Sin tarifas ni cuartos por establecimiento; DataTur hasta 2024; disponibilidad por debajo del objetivo; reproducibilidad sin tercero ajeno; sin cliente ni precio validado; GitHub Pages como hosting académico; el DENUE ampliado solo cubre servicios de viaje; la pregunta de negocio 17 (tarifas) sin fuente.

**Trabajo futuro.** Sostener la captura diaria hasta cumplir la ventana de 14 días; incorporar una fuente oficial de tarifas o un convenio de datos; validar el modelo de negocio con clientes reales; pedir la reproducción a un tercero ajeno. Ver [`prioridades-e4.md`](../E4/prioridades-e4.md).

**Referencias principales.** SECTUR, DataTur Base70 (CC BY 4.0); INEGI, DENUE, Marco Geoestadístico y Anuario Estadístico y Geográfico de Colima 2022; IEEE Std 730; ISO/IEC 25010 e ISO/IEC 25012; MoProSoft (NMX-I-059-NYCE); CMMI; Hyndman y Athanasopoulos, *Forecasting: Principles and Practice*; Wang, Smith y Hyndman (2006), índices de fuerza de la descomposición; Montgomery, *Design and Analysis of Experiments*. Las referencias completas de cada análisis están en su anexo y en [`docs/fuentes/`](../fuentes/README.md).

[[ANEXOS]]
