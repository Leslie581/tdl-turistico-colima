# Modelo de negocio: quién paga, cuánto y por qué, con el costo de operar

Corte: 2026-12-01. El PDF (p. 22) pide «quién paga, cuánto y por qué, con el costo de operar el observatorio» y propone cinco modelos de ingreso (reporte por suscripción, datos como servicio, consultoría de calidad de datos, contenido patrocinado y convenio institucional; p. 34). **Este documento no contiene precios validados, clientes ni disposición de pago comprobada.** Las cifras de precio son hipótesis con su fórmula visible; lo que falta validar se lista en §7.

## 1. Evidencia de demanda que existe (sin extrapolar)
| Fuente | Qué dice | Límite |
|---|---|---|
| Encuesta de E0, [`informe_encuesta_e0.md`](../E0/encuesta/informe_encuesta_e0.md) | 10 respuestas válidas (11 envíos, 1 sin consentimiento). Disposición a pagar (n = 9): sí con condiciones 3, **sí sin condiciones 1**, tal vez 4, no 1. Barrera más citada: dudas sobre la confiabilidad de los datos (4 de 5, V3); que tuviera costo (3 de 5). Funcionalidades pedidas por 8 de 10: pronósticos de ocupación y análisis de precios y competencia. Solo 3 de 10 participantes son hoteles de Manzanillo | Muestra por conveniencia y pequeña; no representa al sector. El propio informe dice que **no valida** al cliente objetivo ni el modelo de negocio |
| Entrevista 01 de E0, [`entrevista_01.md`](../E0/Entrevistas/entrevista_01.md) | Una conversación telefónica de unos 15 minutos con un administrador de alojamiento, reportada por un colaborador externo | Registro secundario; sin grabación; las respuestas no están publicadas por falta de consentimiento; no contiene precio ni disposición de pago que se pueda citar |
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
| Servicio | Alcance | Entregable | Dependencia técnica (estado) |
|---|---|---|---|
| Reporte periódico de inteligencia | Tres hallazgos, evidencia en lenguaje claro, incertidumbre y recomendaciones, de 2 páginas | PDF mensual o trimestral | El formato existe como esquema ([`reporte-inteligencia-esquema.md`](reporte-inteligencia-esquema.md)); los hallazgos están pendientes |
| Tablero con pronóstico | Acceso al tablero público con pronóstico e intervalos | URL | Existe (Streamlit); disponibilidad de la captura **no** cumple el criterio del Sello |
| Auditoría de calidad de datos | Revisión de los datos de un cliente con métricas ISO/IEC 25012, con informe | Informe y lista de hallazgos | Hay metodología aplicada a nuestros propios datos ([`iso25012.md`](../E2/iso25012.md)); no se ha aplicado a datos de un cliente |
| Acceso al dataset | Capa oro publicada con licencia y datasheet | Archivos del repositorio (CC BY 4.0) | Existe; gratuito por licencia: **no puede cobrarse el acceso a lo que ya es abierto**, solo el servicio añadido (soporte, entregas a la medida) |

Fuera de alcance hoy (declarado): tarifas y RevPAR, escenarios tipo COVID, datos posteriores a 2024 de DataTur.

