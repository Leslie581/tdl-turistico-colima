# Relatoría final del proyecto: estructura

El PDF (p. 22) pide «la historia completa de E0 a E4, integrando las relatorías de etapa y una reflexión de cada integrante sobre las tres materias». La relatoría final está en [`docs/relatoria-E4.md`](../relatoria-E4.md) (historia redactada; reflexiones y conformidad pendientes). Este documento solo fija su estructura, el cronograma de decisiones y defectos con sus fuentes y las indicaciones de la reflexión individual. **No contiene texto de reflexión: cada integrante escribe la suya de su puño**, y la declaración de uso de IA generativa debe aparecer (PDF p. 8 y 33). El PDF limita a dos páginas la relatoría de etapa; para la final no se encontró un límite declarado (confirmar con los docentes).

## 1. Estructura propuesta
| # | Sección | Contenido | Fuente | Quién |
|---|---|---|---|---|
| 0 | Encabezado | Equipo, periodo (E0 a E4), horas de la Ciudad de México, conformidad de A y B (solo si queda registrada) | [`relatoria-E3.md`](../relatoria-E3.md) como modelo | A |
| 1 | Qué nos propusimos (todo el proyecto) | La pregunta central, el cliente y los criterios de éxito (incluido el Sello) | [`docs/E0/propuesta.md`](../E0/propuesta.md) | A |
| 2 | Qué hicimos: la historia E0 a E4 | Un párrafo por etapa con fechas, quién lo hizo y tiempo registrado; enlace a cada relatoría | [`docs/E0/ENTREGA.md`](../E0/ENTREGA.md), [`relatoria-E1.md`](../relatoria-E1.md), [`relatoria-E2.md`](../relatoria-E2.md), [`relatoria-E3.md`](../relatoria-E3.md); E4: [`relatoria-E4.md`](../relatoria-E4.md) §2 | A y B |
| 3 | Qué decidimos y por qué | Cronograma de decisiones (§2) | §2 | A y B |
| 4 | Qué salió mal y cómo lo corregimos | Cronograma de defectos (§3), con número de defecto | §3 | A y B |
| 5 | Qué aprendimos por materia | Un párrafo por materia con un ejemplo del proyecto | Las secciones 5 de las tres relatorías | A (datos y calidad), B (estadística) |
| 6 | Reflexión individual (§4) | Dos secciones, una por integrante, **sin texto aquí** | — | Cada integrante |
| 7 | Resultado final frente al objetivo | Qué se cumplió y qué no: Sello no obtenido, disponibilidad, optimización pequeña, MANOVA sin diferencia, cliente sin validar | [`docs/E3/solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md), [`docs/E3/disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md), [`modelo-negocio.md`](modelo-negocio.md) | A y B |
| 8 | Evidencias | Enlaces a commits, notebooks, tablero y entregables de E4 | Fichas de entrega | A |
| 9 | Uso de IA generativa | Herramienta y para qué, como en cada relatoría de etapa | Sección final de cada relatoría | A y B |

