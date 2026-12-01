# Observatorio de Ocupación Hotelera de Colima — Manzanillo

Proyecto integrador **Trusted Data Lab** (Ingeniería de Datos · Análisis Estadístico para Ciencia de Datos · Calidad en los Sistemas de Información). También se le llama TDL de Ocupación Hotelera de Colima («StayMetrics» fue solo el prototipo).

**Qué observa:** ocupación hotelera mensual de Manzanillo (SECTUR/DataTur, 2016–2024) y la oferta de hospedaje (INEGI, DENUE, captura diaria).
**Para quién:** propietarios, administradores, gerentes e inversionistas hoteleros (hipótesis por validar).
**Estado:** **E3 (entrega del 2026-11-30)** (análisis multivariado con mapa PC1–PC2, cierre de auditoría, modelos de proceso, optimización medida, dataset con licencia y datasheet). **El Sello TDL no está obtenido:** la disponibilidad de la captura (43.75 % en 14 días; 61.54 % acumulada conciliada) no alcanza el 95 %; recuperación proyectada al 2026-12-14 (proyección, no resultado). Ver [`docs/E3/ENTREGA.md`](docs/E3/ENTREGA.md) y [`docs/relatoria-E3.md`](docs/relatoria-E3.md).

## Documentación
| Documento | Contenido |
|---|---|
| [`docs/E1/ENTREGA.md`](docs/E1/ENTREGA.md) | Ficha de entrega de E1, con enlaces a evidencias |
| [`docs/relatoria-E1.md`](docs/relatoria-E1.md) | Relatoría (2 páginas): qué hicimos, tiempo por bloque, desviaciones y aprendizajes |
| [`docs/E1/matriz_cumplimiento.md`](docs/E1/matriz_cumplimiento.md) | Matriz de cumplimiento: requisito del PDF, implementación, pruebas, evidencias y limitaciones |
| [`docs/E3/ENTREGA.md`](docs/E3/ENTREGA.md), [`docs/relatoria-E3.md`](docs/relatoria-E3.md) | Ficha de entrega de E3 (criterio por criterio, con pendientes) y relatoría de la etapa |
| [`disponibilidad-y-sello.md`](docs/E3/disponibilidad-y-sello.md), [`solicitud-sello-tdl.md`](docs/E3/solicitud-sello-tdl.md), [`matriz_cumplimiento.md`](docs/E3/matriz_cumplimiento.md) | E3: justificación de la disponibilidad, solicitud del Sello TDL y matriz de cumplimiento |
| [`multivariado.md`](docs/E3/multivariado.md), [`datasheet.md`](docs/E3/datasheet.md), [`tablero-verificacion.md`](docs/E3/tablero-verificacion.md) | E3: análisis multivariado, ficha técnica del dataset y verificación del tablero |
| [`cierre-auditoria.md`](docs/E3/cierre-auditoria.md), [`modelos-proceso.md`](docs/E3/modelos-proceso.md), [`retrospectiva-psp.md`](docs/E3/retrospectiva-psp.md), [`tendencias.md`](docs/E3/tendencias.md) | E3 (Calidad): cierre de la auditoría, MoProSoft y CMMI, retrospectiva PSP y tendencia aplicada |
| [`optimizacion.md`](docs/E3/optimizacion.md), [`incidente-captura-2026-11.md`](docs/E3/incidente-captura-2026-11.md), [`auditoria-rubricas.md`](docs/E3/auditoria-rubricas.md) | E3: optimización medida, incidente de la captura y simulación de evaluación contra la rúbrica del PDF |
| [`docs/E2/ENTREGA.md`](docs/E2/ENTREGA.md), [`docs/relatoria-E2.md`](docs/relatoria-E2.md) | Ficha de entrega de E2 (criterio por criterio, con pendientes) y relatoría de la etapa |
| [`auditoria-cruzada-realizada.md`](docs/E2/auditoria-cruzada-realizada.md), [`auditoria-cruzada-recibida.md`](docs/E2/auditoria-cruzada-recibida.md) | E2: auditoría cruzada que realizamos y la que recibimos, con su evidencia |
| [`docs/E2/geoespacial.md`](docs/E2/geoespacial.md), [`docs/etica-datos.md`](docs/etica-datos.md) | E2: fuente geoespacial (DENUE por AGEB), linaje de datos y declaración de ética y legalidad |
| [`anova_2x3.md`](docs/E2/anova_2x3.md), [`dos_factores_3x2.md`](docs/E2/dos_factores_3x2.md), [`diseno_completo_fraccionado.md`](docs/E2/diseno_completo_fraccionado.md) | E2: experimento factorial 2³ con confirmación, diseño de dos factores y diseños 2⁴ y 2⁴⁻¹ |
| [`iso25010.md`](docs/E2/iso25010.md), [`iso25012.md`](docs/E2/iso25012.md), [`antecedentes_normativos.md`](docs/E2/antecedentes_normativos.md) | E2: evaluación ISO/IEC 25010 y 25012 y antecedentes normativos |
| [`docs/E1/pipeline.md`](docs/E1/pipeline.md), [`contrato_datos.md`](docs/E1/contrato_datos.md) | Pipeline bronce → plata → oro, reglas de calidad y contrato de datos 1.0.0 |
| [`docs/E1/pronostico.md`](docs/E1/pronostico.md), [`exploracion.md`](docs/E1/exploracion.md) | Pronóstico, modelos y exploración |
| [`docs/E1/plan_sqa.md`](docs/E1/plan_sqa.md), [`seguridad.md`](docs/E1/seguridad.md), [`fiabilidad.md`](docs/E1/fiabilidad.md) | Plan de calidad (con las 12 desviaciones), seguridad y fiabilidad de la captura |
| [`calidad/`](calidad/README.md) | Registros PSP individuales, auditorías, riesgos, bitácora de capturas |
| [`docs/E0/`](docs/E0/ENTREGA.md), [`docs/fuentes/`](docs/fuentes/README.md) | Entrega E0, plan de recopilación y permisos de las fuentes |

