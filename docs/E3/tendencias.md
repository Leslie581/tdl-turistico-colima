# Tendencia aplicada: DataOps y observabilidad de datos en el observatorio

Corte: **2026-11-30**. Elegida porque el proyecto ya la practica y porque su incidente más caro, siete capturas perdidas ([`incidente-captura-2026-11.md`](incidente-captura-2026-11.md)), es una **falla silenciosa**. Se descartó ISO/IEC 42001: el observatorio no despliega un sistema de IA con riesgos propios más allá de un pronóstico estadístico.

**Qué es.** *DataOps* aplica a los datos la disciplina del software (versionado, pruebas, CI, entregas repetibles). La *observabilidad de datos* permite **ver** si los datos están sanos en producción (frescura, volumen, esquema, distribución, linaje) y enterarse de un fallo sin ir a buscarlo.

## Lo que ya hacemos
| Práctica | Evidencia |
|---|---|
| Pipeline como código y reproducible | `bronce → plata → oro` en [`pipeline/`](../../pipeline/); `verificar_oro` en el CI; reejecución con salidas idénticas byte a byte |
| Contrato y puerta de calidad | [`contrato_datos.md`](../E1/contrato_datos.md), esquemas `pandera`, cuarentena (2 filas de 31,147) |
| CI y seguridad | `ruff`, cobertura ≥ 75 %, gitleaks, pip-audit, acciones fijadas por SHA ([`ci.yml`](../../.github/workflows/ci.yml)) |
| Linaje y bitácora | [`linaje.py`](../../pipeline/linaje.py) (266 de 266 cadenas); [`bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) |

## Qué falló, con esta lente
| Pilar | Qué pasó | Estado |
|---|---|---|
| **Frescura / fiabilidad** | Las capturas del 23 al 29-nov fallaron antes de la bitácora: 94.12 % según la bitácora, **66.67 %** conciliado con Actions | Corregido en código ([`conciliacion_actions.py`](../../pipeline/conciliacion_actions.py)); sin validar en GitHub |
| **Alerta** | Nadie se enteró en siete días | Trabajo `alerta` (abre un *issue*); escrito, **sin probar en GitHub** |
| **Entorno real** | El CI instala todos los requisitos; la captura solo `requirements.txt` (defecto 37) | Prueba de regresión; **falta un trabajo de CI con entorno mínimo** |
| **Frescura de datos y volumen** | DataTur con 23 meses de retraso solo se mide puntualmente; no hay alerta si cambia el volumen de una captura | Sin chequeo automático |
| **Objetivos como SLO** | O1 se calcula bajo demanda; O1 está NO CUMPLE y nadie fue avisado | Sin panel; el tablero muestra ahora la disponibilidad conciliada |

**Idea central:** el proyecto observaba lo que el código decía de sí mismo (la bitácora), no lo que el sistema de ejecución hacía (Actions). Un dato que no se produce no deja registro de fallo.

## Acciones, por costo-beneficio
1. Validar en GitHub: flujo con `solo_validar`, captura normal y un fallo controlado que active la alerta. Hasta entonces no se afirma que funcione.
2. Trabajo de CI con solo `requirements.txt`, para cerrar la clase de defecto 37.
3. Comprobación de frescura de la última captura en `verificar_e0`, con la misma alerta.

**Límites.** No usamos una plataforma de observabilidad ni se compararon herramientas del mercado; con un flujo diario y tres fuentes basta GitHub Actions, scripts y pruebas. Los pilares son una lectura propia de la tendencia, no un estándar certificable.
