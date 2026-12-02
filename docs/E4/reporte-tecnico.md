# Reporte técnico final · Observatorio de Ocupación Hotelera de Colima — Manzanillo

Leslie Valadez Macías (A) y Eimy Melissa Urbina Meza (B) · Borrador consolidado al 2026-12-02 · Corte de datos: DataTur hasta 2024-12; DENUE al 2026-12-01. Compila la evidencia de E0 a E4; cada cifra lleva su ruta y lo que no está en el repositorio no entra. **Pendiente de revisión por B** (secciones 5 y 10) y de las cifras finales del 4-dic.

## 1. Resumen y alcance
Un observatorio de ocupación hotelera de Manzanillo para hoteleros, asociaciones y dependencias de turismo: datos oficiales abiertos, un pipeline con puerta de calidad, análisis estadístico con supuestos declarados y dos plataformas públicas (tablero en Streamlit y plataforma web en React). **No se entrega:** tarifas, cuartos por establecimiento, datos de DataTur posteriores a 2024 ni el Sello TDL, que no está obtenido. Detalle de estado en [`ENTREGA.md`](ENTREGA.md).

## 2. Arquitectura
Capas bronce (copia intacta con hash), plata (limpia y tipada, no versionada: se regenera) y oro (agregados publicados). Captura diaria desde la API del DENUE (GitHub Actions) → puerta de calidad → plata y oro → agregado por AGEB → JSON de la plataforma web → despliegue a GitHub Pages; el tablero de Streamlit lee el oro. Los flujos y sus interacciones están en [`automatizacion-flujos.md`](automatizacion-flujos.md); la plataforma, en [`web-plataforma.md`](web-plataforma.md) y [`web/CONTRATO.md`](../../web/CONTRATO.md). Base: [`pipeline.md`](../E1/pipeline.md), [`contrato_datos.md`](../E1/contrato_datos.md), [`tablero.md`](../E1/tablero.md). La plataforma React es una mejora propia; Streamlit sigue como tablero oficial de la demo y respaldo.
**Piloto DENUE ampliado (2-dic):** 3 respuestas HTTP 200, conteos verificados contra `Cuantificar`, 22 pruebas; 11 agencias de viajes en 9 AGEB y operadores de tours solo como rango, porque su total revelaría una celda ([`data/ampliado/procedencia.json`](../../data/ampliado/procedencia.json)).
**Verificado el 2026-12-02:** la ejecución #4 de `actualizar-datos` terminó en verde (`actualizar`, `agebs`, `web-datos`) y disparó el flujo `web`, que desplegó React con corte DENUE 2026-12-01. El contrato de datos web pasó a la versión 1.1.0 (16 archivos): ocupación por categoría de hotel, descomposición STL, perfil de la oferta y playa frente a ciudades ([`web-plataforma.md`](web-plataforma.md) §9).

## 3. Fuentes de datos
DataTur (SECTUR, Base70: 64 destinos, mensual, 2016–2024, CC BY 4.0) y DENUE (INEGI, API con token; 134 establecimientos de hospedaje de Manzanillo), más el Marco Geoestadístico para las AGEB. Licencias y ética: [`docs/fuentes/`](../fuentes/README.md), [`etica-datos.md`](../etica-datos.md), [`datasheet.md`](../E3/datasheet.md), [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md). El histórico hasta 2024 está autorizado por el profesor. DataTur reporta destinos turísticos: Colima (ciudad) y Manzanillo (centro de playa) no representan por sí solos a todo el estado.

## 4. Limpieza y transformación
Reglas por fila con identificador (R-D01 a R-D08, R-E01 a R-E07), cuarentena con motivo, exigencia de `leídos = aceptados + rechazados`, y restauración de plata, oro y cuarentena si una puerta falla ([`pipeline/publicar.py`](../../pipeline/publicar.py)). Faltantes marcados y no imputados; atípicos con marcas diagnósticas, sin eliminarlos. Privacidad RNF-PRI-03: celdas con menos de 3 establecimientos se publican como rango con supresión complementaria. Documentos: [`faltantes_y_atipicos.md`](../E1/faltantes_y_atipicos.md), [`transformaciones.md`](../E1/transformaciones.md), [`exploracion.md`](../E1/exploracion.md). **Límite:** las reglas con 0 rechazos reales solo se probaron con datos sintéticos.

