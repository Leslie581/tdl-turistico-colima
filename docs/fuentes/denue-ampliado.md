# DENUE ampliado: piloto de agencias de viajes y operadores de tours (D6, E4)

Consulta de fuentes: **2026-12-01**. Origen: **[V]** leído ese día en la página citada · **[N]** NO verificado · **[D]** decisión del equipo.
Estado: **implementado y probado sin red; el piloto real NO se ha ejecutado** (el `INEGI_TOKEN` no está en el equipo de desarrollo). No hay cifras de cobertura todavía: no se inventan.

## 1. Códigos SCIAN (verificados en la estructura oficial)
[V] Estructura del SCIAN México 2018, INEGI: https://www.inegi.org.mx/contenidos/app/SCIAN/estructura2018.pdf (descargada el 2026-12-01). Subsector 561 → rama 5615 «Agencias de viajes y servicios de reservación» (el PDF la escribe sin «s»):

| Clase | Nombre en la estructura 2018 | Decisión |
|---|---|---|
| **561510** | Agencias de viajes | **Entra al piloto** |
| **561520** | Organización de excursiones y paquetes turísticos para agencias de viajes (operadores de tours) | **Entra al piloto** |
| **561590** | Otros servicios de reservaciones | **Solo se cuenta** con `Cuantificar` (sin costo: va en la misma solicitud); **no se descarga ni se publica** [D] |

