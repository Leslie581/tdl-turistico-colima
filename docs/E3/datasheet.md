# Ficha técnica del conjunto de datos (datasheet)

Conjunto: **capa oro del Observatorio de Ocupación Hotelera de Colima — Manzanillo** (`data/oro/`), contrato de datos [`docs/E1/contrato_datos.md`](../E1/contrato_datos.md). Licencia: CC BY 4.0 ([`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md)). Formato de la ficha: Gebru et al., *Datasheets for Datasets*. Elaborada por A con asistencia de Claude Code; sin revisión de B. Corte: 2026-11-30.

## 1. Motivación
- **Para qué se creó:** medir y pronosticar la ocupación hotelera de Manzanillo y describir su oferta de hospedaje, como ejercicio del Proyecto Integrador Trusted Data Lab (tres materias, 2026).
- **Quién:** equipo de dos integrantes (A y B). **Financiamiento:** ninguno.

## 2. Composición
| Archivo | Contenido | Filas | Origen |
|---|---|---|---|
| `manzanillo_ocupacion_mensual.csv` | Ocupación (%), cuartos disponibles y ocupados, llegadas, estadía y más, mensual, hoteles de 2 a 5 estrellas | 108 (2016-01 a 2024-12) | DataTur (SECTUR) |
| `manzanillo_oferta_hospedaje.csv` | Establecimientos de hospedaje por clase SCIAN y estrato de personal, municipio 06007, 15 capturas (nov-2026, hasta el 30-nov). Las celdas con menos de 3 establecimientos se suprimen y se publica `rango_establecimientos` («1-2») | 330 (105 celdas suprimidas) | DENUE (INEGI) |
| `manzanillo_oferta_ageb.csv` | Establecimientos por AGEB, con rangos para celdas pequeñas, área y densidad | 154 | DENUE + Marco Geoestadístico |
| `manzanillo_ageb_poligonos.geojson` | Polígonos AGEB del municipio, EPSG:4326 | 154 | Marco Geoestadístico (INEGI) |
| `dim_*.csv`, `diccionario_datos.csv` | Dimensiones de tiempo, geografía, ubicación y diccionario de columnas | 108, 1, 49 y 58 entradas del diccionario | Derivados |
Cada tabla tiene su ficha `.meta.json` con SHA-256, versión del contrato, corrida y fecha de proceso.
- **No contiene** personas, nombres, razón social, teléfonos, correos, domicilios ni CLEE de establecimientos (se eliminan antes de escribir bronce; ver [`denue.md`](../fuentes/denue.md)); sí hay conteos por AGEB. Las celdas con menos de 3 establecimientos de la oferta municipal y de la AGEB se publican como rango, con supresión complementaria en la oferta municipal (contrato de la oferta 1.1.0; estado y limitaciones en [`cierre-auditoria.md`](cierre-auditoria.md): el bronce y el historial de Git conservan los conteos exactos).
- **Errores, ruido y faltantes:** DataTur trae ocupación calculada por SECTUR; la ocupación del oro es un cociente de sumas, no un promedio de porcentajes. Se verificaron faltantes y atípicos ([`faltantes_y_atipicos.md`](../E1/faltantes_y_atipicos.md)).
- **Cobertura del diccionario.** `diccionario_datos.csv` describe (columnas `dataset`, `columna`, `tipo`, `unidad`, `definicion`, `fuente`, `regla_de_calculo`) todas las columnas de los seis CSV de datos del oro; se comprobó al cierre de E3 (ninguna columna sin definir ni definida de más). **Limitación:** las propiedades de `manzanillo_ageb_poligonos.geojson` no están en el diccionario; son cinco: `cvegeo` (clave geoestadística de la AGEB, la misma de `manzanillo_oferta_ageb.csv`), `cve_loc` y `cve_ageb` (partes de esa clave), `tipo_ageb` (urbana o rural) y `area_km2` (área calculada sobre los polígonos). Añadirlas al diccionario cambiaría un archivo del oro que el CI exige idéntico al versionado, por lo que se deja como mejora futura.
- **Conjuntos de referencia:** `data/bronce/` y `data/plata/` (trazabilidad, no producto).

## 3. Proceso de recolección
- **DataTur:** descarga manual con navegador de `Base70centros.csv` (datos.gob.mx); no se usa la API CKAN porque su `robots.txt` la prohíbe. La serie termina en 2024-12 y **no se actualiza**: el profesor autorizó conservarla y tratar los periodos posteriores como pronósticos (autorización verbal; la fecha no quedó registrada).
- **DENUE:** API de INEGI con token gratuito, subsector SCIAN 721, una captura diaria programada (GitHub Actions), pausa ≥ 1.5 s y 2–3 solicitudes por ejecución. Las capturas del 23 al 29-nov fallaron por un defecto de pruebas y **no tienen datos** (hay un hueco en la serie DENUE entre el 22 y el 30-nov; [incidente](incidente-captura-2026-11.md)); la disponibilidad conciliada vigente y su cálculo están en [`disponibilidad-y-sello.md`](disponibilidad-y-sello.md) (el objetivo del 95 % no se cumple).
- **Marco Geoestadístico:** descarga única del INEGI (Censo 2020), filtrada al municipio 06007.

## 4. Preprocesamiento
Arquitectura medallón: bronce (crudo sanitizado, con metadatos y hash) → plata (tipos, reglas, cuarentena) → oro (agregados y dimensiones). Puerta de calidad con `pandera` y reglas de DENUE; unión espacial punto-en-polígono (134 de 134 ubicados); linaje por SHA-256. Detalle: [`pipeline.md`](../E1/pipeline.md), [`geoespacial.md`](../E2/geoespacial.md).

## 5. Usos
- **Recomendados:** análisis exploratorio y pronóstico mensual de la ocupación de Manzanillo; enseñanza de calidad de datos; comparar la distribución espacial de la oferta registrada.
- **No recomendados:** medir la **ocupación vigente** (la serie termina en 2024-12); inferir ocupación a partir de la oferta DENUE (mide oferta registrada, no ocupación); identificar o contactar establecimientos o personas; decisiones de política o inversión sin validación adicional; extrapolar a otros destinos; usar los conteos pequeños por AGEB para estimar cifras exactas.
- **Sesgos y limitaciones:** DataTur cubre solo hoteles que reportan al sistema oficial; DENUE es un directorio, puede omitir alojamiento informal; los límites AGEB son geoestadísticos; el desfase de DataTur es de 23 meses a nov-2026. Más en [`etica-datos.md`](../etica-datos.md).

## 6. Distribución, cómo obtener y citar
Repositorio público de GitHub (`Leslie581/tdl-turistico-colima`), carpeta `data/oro/`, licencia CC BY 4.0 ([`LICENCIA-DATOS.md`](../../LICENCIA-DATOS.md)). Sin DOI. No hay restricciones de exportación identificadas.

**Cómo obtenerlo** (la versión citable es la de la etiqueta de entrega `e3`; las direcciones sirven en cuanto la etiqueta esté publicada, y la de la etapa anterior, `e2`, ya existe con una versión previa del oro):
| Qué | Dirección |
|---|---|
| Carpeta del conjunto | <https://github.com/Leslie581/tdl-turistico-colima/tree/e3/data/oro> |
| Un archivo en crudo (ejemplo: la serie mensual) | <https://raw.githubusercontent.com/Leslie581/tdl-turistico-colima/e3/data/oro/manzanillo_ocupacion_mensual.csv> |
| Diccionario de datos | <https://raw.githubusercontent.com/Leslie581/tdl-turistico-colima/e3/data/oro/diccionario_datos.csv> |
| Todo el repositorio de esa versión (ZIP, con `data/oro/`, el código y los documentos) | <https://github.com/Leslie581/tdl-turistico-colima/archive/refs/tags/e3.zip> |
| Con Git | `git clone https://github.com/Leslie581/tdl-turistico-colima.git` y `git checkout e3` |

**Cómo interpretarlo:** [`diccionario_datos.csv`](../../data/oro/diccionario_datos.csv) (columnas, tipo, unidad, definición y regla de cálculo), el contrato [`docs/E1/contrato_datos.md`](../E1/contrato_datos.md) y la ficha `.meta.json` de cada tabla (SHA-256, versión del contrato, atribución).

**Cómo verificar la integridad:** el campo `sha256_csv` de cada `.meta.json` debe coincidir con el SHA-256 del archivo descargado (en PowerShell: `Get-FileHash archivo.csv -Algorithm SHA256`; en Linux: `sha256sum archivo.csv`).

**Cómo reproducirlo:** con Python 3.13 y `pip install -r requirements.txt`, `python -m pipeline.ejecutar --geoespacial no` regenera plata y oro a partir del bronce versionado; `python -m pipeline.verificar_oro` comprueba que la serie mensual, el diccionario y las dimensiones coinciden con lo versionado y `python -m pipeline.linaje` recalcula las cadenas de SHA-256 de cada registro hasta su archivo de origen. El mapa por AGEB requiere además `requirements-lab.txt` y `--geoespacial si`.

**Cita sugerida:** *Equipo TDL de Ocupación Hotelera de Colima (2026). Capa oro del Observatorio de Ocupación Hotelera de Colima — Manzanillo, versión `e3` [conjunto de datos, CC BY 4.0]. GitHub: https://github.com/Leslie581/tdl-turistico-colima/tree/e3/data/oro. Fuentes: SECTUR (DataTur) e INEGI (DENUE, Marco Geoestadístico).* Debe acompañarse del aviso de que los agregados y la reproyección son propios y no son productos del INEGI ni de SECTUR.

**Qué se verificó de las licencias** (consulta del 2026-11-30): la página de los términos de libre uso del INEGI (<https://www.inegi.org.mx/inegi/terminos.html>) permite copiar, distribuir, adaptar y explotar comercialmente, exige citar al INEGI como fuente (formato «Fuente: INEGI, nombre del producto»), avisar a los usuarios de que el análisis o transformación es propio, no insinuar respaldo del INEGI y **no alterar ni suprimir los metadatos**; la página de resumen de CC BY 4.0 (<https://creativecommons.org/licenses/by/4.0/deed.es>) confirma atribución, indicación de cambios y uso comercial. **No se pudo verificar en esta revisión** la ficha de DataTur en datos.gob.mx (el servidor rechazó la consulta automatizada); la licencia CC BY 4.0 de la serie se apoya en la verificación de la etapa E0 ([`docs/fuentes/datatur.md`](../fuentes/datatur.md), C1), hecha en una consulta con navegador el 2026-11-09. Los términos generales del portal gob.mx que esa misma ficha cita (R1) restringen uso comercial y redistribución de «materiales» del portal; el equipo los lee como aplicables al sitio y no al conjunto de datos abiertos con su propia licencia, lectura que **no es un dictamen jurídico** y que debe confirmarse antes de un uso comercial de la serie DataTur.

## 7. Mantenimiento
- **Responsables:** A y B (repositorio del proyecto). Contacto: por *issues* del repositorio.
- **Actualización:** DENUE por captura programada; DataTur no se actualiza. Las versiones se identifican por la etiqueta de entrega, por la versión del contrato (1.0.0 para la serie y las dimensiones; 1.1.0 para la oferta, ver `version_contrato_oferta` en su ficha) y por los SHA-256 de las fichas.
- **Consistencia entre bronce, plata y oro (política vigente).** El flujo `captura-diaria.yml` solo captura, verifica y versiona **bronce y bitácora**; **no regenera plata ni oro**. La plata y el oro versionados se regeneran manualmente (`python -m pipeline.ejecutar`, más `--geoespacial si` donde hay librerías geoespaciales) **al cerrar cada entrega**, y se versionan juntos. El CI (`ci.yml`, en cada push y pull request) regenera el oro desde el bronce de **ese commit** y exige con `pipeline.verificar_oro` que coincidan con lo versionado la serie mensual, el diccionario, las dimensiones de tiempo y geografía y los metadatos (salvo `fecha_proceso_utc` y `corrida`); la oferta de hospedaje y `dim_ubicacion_denue` no se exigen porque cambian con cada captura. Los commits del bot llevan `[skip ci]`, así que no activan el CI.
  - **Brecha, dicha con exactitud:** entre cierres de entrega, el bronce crece y `manzanillo_oferta_hospedaje.csv`, `dim_ubicacion_denue.csv` y el agregado por AGEB quedan **desactualizados respecto del bronce** hasta la siguiente regeneración; ningún control automático lo avisa para la oferta municipal (para el agregado por AGEB, `pipeline.ejecutar` y el tablero avisan si su referencia tiene más de 7 días de atraso). Verificado al 2026-11-30: con el bronce versionado de `e3`, `pipeline.ejecutar` reproduce todos los CSV de oro salvo el agregado por AGEB (no regenerado con `--geoespacial no`; su referencia es la captura del 2026-11-21, 9 días antes de la última, por lo que el aviso de frescura está activo), y `verificar_oro` y `pipeline.linaje` (277 cadenas verificadas, sin fallas) pasan.
  - **Opciones evaluadas:** (1) añadir regeneración y versionado del oro a `captura-diaria.yml`: mantiene las capas siempre sincronizadas, pero amplía la ruta de captura, que ya falló dos veces por pruebas ajenas a la captura, y exigiría dependencias geoespaciales; no se hizo; (2) un paso informativo en `ci.yml` que muestre el desfase de la oferta frente al bronce: es seguro, pero el CI no corre en los commits del bot, así que solo informaría en pushes de código; no se implementó; (3) mantener la política actual y declararla (es la elegida). **Acción futura declarada:** (1), acotada a plata y oro tabulares (sin geoespacial) y con su propia prueba de que ninguna prueba depende de la bitácora viva ni del número de capturas del bronce.
- **Erratas y correcciones:** se registran como defectos en `calidad/`; las auditorías cruzadas y su cierre están en [`cierre-auditoria.md`](cierre-auditoria.md).