## 5. Análisis estadístico (supuestos junto a cada resultado)
| Análisis | Resultado | Supuestos y límite | Evidencia |
|---|---|---|---|
| Pronóstico (SARIMA elegido por RMSE) | Reproduce la forma estacional; error de 2.64 frente a 2.75 puntos del método ingenuo | No supera a la referencia en MAE ni MAPE; residuos no normales (se añade bootstrap); **pronóstico histórico generado con datos hasta 2024, no una predicción actual** | [`pronostico.md`](../E1/pronostico.md) |
| Experimentos (2³, 3×2, confirmación, 2⁴ frente a 2⁴⁻¹) | Efectos de la captura, no de la ocupación | Exploratorios | [`experimento_2x3.md`](../E2/experimento_2x3.md), [`anova_2x3.md`](../E2/anova_2x3.md) |
| Multivariado (PCA, MANOVA por centro) | 19 centros de playa (5/7/7), 7 variables; PC1 42.7 %, PC2 25.4 %, PC3 15.4 %; MANOVA: Wilks 0.434 (p = 0.150), permutación p = 0.151 | Mardia rechaza normalidad; M de Box poco fiable; usar 171 filas sería pseudorreplicación; «no se detecta» no es «son iguales» | [`multivariado.md`](../E3/multivariado.md) |
| Descomposición STL de Manzanillo y Colima (E4) | Fuerza estacional de Manzanillo 0.27 con todos los meses y 0.84 sin los meses de COVID; tendencia 0.52; 7 meses atípicos (5 en la ventana COVID) | La fuerza es max(0, 1 − Var(residuo)/Var(componente + residuo)), un índice de 0 a 1; anomalías = z robusto > 3.5, sin causa atribuida | [`laboratorio/descomposicion/`](../../laboratorio/descomposicion/calcular.py) |
| Hallazgos E4 (tres) | 54.7 % en 2024 (lugar 30 de 63); +8.3 pp desde 2019 con 2.6 pp por menor oferta; septiembre como mes bajo | Intervalos de 95 % en cada hallazgo; semilla 20261201 | [`hallazgos.md`](hallazgos.md), [`reporte-inteligencia.md`](reporte-inteligencia.md) |

**Aclaración sobre E1 (índices de fuerza frente a porcentajes de varianza).** [`docs/E1/faltantes_y_atipicos.md`](../E1/faltantes_y_atipicos.md) §2.1 describe la descomposición con la varianza de cada componente dividida entre la varianza observada (tendencia 23.9 %, estacionalidad 27.7 %, residuo 40.9 %). Esas cifras son correctas como cocientes, pero **no son una partición**: las varianzas de los componentes no suman la varianza total porque los componentes están correlacionados (en E1 suman 92.5 %), así que no deben leerse como «qué porcentaje explica cada uno». En E4 la plataforma usa los **índices de fuerza** (Wang, Smith y Hyndman, 2006), que comparan cada componente con el residuo y van de 0 a 1. Los documentos de E1 no se modifican (etapa entregada; etiqueta `e1` intacta); esta nota es la aclaración vigente.

## 6. Sistema de calidad
Objetivos, ISO 25010 y 25012, plan SQA, seguridad, CI (calidad, auditoría de dependencias, bloqueo del tablero y detección de secretos; cobertura ≥ 75 %), MoProSoft, CMMI y PSP: [`plan_sqa.md`](../E1/plan_sqa.md), [`seguridad.md`](../E1/seguridad.md), [`iso25010.md`](../E2/iso25010.md), [`iso25012.md`](../E2/iso25012.md), [`modelos-proceso.md`](../E3/modelos-proceso.md), [`retrospectiva-psp.md`](../E3/retrospectiva-psp.md), [`calidad/`](../../calidad/README.md). El PSP de E4 es aparte y solo con actividades confirmadas.

