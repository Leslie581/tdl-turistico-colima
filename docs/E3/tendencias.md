# Tendencia aplicada: DataOps y observabilidad de datos en el observatorio

Corte: **2026-11-30**. Elegida porque es la que el proyecto ya practica sin llamarla así y porque su incidente más caro (siete capturas perdidas, [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md)) es un caso de libro de **falla silenciosa**. Se descartó ISO/IEC 42001 (gobierno de IA): el observatorio no despliega un sistema de IA con riesgos propios más allá de un pronóstico estadístico. DevSecOps aparece solo donde toca (§2).

## 1. Qué es, en dos líneas
- **DataOps:** aplicar a los datos la disciplina de ingeniería de software: versionado, automatización, pruebas y CI/CD del pipeline, entregas pequeñas y repetibles.
- **Observabilidad de datos:** poder **ver** en producción si los datos están sanos: frescura (¿llegaron a tiempo?), volumen, esquema, distribución y linaje, y enterarse de un fallo sin ir a buscarlo.

## 2. Lo que ya hacemos, con evidencia
| Práctica | En el observatorio |
|---|---|
| Pipeline como código, versionado y reproducible | `bronce → plata → oro` en [`pipeline/`](../../pipeline/); `python -m pipeline.ejecutar`; oro regenerado idéntico al versionado (`pipeline.verificar_oro`, paso de [`ci.yml`](../../.github/workflows/ci.yml)); prueba de reproducibilidad byte a byte |
| Contrato y esquema | [`contrato_datos.md`](../E1/contrato_datos.md) 1.0.0; esquemas `pandera` ([`pipeline/calidad/`](../../pipeline/calidad/)) |
| Puerta de calidad con cuarentena | Reglas R-D01 a R-D08 y R-E01 a R-E07; el pipeline falla si `leídos ≠ aceptados + rechazados` (O4); 2 filas en cuarentena de 31,147 |
| CI | `ruff`, pruebas con cobertura ≥ 75 %, puerta de datos y verificador de E0 en cada push; trabajos `auditoria-dependencias` (pip-audit), `bloqueo-tablero` y `secretos` (gitleaks sobre el historial) |
| Seguridad en el flujo (DevSecOps) | gitleaks y pip-audit en CI, acciones fijadas por SHA, permisos mínimos, bloqueo del tablero con hashes ([`seguridad.md`](../E1/seguridad.md)) |
| Linaje | [`pipeline/linaje.py`](../../pipeline/linaje.py): 266 de 266 cadenas hasta el bronce y el zip oficial |
| Observabilidad de captura | [`bitacora_capturas.jsonl`](../../calidad/bitacora_capturas.jsonl) con una línea por ejecución; completitud DENUE `Cuantificar` (134 de 134); métricas de [`fiabilidad.py`](../../pipeline/fiabilidad.py) y [`medicion_iso.py`](../../pipeline/medicion_iso.py) |

## 3. Qué falló, leído con esta lente
| Pilar de observabilidad | Qué pasó en el proyecto | Estado |
|---|---|---|
| **Frescura / fiabilidad del flujo** | Las capturas del 23 al 29-nov fallaron antes de llegar a la bitácora. La medición dependía de que el extractor escribiera: bitácora 93.75 % (15 de 16) frente a **65.22 %** (15 de 23) conciliada con Actions | Corregido: [`pipeline/conciliacion_actions.py`](../../pipeline/conciliacion_actions.py) cruza la API de Actions con la bitácora (permiso `actions: read`). **Validación real en GitHub pendiente** |
| **Alerta** | Nadie se enteró en siete días; se vio al revisar a mano la lista de ejecuciones | Trabajo `alerta` de [`captura-diaria.yml`](../../.github/workflows/captura-diaria.yml) abre o comenta un issue con la etiqueta `captura-fallida`. **Escrito, sin probar en GitHub** |
| **Verificar el entorno real (la prueba que faltaba)** | El CI instala todos los `requirements`; la captura, solo `requirements.txt`. Defecto 37 | Prueba de regresión que simula la ausencia de `geopandas` ([`test_conciliacion_actions.py`](../../tests/test_conciliacion_actions.py)). **Falta un trabajo de CI con solo `requirements.txt`** |
| **Frescura de los datos** | DataTur con 23 meses de retraso (ISO/IEC 25012, [`iso25012.md`](../E2/iso25012.md)); se mide en una evaluación puntual, no en cada corrida | Sin chequeo automático ni umbral |
| **Volumen y distribución** | Completitud DENUE se registra por captura; los atípicos se diagnostican en el oro (`diag_atipico_iqr`) | Sin alerta si cambia el volumen o la distribución de una captura |
| **Objetivos como SLO** | O1 (≥ 95 % en 7 días) se calcula bajo demanda con `verificar_e0 --solo disponibilidad` | No hay panel ni aviso cuando una ventana cae por debajo; **O1 NO CUMPLE** y nadie fue notificado |

**Idea central:** el proyecto observaba **lo que el código decía de sí mismo** (la bitácora) y no **lo que el sistema de ejecución hacía** (Actions). Un dato que no se produce no deja registro de fallo.

## 4. Acciones, en orden de costo-beneficio
1. **Validar en GitHub** (tras integrar la rama de captura): lanzar el flujo con `solo_validar`, luego una captura normal; confirmar que pasan «Pruebas sin red», la conciliación y, forzando un fallo controlado, que `alerta` abre el issue. Hasta entonces no se afirma que funcione.
2. **Trabajo de CI con entorno mínimo:** instalar solo `requirements.txt` y correr las pruebas de la captura. Cierra la clase de defecto 37 (entorno de prueba ≠ entorno de ejecución).
3. **Una comprobación de frescura** en `verificar_e0` para la última captura (fecha de la última línea con éxito frente a hoy) con el mismo mecanismo de alerta.
4. **Publicar la salud del pipeline** (disponibilidad conciliada y última captura) en el tablero, para que O1 deje de ser un cálculo manual.
5. **Actualizar** `objetivos.md` y `riesgos.md` con el 65.22 % y el incidente.

## 5. Límites honestos
- No usamos una plataforma de observabilidad ni de orquestación; lo anterior es GitHub Actions, scripts y pruebas. Con un flujo diario y tres fuentes, no hace falta más; sí hace falta cerrar los huecos de §3.
- Los pilares de §3 son una lectura propia de la tendencia, no un estándar certificable. No se compararon herramientas del mercado.
- La mejora del §4 no está implementada salvo lo señalado como «Corregido»; no se promete fecha.
