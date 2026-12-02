# Plan de videos: respaldo del Demo Day y video de 2 minutos para el portafolio

Dos piezas distintas. El PDF exige un video grabado del flujo completo como plan B (p. 34; con él, el criterio de demo baja a la mitad) y un video de 2 minutos para el portafolio (p. 22). Ninguna grabación existe todavía. Todo lo que se muestre debe ser real y estar en `main`; no se simulan resultados ni se editan cifras.

## 1. Herramientas de grabación en Windows (conocidas)
Verifique cada una en su equipo antes del Demo Day: las versiones de Windows difieren.
| Herramienta | Cómo se usa | Límites conocidos |
|---|---|---|
| **Xbox Game Bar** (incluida en Windows) | `Win + G` abre la barra; `Win + Alt + R` inicia y detiene la grabación de la ventana activa | Graba una aplicación (por ejemplo el navegador), **no** el Escritorio ni el Explorador de archivos; hay que activarla en Configuración si está desactivada |
| **Herramienta Recortes** en Windows 11 | Abrir «Recortes», elegir el modo de video, seleccionar el área y grabar | Disponible solo en versiones recientes de Windows 11; grabación del área seleccionada |
| **OBS Studio** (gratuita, de código abierto) | Crear una escena, añadir como fuente la captura de pantalla o de ventana y el micrófono; «Iniciar grabación»; comprobar en una prueba de 10 segundos que se oye el audio | Requiere configurarla; más control (micrófono, varias ventanas) |
| **PowerPoint** | «Grabar presentación» si se quiere narrar las diapositivas | Solo para diapositivas |

Elegir **una** herramienta y probarla hoy con una grabación de 10 segundos (imagen y audio). Si se usa Game Bar, abrir la terminal y el navegador por separado y grabar cada paso (la barra graba ventanas, no el escritorio completo).

## 2. Video de respaldo del flujo completo (plan B)
- **Objetivo:** mostrar, sin cortes engañosos, que los datos llegan, pasan la puerta de calidad y actualizan el tablero. Se reproduce solo si la demo en vivo falla ([`pitch-guion.md`](pitch-guion.md) §5).
- **Duración objetivo:** 3 minutos (la misma ventana de la demo), narración de B o A.
- **Hay que grabarlo antes del Demo Day (2-dic).**

| Toma | Duración | Qué se muestra | Qué se dice |
|---|---|---|---|
| 1 | 0:20 | Actions: el flujo `captura-diaria-denue` con su historial; lanzar la ejecución manual (o mostrar la del día) | «Los datos llegan de DENUE y quedan en el bronce con su hash» |
| 2 | 0:40 | Resultado de la puerta de calidad (`pipeline.ejecutar`): leídos, aceptados, rechazados, cuarentena | «Nada se descarta en silencio; lo rechazado va a cuarentena con su motivo» |
| 3 | 0:30 | Línea nueva en la bitácora de capturas y el bronce con su manifiesto | «Cada captura queda registrada» |
| 4 | 0:50 | Tablero: pestaña «Resumen», bloque «Calidad de la captura», «Proyección 2025–2027» con el rótulo de pronóstico histórico | «El pronóstico se hizo con datos hasta 2024; la franja es su incertidumbre» |
| 5 | 0:40 | «Fuentes y datos» y los límites: disponibilidad 43.75 %, Sello no obtenido | «Decimos lo que no cumplimos» |

**Lista de verificación**
- [ ] Resolución legible (texto del navegador al 125 % o más) y audio probado.
- [ ] Notificaciones del sistema desactivadas; sin token, correos ni datos personales a la vista.
- [ ] El token y `TDL_CONTACTO` no aparecen en pantalla (el código enmascara el token, pero no abrir configuraciones).
- [ ] Una sola toma continua por bloque; no recortar para esconder esperas: si hay espera, se dice.
- [ ] El flujo grabado coincide con la demo en vivo (mismos pasos).
- [ ] Archivo guardado en el equipo del Demo Day y en un segundo medio (USB o nube).
- [ ] Nombre y fecha en el archivo; no se sube al repositorio si pesa mucho (un enlace en la ficha basta).
- [ ] Se graba sobre el flujo real `actualizar-datos` y `web` (ya en `main`); si una ejecución falla durante la grabación, se muestra el fallo y la restauración, no se esconde.

