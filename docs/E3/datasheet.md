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
| `dim_*.csv`, `diccionario_datos.csv` | Dimensiones de tiempo, geografía, ubicación y diccionario de columnas | 108, 1, 49, ver archivo | Derivados |
Cada tabla tiene su ficha `.meta.json` con SHA-256, versión del contrato, corrida y fecha de proceso.
- **No contiene** personas, nombres, razón social, teléfonos, correos, domicilios ni CLEE de establecimientos (se eliminan antes de escribir bronce; ver [`denue.md`](../fuentes/denue.md)); sí hay conteos por AGEB. Las celdas con menos de 3 establecimientos de la oferta municipal y de la AGEB se publican como rango, con supresión complementaria en la oferta municipal (contrato de la oferta 1.1.0; estado y limitaciones en [`cierre-auditoria.md`](cierre-auditoria.md): el bronce y el historial de Git conservan los conteos exactos).
- **Errores, ruido y faltantes:** DataTur trae ocupación calculada por SECTUR; la ocupación del oro es un cociente de sumas, no un promedio de porcentajes. Se verificaron faltantes y atípicos ([`faltantes_y_atipicos.md`](../E1/faltantes_y_atipicos.md)).
- **Conjuntos de referencia:** `data/bronce/` y `data/plata/` (trazabilidad, no producto).

## 3. Proceso de recolección
- **DataTur:** descarga manual con navegador de `Base70centros.csv` (datos.gob.mx); no se usa la API CKAN porque su `robots.txt` la prohíbe. La serie termina en 2024-12 y **no se actualiza**: el profesor autorizó conservarla y tratar los periodos posteriores como pronósticos (autorización verbal; la fecha no quedó registrada).
- **DENUE:** API de INEGI con token gratuito, subsector SCIAN 721, una captura diaria programada (GitHub Actions), pausa ≥ 1.5 s y 2–3 solicitudes por ejecución. La captura del 24-nov al 29-nov falló por un defecto de pruebas y **no tiene datos** ([incidente](incidente-captura-2026-11.md)); la disponibilidad conciliada es 66.67 %.
- **Marco Geoestadístico:** descarga única del INEGI (Censo 2020), filtrada al municipio 06007.

## 4. Preprocesamiento
Arquitectura medallón: bronce (crudo sanitizado, con metadatos y hash) → plata (tipos, reglas, cuarentena) → oro (agregados y dimensiones). Puerta de calidad con `pandera` y reglas de DENUE; unión espacial punto-en-polígono (134 de 134 ubicados); linaje por SHA-256. Detalle: [`pipeline.md`](../E1/pipeline.md), [`geoespacial.md`](../E2/geoespacial.md).

## 5. Usos
- **Recomendados:** análisis exploratorio y pronóstico mensual de la ocupación de Manzanillo; enseñanza de calidad de datos; comparar la distribución espacial de la oferta registrada.
- **No recomendados:** medir la **ocupación vigente** (la serie termina en 2024-12); inferir ocupación a partir de la oferta DENUE (mide oferta registrada, no ocupación); identificar o contactar establecimientos o personas; decisiones de política o inversión sin validación adicional; extrapolar a otros destinos; usar los conteos pequeños por AGEB para estimar cifras exactas.
- **Sesgos y limitaciones:** DataTur cubre solo hoteles que reportan al sistema oficial; DENUE es un directorio, puede omitir alojamiento informal; los límites AGEB son geoestadísticos; el desfase de DataTur es de 23 meses a nov-2026. Más en [`etica-datos.md`](../etica-datos.md).

## 6. Distribución
Repositorio público de GitHub (`Leslie581/tdl-turistico-colima`), `data/oro/`, licencia CC BY 4.0. Cita sugerida: *Equipo TDL de Ocupación Hotelera de Colima (2026). Capa oro del Observatorio de Ocupación Hotelera de Colima — Manzanillo. Fuentes: SECTUR (DataTur) e INEGI (DENUE, Marco Geoestadístico).* Sin DOI. No hay restricciones de exportación identificadas.

## 7. Mantenimiento
- **Responsables:** A y B (repositorio del proyecto). Contacto: por *issues* del repositorio.
- **Actualización:** DENUE por captura programada, condicionada a que el flujo corregido se valide en GitHub; DataTur no se actualiza. Las versiones se identifican por la versión del contrato (hoy 1.0.0 u otra que registre la rama de privacidad) y por los SHA-256 de las fichas.
- **Erratas y correcciones:** se registran como defectos en `calidad/`; las auditorías cruzadas y su cierre están en [`cierre-auditoria.md`](cierre-auditoria.md).
