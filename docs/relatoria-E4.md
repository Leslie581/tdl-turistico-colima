# Relatoría final E0 a E4 · Observatorio de Ocupación Hotelera de Colima — Manzanillo
Leslie Valadez Macías (A) y Eimy Melissa Urbina Meza (B) · 2026-11-09 a 2026-12-04 · Hora de la Ciudad de México. Integra las relatorías de etapa ([E1](relatoria-E1.md), [E2](relatoria-E2.md), [E3](relatoria-E3.md)) y la ficha de [E0](E0/ENTREGA.md). Versión publicada: rediseño de B (PR #49, `636f105`) con la corrección de `agebs` (PR #48); métricas dinámicas con corte en la captura programada del 2026-12-04 de las 15:28 (ejecución 47428923010). **Conformidad con esta relatoría:** A (Leslie) y B (Eimy) **conformes**, confirmado personalmente por cada una el 2026-12-04 (§8). Las reflexiones individuales (§6) las escribe cada integrante.

## 1. ¿Qué nos propusimos?
Responder, con datos oficiales y verificables, **cómo ha evolucionado la ocupación hotelera de Manzanillo entre 2016 y 2024, qué patrón estacional tiene y con qué error puede pronosticarse** ([propuesta](E0/propuesta.md) §2), para propietarios, gerentes e inversionistas hoteleros, con una asociación o una dependencia de turismo como clientes alternativos. Criterios de éxito: datos que viajan de bronce a oro sin intervención y con puerta de calidad; análisis estadístico con supuestos declarados; un tablero público; y el Sello TDL, que exige 95 % de disponibilidad de la captura.

## 2. ¿Qué hicimos? La historia de E0 a E4
| Etapa | Fechas | Qué se logró | Tiempo registrado |
|---|---|---|---|
| **E0** Propuesta | 9 al 12-nov | Pregunta central, fuentes (DataTur Base70 y DENUE), captura diaria en Actions, encuesta y entrevista (registro parcial), migración desde el prototipo | Ver la [ficha de E0](E0/ENTREGA.md) |
| **E1** Pipeline y pronóstico | 12 y 13-nov | Bronce, plata y oro con puerta de calidad y cuarentena; pronóstico elegido por RMSE con Ljung-Box (SARIMA) frente a tres alternativas; tablero en Streamlit | A: 960 min (retrospectivos); B: ver [relatoría E1](relatoria-E1.md) |
| **E2** Geoespacial y experimentos | 21 al 23-nov | Oferta del DENUE por AGEB sin coordenadas; experimento 2³, diseño 3×2, comparación 2⁴ frente a 2⁴⁻¹ y confirmación; auditoría cruzada | A: 533 min (retrospectivos); B: 118 min |
| **E3** Multivariado, calidad y Sello | 24-nov al 1-dic | PCA y MANOVA por centro (n = 19); privacidad RNF-PRI-03 con supresión complementaria; optimización medida; MoProSoft, CMMI y PSP; reparación de la captura; solicitud del Sello | A: 410 min (retrospectivos); B: 162 min |
| **E4** Demo Day y entrega final | 1 al 4-dic | Cadena automática captura → calidad → plata y oro → AGEB → datos web → publicación, validada en GitHub; tres hallazgos validados y reporte de inteligencia de 2 páginas; plataforma web en React con 25 de 27 preguntas de negocio respondidas con datos reales y una más en parte; reporte técnico, pitch, modelo de negocio y materiales de los videos | A: 720 min (retrospectivos, 6 defectos con 85 min dentro del total); B: 360 min (retrospectivos, 7 defectos dentro del rediseño); equipo: 1,080 min de esfuerzo sumado, no tiempo transcurrido ([`calidad/e4/`](../calidad/e4/README.md)) |

**E4 en detalle.** El 1-dic se integraron seis líneas de trabajo en el PR #42 (automatización, datos para la web, React, entregables, piloto DENUE y publicación automática). El 2-dic la ejecución #4 de `actualizar-datos` terminó en verde y disparó el despliegue de la plataforma en GitHub Pages (demostración académica, no alojamiento comercial). Después se añadieron, con datos reales y cálculos reproducibles, la ocupación por categoría de hotel, la descomposición estacional con meses atípicos, el tamaño, tipo e incorporación al directorio de los establecimientos, el peso de la playa frente a las ciudades y los destinos de perfil parecido. Streamlit se conservó como tablero de respaldo. El DENUE ampliado se ejecutó el 2-dic (agencias, restaurantes, recreación, transporte y cultura por AGEB, y conteos de los 10 municipios de Colima) con sus controles en verde; antes de publicar se detectó y corrigió un riesgo de reconstrucción de celdas protegidas entre dos archivos. Se añadió además un escenario de estrés rotulado como tal. El 2 y 3-dic, con la revisión de B en cada PR: capacidad de alojamiento del Anuario de Colima 2022 y seguimiento dinámico del Sello (PR #45); validación del conjunto exacto de archivos de la web tras el fallo de `actualizar-datos` #7 (PR #46); y, en la revisión final, un solo cálculo del Sello para la web y Streamlit (React daba 2 de 2 desde la reparación y Streamlit 3 de 5), caché de Streamlit renovada con los datos, exportación idéntica en Windows y Linux y un aviso en Ecosistema para los grupos sin desglose por AGEB (PR #47, publicado el 3-dic). Este documento no registra la participación en el Demo Day del 2-dic.

## 3. ¿Qué decidimos y por qué?
Las decisiones de cada etapa, con su alternativa descartada y su fuente, están en [`docs/E4/relatoria-final-estructura.md`](E4/relatoria-final-estructura.md) §2. Las de mayor peso:
1. **Alcance honesto desde E0:** ocupación y estacionalidad, sin tarifas ni rentabilidad, porque no hay fuente de precios.
2. **Elegir el pronóstico con un criterio fijado antes de comparar (E1):** RMSE con Ljung-Box. El modelo elegido casi no supera al ingenuo estacional (2.64 frente a 2.75 puntos) y así se reporta.
3. **No forzar la disponibilidad (E2 y E3):** se conservó el dictamen NO CUMPLE y no se diluyeron fallos con ejecuciones manuales.
4. **Unidad estadística correcta (E3):** MANOVA con 19 centros y permutación; con 171 filas habría sido pseudorreplicación.
5. **Privacidad por diseño (E2 a E4):** ningún producto publica coordenadas, claves ni celdas de 1 o 2 establecimientos; en E4 la exportación falla si una celda protegida pudiera reconstruirse.
6. **Dos plataformas (E4):** React como plataforma principal, sin servidor; Streamlit como respaldo funcional; las dos leen los mismos datos y, desde el PR #47, calculan el Sello con el mismo módulo para no mostrar cifras distintas.

## 4. ¿Qué salió mal y cómo lo corregimos?
El cronograma completo, con números de defecto de cada registro, está en [`docs/E4/relatoria-final-estructura.md`](E4/relatoria-final-estructura.md) §3. Los hechos más costosos:
- **Siete capturas perdidas (23 al 29-nov, defecto 37 de A):** pruebas que importaban una librería que la captura no instala. Se corrigió y se concilió la disponibilidad con el historial de Actions; las capturas no se recuperan.
- **Pruebas atadas a datos vivos (defectos 44 y 45 de A):** cada captura exitosa rompía la siguiente; se congelaron las entradas de prueba.
- **Disponibilidad (corte 2026-12-04):** 43.75 % en 14 días (7 de 16) y 66.67 % acumulada (20 de 30) frente a 95 %; 5 de 7 desde la reparación, muestra insuficiente. El Sello TDL **no está obtenido**. La fecha 2026-12-14 es solo un escenario.
- **E4:** la captura no actualizaba el oro mensual ni el agregado por AGEB y los datos web no estaban en la cadena; se resolvió con el flujo `actualizar-datos`. Después: la web exigía exactamente 12 archivos y falló `actualizar-datos` #7 (PR #46); el Sello daba cifras distintas en las dos plataformas (PR #47); y `agebs` partía del commit del disparo, por lo que su `git pull --rebase` falló los tres días con oro nuevo (ejecuciones 1, 5 y 9 de `actualizar-datos`; corregido en el PR #48 y comprobado en producción con oro nuevo el 4-dic, `actualizar-datos` 47429270427; [`automatizacion-flujos.md`](E4/automatizacion-flujos.md) §8). En el PSP de E4 de A: `agebs` es el defecto 1, `web-datos` el 2 y los cuatro del PR #47 del 3 al 6 (sin poder atribuir quién los detectó; los minutos son su revisión); los de B los numera B.

## 5. ¿Qué aprendimos de cada materia?
**Ingeniería de Datos.** Un sistema automático solo es confiable si se mide desde fuera: al corte de E3 la bitácora decía 94 % y el cruce con Actions mostró 61.54 %. Dos plataformas con dos cálculos del mismo indicador terminan por contradecirse: el cálculo debe vivir en un solo lugar. Automatizar la cadena completa exigió serializar los flujos que escriben y evitar que los commits del bot disparen otros flujos.
**Análisis Estadístico.** Contar filas no es contar unidades independientes; «no se detecta diferencia» no es «son iguales»; y un pronóstico con buen error puede no superar a una referencia simple. En E4, la fuerza de la estacionalidad de Manzanillo es 0.27 con los meses de COVID y 0.84 sin ellos: el periodo analizado cambia la conclusión.
**Calidad en los Sistemas de Información.** Los objetivos de calidad sirven cuando se publican también los que no se cumplen; la trazabilidad (hashes, linaje, contrato de datos) permitió detectar y explicar cada fallo.

## 6. Reflexiones individuales
### Reflexión de A (Leslie Valadez Macías)
*Texto proporcionado por Leslie el 2026-12-04 e incorporado sin cambios.*

Al inicio del proyecto imaginaba que desarrollaríamos algo útil y funcional, pero no esperaba que la obtención de los datos fuera tan complicada. Las indicaciones del proyecto establecían un enfoque muy específico; sin embargo, conforme avanzamos, encontramos la oportunidad de aprovechar la información para realizar más análisis y responder otras preguntas de interés para el sector turístico, sin perder el enfoque de nuestra variable principal.

Algo que me pareció increíble durante este proyecto fue comprender cómo podemos obtener datos, procesarlos y convertirlos en información valiosa que puede influir en la dirección de un negocio y en sus decisiones futuras. También comprendí que las tres materias están relacionadas entre sí, ya que no basta con obtener los datos y realizar análisis estadísticos, sino que debemos garantizar su calidad, confiabilidad y seguridad para que los resultados realmente sean útiles.

Una de las mayores dificultades fue mantener funcionando las capturas diarias y la automatización del pipeline. Durante el desarrollo se presentaron problemas con las ejecuciones programadas de GitHub Actions, las dependencias, la integración de cambios y la publicación de los datos. Esto me permitió comprender que desarrollar un sistema funcional no es lo mismo que mantenerlo funcionando constantemente. También aprendí la importancia de identificar las causas de los errores, documentarlos y comprobar que las soluciones funcionen en condiciones reales.

Aunque no conseguimos el Sello TDL, considero que fue una experiencia importante para comprender que la calidad no se demuestra únicamente con el resultado final, sino con la constancia y el seguimiento durante todo el desarrollo. Corregir un problema no elimina los errores anteriores, pero sí nos permite aprender de ellos y mejorar nuestros procesos.

Me siento satisfecha con la información que logramos obtener, aunque una de nuestras limitaciones fue no contar con datos más recientes de algunas fuentes. Sin embargo, de lo que más orgullosa me siento es de los análisis realizados y de cómo logramos presentarlos mediante un observatorio que permite consultar e interpretar la información desde diferentes perspectivas.

También considero que el trabajo en equipo fue fundamental. Aprendí a coordinar actividades, revisar cambios, integrar diferentes aportaciones y tomar decisiones considerando tanto el funcionamiento técnico como las necesidades de los posibles usuarios.

Si volviera a comenzar el proyecto, dedicaría más tiempo desde las primeras etapas a investigar la disponibilidad de las fuentes, establecer mecanismos de monitoreo y prevenir problemas de automatización. También buscaría desde el principio que el observatorio fuera más funcional y aprovechara mejor la información disponible, sin limitarlo únicamente al cumplimiento de los requisitos académicos.

Finalmente, este proyecto me permitió comprender que la ingeniería de datos, el análisis estadístico y la calidad de los sistemas de información pueden complementarse para desarrollar soluciones con un valor real. Más allá de entregar un proyecto escolar, me satisface haber participado en la construcción de un producto funcional que tiene posibilidades de seguir creciendo y ser utilizado por personas del sector turístico.

### Reflexión de B (Eimy Melissa Urbina Meza)
*Texto proporcionado por Eimy el 2026-12-04 e incorporado sin cambios.*

Durante el desarrollo de este proyecto pude comprender cómo los conocimientos adquiridos en diferentes materias pueden complementarse para resolver una problemática real. Al principio, cada etapa parecía tener objetivos independientes, pero conforme avanzamos entendí que la obtención de datos, el análisis estadístico y la calidad son partes de un mismo proceso.

Uno de mis principales aprendizajes fue la aplicación de los métodos estadísticos en un contexto real. Trabajar con series de tiempo, diseños de experimentos y análisis multivariados me permitió comprender mejor su utilidad, más allá de resolver ejercicios en clase. También aprendí que no basta con obtener resultados numéricos, sino que es necesario interpretar lo que representan, comprobar los supuestos y reconocer las limitaciones de cada análisis.

En Ingeniería de Datos comprendí la importancia de contar con información organizada, actualizada y confiable. Cada resultado que mostramos en el observatorio depende del tratamiento previo de los datos, por lo que cualquier error durante ese proceso puede afectar las conclusiones.

Respecto a la calidad de los sistemas de información, aprendí que las pruebas, las auditorías y la documentación son necesarias durante todo el desarrollo. Los problemas que se presentaron con la automatización y el cumplimiento del Sello TDL nos permitieron identificar aspectos que debíamos mejorar y comprender la importancia de prevenir errores, en lugar de únicamente corregirlos cuando aparecen.

Una de mis principales aportaciones durante la etapa final fue el rediseño de la plataforma. Busqué que la información pudiera ser comprendida tanto por personas interesadas en conocer el comportamiento del sector turístico como por usuarios que necesitaran realizar análisis más detallados. La separación entre el panel Comercial y el Analítico permitió presentar los mismos datos de diferentes maneras, dependiendo de las necesidades del usuario.

También aprendí que la presentación de los resultados es tan importante como su procesamiento. Una gráfica puede contener información correcta, pero si sus etiquetas, explicaciones o elementos visuales no son claros, puede generar interpretaciones equivocadas.

El trabajo en equipo nos permitió complementar nuestras habilidades, distribuir responsabilidades y revisar mutuamente nuestras aportaciones. Considero que esto fue fundamental para mejorar el resultado final y detectar errores que podían pasar desapercibidos.

Si volviera a realizar este proyecto, buscaría definir desde las primeras etapas cómo se presentarían los resultados al usuario final, establecer controles de calidad más frecuentes y dedicar mayor atención a la interpretación y comunicación de los análisis.

Finalmente, considero que este proyecto fue una oportunidad para aplicar nuestros conocimientos en el desarrollo de un producto funcional. Me satisface que el resultado no se limitara a cumplir con una actividad académica, sino que se convirtiera en una herramienta con potencial para apoyar la toma de decisiones dentro del sector turístico.

## 7. Resultado final frente al objetivo
| Objetivo | Resultado |
|---|---|
| Datos de bronce a oro sin intervención | **Cumple**, desde el 4-dic: los días con oro nuevo del 1 al 3-dic el trabajo `agebs` falló y la web se actualizó con una ejecución posterior; tras el PR #48, la cadena del 4-dic (captura programada 47428923010 → `actualizar-datos` 47429270427 → `web` 47429576803) publicó oro nuevo sin intervención |
| Pronóstico con error medido | **Cumple**, con la ventaja sobre el ingenuo declarada como pequeña |
| Tablero público | **Cumple**: Streamlit y la plataforma React |
| Sello TDL | **No obtenido** (disponibilidad 43.75 % en 14 días, corte 2026-12-03) |
| Cliente real y precio validado | **No acreditado**: la persona entrevistada en E0 vio una versión demo y manifestó interés en darle seguimiento; sin carta, video, venta ni precio. El modelo de negocio usa hipótesis rotuladas |

## 8. Conformidad de las integrantes
- **A (Leslie Valadez Macías), 2026-12-04:** «Confirmo personalmente mi conformidad con la relatoría final del proyecto Trusted Data Lab Turístico Colima, incluyendo su contenido, mis aportaciones individuales, los aprendizajes y los resultados documentados.»
- **B (Eimy Melissa Urbina Meza), 2026-12-04:** conforme, confirmado personalmente (contenido, aportaciones individuales, aprendizajes y resultados; commit `964e791`).

## 9. Evidencias
[`docs/E4/ENTREGA.md`](E4/ENTREGA.md) · [`reporte-tecnico.md`](E4/reporte-tecnico.md) · [`reporte-inteligencia.md`](E4/reporte-inteligencia.md) · [`hallazgos.md`](E4/hallazgos.md) · [`automatizacion-flujos.md`](E4/automatizacion-flujos.md) · [`web-plataforma.md`](E4/web-plataforma.md) · [`cobertura-preguntas-negocio.md`](E4/cobertura-preguntas-negocio.md) · relatorías de etapa y fichas de entrega de E0 a E3.

*Uso de IA generativa:* Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación y verificaciones; no cuenta como revisión independiente. Las reflexiones individuales no se redactan con IA.
