# Solicitud del Sello TDL

Observatorio de Ocupación Hotelera de Colima — Manzanillo · equipo A (`Leslie581`) y B (`eimymuz`) · Corte **2026-12-01 (UTC)**, entrega del 2026-11-30 · Elaborada por A con asistencia de Claude Code; B dio su conformidad sobre el multivariado y la privacidad residual y repitió la reproducibilidad en un clon limpio; no hay conformidad de B sobre el resto ni revisión del equipo auditor.

**Resultado de la autoevaluación: el Sello TDL NO está obtenido.** De los seis criterios de la tabla del PDF, **cuatro cumplen** (completitud, cobertura, secretos y hallazgos críticos), **uno cumple parcialmente** (reproducibilidad: la verificaron A y B, ambas del equipo, y no existe verificación por un tercero ajeno) y **uno no cumple: la disponibilidad de la captura (43.75 % en los últimos 14 días frente a 95 %)**. Se presenta la evidencia, no se pide el otorgamiento mientras el criterio 1 no se cumpla. No se ocultó ni se corrigió retrospectivamente ninguna ejecución.

| # | Criterio (PDF) | Umbral | Medición vigente | Estado | Evidencia |
|---|---|---|---|---|---|
| 1 | Disponibilidad medida de la captura | 95 % en los últimos 14 días | **43.75 %** (7 de 16 ejecuciones válidas, días locales 17 a 30-nov); **61.54 %** acumulada conciliada con Actions (16 de 26); **1 de 3** posterior a la reparación (n.º 30 éxito; n.º 31 y 32 fallos; muestra insuficiente). Lectura por días: 7 de 14 = 50 %. Ninguna de las tres lecturas llega a 95 % | **NO CUMPLE** | Justificación definitiva de 11 secciones: [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md); [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md); [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json) |
| 2 | Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas no nulas de DataTur y 108 de 108 periodos; oferta DENUE sin vacíos no intencionales (los de la supresión RNF-PRI-03 son por diseño) | **CUMPLE** | [`evidencia/iso25012.json`](evidencia/iso25012.json), generada por `python -m pipeline.medicion_iso` sobre el oro de E3 |
| 3 | Cobertura de pruebas automáticas | 60 % | **87 %** de `pipeline` y `extractores` (`--cov=pipeline --cov=extractores`) con 628 pruebas aprobadas y 2 omitidas, medidos por B en un clon limpio con Python 3.14.3; el CI exige 75 % | **CUMPLE** | [`evidencia/reproducibilidad-clon-limpio-b.md`](evidencia/reproducibilidad-clon-limpio-b.md); [`ci.yml`](../../.github/workflows/ci.yml) |
| 4 | Secretos expuestos | 0 | `gitleaks` 8.30.1 en el CI sobre el historial completo (`--log-opts=--all`): 0 hallazgos en el trabajo `secretos` del CI; antecedente de E1 con 0 | **CUMPLE** (según el CI; no re-ejecutado en esta revisión) | [`ci.yml`](../../.github/workflows/ci.yml) (trabajo `secretos`), [`seguridad.md`](../E1/seguridad.md) |
| 5 | Hallazgos críticos de auditoría abiertos | 0 | La auditoría recibida no tuvo críticos (dos mayores, dos menores): AC-E2-03 cerrado; AC-E2-01 y AC-E2-04 cerrados con limitación; AC-E2-02 (mayor) abierto. El equipo auditor no ha revalidado | **CUMPLE** (0 críticos; un mayor abierto) | [`cierre-auditoria.md`](cierre-auditoria.md) |
| 6 | Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Clon limpio de A (commit `71ce17b`, anterior: 559 pruebas, 86.85 %) y **revisión independiente dentro del equipo** de B (otra persona, otro equipo de cómputo, Python 3.14.3; `59b9ae0`): ruff sin hallazgos, 628 pruebas, 87 % de cobertura, `pipeline.ejecutar` y `verificar_oro` en código 0, multivariado idéntico byte a byte. Salvedad que halló y se corrigió: el oro iba una captura atrás del bronce. **No existe verificación por un tercero ajeno al equipo** | **PARCIAL** | [`evidencia/reproducibilidad-clon-limpio-b.md`](evidencia/reproducibilidad-clon-limpio-b.md); procedimiento en la sección 2 |

**Cómo leer la tabla.** Las cifras de la columna «Medición vigente» son las del corte 2026-12-01 UTC. Los cortes anteriores (93.75 % en E2, 94.12 % de la bitácora sola, 66.67 % y 50 % de la primera conciliación) se conservan como historia, rotulados, en [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) §3.

## 1. Lo que impide el Sello y qué se hizo
- Siete ejecuciones programadas fallaron del 23 al 29-nov por un defecto de pruebas ([incidente](incidente-captura-2026-11.md)); las capturas perdidas no son recuperables. Las ejecuciones n.º 31 y 32 fallaron después por pruebas fijadas a la bitácora viva (defectos 44 y 45).
- Con una captura al día, 95 % en una ventana de 14 días exige cero fallos: el criterio solo se podrá cumplir con una ventana de 14 días sin fallos posterior a la reparación. **Fecha proyectada: 2026-12-14. Es una proyección condicionada a una captura programada exitosa cada día del 1 al 14-dic, no un resultado**; cada fallo la desplaza un día.
- Acciones implementadas: corrección de las pruebas, conciliación de la disponibilidad con las ejecuciones reales de Actions, alerta automática de fallos (operó en las n.º 31 y 32), captura de respaldo a las 13:17 hora local, pruebas independientes de la bitácora viva y prueba de regresión. **Falta una ejecución programada posterior a la reparación** (ver [`ENTREGA.md`](ENTREGA.md), «Validación real en GitHub»).

## 2. Cómo reproducir (criterio 6)
```powershell
git clone https://github.com/Leslie581/tdl-turistico-colima.git
cd tdl-turistico-colima
git checkout e3        # la entrega; los commits 71ce17b y 59b9ae0 verificados por A y B son ancestros de ella
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-lab.txt -r requirements-dev.txt -r tablero/requirements.txt
venv\Scripts\python.exe -m pytest -q --cov=pipeline --cov=extractores
venv\Scripts\python.exe -m pipeline.ejecutar --geoespacial si --fecha-geo 2026-11-21
venv\Scripts\python.exe -m pipeline.verificar_oro
```
Resultado esperado: pruebas en verde y `git status` solo con cambios de `fecha_proceso_utc` (y, si el bronce tiene una captura posterior al último oro versionado, las filas de esa captura en la oferta).
**Limitación de la verificación de A:** en su equipo `streamlit` no se instaló bien, así que `tests/test_tablero_app.py` no corrió en ese clon; sí corrió en el clon de B y en el CI.

## 3. Solicitud
Se presenta la evidencia de los seis criterios. Se pide la **revisión del Sello** sabiendo que el criterio 1 no cumple y el 6 es parcial; se reevaluará cuando exista la ventana de 14 días posterior a la reparación y, si se desea, una verificación por un tercero ajeno. Si el criterio 1 no se cumple, el bono «Sello TDL obtenido» de E4 no aplica.
