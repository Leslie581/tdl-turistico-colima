# Licencia de los datos publicados

**Productos cubiertos:** los archivos de `data/oro/` (capa oro): serie mensual de ocupación hotelera de Manzanillo, oferta de hospedaje por municipio y por AGEB, polígonos AGEB, dimensiones y diccionario de datos. La capa bronce y plata se versionan por trazabilidad, no se ofrecen como producto de datos (ver [`docs/etica-datos.md`](docs/etica-datos.md)).

**Licencia: Creative Commons Atribución 4.0 Internacional (CC BY 4.0)** — <https://creativecommons.org/licenses/by/4.0/legalcode.es>. Se puede copiar, redistribuir y adaptar, incluso con fines comerciales, **dando crédito** y **señalando si se hicieron cambios**.

## Por qué es compatible con las fuentes
| Fuente | Términos | Compatibilidad con CC BY 4.0 |
|---|---|---|
| DataTur, SECTUR (serie mensual) | CC BY 4.0, declarada en la ficha del conjunto en datos.gob.mx ([`docs/fuentes/datatur.md`](docs/fuentes/datatur.md), C1) | Misma licencia |
| DENUE, INEGI (oferta) | [Términos de libre uso del INEGI](https://www.inegi.org.mx/inegi/terminos.html): copiar, distribuir, adaptar y explotar, con crédito a la fuente y aviso de que el análisis propio no es del INEGI | Exigen lo mismo que CC BY (atribución y aviso de cambios); no añaden restricciones incompatibles |
| Marco Geoestadístico, INEGI (polígonos AGEB) | Mismos términos del INEGI | Ídem |

Esta compatibilidad es la lectura del equipo de los términos publicados, **no un dictamen jurídico**.

**Verificación (consulta del 2026-11-30).** Los términos del INEGI (<https://www.inegi.org.mx/inegi/terminos.html>) permiten copiar, distribuir, adaptar, reordenar, extraer y explotar comercialmente; exigen citar al INEGI como fuente («Fuente: INEGI, nombre del producto»), informar que el análisis o la transformación es propia y no insinuar respaldo del INEGI, y **no alterar ni suprimir los metadatos** de la información. Por eso las fichas `.meta.json` de este conjunto conservan la atribución y el origen. La licencia CC BY 4.0 se resume en <https://creativecommons.org/licenses/by/4.0/deed.es> (atribución, indicación de cambios, uso comercial permitido). **No se pudo verificar en esa consulta** la ficha de DataTur en datos.gob.mx (rechazó la consulta automatizada): la licencia CC BY 4.0 de DataTur se apoya en la verificación de E0 ([`docs/fuentes/datatur.md`](docs/fuentes/datatur.md), C1). Esa misma ficha cita términos generales del portal gob.mx que restringen el uso comercial de los «materiales» del sitio; se leen como aplicables al sitio y no al conjunto de datos con su licencia propia, y conviene confirmarlo antes de un uso comercial de la serie DataTur.

**Cambios hechos por el equipo (obligación de «señalar cambios»):** agregación mensual y cociente de sumas (DataTur); conteo por clase SCIAN, estrato y AGEB, con supresión de celdas de menos de 3 establecimientos (DENUE); filtro del municipio 06007 y reproyección a EPSG:4326 (Marco Geoestadístico).

**Cómo obtener y citar:** direcciones y forma de cita en [`docs/E3/datasheet.md`](docs/E3/datasheet.md) §6.

## Atribución obligatoria
- Fuente: Secretaría de Turismo (SECTUR), DataTur, «Ocupación hotelera en los 70 destinos principales monitoreados», CC BY 4.0.
- Fuente: INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE) y Marco Geoestadístico (Censo de Población y Vivienda 2020).
- Agregados, transformaciones y reproyección propios del equipo TDL de Ocupación Hotelera de Colima; **no son productos del INEGI ni de SECTUR ni están avalados por ellos**.

## Lo que la licencia no cubre
- Marcas, logotipos o endoso de SECTUR, INEGI o de la institución educativa.
- El **código** del repositorio (`pipeline/`, `extractores/`, `laboratorio/`, `tablero/`, `tests/`): se publica con licencia MIT ([`LICENSE`](LICENSE)), decisión de A del 2026-11-30; los titulares son los integrantes y B aún no la ha revisado. No hay contradicción: MIT rige el código y CC BY 4.0 rige los datos de `data/oro/`; la capa bronce y plata (trazabilidad, no producto) conserva los términos de sus fuentes.

Ficha técnica del conjunto: [`docs/E3/datasheet.md`](docs/E3/datasheet.md).
