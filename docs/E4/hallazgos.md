# Hallazgos para el cliente (E4)

**Clientes principales:** asociaciones hoteleras, dependencias de turismo y organismos de desarrollo económico. **Secundarios:** hoteles individuales.
**Datos:** DataTur Base70 (SECTUR, CC BY 4.0), 64 destinos, 2016-01 a 2024-12 (histórico autorizado por el profesor), hoteles de 2 a 5 estrellas.
**Cifras de 2025 en adelante** no son observaciones: son un *pronóstico histórico generado con datos hasta 2024* (no una predicción hecha en diciembre de 2026).
**Cómo se calculó:** ocupación = 100 × suma de cuartos ocupados / suma de cuartos disponibles (nunca promedio de porcentajes). Ranking de un año solo entre destinos con los 12 meses
(2024: 63 destinos; El Fuerte no tiene 2024). **Reproducir:** `python -m laboratorio.hallazgos.calcular` (semilla 20261201, 5 000 remuestreos; resultado versionado en
`laboratorio/hallazgos/resultados/hallazgos.json`; pruebas en `tests/test_hallazgos_e4.py`). Todo el análisis sale de `pipeline/indicadores.py`, validado contra el oro de Manzanillo (`tests/test_exportar_web.py`).

**Sobre los intervalos.** DataTur es un registro casi completo de los hoteles que reportan, no una muestra aleatoria; por eso no hay «error de muestreo» en sentido estricto. Los intervalos de este documento
miden *sensibilidad*: (a) **remuestreo común de meses** (se sortean 12 meses con reposición, los mismos para todos los destinos, y se recalcula todo: cuánto depende la cifra de qué meses pesan en el año);
(b) **bootstrap de destinos** para la mediana nacional; (c) una **prueba de signos exacta** para la regularidad estacional. No cubren errores de medición de SECTUR ni el cambio de marco de 2017.

**Corrección de cifras exploratorias.** Las cifras exploratorias de la propuesta (54.7 %, lugar 30 de 63, +8.3 pp, mediana nacional +1.2 pp, +28 % de cuartos, 7.0 % de no residentes, lugar 11 de 19) **se reproducen** con el cálculo validado
(54.72 %, 30/63, +8.27 pp, +1.23 pp, +27.8 %, 6.95 %, 11/19). Dos matices que no estaban en la propuesta: el lugar 30 tiene un intervalo de sensibilidad de 24 a 32 y, sobre todo, **2.6 de los 8.3 pp se explican porque hay menos cuartos, no por más huéspedes** (hallazgo 2).

---

## Hallazgo 1. Manzanillo está en la mitad de la tabla nacional y por debajo de los destinos de playa

**En lenguaje llano.** En 2024, de cada 100 cuartos disponibles en hoteles de 2 a 5 estrellas de Manzanillo se ocuparon 54.7. Eso lo coloca en el **lugar 30 de 63 destinos** (apenas arriba de la mediana nacional, 51.3 %)
y en el **lugar 11 de 19 destinos de playa**, cuya mediana es 57.9 %. Los tres primeros (Nuevo Nayarit 75.9 %, Riviera Maya 75.7 %, Cancún 74.3 %) están más de 19 puntos por encima.

| Cifra (2024) | Valor | Incertidumbre (remuestreo común de meses, 95 %) |
|---|---|---|
| Ocupación de Manzanillo | **54.7 %** | 51.8 % a 57.3 % |
| Lugar entre 63 destinos | **30** (percentil 54) | lugar 24 a 32 |
| Lugar entre 19 destinos de playa | **11** | lugar 10 a 13 |
| Mediana nacional / de playa | 51.3 % / 57.9 % | |
| Destinos a menos de 2 pp de Manzanillo | 4 | |

