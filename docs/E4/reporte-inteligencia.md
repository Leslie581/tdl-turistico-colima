# Reporte de inteligencia: la ocupación hotelera de Manzanillo, 2016–2024
Para asociaciones hoteleras, dependencias de turismo y organismos de desarrollo económico · Observatorio de Ocupación Hotelera de Colima — Manzanillo · Equipo A (Leslie Valadez Macías) y B (Eimy Melissa Urbina Meza) · Corte de datos: diciembre de 2024

## Lo esencial en tres líneas
1. **Manzanillo está a media tabla:** en 2024 ocupó **54.7 de cada 100 cuartos** disponibles, lugar 30 de 63 destinos y 11 de 19 destinos de playa.
2. **Se recuperó mejor que la mayoría tras el COVID, pero casi un tercio de la mejora se debe a que hay menos cuartos disponibles**, no a más huéspedes.
3. **Septiembre es el mes bajo, año tras año**, y la diferencia entre el mejor y el peor mes se ha reducido.

## De dónde salen los datos y qué tan seguros son
Usamos las cifras oficiales de ocupación de la Secretaría de Turismo (DataTur, licencia CC BY 4.0) de 64 destinos, mes por mes, de enero de 2016 a diciembre de 2024, solo para hoteles de 2 a 5 estrellas. La ocupación es el total de cuartos ocupados entre el total de cuartos disponibles. **Los datos llegan hasta diciembre de 2024:** lo posterior no es observación. Las cifras de 2025 en adelante que mostramos son un *pronóstico histórico generado con datos hasta 2024*, no una predicción hecha hoy. Los rangos de incertidumbre de este reporte miden cuánto cambia la cifra si se consideran otros meses del año u otros destinos; no cubren errores de la fuente.

## Hallazgo 1. A media tabla, por debajo de los destinos de playa
| 2024 | Cifra | Margen (95 %) |
|---|---|---|
| Ocupación de Manzanillo | **54.7 %** | 51.8 % a 57.3 % |
| Lugar entre 63 destinos | **30** | 24 a 32 |
| Lugar entre 19 destinos de playa | **11** | 10 a 13 |
| Mediana nacional / de playa | 51.3 % / 57.9 % | |

Los tres primeros (Nuevo Nayarit, Riviera Maya y Cancún) superan a Manzanillo por más de 19 puntos y tienen un perfil muy distinto. **Recomendación:** compararse con los destinos de playa (3.2 puntos por debajo de su mediana), no con los líderes. Cuatro destinos están a menos de 2 puntos de Manzanillo, así que subir o bajar un lugar no significa mucho. **Lo que no podemos decir:** que Manzanillo «rinda mal»; no tenemos tarifas, ingresos ni costos, ni las causas de la diferencia.

## Hallazgo 2. Buena recuperación, pero con menos cuartos
Entre 2019 y 2024 la ocupación pasó de 46.45 % a 54.72 %: **+8.3 puntos** (8.27 sin redondear), contra **+1.2 puntos de mediana nacional** (lugar 11 de 63). Recuperó su nivel de 2019 a los 30 meses de marzo de 2020 (mediana nacional: 32). Pero los cuartos disponibles bajaron 4.8 % mientras los ocupados subieron 12.1 %: **2.6 de los 8.3 puntos vienen de la menor oferta** y 5.6 de más demanda. El margen del +8.3 va de +3.1 a +13.5: es una mejora real en signo, de tamaño incierto. **Recomendación:** comunicar la recuperación con sus dos mitades y vigilar que una reapertura de cuartos no baje la ocupación aunque la demanda siga creciendo; antes de invertir, confirmar la oferta real con otra fuente, porque el directorio de establecimientos del INEGI no trae cuartos. **Lo que no podemos decir:** que alguna medida local causó la mejora (es una observación, no un experimento) ni que el crecimiento continuará.

## Hallazgo 3. Septiembre es el mes bajo
En promedio de 2022 a 2024, septiembre tuvo **43.3 %** de ocupación, **9.4 puntos menos que el promedio anual**; abril, julio y diciembre son los meses altos. Septiembre fue el mes más bajo del año en **6 de los 7 años** sin efecto COVID (la excepción fue febrero de 2022). La diferencia entre el mejor y el peor mes bajó de 27 a 35 puntos (2016–2019) a **16.3 puntos en 2024**. **Recomendación:** programar mantenimiento, capacitación y promociones de temporada baja en septiembre y octubre, y revisar paquetes con datos propios de cada hotel. **Lo que no podemos decir:** que una promoción en septiembre suba la ocupación, ni cuánta habrá en un septiembre futuro: las bandas del pronóstico son muy anchas (de 23 % a 64 % para un mes), y la reducción de la estacionalidad cubre pocos años.

## Qué esperar del pronóstico y cuánto confiar en el observatorio
El modelo elegido (SARIMA, calculado con datos hasta 2024) reproduce la forma estacional, pero su ventaja sobre un método ingenuo es pequeña (error de 2.64 contra 2.75 puntos); úsese para ver el patrón del año, no para fijar un mes. En cuanto a la **confianza en el sistema**: cada cifra de este reporte se calcula con código y datos versionados que cualquiera puede reproducir, con controles de calidad y de privacidad documentados. Como limitación, la captura diaria automática de la oferta de hospedaje tuvo fallas en noviembre de 2026 y su disponibilidad medida (43.75 % en 14 días) está por debajo de nuestra meta; esto no afecta las cifras de ocupación de DataTur de este reporte, que son un archivo oficial fijo, pero sí la frescura de la oferta. Fuentes y metodología: `docs/E4/hallazgos.md`.
