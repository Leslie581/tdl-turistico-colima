# Tendencia aplicada: DataOps y observabilidad de datos en el observatorio

Corte: **2026-11-30**. Elegida porque el proyecto ya la practica y porque su incidente más caro, siete capturas perdidas ([`incidente-captura-2026-11.md`](incidente-captura-2026-11.md)), fue una **falla silenciosa**. Se descartó ISO/IEC 42001: el observatorio no despliega un sistema de IA con riesgos propios más allá de un pronóstico estadístico.

**Qué es.** *DataOps* aplica a los datos la disciplina del software: versionar todo, probar, automatizar y orquestar de punta a punta, y monitorizar calidad y desempeño para detectar variaciones inesperadas [1]. La *observabilidad de datos* monitorea de forma continua la salud, calidad y rendimiento de los sistemas de datos y suele organizarse en cinco pilares: frescura, volumen, distribución, esquema y linaje [2] (algunos proveedores sustituyen «distribución» por «calidad» [3]).

## Lo que ya hacemos
| Práctica | Evidencia |
|---|---|
| Pipeline como código, reproducible | `bronce → plata → oro` en [`pipeline/`](../../pipeline/); `verificar_oro` en el CI; reejecución con salidas idénticas byte a byte |
| Contrato y puerta de calidad | [`contrato_datos.md`](../E1/contrato_datos.md), esquemas `pandera`, cuarentena (2 filas de 31,147) |
| CI y seguridad | `ruff`, cobertura ≥ 75 %, gitleaks, pip-audit, acciones fijadas por SHA ([`ci.yml`](../../.github/workflows/ci.yml)) |
| Linaje y bitácora | [`linaje.py`](../../pipeline/linaje.py) (277 cadenas verificadas); [`bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) |

## Qué falló, con esta lente
| Pilar | Qué pasó | Estado |
|---|---|---|
| **Frescura** | Las capturas del 23 al 29-nov fallaron antes de la bitácora: 94.12 % según la bitácora, **61.54 %** conciliado con Actions (16 de 26; 43.75 % en 14 días) | Corregido en código ([`conciliacion_actions.py`](../../pipeline/conciliacion_actions.py)) |
| **Alerta** | Nadie se enteró en siete días | El trabajo `alerta` abrió la incidencia en los fallos 31 y 32; falta una captura programada exitosa posterior |
| **Entorno real** | El CI instala todos los requisitos; la captura solo `requirements.txt` (defecto 37), y pruebas fijadas a la bitácora viva bloquearon dos capturas | Pruebas independientes de la bitácora viva; **falta un trabajo de CI con entorno mínimo** |
| **Volumen** | No hay alerta si cambia el tamaño de una captura | Sin chequeo automático |
| **Esquema y linaje** | Contrato versionado y linaje verificable; el oro se regenera solo al cerrar cada entrega, no tras cada captura | Brecha declarada en [`datasheet.md`](datasheet.md) §7 |
| **Objetivos como SLO** | O1 se calcula bajo demanda y está NO CUMPLE | El tablero muestra la disponibilidad conciliada |

**Idea central:** el proyecto observaba lo que el código decía de sí mismo (la bitácora), no lo que el sistema de ejecución hacía (Actions). Un dato que no se produce no deja registro de fallo.

## Acciones, por costo-beneficio
1. Validar una captura **programada** posterior a la reparación y mantener la alerta.
2. Trabajo de CI con solo `requirements.txt`.
3. Chequeo de frescura y volumen de la última captura en `verificar_e0`, con la misma alerta.

**Límites.** No usamos una plataforma de observabilidad ni comparamos herramientas; con un flujo diario y tres fuentes bastan GitHub Actions, scripts y pruebas. Los pilares son una lectura propia, no un estándar certificable; las fuentes [2] y [3] son material técnico de proveedores.

**Referencias** (consultadas el 2026-11-30)
1. DataOps Manifesto, <https://dataopsmanifesto.org/en/> (principios: monitorizar calidad y desempeño, reproducibilidad, orquestación de punta a punta).
2. Databricks, «Data observability», <https://www.databricks.com/glossary/data-observability> (definición y cinco pilares).
3. TechTarget, «The 5 pillars of data observability», <https://www.techtarget.com/data-technologies/tip/The-5-pillars-of-data-observability> (lista consultada solo por resultado de búsqueda, no abierta).
