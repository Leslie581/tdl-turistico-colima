# E4: requisitos oficiales frente a mejoras propias

Corte: 2026-12-01. Fuente de los requisitos: PDF del Proyecto Integrador (páginas citadas). Este documento es una lista interna de requisitos y de la evidencia que existe; **no asigna puntos ni estima calificaciones**. Lo que aún no existe se marca «pendiente» y no lleva enlace.

## 1. Requisitos del PDF
| # | Requisito (PDF) | Pág. | Evidencia que existe en `main` | Estado |
|---|---|---|---|---|
| 1 | Pitch de 7 min (pitch y demo) más 5 min de preguntas cruzadas de los tres docentes, organizado en las tres preguntas del cliente; al minuto 7 se corta | 22, 34 | [`pitch-guion.md`](pitch-guion.md), [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Guion listo; diapositivas y ensayo pendientes (las prepara el equipo) |
| 2 | Demo en vivo: datos que llegan, pasan la puerta de calidad y actualizan el tablero | 22 | Captura DENUE en Actions ([`captura-diaria.yml`](../../.github/workflows/captura-diaria.yml)), [`pipeline/`](../../pipeline), [`tablero/streamlit_app.py`](../../tablero/streamlit_app.py) | El oro se regenera a mano al cerrar cada entrega: el flujo automático captura a tablero está pendiente (se creará en otra rama; sin ese flujo la demo usa el comando local, ver [`pitch-guion.md`](pitch-guion.md) §4) |
| 3 | Plan B obligatorio: video grabado del flujo completo (con él, el criterio de demo baja a la mitad) | 34 | [`plan-videos.md`](plan-videos.md) | Plan escrito; grabación pendiente |
| 4 | Reporte de inteligencia de 2 páginas: tres hallazgos, evidencia en lenguaje claro, recomendaciones, incertidumbre comunicada | 22, 28 | [`reporte-inteligencia-esquema.md`](reporte-inteligencia-esquema.md) | Esquema listo; **pendiente de hallazgos validados** (los valida otra línea de trabajo, rama `feature/e4-datos-web`) |
| 5 | Reporte técnico final en el repositorio (arquitectura, fuentes, limpieza, análisis con supuestos, sistema de calidad, auditoría, lecciones) | 22 | [`reporte-tecnico-estructura.md`](reporte-tecnico-estructura.md) (índice) | Índice listo; el reporte (`docs/E4/reporte-tecnico.md`) está pendiente |
| 6 | Relatoría final E0 a E4 con una reflexión de cada integrante sobre las tres materias | 22 | [`relatoria-final-estructura.md`](relatoria-final-estructura.md); [`relatoria-E1.md`](../relatoria-E1.md), [`relatoria-E2.md`](../relatoria-E2.md), [`relatoria-E3.md`](../relatoria-E3.md) | Estructura lista; las reflexiones las escribe cada integrante (sin texto escrito aquí) |
| 7 | Modelo de negocio: quién paga, cuánto y por qué, con el costo de operar | 22 | [`modelo-negocio.md`](modelo-negocio.md) | Escrito con precios como hipótesis; falta validar con clientes |
| 8 | Video de 2 minutos para el portafolio | 22 | [`plan-videos.md`](plan-videos.md) | Guion listo; grabación pendiente |
| 9 | Defensa individual: cada integrante responde sobre su parte y la de su compañera (factor 1.0 / 0.8 / 0.5); aplica en el Demo Day a E2, E3 y E4 | 23 | Guía de estudio cruzada en [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Material listo; el estudio es de cada integrante |
| 10 | Ficha `docs/E4/ENTREGA.md` con tres apartados por materia, relatoría e issues anteriores | 12, 33 | [`ENTREGA.md`](ENTREGA.md) | Borrador con lo existente y «pendiente» donde no |
| 11 | Etiqueta `e4` antes de las 23:59 del día de entrega (lo tardío se evalúa sobre 70) | 8 | — | Pendiente; solo con autorización del usuario y CI en verde |
| 12 | Uso de IA generativa declarado (herramienta y para qué) | 8, 33 | Sección en cada relatoría; [`ENTREGA.md`](ENTREGA.md) | Declarado; se repite en la relatoría final |
| 13 | Reproducibilidad: cualquier persona clona y corre el análisis | 8 | [`README.md`](../../README.md), [`reproducibilidad-clon-limpio-b.md`](../E3/evidencia/reproducibilidad-clon-limpio-b.md) | Revisión dentro del equipo; no hay un tercero ajeno |
| 14 | Bono: Sello TDL obtenido (todos los criterios con evidencia) | 20, 28 | [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md), [`disponibilidad-y-sello.md`](../E3/disponibilidad-y-sello.md) | **No obtenido**: disponibilidad 43.75 % en 14 días frente a 95 %; recuperación proyectada 2026-12-14, solo escenario |
| 15 | Bono: cliente real (carta o video de alguien del sector que usaría o pagaría) | 28 | Plan en [`modelo-negocio.md`](modelo-negocio.md) §6 | Sin evidencia: no se fabrica |
| 16 | Registros PSP de cada integrante (E4 separado) | 32 | [`calidad/`](../../calidad/README.md) | Filas de E4 solo con actividades reales; nada se registra desde estos documentos |

## 2. Mejoras propias (no las pide el PDF)
Estas mejoras no sustituyen ningún requisito; se presentan como valor añadido y con su estado real. Ninguna debe consumir tiempo de los requisitos 1 a 10.

| Mejora | Qué aporta | Estado a 2026-12-01 | Riesgo |
|---|---|---|---|
| Aplicación web en React (estática, sin FastAPI) | Sitio estable y rápido que lee JSON generados por el pipeline | Propuesta; línea paralela en otra rama. El tablero oficial de la demo es el de Streamlit | Doble mantenimiento; poco tiempo antes del 2-dic |
| Comparador de 64 destinos | La capa plata ya contiene los 64 destinos de DataTur; el oro solo publica Manzanillo | Propuesta; las cifras exploratorias no están versionadas ni publicadas | Definición comparable entre destinos por verificar |
| DENUE ampliado (restaurantes, agencias, transporte, cultura) | Ecosistema económico turístico | Propuesta; un piloto limitado como máximo | Volumen, privacidad (no versionar coordenadas), una regla de calidad por código nuevo |
| Flujo automatizado captura, calidad, tablero (`actualizar-datos`) | Cierra el lazo que pide la demo (requisito 2): es **mejora de proceso y a la vez condición práctica del requisito** | Propuesto; pendiente de autorización y de prueba | No tocar la ruta de captura; no añadir pruebas que dependan de datos vivos (lección de las ejecuciones 31 y 32) |
| Comparaciones y pronóstico presentados con intervalos y límites en cada gráfica | Comunicación honesta de la incertidumbre (la pide el PDF; el estilo es nuestro) | En el tablero actual | — |

## 3. Cómo usar esta tabla
- Si una mejora compite por tiempo con un requisito de la sección 1, gana el requisito.
- Una mejora no se menciona en el pitch como hecha si no está en `main` y verificada.
