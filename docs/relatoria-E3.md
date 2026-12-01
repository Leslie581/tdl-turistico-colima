# Relatoría E3 · Observatorio de Ocupación Hotelera de Colima — Manzanillo
Leslie Valadez Macías (A) y Eimy Melissa Urbina Meza (B) · 2026-11-24 a 2026-12-01 (entrega: 2026-11-30) · Hora de la Ciudad de México. Los 410 min de A (300 más 110) son una estimación retrospectiva confirmada por A (sin cronometraje ni la ejecución autónoma de los agentes de IA); de los 162 min de B, 40 están cronometrados y 122 los estimó ella. Conformidad de A y B con esta relatoría: pendiente.

## 1. ¿Qué nos propusimos?
Entregar el análisis multivariado de 19 centros de playa con el mapa PC1–PC2 en el tablero, cerrar la auditoría cruzada con cero críticos abiertos, medir el proceso (MoProSoft, CMMI, PSP), optimizar la captura con medición, publicar el dataset y solicitar el Sello TDL. **Resultado:** de los seis criterios del Sello, cuatro cumplen, la reproducibilidad es parcial (la verificó B, no un tercero ajeno) y la disponibilidad **no cumple**: 43.75 % en 14 días (7 de 16) y 61.54 % acumulada (16 de 26) frente a 95 %. El Sello no está obtenido.

## 2. ¿Qué hicimos?
| Fecha | Qué | Quién | Tiempo |
|---|---|---|---|
| 23 al 29-nov | Siete capturas programadas fallan sin dejar registro (ejecuciones 21 a 27) | — | — |
| 30-nov | Reparación de la captura (import de `geopandas` en pruebas), conciliación con Actions y alerta (defecto 37) | A | 75 min |
| 30-nov | Privacidad RNF-PRI-03, diccionario AGEB y cierre de auditoría | A | 40 min |
| 30-nov | Multivariado y mapa PC1–PC2 en el tablero | A | 35 min |
| 30-nov | MoProSoft, CMMI, retrospectiva PSP y tendencia | A | 25 min |
| 30-nov | Optimización medida (15 repeticiones alternadas) | A | 45 min |
| 30-nov | Licencias, datasheet y justificación de disponibilidad | A | 45 min |
| 30-nov | Relatoría, ficha de entrega y verificación | A | 35 min |
| 30-nov | Revisión estadística (MANOVA, M de Box; PR #36, defectos 27 a 29), PSP y clon limpio | B | 40 medidos + 122 estimados |
| 30-nov al 1-dic | Ejecuciones 29, 31 y 32 fallidas, reparación en `main` (PR #39), validaciones 33 y 35 | A | 110 min en siete actividades (20, 10, 15, 20, 15, 10 y 20) |

Total registrado: A 410 min (300 + 110, ambos retrospectivos); B 162 min.

## 3. ¿Qué decidimos y por qué?
1. **No forzar la disponibilidad.** Con siete fallos en la ventana, 95 % es imposible hoy (13 de 14 es 92.86 %). Descartamos diluir los fallos con ejecuciones manuales (DENUE omite duplicadas), cambiar la definición tras ver el resultado y contar cortes del directorio como capturas perdidas. Proyección al 2026-12-14: escenario, no resultado.
2. **MANOVA por centro (n = 19).** Los años de un centro no son independientes: con 171 filas el resultado (p ≈ 10⁻¹³) es pseudorreplicación. Descartamos un modelo mixto por falta de centros por grupo (5/7/7); usamos permutación entre centros.
3. **Privacidad:** supresión con complementaria en los productos vigentes. Descartamos reescribir el bronce (rompería hashes y linaje) y quitar las coordenadas (se perdería la unión espacial); el riesgo residual se aceptó y documentó.

## 4. ¿Qué salió mal y cómo lo corregimos?
- **Defecto 37 (A):** dos módulos de prueba importaban `geopandas`, que la captura no instala: 7 capturas perdidas, no recuperables. Corregido con omisión condicional.
- **Defectos 44 y 45 (A):** pruebas fijadas a la bitácora viva y a una cifra de un corte anterior (65.22 %): cada captura exitosa rompía la siguiente (ejecuciones 31 y 32). Corregido con copias congeladas y cifras recalculadas.
- **Defectos 46 y 47 (A):** `TDL_CONTACTO` sin definir (ejecución 29) y módulos obsoletos en el tablero público; el despliegue no se pudo verificar.
- **Defectos 38 a 43, 48 y 49 (A):** supresión complementaria, `personal_min_total`, import perezoso, pruebas con cifras vivas, puntualidad con dos horarios y lectura de `powercfg`.
- **Defectos 27 a 29 (B):** valores propios nulos de la MANOVA, `box_m` que sugería validez del supuesto y falta de la autorización del profesor.
- **Abierto:** la disponibilidad (AC-E2-02) y el riesgo residual de privacidad; aún no hay una ejecución programada posterior a la reparación (1 de 3).

## 5. ¿Qué aprendimos de cada materia?
**Ingeniería de Datos.** Una prueba que importa una librería opcional detuvo la captura, y otra que fija un archivo que la captura modifica la detuvo de nuevo; la optimización de mayor efecto aislado (−92.8 % en una regla) pesó 2.2 % del total.
**Análisis Estadístico.** Con 19 centros y siete variables se rechaza la normalidad y la MANOVA casi no tiene potencia: contar filas no es contar unidades independientes; «no se detecta diferencia» no es «son iguales».
**Calidad en los Sistemas de Información.** Medir la disponibilidad solo con lo que el sistema registra de sí mismo oculta sus peores fallos: hay que cruzarla con Actions. La exactitud de estimaciones PSP no se pudo medir porque nunca se registró una estimación previa.

## 6. Evidencias
[`ENTREGA.md`](E3/ENTREGA.md) · [`incidente-captura-2026-11.md`](E3/incidente-captura-2026-11.md) · [`disponibilidad-y-sello.md`](E3/disponibilidad-y-sello.md) · [`multivariado.md`](E3/multivariado.md) y [notebook](../notebooks/multivariado_e3.ipynb) · gráficas [biplot](../laboratorio/multivariado/resultados/figuras/04_biplot_pc1_pc2.png) y [Q-Q](../laboratorio/multivariado/resultados/figuras/02_qq_mahalanobis.png) · [`optimizacion.md`](E3/optimizacion.md) · [`cierre-auditoria.md`](E3/cierre-auditoria.md) · [`retrospectiva-psp.md`](E3/retrospectiva-psp.md) · PSP: [`calidad/`](../calidad/README.md) · commits [`9b5e49a`](https://github.com/Leslie581/tdl-turistico-colima/commit/9b5e49a), [`c96785b`](https://github.com/Leslie581/tdl-turistico-colima/commit/c96785b), [`ca6f0c8`](https://github.com/Leslie581/tdl-turistico-colima/commit/ca6f0c8). No hay capturas de pantalla del tablero público en el repositorio.

*Uso de IA generativa:* Claude Code (Anthropic), en las cuentas de A y de B, para código, pruebas, análisis, documentación y verificaciones; no cuenta como revisión independiente.