## 4. Costos de operar
### 4.1 Lo gratuito, con verificación (consultada el 2026-12-01)
| Elemento | Qué se verificó | Fuente | Límite o condición |
|---|---|---|---|
| GitHub Actions en repositorio público | Los ejecutores estándar de GitHub son gratuitos en repositorios públicos | [Documentación de facturación de Actions](https://docs.github.com/en/billing/managing-billing-for-your-products/managing-billing-for-github-actions/about-billing-for-github-actions) | Aplica mientras el repositorio sea público |
| GitHub Pages | Sitio publicado ≤ 1 GB; límite blando de 100 GB/mes de ancho de banda; 10 compilaciones por hora (no aplica con un flujo propio de Actions); despliegue con tiempo máximo de 10 min | [Límites de GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) | **Importante:** la misma página dice que Pages no está pensado ni permitido como alojamiento gratuito de un negocio en línea, comercio electrónico o software como servicio comercial. Si el observatorio vende un servicio, Pages no debe ser la base del servicio de pago sin revisar esa condición |
| Cloudflare Pages (plan gratuito) | 500 compilaciones/mes; 20,000 archivos por sitio; 25 MiB por archivo; 100 dominios propios por proyecto | [Límites de Cloudflare Pages](https://developers.cloudflare.com/pages/platform/limits) | No se verificaron aquí sus condiciones de uso comercial |
| Streamlit Community Cloud | La documentación dice que crear, desplegar y administrar apps es gratuito | [Documentación de Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud) | **No verificado:** límites de recursos, suspensión de apps inactivas y uso comercial (la página consultada no los declara; hay otra página de «status y limitaciones» que no se leyó). Ya hubo un fallo de despliegue por actualización en caliente (defecto 47) |
| Token DENUE | El repositorio documenta una API con token gratuito del INEGI y términos de libre uso con crédito | [`docs/fuentes/denue.md`](../fuentes/denue.md) | El INEGI no publica cuota; el extractor usa una pausa mínima y pocas solicitudes por ejecución |
| DataTur | CC BY 4.0, descarga abierta | [`docs/fuentes/datatur.md`](../fuentes/datatur.md) | SECTUR puede revisar cifras |

### 4.2 Lo que no es cero
| Costo | Naturaleza | Cifra |
|---|---|---|
| Dominio propio | Pago anual a un registrador | **No verificada**; se cotizará antes de fijar precios |
| Mantenimiento de la captura y del pipeline | Tiempo humano: la disponibilidad pasó de 93.75 % (E2) a 43.75 % en 14 días (E3) por un defecto de pruebas; cada incidente consumió horas | Sin dato fiable: los tiempos de A en E3 son estimaciones retrospectivas ([`retrospectiva-psp.md`](../E3/retrospectiva-psp.md)); se medirá con el registro de tiempo real, no con estos estimados |
| Soporte al cliente | Tiempo humano por consulta | Por medir |
| Revisión humana de calidad antes de cada reporte | Tiempo humano; incluye la verificación de los hallazgos y la privacidad | Por medir |
| Herramientas de asistencia con IA | Suscripciones del equipo (se declara su uso en las relatorías) | **No cuantificado aquí** |
| Cumplimiento y privacidad | Revisión de cualquier nuevo producto con datos por establecimiento (riesgo residual aceptado en E3) | Tiempo |
| Mayor escala (más destinos, más fuentes) | Posible plan de pago de alojamiento si se superan límites gratuitos | **No verificado**; solo si se supera un límite |

## 5. Precio: hipótesis con fórmula visible
No hay precio fijado. Se propone esta estructura para calcularlo cuando existan los datos de §7:

```
Costo mensual de servir  =  costos fijos mensuales  +  (horas de mantenimiento + horas de soporte + horas de revisión) × costo por hora
Precio mínimo por cliente =  (Costo mensual de servir × (1 + margen)) / número de clientes que comparten el servicio
Precio máximo defendible  =  valor que el cliente obtiene al año (decisión mejorada, tiempo ahorrado) × fracción que está dispuesto a pagar
Precio propuesto          =  valor entre el mínimo y el máximo, acordado con el cliente
```

- Todas las variables son **por medir o por preguntar**; no se asignan números en este documento. Los valores que se usen en el pitch deben llevar la etiqueta «hipótesis».
- Referencias externas de precios (tarifas de consultoría, plataformas de inteligencia turística): **no se usan**; si se agregan, deben verificarse y citarse con fecha.
- Cualquier cifra del pitch sobre precio debe decir de qué fórmula sale y qué dato falta.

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
5. **Tiempo:** el 4-dic es la fecha de entrega; el bono solo aplica si llega a tiempo y es real. Lo pendiente de este paso es una decisión del usuario (D5 de la propuesta).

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
