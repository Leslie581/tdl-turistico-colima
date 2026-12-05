# Contenido definitivo de las diapositivas (pitch y demo en 7 minutos)

Versión del 2026-12-04, con la plataforma publicada (rediseño de B, PR #49) y las métricas dinámicas con corte al 2026-12-04. Archivo editable: [`presentacion/diapositivas-e4.pptx`](presentacion/diapositivas-e4.pptx) (constructor y fuentes de cada cifra en [`presentacion/README.md`](presentacion/README.md)); PDF de entrega: [`evidencia/diapositivas-e4.pdf`](evidencia/diapositivas-e4.pdf). Diez diapositivas, fondo claro, poco texto y tipografía grande; lo que se explica va en voz alta. Las gráficas de los tres hallazgos son nativas y salen de los JSON del repositorio. **Los 7 minutos incluyen la demo**; las preguntas cruzadas (5 min) van aparte. Estos tiempos sustituyen a los del guion del 1-dic ([`pitch-guion.md`](pitch-guion.md)), que conserva las frases de honestidad y el plan B.

| # | Título (la conclusión) | Qué se ve | Qué se dice (ideas clave, no lectura) | Fuente | Tiempo | Acumulado | Voz |
|---|---|---|---|---|---|---|---|
| 1 | ¿Cuándo y cuánto se llena Manzanillo? | Foto de la bahía (con atribución), la pregunta y quién decide | Problemática y cliente: hoteleros, asociación y dependencia de turismo planean personal, compras y promociones sin una referencia oficial | [`propuesta.md`](../E0/propuesta.md) | 0:30 | 0:30 | A |
| 2 | Datos oficiales convertidos en decisiones, con calidad visible | Cuatro propuestas de valor y captura de la plataforma publicada | Ocupación comparada (64 centros), pronóstico con margen, oferta territorial, calidad publicada | [`web-plataforma.md`](web-plataforma.md) | 0:25 | 0:55 | A |
| 3 | Una cadena automática: de la fuente oficial a la plataforma | Cinco pasos (fuentes, captura, puerta de calidad, bronce-plata-oro, publicación) y tres cifras: 2 capturas al día, validada el 4-dic, 0 secretos | Bronce intacto con hash; lo rechazado a cuarentena; si la puerta falla, no se publica | [`automatizacion-flujos.md`](automatizacion-flujos.md) | 0:30 | 1:25 | A |
| 4 | 1 · Manzanillo está a media tabla entre los destinos de playa | Barras de ocupación 2024 de los 19 destinos de playa, Manzanillo resaltado; 54.7 % y 11 de 19 | Lugar 30 de 63 con margen 24 a 32; 3.2 puntos bajo la mediana de playa | [`hallazgos.md`](hallazgos.md) | 0:25 | 1:50 | B |
| 5 | 2 · De los +8.3 puntos, 2.6 vienen de menos cuartos | Columnas: 2019 (46.5), 2024 con la oferta de 2019 (52.1), 2024 observado (54.7) | Ocupados +12.1 %, disponibles −4.8 %; no sabemos la causa con estos datos | [`hallazgos.md`](hallazgos.md) | 0:25 | 2:15 | B |
| 6 | 3 · Septiembre es el valle predecible del año | Línea del perfil mensual 2022-2024 frente a su promedio | 43.3 %, 9.4 puntos bajo el promedio; diciembre es el pico; observación hasta 2024 | [`hallazgos.md`](hallazgos.md) | 0:25 | 2:40 | B |
| 7 | Decimos cuánto sabemos y cuánto no | Captura del pronóstico histórico con su franja; RMSE 2.64 frente a 2.75; MANOVA n = 19; lo que no tenemos | Incertidumbre y limitaciones: ventaja pequeña del modelo; «no se detecta» no es «son iguales»; sin tarifas, cuartos por establecimiento ni datos posteriores a 2024 | [`pronostico.md`](../E1/pronostico.md), [`multivariado.md`](../E3/multivariado.md) | 0:30 | 3:10 | B |
| 8 | Demo: captura, puerta de calidad y publicación | Cuatro pasos de la demo; «en vivo» y «plan B» | Se conduce la demo en vivo (o el video de respaldo si falla, diciéndolo) | [`demo-en-vivo.md`](demo-en-vivo.md) | 2:15 | 5:25 | A conduce, B narra |
| 9 | Quién pagaría, cuánto cuesta operar y qué falta validar | Cliente y valor, costo de operar ($0 de infraestructura, el costo real es tiempo humano), precio hipotético 650 a 1,733 MXN al mes; rótulo **SUPUESTOS · sin venta ni precio aceptado**; interés de la persona de E0 sin carta ni video | Modelo de negocio y sostenibilidad: el precio sale de una fórmula con supuestos; Pages no admite un servicio comercial | [`modelo-negocio.md`](modelo-negocio.md) §0 | 0:45 | 6:10 | B y A |
| 10 | Resultado: un observatorio que muestra también lo que falla | Semáforo de los seis criterios del Sello; disponibilidad 43.75 % en 14 días (7 de 16), 66.67 % acumulada (20 de 30), 5 de 7 días desde la reparación; «Sello TDL no obtenido · corte 4-dic»; frase de cierre | Cuatro criterios en verde, reproducibilidad parcial, disponibilidad en rojo por un defecto nuestro ya corregido; el 14-dic es un escenario; qué se lleva el cliente | `web/public/data/calidad.json`, [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md) | 0:50 | 7:00 | A y B |

Total: 7:00 con la demo. Si hay atraso, se recortan primero las diapositivas 2 y 7 (10 s cada una); la demo sale a las 5:25 aunque no haya terminado.

## Preguntas cruzadas (5 minutos, aparte)
Se preparan con la guía cruzada de [`preguntas-cruzadas.md`](preguntas-cruzadas.md): cada integrante contesta su materia y debe poder contestar la de la otra.

## Qué no va en las diapositivas
- Calificaciones, puntos ni autoevaluaciones.
- El Sello TDL como obtenido, o la fecha del 14-dic como resultado.
- Cartas, testimonios, logotipos o clientes que no existan; el escenario de precio sin su rótulo de supuesto.
- Datos individuales de establecimientos (coordenadas, claves, nombres).

## Entrega del archivo
PDF en `docs/E4/evidencia/diapositivas-e4.pdf` y fuente editable en `docs/E4/presentacion/`. Si se presenta con una versión distinta, se entrega la que se presentó y se anota la diferencia.
