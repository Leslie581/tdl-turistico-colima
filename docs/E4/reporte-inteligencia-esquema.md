# Reporte de inteligencia (2 páginas): esquema

**Estado: pendiente de hallazgos validados.** Los tres hallazgos los está validando otra línea de trabajo (rama `feature/e4-datos-web`, archivo `docs/E4/hallazgos.md`, pendiente: no existe en `main`). Este documento fija la plantilla; **no contiene ningún hallazgo ni cifra de hallazgo**. Hasta que existan con su cálculo versionado, el reporte no se redacta ni se menciona en el pitch.

El PDF (p. 22) pide: «los tres hallazgos principales, la evidencia de cada uno en lenguaje claro y las recomendaciones», para el cliente, de dos páginas; la rúbrica pide hallazgos claros con la incertidumbre comunicada honestamente y castiga los hallazgos exagerados o sin evidencia (p. 28).

## 1. Lector
Un hotelero, una asociación o una dependencia de turismo, sin formación estadística. Criterio del PDF: que salga sabiendo qué se descubrió, por qué es cierto y por qué puede confiar (p. 22). Sin jerga: cada término técnico se explica o se evita.

## 2. Estructura de las dos páginas
**Página 1**
| Bloque | Contenido | Extensión |
|---|---|---|
| Encabezado | Título, fecha de corte de los datos, equipo | 3 líneas |
| Resumen para quien decide | Una frase por hallazgo y una por la confianza que se le puede tener | 5 líneas |
| De dónde salen los datos | DataTur (SECTUR, hasta 2024, autorizado) y DENUE (INEGI); qué no cubren (tarifas, cuartos por establecimiento) | 5 líneas |
| Hallazgo 1 | Ver plantilla (§3) | un cuarto de página |
| Hallazgo 2 | Ver plantilla (§3) | un cuarto de página |

**Página 2**
| Bloque | Contenido | Extensión |
|---|---|---|
| Hallazgo 3 | Ver plantilla (§3) | un cuarto de página |
| Recomendaciones | Una acción por hallazgo, con quién la toma y qué decisión mejora; separar lo que sostienen los datos de lo que es criterio del equipo | un cuarto de página |
| Qué NO se concluye | Lista (§4) | 8 líneas |
| Cómo confiar en este reporte | Puerta de calidad, auditoría, **disponibilidad de la captura 43.75 % y Sello no obtenido** (con el corte vigente al redactar) | 6 líneas |
| Uso de IA generativa y fuentes | Herramienta y para qué; enlaces al repositorio | 4 líneas |

## 3. Plantilla de cada hallazgo
| Campo | Qué debe contener | Regla |
|---|---|---|
| **Hallazgo** | Una frase afirmativa, con el destino y el periodo | Solo lo que respalda un cálculo versionado en el repositorio |
| **Evidencia en lenguaje claro** | La cifra, su comparación y una gráfica con una frase de lectura | La cifra exacta y su ruta en el repositorio; «cuarenta de cien cuartos», no «proporción» |
| **Incertidumbre** | Intervalo, margen de error o límite de la medición, dicho en palabras | Los pronósticos con franja y rotulados «pronóstico histórico generado con datos hasta 2024»; no se presentan como predicción respecto de hoy |
| **Qué significa para el cliente** | La decisión que informa | Sin promesas de resultados |
| **Recomendación** | Una acción concreta | Proporcional a la evidencia; sin recomendar lo que el dato no soporta |
| **Límite de esta cifra** | Qué la podría invalidar (definición no comparable, muestra pequeña, datos revisados por SECTUR) | Obligatorio |

## 4. Lo que NO se concluye (lista base, ajustable a los hallazgos)
- No se afirma que los tres tipos de centro de playa sean iguales: **no se detectó diferencia** (MANOVA, 19 centros, potencia baja) ([`multivariado.md`](../E3/multivariado.md)).
- No se presenta el pronóstico como predicción de 2026 ni de 2027: está hecho con datos hasta 2024; el modelo elegido por RMSE no supera a la referencia ingenua en MAE ni en MAPE ([`pronostico.md`](../E1/pronostico.md) §4).
- No se afirma causalidad (el análisis es observacional).
- No se habla de precios, tarifas ni rentabilidad: no hay fuente.
- No se atribuye la ocupación de Manzanillo a establecimientos concretos.
- No se declara el Sello TDL como obtenido.
- No se generalizan los datos de oferta (DENUE) a los cuartos disponibles.

## 5. Cómo se comprobará que ocupa exactamente 2 páginas
El repositorio ya trae el renderizador que se usó para las relatorías: [`calidad/relatoria_a_pdf.py`](../../calidad/relatoria_a_pdf.py). Genera un PDF A4 con márgenes de 2 cm, cuerpo de 10.5 pt y tablas de 9 pt con Edge o Chrome sin interfaz y cuenta las páginas.
```powershell
.\.venv\Scripts\python.exe -X utf8 calidad\relatoria_a_pdf.py --entrada docs\E4\reporte-inteligencia.md --salida docs\E4\evidencia\reporte-inteligencia.pdf
```
(`docs/E4/reporte-inteligencia.md`, el reporte final, está pendiente y no existe aún.) Pasos:
1. Con el reporte redactado, ejecutar el comando y leer el número de páginas que imprime; debe ser **2** (no 1 ni 3). Se informa también si el contador usó `pdftotext` o el conteo de objetos `/Type /Page`.
2. Abrir el PDF y comprobar a ojo que la segunda página no queda casi vacía ni la primera desbordada.
3. Si no cabe: recortar texto, no reducir la letra por debajo de la que usa el renderizador.
4. Guardar el PDF en `docs/E4/evidencia/` (carpeta pendiente: se creará con el PDF) y enlazarlo en [`ENTREGA.md`](ENTREGA.md) cuando exista.
5. Limitación: el convertidor es mínimo (títulos, párrafos, listas, tablas, negritas, cursivas, código en línea y enlaces) y no inserta imágenes: si el reporte lleva gráficas, el conteo debe confirmarse con la versión final que se entregue, en el formato en que se entregue.