## 2. Cronograma de decisiones clave (cada una con su fuente)
| Etapa | Decisión | Alternativa descartada | Fuente |
|---|---|---|---|
| E0 | DataTur como base de ocupación y DENUE como segunda fuente (captura diaria en Actions); migrar del prototipo lo que sirve | Reutilizar el prototipo completo | [`docs/E0/propuesta.md`](../E0/propuesta.md), [`docs/E0/migracion.md`](../E0/migracion.md) |
| E0 | Declarar el alcance real: ocupación y estacionalidad, sin tarifas ni rentabilidad | Prometer análisis de precios | [`docs/E0/propuesta.md`](../E0/propuesta.md) §3 |
| E1 | Elegir el pronóstico por RMSE con Ljung-Box como filtro, fijado antes de comparar | Elegir por MAE (habría favorecido al ingenuo estacional) | [`relatoria-E1.md`](../relatoria-E1.md) §3, [`docs/E1/pronostico.md`](../E1/pronostico.md) §4 |
| E1 | No unir DataTur con DENUE fila a fila; marcar y no eliminar los meses de COVID; MTBF solo exploratorio | Unión forzada; excluir COVID | [`relatoria-E1.md`](../relatoria-E1.md) §3 |
| E2 | Fuente geoespacial: DENUE por AGEB, sin coordenadas ni conteos de 1 o 2 en el agregado | Publicar coordenadas | [`relatoria-E2.md`](../relatoria-E2.md) §3, [`docs/E2/geoespacial.md`](../E2/geoespacial.md) |
| E2 | Experimento con bloques por día y criterios de confirmación fijados antes; no eliminar observaciones | Quitar atípicos | [`relatoria-E2.md`](../relatoria-E2.md) §3 |
| E2 | Conservar el dictamen NO CUMPLE del objetivo O1 y añadir un indicador posterior, separado | Redefinir la ventana o excluir el fallo inicial | [`relatoria-E2.md`](../relatoria-E2.md) §3 |
| E3 | No forzar la disponibilidad ni cambiar su definición | Diluir fallos con ejecuciones manuales | [`relatoria-E3.md`](../relatoria-E3.md) §3, [`docs/E3/disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md) |
| E3 | MANOVA a nivel de centro (n = 19) con permutación | 171 filas (pseudorreplicación); modelo mixto | [`relatoria-E3.md`](../relatoria-E3.md) §3, [`docs/E3/multivariado.md`](../E3/multivariado.md) |
| E3 | Privacidad: supresión en los productos vigentes; aceptar y documentar el riesgo residual del bronce | Reescribir el historial; quitar coordenadas | [`docs/E3/decision-privacidad-residual.md`](../E3/decision-privacidad-residual.md) |
| E4 | Tablero oficial de la demo: el de Streamlit; React y el comparador como línea paralela; el Sello no se declara | Migrar a React antes del Demo Day | [`requisitos-oficiales-vs-mejoras.md`](requisitos-oficiales-vs-mejoras.md); la usuaria pidió conservar Streamlit como respaldo estable y desarrollar React como línea propia (aprobación de la propuesta de E4) |

## 3. Cronograma de defectos y hechos que salieron mal
Los números de defecto son los de cada registro individual ([A](../../calidad/defectos-integrante-a.csv), [B](../../calidad/defectos-integrante-b.csv)); no se comparan entre registros.
| Etapa | Qué salió mal | Defecto o dato | Corrección | Fuente |
|---|---|---|---|---|
| E0 | Disponibilidad medida por debajo del objetivo (83.3 %, 5 de 6, al 12-nov); entrevista con registro parcial | — | Se declaró; seguimiento en E1 | [`docs/E0/ENTREGA.md`](../E0/ENTREGA.md) |
| E1 | CI de `main` en rojo (3 de 30 ejecuciones) por una prueba del tablero que dependía de `__pycache__` | Defecto 22 de A | B la corrigió en `eb8f606` | [`relatoria-E1.md`](../relatoria-E1.md) §4 |
| E1 | Doce PR fusionados sin revisión previa; bitácora de 3.83 de 7 días y éxito 85.7 % (objetivo 95 %); la discretización supervisada no generalizó a 2024 | — | Se declaró | [`relatoria-E1.md`](../relatoria-E1.md) §4, [`docs/E1/plan_sqa.md`](../E1/plan_sqa.md) §5.1 |
| E2 | Objetivo O1 no cumplido (fallo del 10-nov sin `INEGI_TOKEN`); actualidad de DataTur, diccionario AGEB y RNF-PRI-03 incumplidos | Defectos de A 29 a 36; de B 15 a 26 | Documentados; parte cerrada en E3 | [`relatoria-E2.md`](../relatoria-E2.md) §4 |
| E3 | Siete capturas programadas perdidas (23 al 29-nov): módulos de prueba importaban `geopandas` | Defecto 37 de A | Importación condicional; conciliación con Actions y alerta | [`docs/E3/incidente-captura-2026-11.md`](../E3/incidente-captura-2026-11.md), [`relatoria-E3.md`](../relatoria-E3.md) §4 |
| E3 | Pruebas fijadas a la bitácora viva y a una cifra anterior: cada captura exitosa rompía la siguiente (ejecuciones 31 y 32) | Defectos 44 y 45 de A | Copias congeladas | [`relatoria-E3.md`](../relatoria-E3.md) §4 |
| E3 | `TDL_CONTACTO` sin definir; módulos obsoletos en el tablero público | Defectos 46 y 47 de A | Variable definida; módulos importados desde el disco (PR #41) | [`relatoria-E3.md`](../relatoria-E3.md) §4 |
| E3 | MANOVA: valores propios nulos, M de Box que sugería validez, falta de la autorización del profesor | Defectos 27 a 29 de B | PR #36 | [`relatoria-E3.md`](../relatoria-E3.md) §4 |
| E3 | Sello TDL no obtenido (43.75 % en 14 días); exactitud de estimaciones PSP no calculable (0 pares) | Hallazgo AC-E2-02 abierto | Proyección 2026-12-14 solo como escenario | [`docs/E3/solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md), [`docs/E3/retrospectiva-psp.md`](../E3/retrospectiva-psp.md) |
| E4 | La captura no actualizaba el oro mensual ni el agregado por AGEB, y la exportación de los JSON de la plataforma web no estaba conectada a la cadena; `relatoria_a_pdf.py` fallaba con rutas relativas | Sin número de defecto asignado (se numera con el PSP de E4, que confirman A y B) | Flujo `actualizar-datos` con el trabajo `web-datos` y despliegue `web`; validado en GitHub con la ejecución #4 (2026-12-02); rutas absolutas en el renderizador. Pendiente de completar: estado de la captura, demo y resultados del 2 al 4-dic | [`automatizacion-flujos.md`](automatizacion-flujos.md), [`demo-en-vivo.md`](demo-en-vivo.md) |

