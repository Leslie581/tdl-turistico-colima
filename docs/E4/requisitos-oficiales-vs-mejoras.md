# E4: requisitos oficiales frente a mejoras propias

Corte: 2026-12-04. Versión publicada: rediseño de B (PR #49, `636f105`) con la corrección de `agebs` (PR #48); métricas dinámicas con corte en la captura programada del 2026-12-04 de las 15:28 (ejecución 47428923010). Fuente de los requisitos: PDF del Proyecto Integrador (páginas citadas). Lista interna de requisitos y evidencia; **no asigna puntos ni estima calificaciones**. Lo que no existe se marca «pendiente» y no lleva enlace.

## 1. Requisitos del PDF (entregables obligatorios de E4)
| # | Requisito (PDF) | Pág. | Evidencia en el repositorio | Estado al 2026-12-03 |
|---|---|---|---|---|
| 1 | Pitch de 7 min más 5 min de preguntas cruzadas, organizado en las tres preguntas del cliente | 22, 28, 34 | [`pitch-guion.md`](pitch-guion.md), [`diapositivas-contenido.md`](diapositivas-contenido.md) | Contenido definitivo de las diapositivas listo; archivo diseñado pendiente. La presentación del 2-dic no se registra aquí sin evidencia |
| 2 | Demo en vivo: datos que llegan, pasan la puerta de calidad y actualizan el tablero | 22, 28 | [`demo-en-vivo.md`](demo-en-vivo.md), [`automatizacion-flujos.md`](automatizacion-flujos.md), [`actualizar-datos.yml`](../../.github/workflows/actualizar-datos.yml) | Cadena automática funcionando: `actualizar-datos` 47160432505 y `web` 47160775699 en verde el 3-dic. Defecto de `agebs` corregido (PR #48) y comprobado con oro nuevo el 4-dic (`actualizar-datos` 47429270427, `web` 47429576803) |
| 3 | Plan B obligatorio: video grabado del flujo completo | 34 | [`plan-videos.md`](plan-videos.md) §2 | Guion definitivo; grabación pendiente |
| 4 | Reporte de inteligencia de 2 páginas: tres hallazgos, evidencia clara, recomendaciones, incertidumbre | 22, 28 | [`reporte-inteligencia.md`](reporte-inteligencia.md), [PDF](evidencia/reporte-inteligencia.pdf), [`hallazgos.md`](hallazgos.md) | Completo; usa DataTur hasta 2024 y no cambia con la captura diaria. Pendiente revisión final de B |
| 5 | Reporte técnico final (arquitectura, fuentes, limpieza, análisis con supuestos, calidad, auditoría, lecciones) | 22, 28 | [`reporte-tecnico.md`](reporte-tecnico.md) | Actualizado con la versión publicada; pendiente revisión de B (§5 y §10) |
| 5b | Reporte Técnico Ejecutivo en `docs/reporte-final.pdf` (instrucción adicional del docente): reproducir y operar el pipeline, relatoría y modelo de negocio | Docente | [`docs/reporte-final.pdf`](../reporte-final.pdf), fuente en [`docs/reporte-final/`](../reporte-final/README.md); control en [`matriz-cumplimiento.md`](matriz-cumplimiento.md) | Generado (162 páginas); se regenera con las reflexiones |
| 6 | Relatoría final E0 a E4 con una reflexión de cada integrante | 22 | [`relatoria-E4.md`](../relatoria-E4.md) | Historia actualizada al 3-dic; **pendientes las dos reflexiones y la conformidad** |
| 7 | Modelo de negocio: quién paga, cuánto y por qué, con el costo de operar | 22, 28 | [`modelo-negocio.md`](modelo-negocio.md) | Costos actuales, costos futuros y escenario de precio con supuestos rotulados; sin cliente ni precio validado |
| 8 | Video de 2 minutos para el portafolio | 22 | [`plan-videos.md`](plan-videos.md) §3 | Guion definitivo; grabación pendiente |
| 9 | Preguntas cruzadas y defensa individual | 23, 28 | [`preguntas-cruzadas.md`](preguntas-cruzadas.md) | Material listo |
| 10 | Ficha `docs/E4/ENTREGA.md` con tres apartados por materia | 12 | [`ENTREGA.md`](ENTREGA.md) | Actualizada al 3-dic; faltan los enlaces de videos y diapositivas |
| 11 | Etiqueta `e4` antes de las 23:59 del 4-dic y registro en el formulario | 12 | — | Pendiente; solo con autorización y CI en verde |
| 12 | Ningún issue abierto sin respuesta antes de la entrega | 13 | Issues #37 y #43 (alertas del bot) | #37 cerrado; #43 con la condición de cierre cumplida el 4-dic y comentario preparado |
| 13 | Umbrales de E4: completitud ≥ 95 %, cobertura ≥ 60 %, 0 secretos, 0 hallazgos críticos, reproducibilidad | 21 | [`solicitud-sello-tdl.md`](../E3/solicitud-sello-tdl.md) | Cumplen salvo reproducibilidad por un tercero ajeno (no existe; se declara) |
| 14 | Registros PSP/TSP de cada integrante (E4 separado) | 21 | [`calidad/e4/`](../../calidad/e4/README.md) | Actividades y defectos con evidencia recuperados; **duraciones por confirmar por cada integrante** |
| 15 | Uso de IA generativa declarado | 8 | [`ENTREGA.md`](ENTREGA.md), [`relatoria-E4.md`](../relatoria-E4.md) | Declarado |

### Bonos opcionales
| Bono | Pág. | Estado |
|---|---|---|
| Sello TDL obtenido (+5) | 20, 28 | **No obtenido**: 43.75 % en 14 días (7 de 16, del 21-nov al 4-dic) frente a 95 %; 66.67 % acumulada (20 de 30); 5 de 7 desde la reparación. La fecha 2026-12-14 es un escenario |
| Cliente real (+5) | 28 | **No acreditado**: la persona entrevistada en E0 vio una versión demo y manifestó interés en darle seguimiento; no hay carta, video ni venta |

## 2. Mejoras propias (no las pide el PDF)
No sustituyen ningún requisito; se presentan como valor añadido con su estado real.

| Mejora | Qué aporta | Estado al 2026-12-03 |
|---|---|---|
| Plataforma web React en GitHub Pages (8 secciones, contrato 1.4.0) | Vista principal del observatorio, sin servidor | Publicada ([`web-plataforma.md`](web-plataforma.md)) |
| Automatización captura → actualizar-datos → web | Publicación sin intervención (también sostiene el requisito 2) | Funcionando; corrección de `agebs` comprobada en producción el 4-dic ([`automatizacion-flujos.md`](automatizacion-flujos.md) §8) |
| Comparador de destinos de DataTur | Posición de Manzanillo entre 63 destinos | Publicado |
| DENUE ampliado (servicios por AGEB y 10 municipios de Colima) | Ecosistema económico turístico | Publicado con control de privacidad entre archivos |
| Capacidad de alojamiento (Anuario de Colima 2022) | Cuartos por municipio, tipo y categoría (corte 2021) | Publicado |
| Un solo cálculo del Sello para web y Streamlit | Mismas cifras en las dos plataformas | Publicado (PR #47) |
| Rediseño de interfaz de B (rama `feature/e4-ux-paneles-eimy`, desde `main` `77ac739`): panel comercial y analítico, modo claro y oscuro, mejoras visuales y de accesibilidad, correcciones de gráficas y aclaración del indicador de estacionalidad | Mejor lectura para el cliente y accesibilidad | **Publicado** (PR #49, `636f105`, desplegado el 4-dic; 66 pruebas de React y 64 capturas revisadas, según B) |
| Manual de usuario de la plataforma | Revisión de diseño y base del manual definitivo | Actualizado el 4-dic al diseño publicado (paneles Comercial y Analítico, modo oscuro; HTML, PDF de 41 páginas y DOCX); se entrega fuera del repositorio |

## 3. Cómo usar esta tabla
- Si una mejora compite por tiempo con un requisito de la sección 1, gana el requisito.
- Una mejora no se menciona en el pitch como hecha si no está publicada y verificada.
