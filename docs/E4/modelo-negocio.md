# Modelo de negocio: quién paga, cuánto y por qué, con el costo de operar

Corte: 2026-12-04 (verificación de servicios gratuitos: 2026-12-01). Versión publicada del observatorio: rediseño de B (PR #49), desplegado el 2026-12-04. El PDF (p. 22) pide «quién paga, cuánto y por qué, con el costo de operar el observatorio» y propone cinco modelos de ingreso (reporte por suscripción, datos como servicio, consultoría de calidad de datos, contenido patrocinado y convenio institucional; p. 34). **Este documento no contiene precios validados, clientes ni disposición de pago comprobada.** Las cifras de precio son hipótesis con su fórmula visible; lo que falta validar se lista en §7.

## 0. Síntesis para defender el modelo (corte 2026-12-04)
Cada fila separa lo comprobado de lo supuesto; el detalle y las fuentes están en las secciones indicadas.

| Elemento | Qué sostenemos | Tipo de evidencia | Sección |
|---|---|---|---|
| **Cliente objetivo** | Quien paga: asociación hotelera o dependencia de turismo de Colima (convenio o suscripción compartida). Usuarios: administradores de alojamiento de Manzanillo | Hipótesis del equipo; ningún cliente identificado | §2, §5.3 |
| **Necesidad identificada** | Una referencia confiable de la ocupación del destino, su estacionalidad y su pronóstico para planear personal, compras y promociones; la confianza en los datos es la condición | Encuesta de E0 (n = 10): 8 de 10 piden pronósticos y análisis de precios y competencia; la barrera más citada es la confiabilidad (4 de 5). Entrevista de E0: tema de las cinco preguntas, respuestas no publicadas (sin consentimiento) | §1 |
| **Propuesta de valor** | Ocupación oficial de Manzanillo en el ranking de 63 destinos, pronóstico con su incertidumbre, inteligencia territorial (AGEB y DENUE) y un reporte de tres hallazgos, todo con calidad medida y publicada, incluida la que no se cumple | Producto existente y publicado: plataforma React, Streamlit, reporte de inteligencia y PDF | §3 |
| **Precio propuesto y justificación** | Hipótesis: suscripción del reporte y del tablero de 650 a 1,733 MXN al mes por cliente, si 3 organizaciones comparten un servicio de 10 h al mes a 150–400 MXN/h con 30 % de margen. Se justifica por costo, no por valor percibido | **Supuesto**: ninguna persona ha aceptado ni discutido un precio; el máximo defendible no se puede calcular sin preguntar | §5.1, §5.2 |
| **Costos actuales reales** | Infraestructura: $0 (Actions, Pages, Streamlit Community Cloud, APIs de INEGI y DataTur). Costo real: tiempo humano de mantenimiento; en E4, A registró 720 min (20 actividades) y B está por confirmar sus tiempos | Comprobado: planes gratuitos consultados el 2026-12-01; PSP de E4 en [`calidad/e4/`](../../calidad/e4/README.md) | §4.1 |
| **Costos futuros estimados** | Alojamiento comercial (Pages no admite un servicio de pago), dominio, horas de mantenimiento, reporte y soporte; y una fuente de tarifas si un cliente la exige | Por cotizar o por medir; sin cifra inventada | §4.2 |
| **Sostenibilidad y mantenimiento** | Captura y publicación automáticas (2 capturas al día, puerta de calidad, alerta por issue), validadas en producción el 4-dic. Riesgo: disponibilidad de la captura (43.75 % en la ventana de 14 días, 66.67 % acumulada y 5 de 7 días desde la reparación; Sello **no** obtenido) y dependencia de cuentas personales y servicios gratuitos | Comprobado en el repositorio y en las ejecuciones de GitHub Actions | §4, capítulos 16 y 20 del reporte final |
| **Interés comercial frente a ventas** | Interés: la persona entrevistada en E0 vio una versión demo y manifestó interés en darle seguimiento (informado por el equipo); 1 de 9 encuestados pagaría sin condiciones y 3 con condiciones. Ventas: **ninguna**; sin carta, video, precio aceptado ni compromiso de pago; el bono de cliente real no se declara | Interés exploratorio, no validación | §1, §6 |

## 1. Evidencia de demanda que existe (sin extrapolar)
| Fuente | Qué dice | Límite |
|---|---|---|
| Encuesta de E0, [`informe_encuesta_e0.md`](../E0/encuesta/informe_encuesta_e0.md) | 10 respuestas válidas (11 envíos, 1 sin consentimiento). Disposición a pagar (n = 9): sí con condiciones 3, **sí sin condiciones 1**, tal vez 4, no 1. Barrera más citada: dudas sobre la confiabilidad de los datos (4 de 5, V3); que tuviera costo (3 de 5). Funcionalidades pedidas por 8 de 10: pronósticos de ocupación y análisis de precios y competencia. Solo 3 de 10 participantes son hoteles de Manzanillo | Muestra por conveniencia y pequeña; no representa al sector. El propio informe dice que **no valida** al cliente objetivo ni el modelo de negocio |
| Entrevista 01 de E0, [`entrevista_01.md`](../E0/Entrevistas/entrevista_01.md) | Una conversación telefónica de unos 15 minutos con un administrador de alojamiento, reportada por un colaborador externo | Registro secundario; sin grabación; las respuestas no están publicadas por falta de consentimiento; no contiene precio ni disposición de pago que se pueda citar |
| Seguimiento de la misma persona (E4, informado por el equipo; fecha por registrar) | Vio una versión demo del observatorio y manifestó interés en darle seguimiento | Sin carta, video ni registro escrito propio de la persona; sin venta, precio ni compromiso de pago. Es interés, no validación de que pagaría |
| Hallazgo del propio informe | «Análisis de precios» no tiene fuente: ninguna fuente actual trae tarifas | Brecha entre lo que se pide y lo que el observatorio puede ofrecer hoy |

Conclusión permitida: hay interés exploratorio en pronósticos y referencias del destino, y la **confianza en los datos es la condición**, que es lo que el observatorio documenta (calidad, linaje, límites). No se concluye que alguien pague.

## 2. Clientes
| Segmento | Quién | Por qué podría interesarle (hipótesis) | Qué validar |
|---|---|---|---|
| **Principales** | Asociaciones hoteleras | Una referencia común de ocupación y pronóstico para sus afiliados | Si compran información agregada y quién decide |
| | Dependencias de turismo (estatales o municipales) | Seguimiento del destino y comparación con otros destinos de playa | Si contratan convenios o servicios de datos y con qué procedimiento |
| | Organismos de desarrollo económico | Inteligencia territorial de la oferta de hospedaje (AGEB) | Uso real de datos agregados y límites de privacidad |
| **Secundarios** | Hoteles individuales | Ocupación del destino, estacionalidad y pronóstico para planear personal y compras | Pago individual: la encuesta indica que es el segmento con más dudas de costo |

## 3. Servicios, alcance y entregables
| Servicio | Alcance | Entregable | Dependencia técnica (estado al 2026-12-03) |
|---|---|---|---|
| Reporte periódico de inteligencia | Tres hallazgos, evidencia en lenguaje claro, incertidumbre y recomendaciones, de 2 páginas | PDF mensual o trimestral | **Existe un ejemplar real**: [`reporte-inteligencia.md`](reporte-inteligencia.md) y su [PDF](evidencia/reporte-inteligencia.pdf), con cálculo reproducible ([`hallazgos.md`](hallazgos.md)) |
| Plataforma pública con pronóstico e inteligencia territorial | Ocho secciones (demanda, comparador de destinos, AGEB, ecosistema, pronósticos, laboratorio, transparencia) y Streamlit de respaldo | URL | Publicada en GitHub Pages y Streamlit; la disponibilidad de la captura **no** cumple el criterio del Sello (43.75 % en 14 días al corte del 4-dic) |
| Auditoría de calidad de datos | Revisión de los datos de un cliente con métricas ISO/IEC 25012, con informe | Informe y lista de hallazgos | Metodología aplicada a nuestros propios datos ([`iso25012.md`](../E2/iso25012.md)); no aplicada a datos de un cliente |
| Acceso al dataset | Capa oro publicada con licencia y datasheet | Archivos del repositorio (CC BY 4.0) | Existe; gratuito por licencia: **no puede cobrarse el acceso a lo que ya es abierto**, solo el servicio añadido (soporte, entregas a la medida) |

Fuera de alcance hoy (declarado): tarifas y RevPAR (sin fuente oficial), datos de DataTur posteriores a 2024, ocupación por establecimiento.

## 4. Costos de operar
### 4.1 Costos actuales (lo que cuesta hoy operar el observatorio publicado)
| Elemento | Costo monetario actual | Verificación | Límite o condición |
|---|---|---|---|
| GitHub Actions (captura 2 veces al día, actualización y despliegue) | $0 | Ejecutores estándar gratuitos en repositorios públicos ([facturación de Actions](https://docs.github.com/en/billing/managing-billing-for-your-products/managing-billing-for-github-actions/about-billing-for-github-actions), consultada el 2026-12-01) | Solo mientras el repositorio sea público |
| GitHub Pages (plataforma React) | $0 | [Límites de Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits): ≤ 1 GB, 100 GB/mes de ancho de banda (límite blando) | **No permitido como base de un servicio comercial**: sirve para la demostración académica, no para un servicio de pago |
| Streamlit Community Cloud (respaldo) | $0 | [Documentación](https://docs.streamlit.io/deploy/streamlit-community-cloud) | Límites de recursos y uso comercial no verificados |
| Token DENUE y DataTur | $0 | [`docs/fuentes/denue.md`](../fuentes/denue.md), [`docs/fuentes/datatur.md`](../fuentes/datatur.md) | Términos de libre uso con crédito; sin cuota publicada |
| Dominio propio | $0 (no se usa) | — | Se usa la dirección de GitHub Pages |
| Tiempo humano de operación | **No monetizado** | PSP de E4 en registro ([`calidad/e4/`](../../calidad/e4/README.md)); incidentes reales: 7 capturas perdidas (23–29-nov), fallo de `actualizar-datos` #7 (2-dic) y de `agebs` (3-dic) | Cada incidente exigió diagnóstico y corrección; las horas se confirman en el PSP, no aquí |
| Herramientas de IA usadas por el equipo | Por declarar por el equipo | — | Gasto de las integrantes, no del observatorio; se declara su uso |

**Conclusión:** el costo monetario de infraestructura hoy es $0; el costo real es el tiempo humano de mantenimiento, que todavía no está medido con registros confiables.

### 4.2 Costos futuros estimados (si el observatorio se ofrece como servicio)
| Costo | Por qué aparece | Cifra | Estado |
|---|---|---|---|
| Alojamiento comercial de la plataforma (en lugar de Pages) | Pages no permite un servicio comercial | **Por cotizar** (plan de pago de un servicio de alojamiento estático) | Dato a obtener con fuente y fecha |
| Dominio propio | Identidad y continuidad del servicio | **Por cotizar** con un registrador (pago anual) | Dato a obtener con fuente y fecha |
| Mantenimiento de captura y pipeline | Revisar fallos, actualizar dependencias, conciliar disponibilidad | H_m horas al mes | Medir con el PSP |
| Elaboración y revisión del reporte | Validar hallazgos, privacidad y redacción | H_r horas por reporte | Medir con el PSP |
| Soporte al cliente | Consultas y entregas a la medida | H_s horas al mes | Por medir |
| Fuente de tarifas u ocupación reciente | Respondería la pregunta 17 y daría datos posteriores a 2024 | Desconocido (fuente de pago o convenio) | Solo si un cliente lo exige |

## 5. Hipótesis comerciales y precio
### 5.1 Fórmula (sin cambios)
```
Costo mensual de servir  =  costos fijos mensuales  +  (H_m + H_s + H_r × reportes al mes) × costo por hora
Precio mínimo por cliente =  (Costo mensual de servir × (1 + margen)) / número de clientes que comparten el servicio
Precio máximo defendible  =  valor que el cliente obtiene al año × fracción que está dispuesto a pagar
Precio propuesto          =  valor entre el mínimo y el máximo, acordado con el cliente
```

### 5.2 Escenario ilustrativo (SUPUESTOS del equipo, no datos)
Sirve para mostrar que el precio se puede calcular y qué lo mueve; **todas las entradas son supuestos por confirmar** y deben decirse así en el pitch.

| Entrada | Supuesto | Por qué ese valor |
|---|---|---|
| Costos fijos mensuales | C_f (hoy $0; sube con alojamiento comercial y dominio, §4.2) | Infraestructura actual gratuita |
| Horas al mes (H_m + H_s + H_r) | 10 h | Supuesto: un reporte trimestral prorrateado, revisión semanal de la captura y una consulta al mes. **Reemplazar con el PSP** |
| Costo por hora | 150, 250 o 400 MXN | Tres niveles para ver la sensibilidad; el equipo elige y justifica el suyo |
| Margen | 30 % | Supuesto |
| Clientes que comparten el servicio | 3 | Supuesto: el servicio es el mismo para varias organizaciones (reporte del destino) |

| Costo por hora | Costo mensual de servir (C_f = 0) | Precio mínimo por cliente al mes (margen 30 %, 3 clientes) |
|---|---|---|
| 150 MXN | 1,500 MXN | 650 MXN |
| 250 MXN | 2,500 MXN | 1,083 MXN |
| 400 MXN | 4,000 MXN | 1,733 MXN |

Lectura: con un solo cliente el precio mínimo se triplica; con alojamiento comercial C_f deja de ser cero. El precio máximo defendible **no se puede calcular** sin preguntar a un cliente cuánto vale su decisión (§7).

### 5.3 Hipótesis de cliente y modelo de ingreso
- **H1 (preferida):** convenio institucional o suscripción del reporte para una asociación hotelera o una dependencia de turismo, que comparten el costo; el acceso a los datos sigue abierto como garantía de transparencia.
- **H2:** auditoría de calidad de datos (ISO/IEC 25012) como servicio por proyecto, aprovechando la metodología ya aplicada.
- **H3 (descartada por ahora):** pago individual de hoteles, por las dudas de costo de la encuesta y porque no hay datos por establecimiento.
- **Evidencia:** solo la encuesta y la entrevista de E0 (§1); 1 de 9 pagaría sin condiciones. **No hay cliente identificado ni precio aceptado**; ninguna de estas hipótesis está validada.

Modelo de ingresos preferido (sujeto a validación): **convenio institucional o suscripción de reporte para asociaciones y dependencias**, con el acceso a datos abiertos como beneficio de transparencia, no como producto de pago.

## 6. Plan para conseguir evidencia auténtica de un cliente real (bono del PDF, p. 28)
El PDF pide «carta o video de alguien del sector que usaría o pagaría el observatorio». **No se redactan cartas ni testimonios por nadie; solo se solicita y se recibe lo que la persona escriba o grabe por su cuenta.**

1. **Quién podría darla:**
   - La persona entrevistada en E0 (administrador de alojamiento, anónimo, contactada por un colaborador externo): se le pediría consentimiento para publicar un resumen de sus respuestas y, si lo desea, una carta o un video propio. Pasa por el colaborador externo; el equipo no tiene su contacto ([`entrevista_01.md`](../E0/Entrevistas/entrevista_01.md)).
   - Participantes de la encuesta de E0 cuyos datos de contacto existan con su consentimiento (consultar [`LEEME.md`](../E0/encuesta/LEEME.md) antes de contactar a nadie; no se debe suponer que se puede).
   - Una asociación hoteleral, dependencia de turismo u organismo de desarrollo económico de Colima: contacto nuevo, a través de los canales institucionales de la universidad o del docente.
2. **Qué preguntar:** ¿qué decisión tomaría con la ocupación y el pronóstico?, ¿qué le haría confiar o desconfiar de los datos?, ¿qué tendría que mostrar el tablero para que lo usara?, ¿pagaría por ello, quién decide en su organización y qué presupuesto o proceso hay? Después de presentar el tablero real, con sus limitaciones (disponibilidad, pronóstico histórico). Registrar la respuesta tal cual.
3. **Cómo pedir la evidencia:** explicar para qué se usará, que es voluntario y que puede negarse o pedir anonimato; dejar que la persona decida el formato (carta o video) y no sugerirle el contenido. Confirmar por escrito el consentimiento de publicación.
4. **Si hay negativa o silencio:** se acepta y se documenta como resultado honesto («se contactó a X personas; ninguna dio carta o video»). No se sustituye con material de terceros, textos escritos por el equipo ni simulaciones. El bono no se menciona como obtenido. La respuesta, aun siendo negativa («no pagaría»), se usa para ajustar este documento.
5. **Tiempo:** el 4-dic es la fecha de entrega; el bono solo aplica si llega a tiempo y es real. Al 2026-12-04, la persona entrevistada en E0 vio una versión demo y manifestó interés en darle seguimiento, pero no hay carta ni video: **el bono no se declara**. El siguiente paso es pedirle, con su consentimiento, una carta o un video propios (puntos 3 y 4).

## 7. Lo que falta validar con clientes
- [ ] Quién paga realmente (asociación, dependencia, organismo u hotel) y quién decide.
- [ ] Qué servicio compraría primero (reporte, tablero, auditoría o convenio).
- [ ] Rango de presupuesto (preguntado, no supuesto) y frecuencia de pago.
- [ ] Qué nivel de disponibilidad necesita (relevante: la captura hoy no cumple 95 %).
- [ ] Si el pronóstico histórico con datos hasta 2024 es suficiente o necesita datos más recientes (una fuente de pago o convenio).
- [ ] Si el análisis de precios y la ocupación por establecimiento (que hoy no existen) son condición de compra.
- [ ] Condiciones de uso comercial de Streamlit Community Cloud, GitHub Pages y Cloudflare Pages.
- [ ] Costo anual del dominio y de cualquier alojamiento fuera de los planes gratuitos.
- [ ] Horas reales de mantenimiento, soporte y revisión medidas con el registro de tiempo.
