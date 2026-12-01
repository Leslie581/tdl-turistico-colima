# Solicitud del Sello TDL

Observatorio de Ocupación Hotelera de Colima — Manzanillo · equipo A (`Leslie581`) y B (`eimymuz`) · Corte 2026-11-30 · Elaborada por A con asistencia de Claude Code; **con la conformidad de B sobre el multivariado y la privacidad residual (rama `feature/e3-psp-revision-eimy`); sin revisión de B del resto ni del equipo auditor**.

**Resultado de la autoevaluación: el Sello no se cumple todavía.** Cinco de los seis criterios cumplen con evidencia; **la disponibilidad de la captura no** (50 % en los últimos 14 días frente a 95 %). Se solicita el Sello con ese criterio declarado abierto y no se pide su otorgamiento mientras no se cumpla. No se ocultó ni se corrigió retrospectivamente ninguna ejecución.

| # | Criterio (PDF) | Umbral | Medición | Estado | Evidencia |
|---|---|---|---|---|---|
| 1 | Disponibilidad medida de la captura | 95 % en los últimos 14 días | **50 %** (7 de 14 ejecuciones, días locales del 17 al 30-nov); 66.67 % acumulada conciliada (16 de 24). Tres lecturas (por ejecución, por días, por tiempo): ninguna llega a 95 % | **NO CUMPLE** | [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md), [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md), [`calidad/ejecuciones_actions.json`](../../calidad/ejecuciones_actions.json) |
| 2 | Completitud de la capa oro (ISO/IEC 25012) | 95 % | 100 % de celdas no nulas de DataTur, 108 de 108 periodos; oferta DENUE sin vacíos no intencionales (los vacíos de la supresión RNF-PRI-03 son por diseño); 15 capturas con razón registros/`Cuantificar` de 1.00 | **CUMPLE** | [`evidencia/iso25012.json`](evidencia/iso25012.json), generada por `python -m pipeline.medicion_iso` sobre el oro de E3 |
| 3 | Cobertura de pruebas automáticas | 60 % | **86.85 %** (clon limpio, 559 pruebas aprobadas y 2 omitidas, `--cov=pipeline --cov=extractores`, umbral del CI 75 %) | **CUMPLE** | CI de GitHub (`ci.yml`, exige 75 %); [`ci.yml`](../../.github/workflows/ci.yml) |
| 4 | Secretos expuestos | 0 | `gitleaks` 8.30.1 en el CI sobre el historial completo: 0 hallazgos en los trabajos `secretos` en verde del CI sobre la rama de integración; antecedente de E1 con 0 | **CUMPLE** | [`ci.yml`](../../.github/workflows/ci.yml) (trabajo `secretos`), [`seguridad.md`](../E1/seguridad.md) |
| 5 | Hallazgos críticos de auditoría abiertos | 0 | La auditoría recibida no tuvo críticos (dos mayores, dos menores). Estado: AC-E2-03 cerrado; AC-E2-01 y AC-E2-04 cerrados con limitación; AC-E2-02 abierto (mayor) | **CUMPLE** (0 críticos; un mayor abierto) | [`cierre-auditoria.md`](cierre-auditoria.md) |
| 6 | Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Clon limpio de `feature/e3-integracion` (`71ce17b`) en un entorno nuevo con todos los `requirements*.txt`: ruff sin hallazgos; 559 pruebas; `python -m pipeline.ejecutar --geoespacial si --fecha-geo 2026-11-21` y `verificar_oro`/`verificar_e0` en satisfactoria. **Los archivos de datos salieron idénticos byte a byte**; solo cambia `fecha_proceso_utc` en tres fichas | **CUMPLE**: además de mi clon, B (otra persona, otro equipo y Python 3.14.3) lo repitió en `59b9ae0`: 628 pruebas, 87 % de cobertura, multivariado idéntico; salvedad que halló y se corrigió: el oro iba una captura atrás del bronce (ver `ENTREGA.md`). Sigue sin ser «un tercero» ajeno al equipo | Procedimiento en la sección 2 |

> **Cifras vigentes (2026-12-01 UTC):** conciliada 61.54 % (16 de 26), últimos 14 días 43.75 % (7 de 16), posterior a la reparación 1 de 3; las de la tabla son del corte anterior y se conservan. Ver [`incidente-captura-2026-11.md`](incidente-captura-2026-11.md) §6.3 y §6.4.

## 1. Lo que impide el Sello y qué se hizo
- Siete ejecuciones programadas fallaron del 23 al 29-nov por un defecto de pruebas ([incidente](incidente-captura-2026-11.md)); las capturas perdidas no son recuperables.
- Con una captura al día, 95 % en una ventana de 14 días exige cero fallos: el criterio solo se podrá cumplir con una ventana de 14 días sin fallos posterior a la reparación. **Proyección condicionada, no resultado:** si la corrección se integra hoy y todas las capturas programadas del 1 al 14-dic son exitosas, esa ventana daría 100 %.
- Acciones implementadas: corrección de las pruebas, conciliación de la disponibilidad con las ejecuciones reales de Actions, alerta automática de fallos, captura de respaldo a las 13:17 hora local y prueba de regresión. **Ninguna está validada en GitHub todavía** (ver [`ENTREGA.md`](ENTREGA.md), «Validación real»).

## 2. Cómo reproducir (criterio 6)
```powershell
git clone --branch feature/e3-integracion https://github.com/Leslie581/tdl-turistico-colima.git
cd tdl-turistico-colima
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-lab.txt -r requirements-dev.txt -r tablero/requirements.txt
venv\Scripts\python.exe -m pytest -q --cov=pipeline --cov=extractores
venv\Scripts\python.exe -m pipeline.ejecutar --geoespacial si --fecha-geo 2026-11-21
venv\Scripts\python.exe -m pipeline.verificar_oro
```
Resultado esperado: pruebas en verde, `git status` solo con `fecha_proceso_utc` modificado en tres fichas `.meta.json`/`resumen`. Tras integrar en `main`, el comando de clonación es el mismo sin `--branch`.
**Limitación de la verificación:** en el equipo de A, `streamlit` no se instaló bien (falta `streamlit.proto`), así que `tests/test_tablero_app.py` no corrió en el clon local; sí lo hizo en el CI de GitHub (Linux), que exige esas pruebas.

## 3. Solicitud
Se presenta la evidencia de los seis criterios. Se pide la **revisión del Sello** sabiendo que el criterio 1 no se cumple; se reevaluará cuando exista la ventana de 14 días posterior a la reparación.