## Estructura
```
.github/workflows/   ci.yml (pruebas, seguridad, dependencias) y captura-diaria.yml (DENUE: programada + manual)
.github/rulesets/    proteger-main.json (protección de main, activa)
docs/                E0/, E1/, E2/ y E3/ (entregas), fuentes/; E4/ reservada
calidad/             PSP (tiempo y defectos por integrante), auditorías, riesgos, bitácora de capturas
extractores/         captura ética de DENUE y DataTur
pipeline/            bronce → plata → oro con cuarentena, verificaciones y respaldo del bronce
data/                bronce/, plata/, oro/, cuarentena/
laboratorio/         pronosticos/, exploracion/, experimento/, encuesta_e0/, multivariado/, optimizacion/
notebooks/           pronostico_e1.ipynb y multivariado_e3.ipynb (reutilizan los módulos de laboratorio)
tablero/             tablero Streamlit
tests/               pytest
```

## Reproducir E1 desde una instalación limpia
Requisitos: Python 3.13 y Git. Los comandos de PowerShell (Windows); en Linux/macOS cambie `.\.venv\Scripts\python.exe` por `.venv/bin/python`. Son los mismos que ejecuta el CI.

```powershell
git clone https://github.com/Leslie581/tdl-turistico-colima ; cd tdl-turistico-colima
git checkout e1                                # la entrega; omita para la rama de trabajo
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-lab.txt -r requirements-dev.txt -r tablero/requirements.txt
```

**1. Pipeline de datos** (bronce → plata → oro; sale con código 2 si la puerta de calidad no deja una salida confiable) y verificación del oro contra el versionado:
```powershell
.\.venv\Scripts\python.exe -m pipeline.ejecutar
.\.venv\Scripts\python.exe -m pipeline.verificar_oro
.\.venv\Scripts\python.exe -m pipeline.verificar_e0 --solo historico --solo integridad --solo privacidad --exigir-datos
```

