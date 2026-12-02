# Lo que solo pueden aportar las integrantes (lista definitiva, 2026-12-02)

Todo lo demás de E4 está redactado en el repositorio. Esta lista separa **requisitos oficiales del PDF** de **mejoras propias**. Nada de esto se completa con datos inventados: si un dato no existe, se escribe «no disponible».

## Requisitos oficiales del PDF
| # | Qué | Quién | Formato y destino |
|---|---|---|---|
| 1 | **Reflexión individual** sobre las tres materias (aprendizaje con ejemplo, error con número de defecto, qué entiende de la parte de la otra, qué diría al cliente) | A y B, cada una la suya | Texto propio en [`relatoria-E4.md`](../relatoria-E4.md) §6 (guía en [`relatoria-final-estructura.md`](relatoria-final-estructura.md) §4); no redactarla con IA |
| 2 | **Conformidad** con la relatoría final | A y B | Una línea con fecha en el encabezado de [`relatoria-E4.md`](../relatoria-E4.md) o la aprobación del PR que la contenga |
| 3 | **PSP de E4**: actividades humanas reales, minutos (medidos o estimados, diciendo cuál) y defectos con fase de inyección y de detección | A y B, por separado | Filas en `calidad/e4/tiempo-integrante-{a,b}.csv` y `defectos-integrante-{a,b}.csv`; sin contar el tiempo autónomo de los agentes |
| 4 | **Video de respaldo** del flujo completo (3 min) | A graba, B narra o revisa | Secuencia en [`plan-videos.md`](plan-videos.md) §5; enlace en [`ENTREGA.md`](ENTREGA.md) |
| 5 | **Video de portafolio** (2 min) | A y B | Texto de ≤ 280 palabras con cifras del reporte; enlace en [`ENTREGA.md`](ENTREGA.md) |
| 6 | **Modelo de negocio, datos reales**: costo anual del dominio cotizado (con fuente y fecha), horas reales de mantenimiento si se midieron, y respuesta de algún cliente o entrevistado si existe | A y B | [`modelo-negocio.md`](modelo-negocio.md) §4.2 y §7; lo que no exista queda como hipótesis |
| 7 | **Bono de cliente real**: solo si una persona del sector entrega una carta o un video auténtico | A y B | Archivo original y permiso de uso; nunca redactado por el equipo |
| 8 | **Diseño de las diapositivas y ensayo** del pitch con la demo | A y B | Contenido en [`diapositivas-contenido.md`](diapositivas-contenido.md) y guion en [`pitch-guion.md`](pitch-guion.md) |
| 9 | **Revisión de B** del reporte técnico (§5 y §10) y del reporte de inteligencia | B | Comentarios en el PR o aprobación |
| 10 | **Autorización de la etiqueta `e4`** | A | Solo con CI en verde en `main` |

## Mejoras propias (no son requisitos del PDF)
| # | Qué | Quién |
|---|---|---|
| 11 | Ejecutar `piloto-denue-ampliado` con el conjunto `servicios` y después con `municipios` (cuando la rama esté en `main`), y compartir cada artefacto descomprimido (sin el token) | A |
| 12 | Revisión visual de la plataforma pública (diseño, navegación, mapas, filtros) | A y B |

## Candidatos para el PSP de E4 de A (confirmar o descartar; sin tiempos sugeridos)
- Actividades: revisión y aprobación de la propuesta de E4 (decisiones D1 a D9); revisión de las entregas de los agentes; configuración en GitHub (Pages, `PAGES_AUTO`, ejecuciones de `actualizar-datos` y `web`); revisión de los PR #42 y #44; revisión de la plataforma.
- Defectos detectados en E4: la captura no regeneraba el oro mensual ni el agregado por AGEB; la exportación web no estaba en la cadena; `relatoria_a_pdf.py` fallaba con rutas relativas; el favicon usaba una ruta relativa que se rompía bajo la base de Pages; el título de clases de alojamiento afirmaba un líder con un empate dentro del rango (corregido antes de publicar).
