# Matriz de cumplimiento de E3

Rúbrica E3 del PDF del profesor («Mapa multivariado y sello»; puntos en el PDF por materia). **Estado al 2026-11-30**, actualizado al integrar cada rama. Los estados son del equipo; no hay calificación ni revisión independiente. **Nota sobre los puntos:** la tabla de la rúbrica del PDF sale desordenada al extraer el texto; los puntos se reconstruyeron de modo que cada materia sume 90 (más 10 de la relatoría): Estadística 15 + 25 + 25 + 25 y Calidad 35 + 15 + 30 + 10; Ingeniería de Datos 50 + 40. La suma está verificada, **la asignación exacta de cada cifra a su criterio dentro de una materia no es segura** (en versiones previas de esta matriz el mapa figuraba con 10 y los modelos con 25, lo que no sumaba 90). Detalle en [`auditoria-rubricas.md`](auditoria-rubricas.md). B (Eimy) revisó lo estadístico en el PR #36; lo marcado «sin revisión de B» no tiene revisión suya adicional.

| Materia | Criterio (pts) | Entregable | Evidencia | Estado |
|---|---|---|---|---|
| Estadística | Matriz y normalidad multivariada (15) | Matriz ≥ 5 variables, covarianzas y correlaciones, Mardia, Q-Q de Mahalanobis | `docs/E3/multivariado.md`, `laboratorio/multivariado/` | CUMPLE (revisado por B, conforme el 2026-11-30) |
| Estadística | Componentes principales (25) | Estandarización, sedimentación, varianza, cargas, biplot, componentes nombrados | ídem | CUMPLE (revisado por B, conforme el 2026-11-30) |
| Estadística | MANOVA (25) | Wilks y Pillai, supuestos, dependencia por centro, diferencia con varios ANOVA | ídem | CUMPLE (revisado por B, conforme el 2026-11-30) |
| Estadística | Mapa en el tablero (25) | PC1–PC2 con interpretación | `tablero/` | CUMPLE |
| Calidad | Cierre de auditoría (35) | Hallazgos con acción, evidencia y estado; cero críticos abiertos | `docs/E3/cierre-auditoria.md` | CUMPLE: 0 críticos abiertos; AC-E2-02 (mayor) abierto |
| Calidad | Modelos de proceso (15) | MoProSoft, CMMI y comparativa | `docs/E3/modelos-proceso.md` | CUMPLE (fuentes de pago no consultadas) |
| Calidad | Retrospectiva PSP (30) | Exactitud de estimaciones, defectos por fase, revisiones, E0→E3 | `docs/E3/retrospectiva-psp.md` | CUMPLE con limitaciones (exactitud de estimaciones no calculable) |
| Calidad | Tendencias (10) | Una página aplicada al observatorio | `docs/E3/tendencias.md` | CUMPLE |
| Ing. de Datos | Optimización medida (50) | Antes y después en tiempo, errores y calidad | `docs/E3/optimizacion.md` | CUMPLE: medición real; mejora 2.2 % en el pipeline completo y 92.8 % en la regla aislada; `orjson` sin mejora distinguible |
| Ing. de Datos | Dataset publicado (40) | Licencia abierta y datasheet | `docs/E3/datasheet.md`, `LICENCIA-DATOS.md`, `LICENSE` | CUMPLE |
| Las tres | Relatoría de etapa (10) | `docs/relatoria-E3.md` (≤ 2 páginas) | [`relatoria-E3.md`](../relatoria-E3.md) | CUMPLE; conformidad de A y B pendiente |
| Transversal | Ficha de entrega | `docs/E3/ENTREGA.md` | [`ENTREGA.md`](ENTREGA.md) | CUMPLE |

## Criterios del Sello TDL
| Criterio | Umbral | Medición | Estado |
|---|---|---|---|
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | 50 % (7 de 14, días locales 17 a 30-nov); 66.67 % acumulada conciliada. [Análisis](disponibilidad-y-sello.md) | **NO CUMPLE** (7 fallos del 23 al 29-nov, ver [incidente](incidente-captura-2026-11.md)); corrección en PR, validación en GitHub pendiente |
| Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas, 108 de 108 periodos (corte 22-nov, [`iso25012.md`](../E2/iso25012.md)) | CUMPLE (evidencia E3 regenerada tras la supresión) |
| Cobertura de pruebas automáticas | 60 % | 86.85 % (clon limpio, 559 pruebas); CI en verde (ejecución n.º 143) | CUMPLE |
| Secretos expuestos en el repositorio | 0 | gitleaks en el CI y evidencia de E1 ([`seguridad.md`](../E1/seguridad.md)) | CUMPLE (CI); reverificar al final |
| Hallazgos críticos de auditoría abiertos | 0 | La auditoría recibida no tuvo críticos | CUMPLE |
| Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Clon limpio de A y verificación independiente de B (628 pruebas, 87 %; [evidencia](evidencia/reproducibilidad-clon-limpio-b.md)); oro sincronizado con el bronce el 2026-12-01 | CUMPLE (clon limpio: datos idénticos byte a byte; solo cambian marcas de tiempo) |
