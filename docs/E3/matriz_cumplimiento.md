# Matriz de cumplimiento de E3

Rúbrica E3 del PDF del profesor («Mapa multivariado y sello»; puntos en el PDF por materia). **Estado al 2026-11-30**, actualizado al integrar cada rama. Los estados son del equipo; no hay calificación ni revisión independiente. Pendiente de la revisión de B (Eimy) en todo lo marcado «sin revisión de B».

| Materia | Criterio (pts) | Entregable | Evidencia | Estado |
|---|---|---|---|---|
| Estadística | Matriz y normalidad multivariada (15) | Matriz ≥ 5 variables, covarianzas y correlaciones, Mardia, Q-Q de Mahalanobis | `docs/E3/multivariado.md`, `laboratorio/multivariado/` | EN CURSO (rama `feature/e3-multivariado-mapa`) |
| Estadística | Componentes principales (25) | Estandarización, sedimentación, varianza, cargas, biplot, componentes nombrados | ídem | EN CURSO |
| Estadística | MANOVA (25) | Wilks y Pillai, supuestos, dependencia por centro, diferencia con varios ANOVA | ídem | EN CURSO |
| Estadística | Mapa en el tablero (10) | PC1–PC2 con interpretación | `tablero/` | EN CURSO |
| Calidad | Cierre de auditoría (35) | Hallazgos con acción, evidencia y estado; cero críticos abiertos | `docs/E3/cierre-auditoria.md` | EN CURSO (rama `feature/e3-cierre-auditoria-privacidad`) |
| Calidad | Modelos de proceso (25) | MoProSoft, CMMI y comparativa | `docs/E3/modelos-proceso.md` | EN CURSO (rama `feature/e3-modelos-psp-tendencias`) |
| Calidad | Retrospectiva PSP (30) | Exactitud de estimaciones, defectos por fase, revisiones, E0→E3 | `docs/E3/retrospectiva-psp.md` | EN CURSO |
| Calidad | Tendencias (10) | Una página aplicada al observatorio | `docs/E3/tendencias.md` | EN CURSO |
| Ing. de Datos | Optimización medida (50) | Antes y después en tiempo, errores y calidad | `docs/E3/optimizacion.md` | EN CURSO (rama `feature/e3-optimizacion-medida`) |
| Ing. de Datos | Dataset publicado (40) | Licencia abierta y datasheet | `docs/E3/datasheet.md`, `LICENCIA-DATOS.md` | PENDIENTE |
| Las tres | Relatoría de etapa (10) | `docs/relatoria-E3.md` (≤ 2 páginas) | — | PENDIENTE |
| Transversal | Ficha de entrega | `docs/E3/ENTREGA.md` | — | PENDIENTE |

## Criterios del Sello TDL
| Criterio | Umbral | Medición | Estado |
|---|---|---|---|
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | 50 % (7 de 14, días locales 16 a 29-nov); 65.22 % acumulada conciliada. [Análisis](disponibilidad-y-sello.md) | **NO CUMPLE** (7 fallos del 23 al 29-nov, ver [incidente](incidente-captura-2026-11.md)); corrección en PR, validación en GitHub pendiente |
| Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas, 108 de 108 periodos (corte 22-nov, [`iso25012.md`](../E2/iso25012.md)) | CUMPLE en E2; reverificar tras la rama de privacidad |
| Cobertura de pruebas automáticas | 60 % | 85.90 % (suite completa local, 2026-11-30); CI en verde en `c8eea70` | CUMPLE |
| Secretos expuestos en el repositorio | 0 | gitleaks en el CI y evidencia de E1 ([`seguridad.md`](../E1/seguridad.md)) | CUMPLE (CI); reverificar al final |
| Hallazgos críticos de auditoría abiertos | 0 | La auditoría recibida no tuvo críticos | CUMPLE |
| Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Clon limpio + pruebas + pipeline | PENDIENTE de verificación final |
