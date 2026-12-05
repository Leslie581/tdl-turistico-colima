# Pitch del Demo Day (2026-12-02): guion de 7 minutos

Formato del PDF (p. 34): 7 minutos de pitch **y demo**, 5 de preguntas cruzadas, «al minuto 7 se corta». El PDF (p. 22) pide organizarlo en las tres preguntas del cliente y evitar leer diapositivas. Este guion fija contenido, orden y tiempos; el diseño visual lo decide el equipo. **A** = Leslie (Ingeniería de Datos y Calidad); **B** = Eimy (Estadística).

> Los tres hallazgos ya están validados ([`hallazgos.md`](hallazgos.md), [`reporte-inteligencia.md`](reporte-inteligencia.md)): Manzanillo en el lugar 30 de 63 destinos con 54.7 % en 2024; recuperación de +8.3 puntos de los cuales 2.6 vienen de menor oferta; septiembre como mes bajo. Se dicen con su margen y como observaciones hasta 2024; lo posterior es pronóstico histórico.

## 1. Línea de tiempo (minuto a minuto, actualizada el 2026-12-04)
Diez diapositivas; **los 7 minutos incluyen la demo** y las preguntas cruzadas (5 min) van aparte. El detalle de cada diapositiva está en [`diapositivas-contenido.md`](diapositivas-contenido.md).

| Tiempo | Bloque | Quién | Diapositivas |
|---|---|---|---|
| 0:00–0:30 | Problemática y cliente | A | 1 |
| 0:30–1:25 | Propuesta de valor y arquitectura (**¿de dónde salen los datos?**) | A | 2 y 3 |
| 1:25–2:40 | Tres hallazgos con su margen | B | 4, 5 y 6 |
| 2:40–3:10 | Incertidumbre y limitaciones (**¿cómo sabemos que es cierto?**) | B | 7 |
| 3:10–5:25 | **Demo en vivo (2:15)**: captura, puerta de calidad y publicación | A conduce, B narra | 8 |
| 5:25–6:10 | Modelo de negocio y sostenibilidad | B y A | 9 |
| 6:10–7:00 | Resultados y cierre (**¿por qué se puede confiar?**). **Se corta al minuto 7** | A y B | 10 |

Margen: ningún bloque debe usar todo su tiempo; la demo se corta por señal (§4), no por terminar.

## 2. Contenido y estructura de cada diapositiva
Ver [`diapositivas-contenido.md`](diapositivas-contenido.md) (título, qué se ve, qué se dice, fuente y tiempo de cada una de las diez diapositivas). Máximo una idea por diapositiva; cada cifra se ubica en el repositorio ([`presentacion/README.md`](presentacion/README.md)).

## 3. Lo que se dice con honestidad (frases base)
- **Disponibilidad.** «La captura corrió 7 de 16 veces en los últimos 14 días: 43.75 %, no 95 %. Siete capturas se perdieron del 23 al 29 de noviembre por un defecto nuestro, ya corregido. Por eso el Sello no está obtenido. Si la captura corre cada día, el criterio podría cumplirse el 14 de diciembre; es un escenario, no un resultado.» Fuente: [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md).
- **MANOVA.** «No detectamos diferencia entre los tres tipos de centro de playa. Eso no prueba que sean iguales: con 19 centros hay poca potencia. Además, con 171 filas el resultado habría sido pseudorreplicación y lo descartamos.» Fuente: [`multivariado.md`](../E3/multivariado.md) §4 y §8.
- **Optimización.** «Medimos la mejora: una regla aislada bajó 92.8 %, pero en el proceso completo fue 2.2 %. Es pequeña y lo decimos.» Fuente: [`optimizacion.md`](../E3/optimizacion.md).
- **Pronóstico.** «Es un pronóstico histórico generado con datos hasta 2024; no es una predicción respecto de hoy.» El modelo elegido por RMSE no supera a la referencia ingenua en MAE ni MAPE ([`pronostico.md`](../E1/pronostico.md) §4).
- **Reproducibilidad.** «La verificó una integrante en otro equipo; no hay un tercero ajeno al equipo.»

## 4. Demo en vivo (2 minutos 15 segundos): señales
**Antes:** abrir con anticipación (10 min antes) las pestañas: Actions de la captura, el tablero público, una copia local del tablero y el video de respaldo ([`plan-videos.md`](plan-videos.md)). Comprobar que el token y `TDL_CONTACTO` están configurados y que el tablero carga.

