# PSP de E4: propuesta de distribución de tiempos (pendiente de confirmación)

**Estado (2026-12-04): A registrada en [`calidad/e4/`](../../calidad/e4/README.md); B sigue como propuesta.** Leslie confirmó sus totales y la distribución; se registraron sus 720 min. El Demo Day no se registró; los 120 min restantes del 2-dic los asignó Leslie a la preparación de la defensa técnica y revisión del pipeline (40), la revisión de la optimización, fuentes y licencias (30) y la preauditoría y revisión de requisitos de entrega (50), con contexto recuperado de sus sesiones 54-55; el repositorio respalda la parte de fuentes y requisitos (commits del 2-dic de las 11:52 y de las 14:00 a 16:08), no la preparación de la defensa. Los 110 min del 4-dic incluyen su reflexión ya escrita, no los videos. De los 105 min de defectos propuestos se registraron 85; relatoría PDF y favicon/título con empate quedan sin registrar (sin evidencia de detección humana).

**Texto original de la propuesta:** Los totales diarios los reportó cada integrante como estimación de su tiempo personal; la distribución entre actividades es una propuesta construida sobre la evidencia con hora de GitHub. Nada de esto se copia a [`calidad/e4/`](../../calidad/e4/README.md) hasta que cada integrante confirme sus filas; al hacerlo se rotulan `[ESTIMADO RETROSPECTIVO POR <NOMBRE>]`. No se cuenta la espera de GitHub Actions ni la ejecución autónoma de agentes de IA. Los registros de E0 a E3 no se modifican. Horas en hora de la Ciudad de México.

## Leslie (A): 720 minutos reportados (1-dic 180, 2-dic 240, 3-dic 120, 4-dic 180)
| Fecha | Fase | Actividad | Evidencia | Min. propuestos |
|---|---|---|---|---|
| 2026-12-01 | planeación | Revisar y aprobar la propuesta de E4 (D1 a D9) | [`propuesta-evolucion-e4.md`](propuesta-evolucion-e4.md) (08:01) | 40 |
| 2026-12-01 | revisión | Revisar y fusionar el PR #42 | Abierto 09:45, fusionado 10:17 | 70 |
| 2026-12-01 | configuración | GitHub Pages y variable `PAGES_AUTO` | Configuración del repositorio | 30 |
| 2026-12-01 | revisión | Abrir y primera revisión del PR #44 | Abierto 18:33 | 40 |
| 2026-12-02 | revisión | Revisión final y fusión del PR #44 | Fusionado 16:41 | 40 |
| 2026-12-02 | ejecución | Lanzar y verificar `servicios` y `municipios` del DENUE ampliado (sin la espera) | Ejecuciones 46972414678 y 46972849220 | 30 |
| 2026-12-02 | presentación | Ensayo y presentación del pitch y la demo | Demo Day: **confirmar que se presentó ese día** | 120 |
| 2026-12-02 | revisión | Revisar el PR #45 y aportar la foto de la bahía | Fusionado 23:23 | 50 |
| 2026-12-03 | corrección | Diagnosticar y aprobar la corrección de `web-datos` | PR #46, fusionado 00:19 | 20 |
| 2026-12-03 | revisión | Revisión final y fusión del PR #47 | Fusionado 11:11 | 30 |
| 2026-12-03 | despliegue | Publicar y verificar | 11:16 a 11:18 | 15 |
| 2026-12-03 | documentación | Revisar el manual y enviarlo a B | Manual del 3-dic | 20 |
| 2026-12-03 | diagnóstico | Revisar el registro del fallo de `agebs` | Ejecución 47144022002 | 15 |
| 2026-12-03 | revisión | Abrir y fusionar el PR #48 | Abierto 19:10, fusionado 22:13 | 20 |
| 2026-12-04 | revisión | Abrir y fusionar el PR #49 | Abierto 06:45, fusionado 08:02 | 30 |
| 2026-12-04 | despliegue | Lanzar `web` manual y verificar Pages | Ejecución 47385034662 (11:15) | 20 |
| 2026-12-04 | diagnóstico | Revisar la ausencia de las capturas programadas | [`evidencia/diagnostico-capturas-2026-12-04.md`](evidencia/diagnostico-capturas-2026-12-04.md) (~15:00) | 20 |
| 2026-12-04 | cierre | Revisión documental: matriz, PSP, modelo de negocio, entrevista y reporte final | Rama `docs/e4-cierre-final` | 110 |

**Por confirmar:** si el Demo Day ocurrió el 2-dic (si no, los 120 min se reparten en las demás actividades de ese día) y si los 110 min del 4-dic incluyen la reflexión o los videos (solo se registra trabajo ya hecho).

## Eimy (B): 360 minutos propuestos (1-dic 45, 2-dic 60, 3-dic 210, 4-dic 45), pendientes de su confirmación
| Fecha | Fase | Actividad | Evidencia | Min. propuestos |
|---|---|---|---|---|
| 2026-12-01 | revisión | Revisión del PR #42 | Aprobado 10:16 | 25 |
| 2026-12-01 | revisión | PR #44, ronda 1 | Revisión 19:29 | 20 |
| 2026-12-02 | revisión | PR #44, rondas 2 a 4 | 12:18, 15:04 y aprobación 15:31 | 25 |
| 2026-12-02 | revisión | Revisión del PR #45 | Aprobado 23:20 y 23:23 | 15 |
| 2026-12-02 | presentación | Demo Day | **Por confirmar** | 20 |
| 2026-12-03 | revisión | Revisión del PR #46 | Aprobado 00:04 | 15 |
| 2026-12-03 | revisión | PR #47, dos rondas | Aprobado 07:33 y 10:30 | 40 |
| 2026-12-03 | revisión | Revisión del PR #48 | Aprobado 19:33 | 15 |
| 2026-12-03 | construcción | Rediseño: paneles, modo oscuro, accesibilidad y gráficas | Commit `bcb0ddd` | 120 |
| 2026-12-03 | revisión UX | Revisión del manual | Manual del 3-dic | 20 |
| 2026-12-04 | revisión | Revisión del PR #49 | Aprobado 08:00 | 15 |
| 2026-12-04 | construcción | Ajustes finales del rediseño | PR #49 | 30 |

**A revisar por B:** con 60 min el 2-dic, el Demo Day queda en 20 min; y 120 min para el rediseño (66 pruebas de React y 64 capturas revisadas, según B) pueden ser pocos.

## Defectos de E4: minutos de corrección (dentro del tiempo de las actividades, sin contarlos dos veces)
| Defecto | Integrante | Min. propuestos | Dentro de |
|---|---|---|---|
| `agebs` partía del commit del disparo (defecto 1 de A, ya registrado sin minutos) | A | 35 | Diagnóstico de `agebs` (15) y PR #48 (20) |
| `web-datos` exigía exactamente 12 archivos | A | 20 | Corrección del PR #46 |
| Defectos de interfaz corregidos en el rediseño | B | Los numera B | Rediseño |
| Oro y AGEB no regenerados (PR #42), `relatoria_a_pdf.py`, favicon, título con empate (PR #44), Sello React/Streamlit, caché, CRLF y ecosistema (PR #47) | **Por confirmar quién los detectó** | — | Si los detectó y corrigió un agente de forma autónoma, no llevan minutos humanos |