## 3. Video de 2 minutos para el portafolio
- **Objetivo:** que una persona sin formación estadística entienda qué descubrió el equipo, por qué es cierto y por qué puede confiar (criterio «terminado cuando» del PDF, p. 22).
- **Duración:** 2:00 exactos o menos; ritmo de unas 280 palabras habladas como máximo.
- **Estructura (guion de 2 min)**
| Tiempo | Contenido | Qué mostrar |
|---|---|---|
| 0:00–0:15 | El problema: quién necesita la ocupación de Manzanillo y para qué | Portada y una frase |
| 0:15–0:40 | De dónde salen los datos (DataTur, DENUE) y su licencia | Esquema bronce, plata, oro |
| 0:40–1:10 | Un hallazgo y su incertidumbre | Uno de los tres hallazgos validados ([`reporte-inteligencia.md`](reporte-inteligencia.md)), por ejemplo «+8.3 puntos desde 2019, pero 2.6 por menor oferta», con su margen |
| 1:10–1:35 | Cómo sabemos que es cierto: puerta de calidad, pruebas, error del pronóstico | Resumen de la puerta de calidad |
| 1:35–1:55 | Lo que no cumplimos y lo que aprendimos: disponibilidad 43.75 %, MANOVA sin diferencia detectable | Semáforo de las seis condiciones del Sello |
| 1:55–2:00 | Cierre y enlace al repositorio | URL |

**Lista de verificación**
- [ ] Sin cifras que no estén en el repositorio; el hallazgo se dice con su margen.
- [ ] Rótulo visible: «pronóstico histórico generado con datos hasta 2024».
- [ ] No se dice «Sello obtenido» ni se muestran logos de organismos que no lo respaldan.
- [ ] No se incluyen testimonios ni citas de terceros.
- [ ] Subtítulos o texto en pantalla de las cifras clave.
- [ ] Declaración de IA generativa en la descripción o en la ficha ([`ENTREGA.md`](ENTREGA.md)).
- [ ] Ambas integrantes aparecen o son mencionadas; la locución la graba quien la firma.

## 4. Orden de trabajo
1. Hoy: probar la herramienta y ensayar las tomas 1 a 3 del respaldo.
2. Antes del Demo Day: grabar el respaldo completo y copiarlo.
3. 3 y 4-dic: grabar el video de 2 minutos con los hallazgos validados y enlazarlo en [`ENTREGA.md`](ENTREGA.md).

## 5. Secuencia exacta de grabación
Cada paso se graba en una sola toma; si hay espera, se dice. Nada de tokens, correos ni configuraciones a la vista.

**Video de respaldo del flujo (3:00) · grabar antes del Demo Day**
1. Preparar: cerrar notificaciones, navegador al 125 %, pestañas abiertas en este orden: Actions (`actualizar-datos`), la última ejecución terminada, la plataforma React, el tablero de Streamlit.
2. Toma 1 (0:20): Actions → `captura-diaria-denue`, historial y última captura exitosa.
3. Toma 2 (0:40): ejecución de `actualizar-datos`: trabajos `actualizar`, `agebs` y `web-datos` en verde; abrir el registro de la puerta de calidad (leídos, aceptados, rechazados).
4. Toma 3 (0:30): el flujo `web` disparado por `actualizar-datos` y su despliegue; la nueva línea de la bitácora de capturas.
5. Toma 4 (0:50): la plataforma React: «Transparencia» (corte y fecha de generación), «Territorio» (mapa por AGEB) y «Pronósticos» con su rótulo de pronóstico histórico; después, el tablero de Streamlit con el mismo corte.
6. Toma 5 (0:40): «Transparencia»: disponibilidad 43.75 % y Sello no obtenido.
7. Guardar en dos medios; revisar que se oiga y se lea; no subir al repositorio si pesa mucho.

**Video de portafolio (2:00) · grabar el 3 o el 4-dic**
1. Escribir el texto (máximo 280 palabras) con las cifras del reporte de inteligencia y confirmarlo contra el repositorio.
2. Grabar primero la pantalla: portada, esquema de capas, un hallazgo con su gráfica, resumen de la puerta de calidad, semáforo del Sello.
3. Grabar después la locución de quien firma y montar con subtítulos de las cifras.
4. Revisar la lista de verificación del §3 y declarar el uso de IA generativa en la ficha.
5. Enlazar el video en [`ENTREGA.md`](ENTREGA.md).
