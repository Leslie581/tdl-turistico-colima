# PSP de A: actividades de E3 pendientes de confirmación

Corte: **2026-11-30**. Estado: **propuesta de A, NO confirmada**. Las siete filas existen en [`calidad/tiempo-integrante-a.csv`](../../calidad/tiempo-integrante-a.csv) como `[E3][PENDIENTE DE CONFIRMACION DE TIEMPO]` **sin minutos ni horarios**; no suman nada. Los **300 min** de E3 confirmados por A (7 filas P0 a P7) no cambian.

## Por qué estas actividades no están en los 300 min
Los 300 min se confirmaron en el commit `3db7a2f` (2026-11-30 20:44 hora local). Las siete actividades de la tabla ocurrieron o se documentaron **después** de esa hora (commits `f2aeda3` 20:59, `8ef8590` 20:53, `053df88` 21:09, `9b5e49a` 22:17, `d67d040` 22:34, `05ce697` 22:55, ejecuciones de Actions n.º 29 a 35). Además, ninguna de las siete descripciones de las filas P0 a P7 las nombra. Lo que **sí** puede solaparse se indica en la última columna.

## Propuesta retrospectiva de A (minutos sin confirmar)
| Fila | Actividad | Min propuestos | Por qué no se solapa con los 300 min | Posible solape a vigilar |
|---|---|---|---|---|
| PEND-1 | Diagnóstico de las capturas n.º 31 y 32 | 20 | P0 (75) trata las siete ejecuciones del 23 al 29-nov (n.º 21 a 27). Las n.º 31 y 32 fallaron el 2026-12-01 03:49 y 03:54 UTC (30-nov hora local, tras la confirmación de los 300 min). Su causa (pruebas fijadas a la bitácora viva, defecto 44) es otra | Ninguno con P0 |
| PEND-2 | Configuración de GitHub y permisos | 10 | La variable de repositorio `TDL_CONTACTO` se definió tras la ejecución n.º 29 (02:52 UTC, 20:52 local), después de los 300 min. P0 cubre el código de la captura y los permisos **dentro del flujo** (`actions: read`, `issues: write`), no los ajustes del repositorio en GitHub | Parcial solo si A cuenta aquí el permiso `actions: read` del YAML: eso ya está en P0 |
| PEND-3 | Revisión del PR #38 (PSP definitivo de B) | 15 | Ninguna fila P0 a P7 es revisión de un PR de B; el PR #38 se integró a las 22:34 | Ninguno |
| PEND-4 | Gestión del PR #39 y del CI | 20 | El PR #39 (pruebas independientes de la bitácora) se integró a las 22:55, después de la confirmación; el CI en rojo por la cifra fija del tablero (defecto 45) es posterior (commit `8cebb3d`, 21:27) | Si PEND-1 ya incluye escribir la corrección de las pruebas, no contarla otra vez aquí (la corrección en sí no es gestión del PR) |
| PEND-5 | Validación de las ejecuciones manuales n.º 33 y 35 | 15 | Ejecuciones posteriores al PR #39 (2026-12-01 UTC) | Ninguno |
| PEND-6 | Revisión y reinicio del tablero publicado | 10 | Operación posterior; P2 incluye construir el mapa PC1-PC2 del tablero, no revisarlo ni reiniciarlo en producción | Si estos 10 min incluyen escribir la corrección de módulos obsoletos (`053df88`, defecto 47), indicarlo; el código del tablero de P2 es otra actividad |
| PEND-7 | Auditoría final de documentación y rúbricas | 20 | La auditoría de las rúbricas contra el PDF es `8ef8590` (20:53), posterior a la confirmación | **Sí hay solape posible con P7 (35 min: relatoría, ENTREGA, matriz de cumplimiento y «verificación integral») y con P1 («cierre de auditoría»)**: A debe confirmar que estos 20 min son una auditoría adicional posterior y no la «verificación integral» ya contada en P7 |
| | **Total propuesto** | **110** | Total E3 potencial: 300 + 110 = **410** (solo si A confirma las siete) | |

## Cómo se convierte una fila en confirmada
1. A confirma, o ajusta, los minutos de cada fila (puede dejar una pendiente o eliminarla si se solapa).
2. En `calidad/tiempo-integrante-a.csv`, cambiar `[PENDIENTE DE CONFIRMACION DE TIEMPO]` por `[ESTIMADO RETROSPECTIVO POR LESLIE]` y escribir los minutos en `minutos_estimados`. Sin horarios (`inicio`, `fin` e `interrupcion_min` vacíos): son estimaciones, no mediciones.
3. Actualizar `tests/test_calidad_plantillas.py` (la prueba de E3 fija hoy 300 confirmados y 7 pendientes), regenerar `python calidad/retrospectiva_psp.py --escribir` y las cifras de [`retrospectiva-psp.md`](retrospectiva-psp.md), `calidad/README.md`, la relatoría y la ficha de entrega.
4. Hasta entonces las cifras oficiales siguen siendo **300 min** de A en E3 y **110 min** de corrección de los defectos 37 a 43 (incluidos en los 300, no se suman). Los defectos 44 a 49 no tienen minutos de corrección porque no hay tiempo respaldado.