| Reloj | Acción | Se ve |
|---|---|---|
| **3:10 señal de entrada** (B dice: «Leslie, mostramos cómo llegan los datos») | A abre Actions y lanza la captura manual (`workflow_dispatch`) o muestra la ejecución del día | Ejecución de `captura-diaria-denue` |
| 3:35 | Resumen de la puerta de calidad: leídos, aceptados, rechazados, cuarentena (salida de `pipeline.ejecutar`) | Registros rechazados con su motivo |
| 4:15 | Nueva línea en la bitácora de capturas | Fecha y resultado de la captura |
| 4:45 | Plataforma y tablero: bloque «Calidad de la captura» y pestaña «Proyección 2025–2027» con la fecha de la última captura | Fecha actualizada y franja de incertidumbre |
| **5:25 señal de salida** (A dice: «Eso es lo que llega; ahora quién lo pagaría») | Se cambia a la diapositiva 9, **aunque la demo no haya terminado** | — |

Notas sobre el flujo: la captura escribe bronce y bitácora; al terminar con éxito, `actualizar-datos` regenera plata y oro, el agregado por AGEB y los JSON de la plataforma web, y `web` publica React (cadena validada en GitHub el 2026-12-02, ejecución #4; ver [`demo-en-vivo.md`](demo-en-vivo.md) y [`automatizacion-flujos.md`](automatizacion-flujos.md)). Para no esperar el despliegue frente al jurado, la demo lanza `actualizar-datos` y muestra el resultado de una ejecución ya terminada y la plataforma con el corte nuevo. Si Actions falla, se ejecuta el mismo comando en local. Una captura puede resultar `omitida_duplicada`: eso no es falla y se explica en una frase.

## 5. Plan B si falla la demo
1. **Criterio de falla:** Actions o el tablero no responden 20 segundos después de la señal de entrada. Se decide al instante, sin depurar frente al jurado.
2. **Primer respaldo:** copia local del tablero y ejecución local de `pipeline.ejecutar` (preparada y probada antes).
3. **Segundo respaldo:** el video grabado del flujo completo ([`plan-videos.md`](plan-videos.md)); se reproduce con sonido apagado y B narra. El PDF avisa que con el video el criterio de demo baja a la mitad (p. 34): se dice la verdad, «la demo en vivo falló; este es el flujo grabado».
4. En cualquier caso se pasa a la diapositiva 9 a las 5:25.

## 6. Reparto de turnos
| Parte | A (Leslie) | B (Eimy) |
|---|---|---|
| Apertura y cierre | Apertura | Cierre |
| Pregunta 1: datos | Habla | Escucha; puede completar con la limitación de DataTur |
| Demo | Conduce | Narra el significado de lo que se ve |
| Pregunta 2: cierto | Interviene solo en la pregunta cruzada | Habla (pronóstico, MANOVA, hallazgos) |
| Pregunta 3: confianza | Habla (puerta de calidad, disponibilidad, Sello) | Aporta la revisión estadística y el clon limpio |
| Preguntas cruzadas | Contesta Ingeniería de Datos y Calidad; debe poder contestar Estadística | Contesta Estadística; debe poder contestar Datos y Calidad |

Ambas deben poder explicar cualquier parte (defensa individual, PDF p. 23): ver la guía de estudio cruzada en [`preguntas-cruzadas.md`](preguntas-cruzadas.md).

## 7. Ensayo cronometrado (lista de verificación)
- [ ] Ensayo 1 con cronómetro y sin diapositivas de lectura: ¿termina en 6:30 a 7:00 incluida la demo?
- [ ] Cada bloque respeta su tiempo (±10 s): problema 0:30, valor y arquitectura 0:55, hallazgos 1:15, incertidumbre 0:30, demo 2:15, negocio 0:45, cierre 0:50.
- [ ] Ensayo 2 con la demo real y la señal de entrada y de salida dichas en voz alta.
- [ ] Ensayo 3 simulando una falla (desconectar la red) y pasando al plan B sin pausa de más de 20 s.
- [ ] Cada integrante contesta tres preguntas de la parte de la otra (guía cruzada) sin leer.
- [ ] Las frases de honestidad (§3) se dicen sin suavizar las cifras.
- [ ] Cada hallazgo se dice con su margen y como observación hasta 2024.
- [ ] Verificación de los 10 minutos previos: token y `TDL_CONTACTO`, captura disponible, tablero cargando, copia local, video de respaldo abierto, batería y pantalla.
- [ ] `main` congelado el 2-dic (sin merges salvo emergencia): propuesta pendiente de autorización del usuario.