Por qué 561590 no entra: es una clase residual («otros»); su contenido exacto no se pudo leer en la página interactiva del SCIAN (https://www.inegi.org.mx/app/scian/ solo devolvió el título en la consulta automatizada) **[N]**, así que no se sabe si todas sus unidades son turismo. El conteo de `Cuantificar` queda en la bitácora para decidir con evidencia si se incorpora después.

## 2. API del DENUE: parámetros
[V] https://www.inegi.org.mx/servicios/api_denue.html (leída el 2026-12-01). El ejemplo oficial de `BuscarAreaAct` es `…/consulta/BuscarAreaAct/01/0/0/0/0/0/0/0/0/oxxo/1/15/0/[token]`.

**`BuscarAreaAct`**, en orden de la URL: 1 entidad (2 dígitos; 00 = todas) · 2 municipio (3) · 3 localidad (4) · 4 AGEB (4) · 5 manzana (3) · 6 **sector** (2) · 7 **subsector** (3) · 8 **rama** (4) · 9 **clase** (6) · 10 nombre del establecimiento · 11 registro inicial · 12 registro final · 13 Id · 14 token; `0` = «todos» en cada posición. Esto coincide con la URL de hospedaje del repositorio (`…/06/007/0/0/0/72/721/0/0/0/1/1000/0/`: sector 72, subsector 721, rama y clase 0, nombre 0, registros 1 a 1000, Id 0).
- Para pedir una **clase**: poner el código de 6 dígitos en la posición 9. [V] la página lo documenta (ejemplo 464112) pero **no** da una URL completa con clase ni dice si sector/subsector/rama deben coincidir con la clase **[N]**. El piloto rellena **toda la jerarquía de forma coherente**: `BuscarAreaAct/06/007/0/0/0/56/561/5615/561510/0/1/1000/0/<token>` (ídem 561520). Si la API la rechazara o devolviera algo distinto, la puerta de §6 lo detiene y no se escribe nada.
- Campos devueltos [V]: 29 (CLEE, Id, Nombre, Razón social, clase, estrato, vialidad, números, colonia, CP, localidad/municipio/entidad, teléfono, correo, sitio de internet, tipo, longitud, latitud, corredor industrial, local, AGEB, manzana, edificio, IDs de clase/sector/subsector/rama); el JSON de ejemplo añade `Tipo_Asentamiento`, `Fecha_Alta` y `AreaGeo`. Los nombres exactos de las claves de localidad no están documentados [N]: el extractor usa `localidad` si existe y, si no, el primer componente de `Ubicacion`.

**`Cuantificar`**: `Cuantificar/{actividad}/{área}/{estrato}/{token}` [V]. Actividad: 2 a 6 dígitos (sector, subsector, rama, subrama o clase), **varios valores separados por coma**; área: 2 dígitos (entidad), 5 (municipio) o 9 (localidad); estrato: 1 dígito, 0 = todos (1 = 0 a 5 personas … 7 = 251 y más). Devuelve objetos `{AE, AG, Total}`. El piloto lo usa así: `Cuantificar/561510,561520,561590/06007/0/<token>` (una sola solicitud). La atribución del total a cada clase depende de `AE`; si la respuesta no lo trae el piloto se detiene sin descargar **[N: no se ha visto una respuesta real con clase de 6 dígitos]**.

## 3. Licencia y términos de uso
[V] https://www.inegi.org.mx/inegi/terminos.html: Términos de Libre Uso de la Información del INEGI (copiar, distribuir, adaptar y explotar comercialmente con crédito «Fuente: INEGI, [producto]», fecha de actualización y aviso de que los análisis propios no son del INEGI). Ya verificado en E0 (`docs/fuentes/denue.md`). Atribución del agregado: *Fuente: INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE), API de consulta; agregado del equipo, sin respaldo del INEGI.*

## 4. Cuotas
[V] la documentación **no publica** máximo de registros por solicitud, límite de tasa ni cuota para `BuscarAreaAct` ni `Cuantificar` (el único límite numérico que menciona es un radio de 5,000 m del método `Buscar`, que no se usa). Por eso el piloto se autolimita: **máximo 3 solicitudes por ejecución** (Cuantificar + una página de 1000 por clase; tope impuesto por código y probado), pausa ≥ 1.5 s, User-Agent identificable de `extractores/base.py` (con `TDL_CONTACTO`) y revisión de `robots.txt` (una solicitud adicional a `/robots.txt`, no a la API). Si Cuantificar anuncia más de 1000 registros en una clase el piloto se detiene (no pagina). Se ejecuta a mano, nunca de forma programada.

## 5. Privacidad (decisión del usuario: no se publican coordenadas ni información sensible)
El cuerpo de cada respuesta **nunca se escribe en disco**: se reduce en memoria a `(clase, localidad, AGEB)` y se descarta el resto. **No hay bronce de registros individuales** (la ficha de cada respuesta solo guarda método, URL con el token enmascarado, estado HTTP, SHA-256 y bytes, y ni siquiera eso va a Git).

| Campo | Destino |
|---|---|
| Nombre, razón social, teléfono, correo, sitio de internet | Descartado |
| Calle, números, edificio, local, tipo de vialidad, CP | Descartado |
| **Latitud, longitud, manzana, CLEE, Id** | Descartado (CLEE/Id solo se usan en memoria para quitar duplicados) |
| **Colonia** | **Descartada** [D]: no hace falta para contar por AGEB y, combinada con AGEB y clase, acerca a un establecimiento concreto cuando los conteos son pequeños (justo el caso de estas dos clases) |
| **Fecha de alta** | **Descartada** [D]: contar por año de alta no se pidió para el piloto y es un identificador cuasi-único en celdas chicas; se puede reabrir como conteo anual agregado |
| Estrato | No se publica en el agregado (más cortes = celdas más chicas); el conteo es AGEB × clase |
| Clase SCIAN, localidad, AGEB | Conservados solo para contar |

**Agregado publicable** (`data/ampliado/ecosistema_turistico_ageb.csv`, columnas `fecha_referencia, municipio_clave, scian_clase, clase_actividad, localidad, cve_ageb, nivel, n_establecimientos, rango`): conteos por AGEB y clase con **RNF-PRI-03** igual que el oro hotelero: celdas con 1 o 2 → solo el rango «1-2» (sin conteo), con **supresión complementaria** (`pipeline.oro.suprimir_celdas`, reutilizada, por clase) para que el valor no se recupere por diferencia con el total; si una clase no se puede proteger a nivel AGEB solo se publica su total municipal (`nivel = municipio`). Una prueba por fuerza bruta comprueba que ninguna celda suprimida es recuperable. Las filas sin AGEB (zona rural) se agrupan como `sin_ageb`.

**Riesgos que quedan:** (1) estas clases tendrán pocos establecimientos y varias celdas saldrán como rango, con poca resolución espacial; (2) los datos de origen son públicos en el propio DENUE (el sitio del INEGI permite consultar cada establecimiento): la supresión es una política de minimización coherente con el resto del repositorio, **no** un secreto; (3) un total municipal publicado con una clase de 1 o 2 establecimientos se publica como rango, pero cruzarlo con el DENUE público lo revelaría; (4) la bitácora `calidad/bitacora_ampliado.jsonl` contiene los totales por clase de `Cuantificar` (agregados, no sensibles); (5) si el artefacto se sube al repositorio, queda en el historial de Git.

## 6. Control de calidad (equivalente a la puerta R-E02 del hospedaje)
Por clase: registros **únicos** recibidos / `Total` de `Cuantificar` entre **0.98 y 1.02** (misma tolerancia que `denue.validar`); si `Total = 0`, se esperan 0 registros. Además se descartan y cuentan los duplicados y los registros cuya clase declarada no coincide con la pedida. **Si la puerta falla no se escribe el agregado** (queda el registro del fallo en la bitácora).

## 7. Cobertura esperada
**No se conoce.** El conteo real lo dará `Cuantificar` en la primera ejecución y quedará en `cuantificar_por_clase` de la bitácora y de la ficha del agregado. Se espera un volumen pequeño (decenas como mucho), pero es una expectativa sin verificar.

## 8. Cómo ejecutar el piloto (pasos exactos)
1. Rama `feature/e4-denue-piloto` publicada en el repositorio. Los flujos con `workflow_dispatch` solo aparecen en la pestaña **Actions** si el archivo está en la rama por defecto: o bien se fusiona la rama (el flujo es inerte hasta que alguien lo lance) o bien se ejecuta en local (paso 5).
2. Requisitos en GitHub: secreto `INEGI_TOKEN` y variable `TDL_CONTACTO` (ya los usa la captura diaria).
3. Actions → **piloto-denue-ampliado** → *Run workflow*. Con `solo_validar` marcado solo comprueba la configuración (sin red).
4. Al terminar, descargar el artefacto `piloto-denue-ampliado-<run>`: trae `ecosistema_turistico_ageb.csv`, su `.meta.json`, `bitacora_ampliado.jsonl` y el resultado de las pruebas. **No se confirma nada en main.**
5. Local: `python -m extractores.captura_denue_ampliado --validar-configuracion` y luego `python -m extractores.captura_denue_ampliado` con `INEGI_TOKEN` y `TDL_CONTACTO` definidos.

**El piloto fue exitoso si:** el paso «Piloto DENUE ampliado» sale en verde; la última línea de la bitácora tiene `resultado = exito`, `puerta_cuantificar.ok = true` y `solicitudes` con 3 entradas HTTP 200 (menos solo si una clase tiene total cero); el CSV no contiene columnas fuera del contrato y ninguna celda con conteo < 3; y el equipo revisa que `cuantificar_por_clase` sea verosímil. Si falla, la bitácora trae `error` y el detalle de los controles sin datos de establecimientos.

## Estado
| Elemento | Estado |
|---|---|
| Extractor, agregador, flujo manual | **IMPLEMENTADO**, probado con respuestas sintéticas (`tests/test_ecosistema.py`) |
| Formato real de `Cuantificar` con clases de 6 dígitos; jerarquía en `BuscarAreaAct` por clase; claves de localidad | **NO VERIFICADO** hasta la primera ejecución real |
| Cobertura (cuántos establecimientos) | **Desconocida** |

## Ampliación de E4: conjuntos del flujo `piloto-denue-ampliado`
| Conjunto | Qué captura | Solicitudes | Salida (artefacto) |
|---|---|---|---|
| `viajes` | 561510 y 561520 por AGEB; 561590 solo conteo (el piloto original) | 3 | `ecosistema_turistico_ageb.csv` |
| `servicios` | Viajes más restaurantes (722511 a 722519), recreación (713113, 713114, 713910, 713930), transporte turístico (487110, 487210, 487990) y cultura (712111, 712112, 712131, 712132, 712190) por AGEB, con paginación de 1000 | 1 + una por cada 1000 registros de cada clase (máximo 80) | `ecosistema_turistico_ageb.csv` |
| `municipios` | `Cuantificar` de hospedaje (721), restaurantes (7225), recreación (las 4 clases), transporte (487), cultura (712) y viajes (5615) en los 10 municipios de Colima | 10 | `comparacion_municipios.csv` |

Las mismas reglas del piloto: el cuerpo de las respuestas se descarta en memoria, puerta frente a `Cuantificar` (0.98 a 1.02 por clase), supresión primaria y complementaria por clase (RNF-PRI-03) y ningún dato por establecimiento en el disco. En `municipios` se publican conteos por municipio y grupo con supresión primaria, sin totales.

**Incorporación al repositorio:** `python -m pipeline.incorporar_ampliado <artefacto descomprimido>`. Rechaza el artefacto si la ejecución no fue exitosa, si alguna solicitud no respondió 200, si la puerta no pasó, si el SHA-256 no coincide con la ficha o si hay conteos exactos menores a 3. Solo versiona los totales por clase que no permiten reconstruir celdas; la ficha y la bitácora completas quedan en el artefacto.

## Resultados incorporados (2-dic-2026)
| Ejecución | Conjunto | Controles | Resultado publicado |
|---|---|---|---|
| 46936903729 | `viajes` | 3 solicitudes HTTP 200, puerta en verde | Sustituido por la ejecución de `servicios`, que incluye las mismas clases |
| 46972414678 | `servicios` | 16 solicitudes HTTP 200, puerta en verde, 0 duplicados, 0 clases inconsistentes, 598 filas | Restaurantes 1,680 (126 AGEB); viajes 12 a 13; recreación 4 a 5 y transporte 4 a 5 solo como total municipal; cultura 0 |
| 46972849220 | `municipios` | 10 solicitudes HTTP 200, todas las actividades con total | 10 municipios × 6 grupos; valores de 1 o 2 como rango |

**Riesgo detectado y corregido antes de publicar:** los totales municipales exactos de Manzanillo en recreación (4), transporte (4) y viajes (12), junto con los totales exactos de otras clases del ecosistema, permitían recuperar por diferencia tres clases protegidas. El valor de Manzanillo de esos grupos se publica como intervalo y una validación del exportador impide que vuelva a ocurrir.
