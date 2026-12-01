# Verificación del tablero (E3)

Documento de verificación del tablero Streamlit (`tablero/streamlit_app.py`). Separa lo que se **probó localmente** de lo que **solo se puede comprobar en el despliegue público** (https://tdl-turistico-colima.streamlit.app), con instrucciones para el equipo.

## 1. Hallazgo principal: la causa del error en el despliegue público

El 2026-11-30 a las 23:26 hora local (05:26 UTC del 1 de diciembre) se abrió la URL pública con el navegador integrado y la aplicación mostraba esta excepción (leída del iframe de la app):

```
ModuleNotFoundError
File "/mount/src/tdl-turistico-colima/tablero/streamlit_app.py", line 43, in <module>  d = _cargar()
File ".../tablero/cargador.py", line 354, in cargar_todo  ... cargar_mapa_oferta(raiz)
File ".../tablero/cargador.py", line 347, in cargar_mapa_oferta   from pipeline.frescura import frescura_agregado
```

**Causa.** `cargar_mapa_oferta` importa `pipeline.frescura` (biblioteca estándar solamente), pero Streamlit Community Cloud agrega a `sys.path` solo la carpeta del script (`tablero/`), no la raíz del repositorio. Localmente no se notaba porque `python -m streamlit` agrega el directorio actual. Solo `cargar_calidad_captura` hacía `sys.path.insert(raiz)`, y se ejecuta más tarde (pestaña «Fuentes»), por lo que la carga inicial fallaba en la nube y la app no mostraba nada (no es lentitud: es un fallo de arranque).

**Corrección** (`tablero/cargador.py`, 4 líneas): la raíz del repositorio se agrega a `sys.path` al importar el módulo. Regresión: `tests/test_tablero_arranque.py::test_cargar_todo_funciona_como_en_la_nube_...` replica la nube (solo `tablero/` en `sys.path`, otro directorio de trabajo); se comprobó que **falla sin la corrección y pasa con ella**.

Hasta que la corrección llegue a `main` y la app se reinicie, el sitio público seguirá mostrando ese error.

## 2. Lo que se probó LOCALMENTE

Entorno: Windows 11, Python 3.13.15, Streamlit 1.67.0, Altair 6.3.0, pandas 3.0.5, numpy 2.5.3. Streamlit instalado fuera de `.venv` (`pip install --target <carpeta> streamlit==1.67.0 altair==6.3.0` y borrando de esa carpeta `pandas*`, `numpy*`, `numpy.libs`, porque el equipo bloquea esos DLL cuando se instalan con `--target`) y usado con `PYTHONPATH`.

| Prueba | Comando | Resultado |
|---|---|---|
| Ejecución real con `AppTest` (todas las pestañas) | `streamlit.testing.v1.AppTest.from_file("tablero/streamlit_app.py").run()` | Sin excepciones ni errores; 8 pestañas; 11 gráficas |
| Servidor real | `STREAMLIT_GLOBAL_DEVELOPMENT_MODE=false python -X utf8 -m streamlit run tablero/streamlit_app.py --server.headless true --server.port 8599` | `/_stcore/health` responde `ok` (200); página cargada en el navegador integrado; se recorrieron las 8 pestañas con clic real: 0 elementos `stException` |
| Pruebas del tablero | `pytest tests/test_tablero_*.py tests/test_bloqueo_tablero.py` (con `PYTHONPATH` a Streamlit) | todas pasan (85 antes de añadir las 11 nuevas) |
| Lint | `ruff check tablero tests` | sin hallazgos |

Contenido verificado por pestaña (AppTest + navegador):

| Pestaña | Qué se comprobó |
|---|---|
| Resumen | Resumen ejecutivo, fechas clave, 4 métricas, selector de periodo, gráfica |
| Pronóstico 2024 | Gráfica con intervalo del 95 %, métricas, sección de intervalo sin normalidad |
| Comparación de modelos | Gráficas por modelo y tabla |
| Proyección 2025–2027 | Aviso de «proyección histórica», gráfica y tabla |
| Mapa de oferta | Mapa de AGEB por rangos, 3 métricas, tabla; aviso «Mapa desactualizado» solo si la referencia del agregado es más de 7 días anterior a la última captura (al verificar, el 2026-11-30, lo estaba 9 días; el agregado se regeneró el 2026-12-01 con referencia 2026-11-30 y el aviso ya no aparece) |
| Mapa multivariado | Gráfica PC1–PC2, «Cómo leer los ejes», «Qué concluir, y con qué cautela» (MANOVA/Mardia e incertidumbre) |
| Cómo leerlo | Texto explicativo |
| Fuentes y datos | Tabla de fuentes, atribución y bloque «Calidad de la captura» (acumulada conciliada, solo bitácora, 14 días, posterior a la reparación, objetivo del 95 %) |

### Tiempos medidos (esta máquina; la nube suele ser varias veces más lenta)

| Medida | Tiempo |
|---|---|
| Importar streamlit | 1,3–1,9 s |
| Importar pandas + numpy + altair | 1,6 s |
| **Primer render (frío, `AppTest`)** | **5,0–5,6 s** |
| Render con caché (cualquier interacción, p. ej. el selector de periodo) | 1,4 s (antes 1,9 s) |
| `cargar_todo()` (todos los CSV/JSON/GeoJSON, con validación y SHA-256) | 0,13 s |
| `cargar_multivariado()` / `cargar_calidad_captura()` | 0,015 s / 0,005 s |
| Construir + serializar la gráfica del mapa de oferta | 0,32 s + 0,35 s; la especificación pesa unos 1,7 MB (GeoJSON de AGEB incrustado) |

Cuellos de botella: (a) importaciones (~3 s en frío), (b) la gráfica del mapa se reconstruía en **cada** interacción; ahora se construye una vez y se guarda en `st.cache_data` (`_grafica_mapa_oferta`, llave = SHA-256 del CSV de AGEB). Las lecturas de datos son despreciables (0,13 s) y `cargar_todo` ya estaba en caché. No se encontraron lecturas innecesarias de CSV/GeoJSON.

## 3. Diagnóstico de lentitud/fallo en Streamlit Community Cloud

- **Peso del repositorio** (descarga de la rama): 421 archivos versionados, **8,8 MiB** en total; `data/bronce` 4,4 MB (de ellos `bronce/denue`, 15 capturas, 1,8 MB; `Base70centros.csv` 2,7 MB); `.git` empaquetado ~3,9 MiB. **El tamaño del repositorio NO explica la lentitud**: el clonado es de segundos. El bronce de DENUE crecerá por la captura diaria, pero a este ritmo seguirá en pocos MB.
- **Dependencias** (`tablero/requirements.txt`): solo `streamlit`, `altair`, `pandas`, `numpy` (el lock tiene 34 paquetes). **No** necesita statsmodels, geopandas, scipy ni shapely, y la app no los importa (prueba nueva lo vigila, estática y con un intérprete limpio). La instalación en frío en la nube (primer arranque o tras borrar el entorno) tarda minutos; es normal y ocurre una vez.
- **Versión de Python:** `numpy==2.5.3` exige Python **≥ 3.12** (pandas 3.0.5 y Streamlit 1.67.0, ≥ 3.11). Si en la configuración de la app en Streamlit Cloud (Settings → General → Python version) está 3.11 o menos, la instalación **falla**. Usar 3.13 (con el que se probó) o 3.12.
- **Archivo de dependencias:** Streamlit Cloud busca `requirements.txt` primero junto al archivo principal (`tablero/requirements.txt`); el `requirements.txt` de la raíz (captura) no se usa para la app. Correcto.
- **Imports de `pipeline`:** solo `pipeline.frescura` y `pipeline.conciliacion_actions`, que importan biblioteca estándar y `pipeline.config` (estándar). Disponibles en la nube porque el repositorio completo se clona en `/mount/src/<repo>/`; faltaba la ruta (sección 1).
- **Caché:** `st.cache_data` en `_cargar` y en la gráfica del mapa. Sus llaves no incluyen la fecha del repositorio: tras un redespliegue la caché de datos se vacía al reiniciar el proceso, no antes. Un proceso viejo que no reinició puede conservar módulos `cargador`/`graficas` obsoletos (ya mitigado con `importlib.reload`).
- **Lo que sí hace lento un arranque en la nube:** reposo de la app (Streamlit la duerme tras días sin visitas y despertarla tarda 30 s a varios minutos), instalación de dependencias en el primer arranque, y CPU compartida de la nube.

## 4. Lo que NO se puede verificar desde aquí

- Los **registros (Logs) de la nube** y la configuración de la app (versión de Python, rama, archivo principal): requieren la sesión de la cuenta del equipo.
- Que **tras el reinicio** la app cargue: el sitio público estaba aún en la versión que fallaba (sección 1) cuando se consultó.
- Los tiempos reales del despliegue público.

## 5. Instrucciones exactas para el equipo

1. Integrar la corrección en `main` (el despliegue lee `main`).
2. Entrar a https://share.streamlit.io, abrir la app y verificar en **Settings → General**: *Repository* `Leslie581/tdl-turistico-colima`, *Branch* `main`, *Main file path* `tablero/streamlit_app.py`, *Python version* 3.12 o 3.13.
3. **Reiniciar:** en la app, abajo a la derecha **Manage app** → menú de tres puntos → **Reboot app** (vacía los módulos en memoria y la caché de `st.cache_data`). Alternativa en el menú de la app (⋮ arriba a la derecha): **Clear cache** y recargar.
4. **Registros:** Manage app → **Logs** (panel lateral). Buscar `Traceback`, `ModuleNotFoundError`, `AttributeError`, `ERROR: Could not find a version` (Python incompatible) o `Installing dependencies`. Mientras instala, es normal esperar.
5. **Qué revisar en cada pestaña** (tras el reinicio y en cuanto cargue):
   - Resumen: resumen ejecutivo, 4 métricas y gráfica; fechas clave bajo el resumen.
   - Pronóstico 2024 y Comparación de modelos: gráficas con franja del 95 %.
   - Proyección 2025–2027: aviso de «proyección histórica, no pronóstico vigente».
   - Mapa de oferta: mapa de AGEB coloreado por rango y, si el agregado está atrasado, el aviso amarillo «Mapa desactualizado».
   - Mapa multivariado: puntos PC1–PC2, «Cómo leer los ejes» y «Qué concluir, y con qué cautela».
   - Cómo leerlo y Fuentes y datos: bloque «Calidad de la captura» con el porcentaje de disponibilidad y el estado del objetivo del 95 %.
6. **Si tarda:** esperar el primer arranque (hasta unos minutos); si pasa de ~5 minutos o queda en «Your app is in the oven», abrir **Logs**. Si el registro muestra un traceback, el error es de código (no de lentitud): copiarlo completo. Si se repite el reposo, es el comportamiento de Community Cloud tras inactividad.
7. **Síntomas de una versión obsoleta:** `AttributeError: module 'cargador' has no attribute ...` o falta alguna pestaña (por ejemplo «Mapa multivariado»). Remedio: Reboot app (no basta recargar el navegador) y confirmar que *Branch* es `main` y que el último *commit* desplegado es el esperado (Manage app → pie del panel).
8. Comprobación rápida del despliegue: abrir `https://tdl-turistico-colima.streamlit.app/~/+/_stcore/health`; debe responder `ok` (confirma que el servidor vive, no que la app cargue sin errores).

## 6. Pruebas de regresión añadidas

`tests/test_tablero_arranque.py` (sin cifras fijas, no dependen de la bitácora viva): arranque en frío y con caché sin excepciones; ocho pestañas no vacías; gráficas dibujadas; mapa de oferta con 3 métricas y aviso de frescura si y solo si el agregado está atrasado (contrastado con su fuente); mapa multivariado con ejes e incertidumbre; bloque de calidad de la captura; ausencia estática de librerías del laboratorio y de importaciones fuera de la biblioteca estándar y de `tablero/requirements.txt`; `requirements` del tablero sin librerías del laboratorio; réplica de la nube (solo `tablero/` en `sys.path`, otro directorio de trabajo) en un intérprete limpio; y la caché de la gráfica del mapa. Junto con `tests/test_tablero_atributos.py` (atributos inexistentes) cubren importaciones faltantes y fallos de arranque.

## 7. Evidencias visuales que deben obtenerse después del merge y del reinicio
Hasta que existan, el repositorio **no contiene capturas del tablero público** (se declara en la relatoría y en la ficha de entrega). Tras integrar el PR #40 en `main` y hacer *Reboot app*, tomar capturas de pantalla (navegador a pantalla completa, con la barra de direcciones y la hora visibles) y guardarlas en `docs/E3/evidencia/tablero/` con estos nombres:

| Archivo | Qué debe verse |
|---|---|
| `01-resumen.png` | Pestaña «Resumen» sin mensajes de error: métricas y gráfica de ocupación |
| `02-mapa-multivariado.png` | Pestaña «Mapa multivariado»: puntos PC1–PC2 por tipo, «Cómo leer los ejes» y «Qué concluir, y con qué cautela» |
| `03-mapa-oferta.png` | Pestaña «Mapa de oferta»: mapa de AGEB por rangos, sus 3 métricas y, si aparece, el aviso de frescura |
| `04-pronostico-y-modelos.png` | Pestañas de pronóstico 2024, comparación de modelos y proyección 2025–2027 (una o varias capturas) |
| `05-calidad-captura.png` | «Fuentes y datos»: bloque «Calidad de la captura» con el 43.75 % (o la cifra vigente), el aviso «NO CUMPLIDO» y la tabla de recuperación proyectada rotulada REAL / ESCENARIO |
| `06-sin-errores.png` | Registros (Logs) de la app sin `Traceback`, `ModuleNotFoundError` ni `AttributeError`, o la página `/_stcore/health` respondiendo `ok` |

Después, enlazar las capturas desde [`relatoria-E3.md`](../relatoria-E3.md) §6 y desde [`ENTREGA.md`](ENTREGA.md), y registrar la fecha y hora de la comprobación. **Una captura obtenida antes del reinicio o de la integración no sirve** como evidencia del despliegue corregido.

## 8. Fallo del despliegue público tras el merge del 2026-12-01: causa raíz y corrección
**Evidencia (registros reales de Streamlit Cloud, descargados el 2026-12-01 06:20 UTC):** el proceso arrancó una sola vez (`05:10:46 Starting up repository … branch: 'main'`) y después Streamlit Cloud aplicó dos actualizaciones **en caliente**, sin reiniciar (`05:12:54 Updated app!` y `06:16:21 Updated app!`, esta última 6 s después del merge del PR #40 a las 06:16:15). En ambos arranques el error fue `ModuleNotFoundError: No module named 'pipeline'` en `cargar_mapa_oferta`.

**Causa raíz:** (1) Streamlit Cloud solo agrega `tablero/` al `sys.path` y no la raíz del repositorio, así que `from pipeline.frescura import …` fallaba en la nube aunque funcionara en local (corregido en `tablero/cargador.py` en el PR #40: la raíz entra a `sys.path`); y (2) **la actualización en caliente vuelve a leer el script de la app pero no los módulos hermanos ya importados**: `sys.modules` conservaba el `cargador` anterior (sin la corrección) y el script nuevo lo ejecutaba. Lo demuestran los números de línea del traceback público (los de `streamlit_app.py` son los del código nuevo; los de `cargador.py`, los del código anterior, con el texto de esas líneas leído del archivo nuevo). La guarda anterior (`importlib.reload` solo si faltaba una función concreta) no detectaba este caso porque el módulo viejo sí tenía esa función.

**Corrección mínima:** `tablero/streamlit_app.py` descarta `cargador` y `graficas` de `sys.modules` en cada ejecución y los importa siempre desde el disco. No se ocultan errores ni se desactiva ninguna pestaña. **Prueba de regresión** (`tests/test_tablero_arranque.py::test_un_modulo_cargador_obsoleto_en_memoria_no_rompe_la_aplicacion`): deja en `sys.modules` un `cargador` obsoleto que falla como el de la nube y exige que la app arranque con sus ocho pestañas; falla sin la corrección. Junto con `test_cargar_todo_funciona_como_en_la_nube…` (intérprete limpio con solo `tablero/` en `sys.path`) cubre las dos condiciones del fallo.

**Qué comprobar tras integrar la corrección:** en Manage app → Logs debe aparecer `Pulling code changes from Github… Updated app!` y la app debe cargar sin `Traceback`; si sigue mostrando el error, hacer *Reboot app* y confirmar que el registro empieza con una línea `Starting up repository … branch: 'main'` posterior a la hora del merge. Una recarga del navegador no reinicia el proceso.
