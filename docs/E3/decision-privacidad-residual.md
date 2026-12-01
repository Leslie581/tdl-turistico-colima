# Privacidad residual del bronce de DENUE (RNF-PRI-03): análisis y decisión pendiente del equipo

Corte 2026-11-30. Este documento **no cambia datos ni historial**: analiza qué sigue siendo derivable después de la supresión en el oro (oferta municipal 1.1.0 y agregado por AGEB 1.1.0) y deja redactada una decisión que corresponde al equipo.

## 1. Qué sigue derivable (evidencia)

| Hecho | Evidencia |
|---|---|
| El bronce versionado trae, por establecimiento, `CLEE`, `Latitud`, `Longitud`, `AGEB`, `Manzana`, `Colonia`, `CP`, `Estrato` y claves SCIAN | Lectura de `data/bronce/denue/2026-11-21/*BuscarAreaAct.json`: 134 registros, 134 `CLEE` distintos, 23 campos (sin nombre, razón social, teléfono, correo ni calle; esos se excluyen al capturar, `docs/fuentes/denue.md`) |
| Las coordenadas llevan 8 decimales (134 de 134), del orden del milímetro | Misma lectura |
| El bronce está en 61 archivos de `data/bronce/denue` y en 16 commits del historial | `git ls-files` y `git rev-list --count HEAD -- data/bronce/denue` |
| Con el bronce se reconstruye el conteo exacto de cualquier celda suprimida del oro (clase x estrato, por AGEB) | Es la misma información agregada; la supresión del oro no la afecta |
| Los mismos campos son públicos en el DENUE | Documentación de la API del INEGI (`https://www.inegi.org.mx/servicios/api_denue.html`, consultada el 2026-11-30, una solicitud): los métodos de consulta devuelven CLEE, Latitud y Longitud, nombre y dirección; AGEB y Manzana en `BuscarAreaAct`. La API pide un token gratuito. **No se hizo ninguna consulta autenticada a la API** (no hay token en este entorno), así que no se verificó con datos reales de otro establecimiento; se apoya en la documentación |
| El historial conserva las versiones anteriores de `manzanillo_oferta_hospedaje.csv` con conteos exactos | `git log` del archivo |

Conclusión: la supresión protege el **producto vigente** (oro y tablero). La información que oculta sigue accesible en el bronce y en el historial y, además, es pública en la fuente. El riesgo de información **nueva** es bajo; el incumplimiento residual es de **criterio interno** y de coherencia (se publica el detalle que el producto oculta).

## 2. Opciones

| Opción | Privacidad | Reproducibilidad, hashes y linaje | `verificar_e0` y pruebas | Veredicto |
|---|---|---|---|---|
| **A. Dejar de versionar `data/bronce/denue/`** (carpeta fuera de Git, `.gitignore`) | Mejora hacia adelante; **no retira el historial** (haría falta reescribirlo: invalida SHA de commits, ramas, PR y el CI) | Alta afectación: el linaje (`pipeline/linaje.py`), `verificar_e0 integridad`, `test_pipeline_real`, `test_geoespacial` y las pruebas de reproducibilidad leen el bronce del repositorio; el CI y el tablero no podrían regenerar ni verificar sin un almacén externo con los mismos hashes. La captura diaria publica el bronce con una llave de despliegue | Cambian `verificar_e0` (integridad y privacidad) y todas las pruebas con marca `datos` | **No segura hoy** |
| **B. Reducir la precisión de las coordenadas** (p. ej. 8 a 4 decimales, ~11 m) | Parcial: el `CLEE` y la `Manzana` siguen identificando; las coordenadas ya son públicas a 8 decimales en la fuente | En el bronce **altera los hashes** de cada archivo y rompe `verificar_e0 integridad` y el linaje; en la plata no tiene efecto sobre lo versionado. Hacia adelante (extractor) cambia las capturas futuras y puede mover puntos de borde entre AGEB (hoy la concordancia con el AGEB de DENUE es 134 de 134) | Cambia pruebas de unión espacial y de bronce; exige versionar el cambio de formato del bronce | **No segura hoy** |
| **C. Mantener con aceptación de riesgo documentada** | Sin cambio en lo ya publicado | Sin cambio | Sin cambio | **Segura hoy** (es lo que está vigente) |
| **D. (Variante hacia adelante) dejar de guardar `Latitud`, `Longitud` y `Manzana` en las capturas nuevas** | Reduce lo publicado en adelante; el AGEB que trae DENUE basta para el agregado (concordancia 134 de 134) | Capturas nuevas con otro formato: la unión espacial real (`sjoin`) del mapa y su prueba dejan de aplicar a ellas; el historial no cambia | Cambia la regla de privacidad de `verificar_e0` y el esquema de la plata | Requiere decisión: sacrifica el análisis espacial puntual |

## 3. Recomendación (sin aplicarla)

1. **Hoy:** opción C, con esta aceptación de riesgo escrita en `docs/etica-datos.md`: el dato es público en la fuente, no incluye nombres ni domicilios y el producto publicado (oro y tablero) ya cumple RNF-PRI-03.
2. **Decisión del equipo antes de seguir capturando:** elegir entre **D** (minimizar coordenadas y manzana en capturas futuras) y mantener el formato actual. Mi recomendación es **D**, porque el agregado por AGEB no necesita las coordenadas, pero sacrifica la unión espacial punto en polígono, que es la pieza geoespacial de E2: es un intercambio entre privacidad y reproducibilidad del método y por eso no lo apliqué.
3. **No** reescribir el historial (A) ni modificar el bronce ya publicado (B): rompen hashes, linaje y el CI, y no retiran lo que es público en el INEGI.

Las decisiones A, B y D no se aplicaron. Quien decida debe registrar la fecha y las personas (no consta ninguna decisión sobre este punto en esta fecha).

## Decisión del 2026-11-30 (A)
A decidió **conservar las coordenadas y demás campos del bronce** necesarios para el análisis geoespacial (opción de aceptar el riesgo residual) y **no** dejar de guardar latitud, longitud ni manzana en las capturas nuevas. Riesgo residual aceptado y vigente: el bronce y el historial de Git publican, por establecimiento, CLEE y coordenadas (campos públicos del DENUE del INEGI) y los conteos exactos de celdas pequeñas son deducibles de ellos; la supresión rige solo para los productos vigentes (oro y tablero). Se reevaluaría si cambian los términos del INEGI o si se detecta un caso de reidentificación.

**Revisión de B (2026-11-30):** B (Eimy) revisó esta decisión y está **conforme** con conservar las coordenadas y aceptar el riesgo residual descrito; no registró objeciones. Conformidad comunicada por Eimy en su sesión de Claude Code del 2026-11-30 e integrada mediante su PR hacia `feature/e3-integracion`.
