# Verificación de reproducibilidad desde un clon limpio (integrante B)

Criterio 6 del Sello TDL: «un tercero clona y obtiene los mismos resultados». La verificación la ejecutó B (Eimy, `eimymuz`) en su equipo, con asistencia de Claude Code, el 2026-11-30 de 21:29:21 a 21:41:29 (hora de la Ciudad de México). Es independiente de la de A (otra persona y otro equipo), aunque no la hizo alguien ajeno al equipo.

## Entorno
- Windows 11 (10.0.26300), CPython 3.14.3 y un entorno virtual nuevo, creado dentro del clon.
- Versiones instaladas: pandas 3.0.5, numpy 2.5.3, scipy 1.18.1, pyarrow 26.0.1, geopandas 1.2.0, matplotlib 3.11.2, streamlit 1.67.0, pytest 9.2.0 y ruff 0.17.5.
- Clon nuevo en un directorio temporal fuera de cualquier copia de trabajo previa: rama de trabajo `feature/e3-integracion` (anterior a la etiqueta `e3`; el commit es ancestro de la entrega), commit **`59b9ae01072b72959487dd361515e380342cbcf2`**.

## Comandos (los de `solicitud-sello-tdl.md` §2, más el multivariado)
```bash
git clone --branch feature/e3-integracion https://github.com/Leslie581/tdl-turistico-colima.git
cd tdl-turistico-colima
py -3.14 -m venv venv
venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-lab.txt -r requirements-dev.txt -r tablero/requirements.txt
venv/Scripts/python.exe -m ruff check .
venv/Scripts/python.exe -m pytest -q --cov=pipeline --cov=extractores
venv/Scripts/python.exe -m pipeline.ejecutar --geoespacial si --fecha-geo 2026-11-21
venv/Scripts/python.exe -m pipeline.verificar_oro
venv/Scripts/python.exe -m laboratorio.multivariado
git status --short
```

## Resultados
| Paso | Resultado |
|---|---|
| Instalación de dependencias | Sin errores |
| `ruff check .` | Sin hallazgos |
| `pytest` con cobertura | **628 pasan, 2 se omiten y 0 fallan** en 8 min 8 s; cobertura de `pipeline` y `extractores` **87 %** (2,682 sentencias, 347 sin cubrir). Las pruebas del tablero corrieron y pasaron. Las omisiones dependen de condiciones de los datos (`skipif`); no se identificaron una por una. |
| `pipeline.ejecutar` | Código de salida 0 |
| `pipeline.verificar_oro` | Código de salida 0 |
| `laboratorio.multivariado` | Código de salida 0. Los CSV y `manova.json` salieron **idénticos byte a byte**; en `resumen.json` solo cambia la versión de Python (3.13.15 → 3.14.3); el biplot PNG difiere en unos bytes (79,792 frente a 79,781) por el renderizado de cada plataforma. |

Archivos que `git status` muestra modificados después de los comandos:

| Archivo | Diferencia | Causa |
|---|---|---|
| `data/oro/manzanillo_oferta_hospedaje.csv` | Solo **se añaden 22 filas**, todas de `fecha_captura_local = 2026-11-30`; las 308 filas previas son idénticas | La captura del 30-nov (`1c92292`, del flujo programado) está en el bronce, pero el oro versionado (`00e4306`) es anterior a ella. |
| `data/oro/dim_ubicacion_denue.csv` | Se añade 1 colonia (variante «PENINSULA DE SANTIGO» de la misma captura) | La misma |
| `data/oro/*.meta.json` (2) | `corrida`, `fecha_proceso_utc`; en la oferta también `filas` (308 → 330), `celdas_suprimidas` (98 → 105) y `sha256_csv` | La misma, más la hora de proceso |
| `data/cuarentena/resumen_e1-f543623bd411.json` (nuevo) | Resumen de cuarentena de esta corrida | Se genera en cada corrida |

## Conclusión
- **Reproducible para lo versionado:** el código, las pruebas, el multivariado y las 308 filas del oro se reproducen igual en otro equipo y con otra versión de Python.
- **Salvedad: el oro versionado va una captura atrás del bronce.** `captura-diaria.yml` versiona el bronce y la bitácora, pero no regenera el oro, así que un tercero que clona después de una captura obtiene esas filas adicionales. No es indeterminismo: la diferencia se explica completa por la captura del 2026-11-30.
- **Opciones del equipo para cerrar la salvedad:** regenerar y versionar el oro después de cada captura, o documentar que la referencia reproducible es el oro de un commit dado con el bronce de ese mismo commit.