## 7. Disponibilidad y Sello TDL
Disponibilidad de la captura: 43.75 % en los últimos 14 días (7 de 16) y 61.54 % acumulada (16 de 26) frente a 95 %; siete capturas se perdieron del 23 al 29-nov por un defecto de pruebas, ya corregido. Recuperación proyectada al 2026-12-14 **solo como escenario**. **El Sello no está obtenido.** [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md), [`incidente-captura-2026-11.md`](../E3/incidente-captura-2026-11.md), [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md).

## 8. Resultados de la auditoría
Hallazgos AC-E2-01, 03 y 04 atendidos; **AC-E2-02 (disponibilidad) abierto**; riesgo residual de privacidad aceptado y documentado. [`auditoria-cruzada-recibida.md`](../E2/auditoria-cruzada-recibida.md), [`auditoria-cruzada-realizada.md`](../E2/auditoria-cruzada-realizada.md), [`cierre-auditoria.md`](../E3/cierre-auditoria.md), [`decision-privacidad-residual.md`](../E3/decision-privacidad-residual.md).

## 9. Optimización y dataset publicado
Una regla aislada bajó 92.8 %, pero la mejora del proceso completo fue de 2.2 %: pequeña y declarada así. [`optimizacion.md`](../E3/optimizacion.md). Dataset con ficha y licencia: [`datasheet.md`](../E3/datasheet.md).

## 10. Reproducibilidad
Instrucciones en el [`README.md`](../../README.md); la reproducción la verificó B en un clon limpio ([evidencia](../E3/evidencia/reproducibilidad-clon-limpio-b.md)); **no hay un tercero ajeno al equipo**. Los hallazgos se reproducen con `python -m laboratorio.hallazgos.calcular` y los JSON de la plataforma con `python -m pipeline.exportar_web`.

## 11. Lecciones aprendidas
Una prueba que importa una librería opcional detuvo la captura, y otra anclada a un archivo que la captura modifica la detuvo de nuevo; medir la disponibilidad solo con lo que el sistema registra de sí mismo oculta sus peores fallos (hay que cruzarla con Actions); una actualización en caliente de Streamlit dejó módulos obsoletos en memoria. En E4: automatizar la cadena completa exige serializar los flujos que escriben (grupo de concurrencia compartido) y no encadenar commits del bot. Por materia y con defectos numerados: [`relatoria-E1.md`](../relatoria-E1.md), [`relatoria-E2.md`](../relatoria-E2.md), [`relatoria-E3.md`](../relatoria-E3.md). Las reflexiones personales van en la relatoría final, no aquí.

## 12. Limitaciones y trabajo futuro
Sin tarifas ni cuartos por establecimiento; datos de DataTur hasta 2024; disponibilidad por debajo del objetivo; sin tercero ajeno que reproduzca; sin cliente real ni precio validado; GitHub Pages es hosting de demostración académica, no definitivo para un servicio comercial; el piloto DENUE ampliado (2-dic, ejecución 46936903729) solo cubre servicios de viaje. De las 27 preguntas de negocio, 22 se responden (la 25 como escenario de estrés), 18 y 19 en parte con el piloto, y 3 no: 16 y 17 necesitan cuartos y tarifas que no publica ninguna fuente abierta que usemos, y 20 exige capturar el DENUE de otros municipios ([`cobertura-preguntas-negocio.md`](cobertura-preguntas-negocio.md)). Futuro: [`prioridades-e4.md`](prioridades-e4.md) y [`cobertura-preguntas-negocio.md`](cobertura-preguntas-negocio.md).

## 13. Uso de IA generativa
Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación y verificaciones; no cuenta como revisión independiente. Las reflexiones individuales no se redactan con IA.