## 4. Reflexión individual (sin texto escrito)
Cada integrante escribe de su puño una sección propia, en primera persona; nadie la redacta por la otra ni se reutiliza texto generado. Si se usó una herramienta de IA para revisarla, se declara. Longitud sugerida: una página.

**Indicaciones comunes (por materia, con un ejemplo concreto del proyecto, no adjetivos):**
- Qué aprendí que no sabía al empezar y cómo lo comprobé.
- Qué hice mal y qué cambiaría, con el número de defecto o el documento donde consta.
- Qué parte de la otra integrante entiendo y qué todavía no.
- Qué le diría al cliente con honestidad sobre lo que este sistema no puede garantizar.

| Integrante | Sección | Preguntas guía por materia |
|---|---|---|
| **A (Leslie)** | Reflexión de A | *Ingeniería de Datos:* qué aprendí de la captura, las capas y la privacidad. *Estadística:* qué entiendo del pronóstico y del MANOVA aunque no lo hice. *Calidad:* qué enseñó la disponibilidad medida y el PSP |
| **B (Eimy)** | Reflexión de B | *Estadística:* qué aprendí del pronóstico, el experimento y el multivariado, y de sus supuestos. *Ingeniería de Datos:* qué entiendo del flujo bronce, plata y oro. *Calidad:* qué enseñó la reproducibilidad y la revisión independiente |

## 5. Condiciones de entrega
- Enlaces solo a archivos existentes en `main` (prueba `tests/test_documentos_e1.py`); las evidencias de E4 aún inexistentes, en texto plano.
- No se afirma conformidad de A o B si no está registrada.
- Cifras y fechas de la disponibilidad con su corte; el Sello no obtenido.
