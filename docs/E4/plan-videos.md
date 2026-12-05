# Plan de videos: respaldo del flujo completo y video de 2 minutos para el portafolio

Versión definitiva del 2026-12-04 (el video de respaldo se ajustó a 2:15, el bloque de la demo en el pitch de 7 minutos). Dos piezas distintas: el video del flujo completo que el PDF exige como plan B (p. 34) y el video de 2 minutos para el portafolio (p. 22). **Ambas grabaciones existen (2026-12-04); enlaces en [`ENTREGA.md`](ENTREGA.md).** Todo lo que se muestra es real y está publicado (código del PR #47; métricas con corte en la captura del 2026-12-03 de las 09:51). Si al grabar las cifras dinámicas ya cambiaron, se dice la cifra que aparece en pantalla y su fecha de corte: no se edita para que coincida con este guion.

## 1. Herramientas de grabación en Windows (conocidas)
Verifique cada una en su equipo antes del Demo Day: las versiones de Windows difieren.
| Herramienta | Cómo se usa | Límites conocidos |
|---|---|---|
| **Xbox Game Bar** (incluida en Windows) | `Win + G` abre la barra; `Win + Alt + R` inicia y detiene la grabación de la ventana activa | Graba una aplicación (por ejemplo el navegador), **no** el Escritorio ni el Explorador de archivos; hay que activarla en Configuración si está desactivada |
| **Herramienta Recortes** en Windows 11 | Abrir «Recortes», elegir el modo de video, seleccionar el área y grabar | Disponible solo en versiones recientes de Windows 11; grabación del área seleccionada |
| **OBS Studio** (gratuita, de código abierto) | Crear una escena, añadir como fuente la captura de pantalla o de ventana y el micrófono; «Iniciar grabación»; comprobar en una prueba de 10 segundos que se oye el audio | Requiere configurarla; más control (micrófono, varias ventanas) |
| **PowerPoint** | «Grabar presentación» si se quiere narrar las diapositivas | Solo para diapositivas |

Elegir **una** herramienta y probarla hoy con una grabación de 10 segundos (imagen y audio). Si se usa Game Bar, abrir la terminal y el navegador por separado y grabar cada paso (la barra graba ventanas, no el escritorio completo).

## 2. Video del flujo completo (plan B) · 2:15 · graba A, narra B (o A)
**Antes de grabar:** notificaciones desactivadas, navegador al 125 %, sin token, correos ni configuraciones a la vista. Pestañas en este orden: (1) Actions → `captura-diaria-denue`; (2) Actions → `actualizar-datos`, ejecución 47160432505 (o la más reciente en verde); (3) Actions → `web`, su despliegue; (4) plataforma web; (5) Streamlit. Una toma continua por bloque; si hay espera, se dice.

| Toma | Tiempo | Qué se muestra (pantalla) | Qué se dice (texto de la narración) |
|---|---|---|---|
| 1 | 0:00–0:20 | Historial de `captura-diaria-denue`: ejecuciones programadas de las 07:17 y 13:17 (hora local) y la última en verde | «Dos veces al día, GitHub Actions consulta la API del DENUE del INEGI. Lo que llega se guarda intacto, con su huella digital, en la capa bronce.» |
| 2 | 0:20–0:50 | `actualizar-datos`: los trabajos `actualizar`, `agebs` y `web-datos` en verde; abrir el resumen de la puerta de calidad (leídos, aceptados, rechazados) | «Al terminar la captura empieza la actualización. Primero la puerta de calidad: cada registro leído se acepta o se rechaza con su motivo, y las cuentas deben cuadrar. Si algo falla, se conserva la última publicación válida.» |
| 3 | 0:50–1:10 | El flujo `web` disparado por `actualizar-datos` y su despliegue a GitHub Pages | «Si todo pasa, se regeneran los datos de la plataforma y se publica sin intervención.» |
| 4 | 1:10–1:45 | Plataforma web: Panorama (fecha de corte), Inteligencia territorial (mapa por AGEB), Pronósticos (rótulo «pronóstico histórico con datos hasta 2024»); después Streamlit con la misma fecha | «La plataforma muestra el corte de los datos. El mapa agrega por zona: nunca se publica un negocio individual. El pronóstico se calculó con datos hasta 2024 y lleva su franja de incertidumbre. Streamlit es el respaldo y muestra los mismos datos.» |
| 5 | 1:45–2:15 | Transparencia y calidad: disponibilidad en 14 días, acumulada, desde la reparación y «Sello no obtenido» | «Y mostramos lo que no cumplimos: al corte del <fecha en pantalla>, la captura funcionó <cifra en pantalla> de las veces en 14 días, lejos del 95 % que pide el Sello TDL. El Sello no está obtenido; la fecha estimada es un escenario.» |

**Sobre `agebs`:** la corrección (PR #48) está en `main` y se validó en producción el 4-dic (`actualizar-datos` 47429270427). Para no esperar, se graba esa ejecución ya terminada o la del día; si algo falla, se graba tal cual y se dice.

## 3. Video de portafolio · 2:00 · narración de 270 palabras
Lo graban las dos (la locución la graba quien la firma). Texto en pantalla con las cifras clave; enlace al repositorio al final; declaración de IA generativa en la descripción.

| Tiempo | Pantalla | Narración (borrador para ajustar con su voz) |
|---|---|---|
| 0:00–0:15 | Portada de la plataforma con la bahía | «Si administras un hotel en Manzanillo, decides cuánto personal contratar y cuándo lanzar promociones. Construimos un observatorio para decidirlo con datos oficiales.» |
| 0:15–0:40 | Esquema bronce → plata → oro y las fuentes | «Usamos la ocupación hotelera de la Secretaría de Turismo, de 2016 a 2024, y el directorio de negocios del INEGI, que capturamos dos veces al día. Cada dato pasa una puerta de calidad antes de publicarse.» |
| 0:40–1:10 | Hallazgo 2 con su gráfica y el margen | «Un hallazgo: de 2019 a 2024 la ocupación de Manzanillo subió 8.3 puntos, mucho más que la mediana del país. Pero 2.6 de esos puntos vienen de que hay menos cuartos, no de más turistas. Por eso cada cifra lleva su margen.» |
| 1:10–1:35 | Pronóstico con franja; puerta de calidad | «¿Cómo sabemos que es cierto? Comparamos modelos con un criterio fijado antes, y reportamos que el elegido apenas supera a uno simple. Las pruebas automáticas cubren la mayor parte del código.» |
| 1:35–1:55 | Transparencia y calidad: disponibilidad | «Y decimos lo que falla: un error nuestro detuvo la captura una semana; hoy la disponibilidad está por debajo del 95 % y el Sello de calidad no está obtenido.» |
| 1:55–2:00 | URL del repositorio y nombres | «Observatorio Turístico Colima-Manzanillo. Leslie Valadez y Eimy Urbina.» |

## 4. Lista de verificación (ambos videos)
- [ ] Herramienta probada con 10 segundos de imagen y audio (§1).
- [ ] Ninguna cifra que no esté en pantalla o en el repositorio; los hallazgos con su margen.
- [ ] Rótulo visible «pronóstico histórico con datos hasta 2024».
- [ ] No se dice «Sello obtenido», «cliente» ni «Demo Day» como hechos sin evidencia; sin testimonios ni logos ajenos.
- [ ] Sin token, `TDL_CONTACTO`, correos ni datos personales en pantalla.
- [ ] Archivos con nombre y fecha, en dos medios; se publican como enlace (YouTube no listado o Drive) y el enlace va en [`ENTREGA.md`](ENTREGA.md); no se suben al repositorio si pesan mucho.
