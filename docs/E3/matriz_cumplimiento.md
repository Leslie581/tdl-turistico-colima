# Matriz de cumplimiento de E3

Rúbrica E3 del PDF del Proyecto Integrador («Rúbrica E3 — Mapa multivariado y sello», pp. 27–28; requisitos en pp. 19–21). Corte: **2026-12-01 (UTC)**. Estados del equipo (CUMPLE / PARCIAL / NO CUMPLE); no hay calificación ni revisión independiente del equipo docente. Puntos por materia: cada una suma 100. La simulación de evaluación con puntuación conservadora está en [`auditoria-rubricas.md`](auditoria-rubricas.md).

## Análisis Estadístico (100)
| Criterio | Pts | Evidencia | Estado |
|---|---|---|---|
| Matriz y normalidad multivariada | 15 | [`multivariado.md`](multivariado.md) §1–2, `laboratorio/multivariado/resultados/` | **CUMPLE**: 7 variables, covarianzas, correlaciones, Mardia (rechaza normalidad), Q-Q de Mahalanobis; verificado con código independiente |
| Componentes principales | 35 | [`multivariado.md`](multivariado.md) §3 | **CUMPLE**: estandarizado, sedimentación, varianza, cargas, tres componentes nombrados, biplot; cargas con IC amplios (declarado) |
| MANOVA | 25 | [`multivariado.md`](multivariado.md) §4 y §8 | **CUMPLE**: Wilks y Pillai a nivel de centro (n = 19), supuestos, diferencia con varios ANOVA; sin diferencia detectable; potencia baja (declarado) |
| Mapa en el tablero | 15 | Pestaña «Mapa multivariado», [`tablero-verificacion.md`](tablero-verificacion.md) | **PARCIAL**: verificado con Streamlit real en local; el despliegue público no se pudo comprobar desde aquí |
| Relatoría de etapa | 10 | [`relatoria-E3.md`](../relatoria-E3.md) | **CUMPLE con reservas**: seis preguntas oficiales y **2 páginas medidas** ([`evidencia/relatoria-E3.pdf`](evidencia/relatoria-E3.pdf)); faltan capturas del tablero y la conformidad de A y B ([`conformidad.md`](conformidad.md)) |

## Calidad en los Sistemas de Información (100)
| Criterio | Pts | Evidencia | Estado |
|---|---|---|---|
| Cierre de auditoría | 30 | [`cierre-auditoria.md`](cierre-auditoria.md) | **PARCIAL**: 0 críticos; todos con acción, evidencia y estado, pero AC-E2-02 (mayor) sigue abierto y AC-E2-01/04 cerrados con limitación |
| Modelos de proceso | 25 | [`modelos-proceso.md`](modelos-proceso.md) | **CUMPLE**: MoProSoft y CMMI con niveles y brechas concretas, tabla comparativa con ISO 9001, SPICE y PSP/TSP, referencias; fuentes de pago no consultadas (declarado) |
| Retrospectiva PSP | 25 | [`retrospectiva-psp.md`](retrospectiva-psp.md) | **PARCIAL**: defectos por fase, revisiones y evolución E0–E3; exactitud de estimaciones no calculable (0 pares estimado-antes/real) |
| Tendencias | 10 | [`tendencias.md`](tendencias.md) | **CUMPLE**: una página, DataOps y observabilidad aplicadas al observatorio, con referencias |
| Relatoría de etapa | 10 | [`relatoria-E3.md`](../relatoria-E3.md) | **CUMPLE con reservas** (igual que arriba) |
| Solicitud del Sello (requisito de E3) | — | [`solicitud-sello-tdl.md`](solicitud-sello-tdl.md) | **CUMPLE como solicitud**; el Sello **no** se obtiene (ver abajo) |

## Ingeniería de Datos (100)
| Criterio | Pts | Evidencia | Estado |
|---|---|---|---|
| Optimización medida antes y después | 50 | [`optimizacion.md`](optimizacion.md) | **PARCIAL**: medición completa en tiempo, errores y calidad con salidas idénticas; mejora distinguible solo en una regla (−92.8 %) y de 2.2 % en el pipeline completo; `orjson` sin mejora distinguible |
| Dataset publicado con licencia y datasheet | 40 | [`datasheet.md`](datasheet.md), [`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md), `data/oro/` | **CUMPLE**: CC BY 4.0 compatible con las fuentes, datasheet completo, cómo obtenerlo y citarlo; diccionario completo, incluidas las propiedades del GeoJSON |
| Relatoría de etapa | 10 | [`relatoria-E3.md`](../relatoria-E3.md) | **CUMPLE con reservas** (igual que arriba) |

## Criterios del Sello TDL (PDF p. 20–21)
| Criterio | Umbral | Medición | Estado |
|---|---|---|---|
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | **43.75 %** (7 de 16, días locales 17 a 30-nov); 61.54 % acumulada conciliada; posterior a la reparación 1 de 3. Recuperación proyectada: 2026-12-14 ([`disponibilidad-y-sello.md`](disponibilidad-y-sello.md)) | **NO CUMPLE** |
| Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas no nulas y 108 de 108 periodos ([`evidencia/iso25012.json`](evidencia/iso25012.json)) | **CUMPLE** |
| Cobertura de pruebas automáticas | 60 % | 87 % de `pipeline` y `extractores` (verificación independiente de B en `59b9ae0` y clon de A) | **CUMPLE** |
| Secretos expuestos | 0 | `gitleaks` 8.30.1 en el CI sobre el historial completo | **CUMPLE** |
| Hallazgos críticos de auditoría abiertos | 0 | La auditoría recibida no tuvo críticos ([`cierre-auditoria.md`](cierre-auditoria.md)) | **CUMPLE** |
| Reproducibilidad por un tercero | Un tercero clona y obtiene los mismos resultados | Clon limpio de A y revisión independiente dentro del equipo de B (otra persona, otro equipo de cómputo, Python 3.14.3, 628 pruebas, 87 %; [`evidencia`](evidencia/reproducibilidad-clon-limpio-b.md)); no existe verificación por un tercero ajeno al equipo | **PARCIAL** |

**El Sello TDL no se declara obtenido**: exige los seis criterios.

## Requisitos de E4 (no se evalúan aquí)
Demo Day (2-dic), reporte final (4-dic), preguntas cruzadas, modelo de negocio y bonos (Sello obtenido, cliente real).