**Estabilidad:** lugar 30/63 en 2022, 28/64 en 2023 y 30/63 en 2024. **Supuestos y límites.** (1) La ocupación mezcla las categorías 2 a 5 estrellas que reportan; destinos con otra mezcla de categorías no son perfectamente comparables.
(2) Cambia el marco de la fuente en 2017-06; 2024 queda posterior a ese cambio. (3) Con 4 destinos a menos de 2 pp, un lugar o dos arriba o abajo no es una diferencia que deba interpretarse.
**Recomendación.** Presentar el posicionamiento como «a media tabla» y usar como referencia de competencia a los destinos de playa (brecha de 3.2 pp frente a su mediana), no a Cancún o Riviera Maya, que tienen perfiles de escala muy distintos (análisis multivariado de E3).
**Qué NO se puede concluir.** No que Manzanillo «rinda mal» (no hay datos de tarifa, ingreso por cuarto ni costos), ni que un lugar más en el ranking tenga un efecto económico; ni causas de la brecha.

## Hallazgo 2. La recuperación posterior al COVID fue de las mejores del país, pero casi un tercio es por menos cuartos disponibles

**En lenguaje llano.** Entre 2019 y 2024 la ocupación de Manzanillo subió de 46.5 % a 54.7 %: **+8.3 puntos porcentuales (pp)** (calculado sin redondear: 54.72 − 46.45 = 8.27; restar las cifras ya redondeadas da 8.2), frente a una **mediana nacional de +1.2 pp**; es el **lugar 11 de 63** en mejora. Recuperó su nivel de 2019 (ocupación móvil de 12 meses) 30 meses
después de marzo de 2020, contra 32 meses de mediana (45 de 63 destinos ya lo habían recuperado). Pero la mejora **no es solo más huéspedes**: los cuartos disponibles bajaron 4.8 % (de 1 658 014 a 1 578 560 cuartos-noche al año)
mientras los ocupados subieron 12.1 % (de 770 190 a 863 754). Con la oferta de 2019, la ocupación de 2024 habría sido 52.1 %: **2.6 de los 8.3 pp vienen de la menor oferta**; los otros 5.6 pp, de más demanda.

| Cifra (2019 → 2024) | Valor | Incertidumbre (95 %) |
|---|---|---|
| Cambio de ocupación de Manzanillo | **+8.3 pp** | +3.1 a +13.5 pp (remuestreo común de meses) |
| Lugar en el cambio, entre 63 | **11** | 6 a 23 |
| Mediana nacional del cambio | **+1.2 pp** | -1.3 a +3.8 pp (bootstrap de destinos) |
| Mediana entre 19 destinos de playa | +3.0 pp | |
| Cuartos disponibles | -4.8 % (mediana nacional +3.8 %) | |
| Cuartos ocupados | +12.1 % | |
| Parte del cambio por menos cuartos | 2.6 pp | exacta (aritmética, sin azar) |
| Meses para recuperar el nivel de 2019 | 30 (mediana nacional 32) | 45 de 63 recuperaron |

**Supuestos y límites.** (1) 2019 es una base baja para Manzanillo (46.5 %, contra 51.8 % en 2017); parte de la mejora es regreso a un nivel anterior. (2) Los intervalos muestran que el +8.3 pp es sólido en signo (el límite inferior sigue siendo positivo), pero su tamaño es incierto; el lugar 11 es una posición «entre los mejores», no un valor exacto (6 a 23).
(3) La reducción de cuartos disponibles viene de los datos de SECTUR; la fuente no dice si son cierres, remodelaciones o un cambio en quién reporta. (4) Residentes/no residentes no se usan aquí.
**Recomendación.** A las dependencias y asociaciones: comunicar la recuperación con las dos mitades (más demanda y menos oferta) y vigilar que una reapertura de cuartos no devuelva la ocupación a la baja aunque la demanda siga creciendo. Antes de decidir inversión nueva, comprobar la oferta real con otra fuente (DENUE no trae cuartos).
**Qué NO se puede concluir.** Que las medidas locales causaron la mejora (es un estudio observacional sin grupo de control); ni que el crecimiento continuará; ni que la demanda aumentó 12.1 % en turistas (son cuartos-noche ocupados, no personas).

## Hallazgo 3. Septiembre es el mes bajo, regular y profundo; la estacionalidad se ha reducido

