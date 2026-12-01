# Relatoría E3 · Observatorio de Ocupación Hotelera de Colima — Manzanillo
Equipo: Leslie Valadez Macías (A) y Eimy Melissa Urbina Meza (B) · Periodo: 2026-11-24 a 2026-12-01 (entrega: 2026-11-30)
Horas de la Ciudad de México (UTC−6). Los 300 min de A son una estimación retrospectiva confirmada por A (no cronometraje y sin la ejecución autónoma de los agentes de IA); de los 162 min de B, 40 están cronometrados y 122 los estimó ella retrospectivamente. Conformidad de A y B con esta relatoría: pendiente.

## 1. Qué nos propusimos
Entregar el análisis multivariado de los centros de playa con el mapa PC1–PC2 en el tablero, cerrar los cuatro hallazgos de la auditoría cruzada con cero críticos abiertos, medir el proceso (MoProSoft, CMMI, PSP), optimizar la captura con medición, publicar el dataset y cumplir los seis criterios del Sello TDL. **Resultado:** cinco de los seis criterios cumplen o cumplen con salvedad; la disponibilidad (≥ 95 % en 14 días) no: 43.75 % (7 de 16).

## 2. Qué hicimos (cronología con fechas, responsable y horas)
| Fecha | Qué | Quién | Tiempo |
|---|---|---|---|
| 23 al 29-nov | Siete capturas programadas fallan sin dejar registro (ejecuciones 21 a 27) | — | — |
| 30-nov | Reparación de la captura: causa (import de `geopandas` en pruebas), conciliación con Actions, alerta (defecto 37) | A | 75 min |
| 30-nov | Privacidad RNF-PRI-03, diccionario AGEB, etapa geoespacial, cierre de auditoría | A | 40 min |
| 30-nov | Multivariado y mapa PC1–PC2 en el tablero | A | 35 min |
| 30-nov | MoProSoft, CMMI, retrospectiva PSP, tendencia | A | 25 min |
| 30-nov | Optimización medida (15 repeticiones alternadas) | A | 45 min |
| 30-nov | Licencias, datasheet y justificación de disponibilidad | A | 45 min |
| 30-nov | Relatoría, ficha de entrega y verificación | A | 35 min |
| 30-nov | Revisión estadística: MANOVA estable entre plataformas, supuestos de M de Box, autorización del profesor (PR #36; defectos 27 a 29) | B | 11 min medidos |
| 30-nov | Cierre del PSP de E3 de B (17 min medidos) y verificación de reproducibilidad en clon limpio (12 min medidos) | B | 29 min medidos + 122 estimados |
| 30-nov al 1-dic | Fallos de las ejecuciones 29, 31 y 32, reparación en `main` (PR #39) y validaciones 33 y 35 | A | siete actividades **sin confirmar** (propuesta de 110 min, no sumada) |

Total registrado: A 300 min; B 162 min.

## 3. Qué decidimos y por qué (alternativas descartadas)
1. **No forzar la disponibilidad.** Con siete fallos en la ventana, 95 % es imposible hoy (con una captura diaria 13 de 14 es 92.86 %). Descartamos diluir los fallos con ejecuciones manuales (unas 126 más; DENUE omite las duplicadas), cambiar la definición después de ver el resultado y contar cortes del directorio como capturas de los días perdidos. Se conserva el historial y se proyecta la recuperación al 2026-12-14 (proyección, no resultado).
2. **MANOVA por centro.** Los años de un centro no son independientes: con 171 filas el resultado (p ≈ 10⁻¹³) es pseudorreplicación. Se analizaron las medias de 19 centros con permutación entre centros; descartamos un modelo mixto por no haber suficientes centros por grupo (5/7/7).
3. **Privacidad:** supresión con complementaria en los productos vigentes. Descartamos reescribir el bronce (rompería hashes y linaje) y quitar las coordenadas de las capturas nuevas (se perdería la unión espacial); el riesgo residual se aceptó y se documentó.

## 4. Qué salió mal y cómo lo corregimos (con número de defecto)
- **Defecto 37 (A):** dos módulos de prueba importaban `geopandas`, que la captura no instala; 7 capturas perdidas y no recuperables. Corregido con omisión condicional.
- **Defectos 44 y 45 (A):** pruebas fijadas a la bitácora viva y a la cifra 65.22 % del tablero: cada captura exitosa rompía la siguiente (ejecuciones 31 y 32). Corregido con copias congeladas y cifras recalculadas.
- **Defecto 46 (A):** `TDL_CONTACTO` sin definir como variable del repositorio (ejecución 29); la validación ética funcionó.
- **Defecto 47 (A):** módulos obsoletos en el tablero público (`AttributeError`) y, al verificar, una importación que falla en Streamlit Cloud; corregida sin poder verificar el despliegue.
- **Defectos 38 a 43, 48 y 49 (A):** supresión complementaria, `personal_min_total` que revelaba el conteo, import perezoso, pruebas con cifras vivas, puntualidad con dos horarios y lectura de `powercfg`.
- **Defectos 27 a 29 (B):** valores propios nulos de la MANOVA, `box_m` que sugería validez del supuesto y falta de la autorización del profesor en la documentación.
- **Sigue abierto:** la disponibilidad (AC-E2-02) y el riesgo residual de privacidad; la corrección aún no se ha visto en una ejecución programada.

## 5. Qué aprendimos
### Ingeniería de Datos
Una prueba que importa una librería opcional detuvo la captura, y otra que fija el estado de un archivo que la captura modifica la detuvo de nuevo. El oro debe regenerarse con el bronce de su commit. La optimización de mayor efecto aislado (−92.8 % en una regla) pesó 2.2 % del tiempo total.
### Análisis Estadístico
Con 19 centros y siete variables se rechaza la normalidad y la MANOVA casi no tiene potencia: contar filas no es contar unidades independientes. «No se detecta diferencia» no equivale a «son iguales».
### Calidad en los Sistemas de Información
Medir la disponibilidad solo con lo que el sistema registra de sí mismo oculta sus peores fallos: hay que cruzarla con Actions. La exactitud de estimaciones PSP no se pudo medir porque nunca se registró una estimación antes del tiempo real.

## 6. Evidencias (enlaces a commits, notebooks y capturas)
[`ENTREGA.md`](E3/ENTREGA.md) · [`incidente-captura-2026-11.md`](E3/incidente-captura-2026-11.md) · [`disponibilidad-y-sello.md`](E3/disponibilidad-y-sello.md) · [`multivariado.md`](E3/multivariado.md) y [notebook](../notebooks/multivariado_e3.ipynb) · gráficas [biplot](../laboratorio/multivariado/resultados/figuras/04_biplot_pc1_pc2.png) y [Q-Q](../laboratorio/multivariado/resultados/figuras/02_qq_mahalanobis.png) · [`optimizacion.md`](E3/optimizacion.md) · [`cierre-auditoria.md`](E3/cierre-auditoria.md) · [`retrospectiva-psp.md`](E3/retrospectiva-psp.md) · PSP: [`calidad/`](../calidad/README.md) · commits [`9b5e49a`](https://github.com/Leslie581/tdl-turistico-colima/commit/9b5e49a), [`c96785b`](https://github.com/Leslie581/tdl-turistico-colima/commit/c96785b), [`ca6f0c8`](https://github.com/Leslie581/tdl-turistico-colima/commit/ca6f0c8). No hay capturas de pantalla del tablero público en el repositorio.

## Uso de IA generativa (herramienta y para qué)
Claude Code (Anthropic), en las cuentas de A y de B, con agentes en paralelo: código, pruebas, análisis, documentación y verificaciones. No cuenta como revisión independiente; las sesiones de B están marcadas como asistidas.