**2. Laboratorio** (pronósticos, exploración y, en la rama de mejoras, intervalos y ruido; escriben en `laboratorio/*/resultados/`):
```powershell
.\.venv\Scripts\python.exe -m laboratorio.pronosticos.ejecutar --fuente oro
.\.venv\Scripts\python.exe -m laboratorio.exploracion.explorar
.\.venv\Scripts\python.exe -m laboratorio.pronosticos.intervalos     # mejoras de E1; ≈ 1 min
.\.venv\Scripts\python.exe -m laboratorio.exploracion.ruido          # mejoras de E1
```

> **Nota:** volver a ejecutar el laboratorio en otro equipo cambia los resultados en el 5.º o 6.º decimal (tolerancia declarada: 1e-2, RNF-REP-04), y las pruebas del tablero comparan contra los valores versionados. Para probar el tablero después de regenerar, restaure primero los resultados: `git checkout -- laboratorio/pronosticos/resultados`. Comprobado en un entorno nuevo (Python 3.13): pipeline, verificación del oro, laboratorio, exploración, intervalos y ruido terminan en 0; 430 pruebas pasan y las 2 que fallan lo hacen solo por esa diferencia de 7e-6.

**3. Pruebas y calidad** (el CI exige cobertura ≥ 75 %):
```powershell
.\.venv\Scripts\python.exe -m ruff check .
$env:TDL_EXIGIR_PRONOSTICOS = "1" ; $env:TDL_EXIGIR_TABLERO = "1"     # sin estas variables, las pruebas que faltan de dependencias se omiten
.\.venv\Scripts\python.exe -m pytest -q -rs --cov=pipeline --cov=extractores --cov=laboratorio --cov=tablero --cov-fail-under=75
Remove-Item Env:\TDL_EXIGIR_PRONOSTICOS, Env:\TDL_EXIGIR_TABLERO
```

**4. Tablero** (<http://localhost:8501>):
```powershell
.\.venv\Scripts\python.exe -m streamlit run tablero/streamlit_app.py
```
Para instalar solo el tablero con el cierre exacto y *hashes*: `pip install --require-hashes -r tablero/requirements.lock.txt`.

**5. Captura DENUE real** (opcional; requiere un token gratuito de INEGI que no se sube a Git):
```powershell
Copy-Item .env.example .env ; notepad .env      # llenar INEGI_TOKEN y TDL_CONTACTO
.\.venv\Scripts\python.exe -m extractores.captura_denue                  # repetirla el mismo día no consulta la API; --forzar la repite
```
Solo `INEGI_TOKEN` y `TDL_CONTACTO` son configuración; **nunca** se versiona `.env`.

## Reglas del proyecto que el código aplica
Respeto a `robots.txt`; User-Agent identificable; pausa ≥ 1 s entre peticiones al mismo dominio; sin evadir bloqueos (un HTTP 403 se registra y no se elude); cero datos personales en bronce; datos con permiso incierto fuera del repositorio (ver `docs/fuentes/datatur.md`).

## Datos y licencias
- `data/bronce/datatur/Base70centros.csv`: SECTUR, **CC BY 4.0**, sin modificaciones ([atribución](data/bronce/datatur/LEEME.md)).
- DENUE: *Fuente: INEGI, DENUE*, términos de libre uso del INEGI, sin campos personales.
- Código: licencia MIT ([`LICENSE`](LICENSE)); datos de `data/oro/`: CC BY 4.0 ([`LICENCIA-DATOS.md`](LICENCIA-DATOS.md)).
- Declaración de IA generativa: ver [`docs/relatoria-E3.md`](docs/relatoria-E3.md), [`docs/relatoria-E1.md`](docs/relatoria-E1.md) y [`docs/E0/ENTREGA.md`](docs/E0/ENTREGA.md).