**En lenguaje llano.** Septiembre es el mes de menor ocupación: **43.3 %** en promedio 2022-2024, **9.4 pp por debajo del promedio anual** (52.7 %); abril, julio y diciembre son los máximos (58.9 %, 58.0 % y 59.9 %). Septiembre fue el mínimo del año en **6 de los 7 años** sin efecto COVID (la excepción fue
febrero de 2022). La diferencia entre el mejor y el peor mes bajó: de **27 a 35 pp (2016-2019)** a **16.3 pp en 2024** (16.5 pp en el perfil 2022-2024); Manzanillo es hoy más estable que la mediana de los destinos (amplitud 19.9 pp; Manzanillo ocupa el lugar 45 de 63 en amplitud, de mayor a menor).

| Cifra | Valor | Incertidumbre |
|---|---|---|
| Septiembre, promedio 2022-24 | **43.3 %** | rango entre años: 39.8 % a 45.4 % (solo 3 años) |
| Septiembre menos promedio anual | -9.4 pp | |
| Años con septiembre como mínimo (2016-19 y 2022-24) | 6 de 7 | prueba de signos exacta: probabilidad 2×10⁻⁶ si cada mes tuviera igual oportunidad de ser el mínimo |
| Amplitud (máx. menos mín. mensual) | 16.5 pp | por año: 29.4, 35.1, 27.4, 29.4, 23.8, 17.4, 16.3 |
| Meses bajo el promedio anual | ene, feb, mar, sep, oct | |

**Supuestos y límites.** (1) Solo 3 años recientes y 7 sin COVID: el perfil es estable, pero la reducción de amplitud (de ~30 a ~17 pp) cubre pocos años y puede mezclar menos cuartos en temporada baja, más demanda en meses bajos y cambios de composición de categorías; no se sabe cuál domina.
(2) El índice estacional de E1 (descomposición aditiva, -12.5 pp en septiembre) usa 2016-2024 completo con COVID; las cifras de este documento excluyen los meses COVID y no son idénticas. (3) El pronóstico histórico 2025 (modelo SARIMA elegido en E1) da 43.7 % para septiembre, con banda del 95 % de 23 % a 64 %: la forma estacional se reproduce, pero la banda es demasiado ancha para planear un mes en particular.
**Recomendación.** Para hoteles y asociaciones: programar mantenimiento, capacitación y promociones en septiembre y octubre, y revisar paquetes de temporada baja (estadía, residentes) con datos propios del hotel. **Qué NO se puede concluir.** Que una promoción en septiembre aumente la ocupación (no hay evidencia causal ni de tarifas); ni cuánta ocupación habrá en un septiembre futuro (las bandas son muy anchas); ni que la reducción de la estacionalidad se mantenga.

---

## Candidatos descartados

| Candidato | Motivo para descartarlo como hallazgo |
|---|---|
| Pronóstico histórico 2025 | Es una herramienta, no un hallazgo; la banda del 95 % de un mes es de ±20 pp. El modelo gana al ingenuo estacional solo en RMSE (2.64 contra 2.75 pp), no en MAE ni MAPE (E1). Se publica con su rótulo y errores de 2024, no como conclusión. |
| Crecimiento de cuartos 2016 → 2024 (+27.8 %) | Mezcla crecimiento real con el cambio de marco de 2017-06 (los cuartos suben +11.7 % de 2016 a 2017): no se puede separar. Se usa la base 2019-2024 (hallazgo 2). |
| Dependencia de demanda extranjera (6.95 % de cuartos de no residentes) | Residentes/no residentes solo aproxima nacional/extranjero; sin intervalo defendible ni contraste con destinos comparables. Queda en el comparador como indicador, no como hallazgo. |
| Perfiles multivariados y MANOVA (E3) | Sin diferencia detectable entre los 3 grupos de playa (p de Pillai 0.16; permutación 0.15; 19 centros, potencia baja): evidencia insuficiente para recomendar. |
| Concentración de la oferta por AGEB (HHI 869, Gini 0.34) | Solo 134 establecimientos de hospedaje, 22 de 154 AGEB ocultas por privacidad; la base de 19 AGEB cubre 106 establecimientos. Útil como contexto territorial, frágil como conclusión. |
| Experimento y optimización de E2 | Son resultados de ingeniería del propio pipeline, sin utilidad para el cliente de turismo. |

**Sello TDL.** No está obtenido; este documento no lo declara ni lo anticipa.
