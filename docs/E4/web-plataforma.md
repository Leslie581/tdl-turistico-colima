# Plataforma web del observatorio (E4, MVP independiente)

Estado: **MVP validado en desarrollo local y en compilación local; la compilación en Linux (GitHub Actions) se confirma en el primer ciclo de `web.yml` tras el push.** El tablero oficial de la demo sigue siendo el de Streamlit (`tablero/`), que no se toca. Esta plataforma es una línea paralela: no sustituye nada y no declara el Sello TDL (no está obtenido).

## 1. Arquitectura

```
Python (pipeline)  ──exportar_web──►  web/public/data/*.json, *.geojson  ──(Vite copia)──►  dist/data/
                                                                                   │
                         React + TypeScript + Vite + Tailwind + ECharts + MapLibre ◄┘  (solo lectura, sin servidor)
```

- **Estática**: no hay FastAPI ni servidor. Los datos cambian por lotes (captura diaria, cierre de entrega) y son de solo lectura; un servidor añadiría costo, superficie de ataque y un punto de falla.
- **Contrato de datos**: `web/CONTRATO.md` (esquema 1.0.0), producido por `pipeline/exportar_web.py` en la rama `feature/e4-datos-web` y fusionado en esta rama. Esta aplicación **no reescribe ni genera** esos archivos; los lee. Los tipos TypeScript (`web/src/lib/types.ts`) están escritos a mano a partir del contrato y cada archivo se valida al cargarlo (`web/src/lib/data.ts`): raíz objeto, campo `archivo` esperado, versión mayor del esquema compatible y presencia/tipo de los campos que la interfaz usa. Un archivo faltante o inválido produce un estado de error con «Reintentar», no una pantalla en blanco.
- **Enrutado por hash** (`#/demanda`, `#/comparador`…): en GitHub Pages no hay 404 por rutas profundas. `base` de Vite = `/tdl-turistico-colima/` (se cambia con la variable `VITE_BASE`).
- **Gráficas**: Apache ECharts con importación selectiva (solo los tipos usados) y un tema de marca; cada serie lleva color **y** un segundo canal no cromático (forma de símbolo, estilo de trazo, leyenda y rótulos). Desde la sección 13 no se usan tramas `aria.decal`: los colores son lisos.
- **Mapa**: MapLibre GL **sin mapa base de teselas** (`style` con solo un fondo liso y los polígonos AGEB propios). No hay solicitudes a servidores de mapas. Leyenda en palabras, borde discontinuo para celdas ocultas y descripción textual de cada AGEB.
- **Componentes de interfaz**: propios, con la convención de shadcn/ui (variantes + `cn` con `clsx` y `tailwind-merge`). No se instaló el CLI de shadcn ni sus paquetes de Radix porque ningún componente interactivo complejo lo exigió (ver dependencias).

## 2. Secciones y estado real

| Sección (ruta) | Contenido | Estado |
|---|---|---|
| Panorama (`#/`) | 6 indicadores de Manzanillo (ocupación 2024, lugar entre 63 y entre 19 de playa, cambio 2019-2024 frente a la mediana, crecimiento de cuartos, estacionalidad, pronóstico histórico 2025), gráfica anual, guía de las 27 preguntas agrupadas en 6 módulos | Funciona con datos reales |
| Demanda histórica (`#/demanda`) | Selector de los 64 destinos; serie mensual con franja COVID, perfil mensual, calendario de calor, llegadas por mes, oferta frente a demanda, % no residentes, estadía | Funciona (7 gráficas por destino) |
| Comparador (`#/comparador`) | Filtros por tipo, subtipo, año y búsqueda; selección múltiple (máx. 6); ranking con Manzanillo resaltado; evolución; pendiente 2019→2024; tabla ordenable | Funciona |
| Inteligencia territorial (`#/territorio`) | Mapa MapLibre de 154 AGEB por rango, leyenda, privacidad, HHI y Gini, conteo por rango | Funciona; la AGEB insular (Revillagigedo) queda fuera del encuadre y se avisa |
| Pronósticos (`#/pronosticos`) | Observado continuo; retrospectiva 2024 y pronóstico 2025-2027 discontinuos con franja de 95 % (gaussiano o bootstrap); errores 2024 por modelo | Funciona |
| Laboratorio (`#/laboratorio`) | PCA (dispersión, cargas, varianza), MANOVA con supuestos, experimento E2 (2³, 3×2, confirmación) | Funciona; lectura defensiva de estructuras abiertas |
| Transparencia (`#/transparencia`) | Disponibilidad REAL (43.75 % en 14 días; 66.67 % acumulada al 4-dic), escenario rotulado, fuentes y licencias, límites, frescura, linaje con SHA-256, definiciones; Sello no obtenido | Funciona |
| Ecosistema (`#/ecosistema`) | Estado vacío honesto: `ecosistema.json` dice `disponible: false` | Funciona (sin datos, a propósito) |

Reglas de honestidad implementadas: el pronóstico se rotula siempre como **pronóstico histórico generado con datos hasta 2024-12, no una predicción hecha en diciembre de 2026**; el escenario de recuperación de la captura se rotula **ESCENARIO (no es medición)** frente a **REAL**; el Sello TDL se declara **no obtenido**; ningún archivo de datos contiene coordenadas, CLEE ni nombres de establecimientos (lo verifica una prueba).

## 3. Cómo correrla

Requisitos: Node 22 o superior y npm (probado con Node 24.20.0 y npm 11.19.0 en Windows 11).

```
cd web
npm ci            # instala exactamente lo fijado en package-lock.json
npm run dev       # http://localhost:5173/tdl-turistico-colima/
npm run lint      # eslint
npm test          # vitest
npm run build     # tsc estricto + vite build -> web/dist
npm run smoke     # prueba de humo de dist/
npm run preview   # sirve dist/ localmente
```

## 4. Cómo se actualiza la data

Los datos **no se editan a mano**. Los regenera el pipeline (`python -m pipeline.exportar_web`, rama `feature/e4-datos-web`), que es determinista y escribe `web/public/data/`. Después: `npm run build`. Si el contrato cambia de versión mayor, la interfaz rechaza el archivo con un mensaje claro (versión no compatible) en lugar de mostrar cifras mal interpretadas. El trabajo `web-datos` de `actualizar-datos` los regenera y confirma solo tras cada actualización válida (docs/E4/automatizacion-flujos.md).

## 5. Publicación (GitHub Pages) y CI

`.github/workflows/web.yml`:

- En `pull_request` y `push` que toquen `web/**`: `npm ci`, lint, pruebas, build, prueba de humo, `npm audit --audit-level=high` y subida del artefacto. Permisos mínimos (`contents: read`), acciones fijadas por SHA (las de `ci.yml` más `setup-node` v4.4.0, `upload-pages-artifact` v3.0.1 y `deploy-pages` v4.0.5, cuyas SHA se obtuvieron de las etiquetas oficiales de cada repositorio con `git ls-remote`).
- **Despliegue manual** (`workflow_dispatch` con `desplegar = true`) **o automático** al terminar `actualizar-datos` con éxito, solo si la variable de repositorio `PAGES_AUTO` vale `true`. Pasos del usuario (habilitar Pages, crear `PAGES_AUTO`) en docs/E4/automatizacion-flujos.md. No se activó Pages ni se contrató ningún servicio; es alojamiento de la demostración académica.

## 6. Pruebas y resultados

Resultados reales de esta máquina: sección 7.

Qué cubren las pruebas (Vitest, 4 archivos):
- `format.test.ts`: redondeo, porcentajes, puntos porcentuales con signo, miles, periodos, fechas, rotulado observado/pronóstico/REAL/ESCENARIO y el aviso del pronóstico.
- `analytics.test.ts`: filtros, ranking (excluye destinos sin 12 meses), agregación **ponderada** (no promedio de porcentajes), alineación observado/pronóstico, separación REAL/ESCENARIO, títulos derivados de los datos.
- `datos.test.ts`: validación de la envoltura del contrato, URL con la base de Pages y comprobación sobre los **datos reales** (envoltura de cada JSON, sin coordenadas/CLEE/nombres, Sello no obtenido, pronóstico rotulado, 64 destinos alineados con los periodos).
- `mapa.test.ts`: encuadre del mapa y texto de cada AGEB (celdas ocultas solo con rango).
- Prueba de humo del build (`scripts/smoke-build.mjs`): `dist/index.html` bajo la base, JS/CSS, archivos de datos clave, JSON válido y < 1 MB cada uno.

## 7. Resultados reales (2026-12-01, Windows 11, Node 24.20.0, npm 11.19.0)

| Paso | Resultado |
|---|---|
| `npm install` (primera vez) | 221 paquetes, 3 min 23 s, 0 vulnerabilidades. Sin bloqueo de binarios nativos (rolldown, lightningcss y esbuild cargaron sin problema en esta máquina). |
| `npm ci` | 221 paquetes, 9 s (con caché), 0 vulnerabilidades |
| `npm run lint` | sin errores ni avisos |
| `tsc --noEmit` (estricto, `noUncheckedIndexedAccess`) | sin errores |
| `npm test` | 4 archivos, **51 pruebas, todas pasan** (≈ 1 s) |
| `npm run build` | éxito en ≈ 0.5 s; 15 activos |
| `npm run smoke` | OK (16 activos, 17 archivos de datos, base `/tdl-turistico-colima/`) |
| `npm run dev` | arranca en < 1 s; las 8 rutas cargan sin errores de consola ni de red; sin desbordamiento horizontal a 375 px ni a 1280 px |
| `npm run preview` (build de producción) | las 8 rutas cargan; el mapa MapLibre y su worker funcionan |
| `npm audit` (todas las dependencias) | **0 vulnerabilidades** (también con `--omit=dev`) |

Pendiente de confirmar: la misma cadena en Linux dentro de GitHub Actions (`web.yml`), que corre al hacer push de esta rama.

## 8. Límites y riesgos

- **No hay pruebas automáticas de interfaz en navegador** (sin Playwright; no se añadió esa dependencia). La revisión visual se hizo a mano en el navegador integrado (1280 px y 375 px, sin desbordamiento horizontal ni errores de consola) y debe repetirse antes de cualquier uso público.
- Contraste AA calculado para los pares de tokens usados; no se pasó un auditor automático (axe/Lighthouse). La navegación por teclado y los `aria` básicos están, pero no se probó con un lector de pantalla.
- Las gráficas ECharts tienen descripción textual (`aria-label`) pero no una tabla alternativa por gráfica (sí en el comparador, pronósticos, mapa y laboratorio).
- El mapa necesita WebGL; sin él se muestra un mensaje y las cifras siguen en la gráfica y la leyenda. MapLibre 6 requirió fijar la URL de su worker con Vite (`?worker&url`); es una peculiaridad de esta versión.
- Pesos del build (sin comprimir): ECharts ≈ 610 kB y MapLibre ≈ 1.07 MB (≈ 204 kB y 296 kB con gzip); MapLibre solo se descarga al entrar a la sección territorial.
- Versiones fijadas (sin `^`) con `package-lock.json`; TypeScript 6.0.3 porque `typescript-eslint` 8.74 declara compatibilidad con `< 6.1`. Vite 8, Vitest 5 y ECharts 6 son versiones muy recientes: riesgo de cambios menores. `npm audit` se vuelve a ejecutar en el CI; los resultados cambian con el tiempo.
- Doble mantenimiento mientras convivan Streamlit y esta web. **Si algo no queda validado en el CI de Linux antes del Demo Day, la demo usa Streamlit.**
- El pronóstico 2025-2027 es histórico (datos hasta 2024-12); su intervalo de 95 % se ensancha de unos 24 pp en el primer mes a unos 62 pp en el último: es información sobre la incertidumbre, no un defecto de la interfaz.

## 9. Ampliación del 2026-12-02 (esquema 1.1.0, mejora de la línea B)
Ocho preguntas de negocio más, con datos reales y cálculos reproducibles en Python ([`cobertura-preguntas-negocio.md`](cobertura-preguntas-negocio.md)). Contrato en [`web/CONTRATO.md`](../../web/CONTRATO.md) §12 a §15.

| Sección | Qué se añadió | Cálculo y control |
|---|---|---|
| Demanda | Selector limitado a Colima y Manzanillo; **ocupación por categoría de hotel** (2 a 5 estrellas) | Cociente de sumas; solo años con los 12 meses de la categoría; recomposición validada contra la ocupación total |
| Demanda | **Descomposición STL** (tendencia, estacionalidad, residuo) y **meses atípicos** | `python -m laboratorio.descomposicion.calcular` (misma llamada que E1); fuerza de 0 a 1 que no es porcentaje de varianza; anomalías = z robusto > 3.5, sin causa atribuida; aviso cuando cambia la composición de categorías de DataTur |
| Territorio | **Tamaño (estrato)**, **tipo de alojamiento (clase)** e **incorporación al directorio** | Todo sale de la tabla del oro ya protegida (RNF-PRI-03) o de periodos con 3 o más registros; el total solo se usa si cada celda suprimida admite al menos 2 valores (fuerza bruta; si no, la exportación falla); `Fecha_Alta` se presenta como incorporación al DENUE, no apertura |
| Comparador | **Playa frente a ciudades** y **destinos parecidos** a Manzanillo | Solo destinos con año completo; cercanía en el plano PC1-PC2 (exploratorio) |

Cada gráfica trae «qué significa, cómo leerla y para qué sirve», su tabla de datos y sus límites. Comprobado a 1280 y 375 px (sin desborde horizontal en las 8 secciones).

## 10. Piloto DENUE y escenario de estrés (esquema 1.2.0)
- **Ecosistema económico** con datos reales del piloto (ejecución 46936903729): 11 agencias de viajes en 9 AGEB, operadores de tours solo como rango y 0 de otros servicios de reservaciones; mapa con las AGEB con agencia resaltadas sobre la oferta de hospedaje y cruce por AGEB. El total de operadores (una sola celda) no se publica porque la revelaría. Procedencia en `data/ampliado/procedencia.json`.
- **Escenario de estrés** en Pronósticos (pregunta 25): analogía con el perfil 2020-2021, rotulado ESCENARIO.
- El mapa se reajusta con un `ResizeObserver` cuando cambia el ancho de su contenedor.

## 11. Ecosistema por grupos y comparación municipal (esquema 1.3.0)
- **Ecosistema económico**: indicadores por grupo (viajes, restaurantes, recreación, transporte y cultura, según lo capturado), mapa con filtro «Resaltar en el mapa» por grupo y AGEB con hospedaje sin servicios. Mientras falten grupos se avisa «Captura parcial» y no se muestran cifras de ellos.
- **Territorio → Manzanillo frente a los demás municipios de Colima**: barras por municipio con selector de actividad; los valores de 1 o 2 se dibujan como rango discontinuo. Sin datos muestra el motivo.
- Revisión visual: Ecosistema con los datos reales del piloto; la comparación municipal, con un archivo sintético temporal solo en `dist` (no versionado), porque la ejecución real está pendiente.

**Con datos reales (2-dic):** Ecosistema muestra los cinco grupos, 39 de 41 AGEB con hospedaje con algún servicio y el filtro del mapa por grupo; Territorio compara los 10 municipios. Revisado en el navegador (filtros, mapa, indicadores, sin errores de consola) y a 375 px en las 8 secciones sin desbordes.

## 12. Cierre funcional (esquema 1.4.0)
- **Navegación:** menú lateral izquierdo con iconos, sección activa resaltada y botón para contraerlo en escritorio (la preferencia se recuerda en el navegador); en móvil, barra superior con menú desplegable. El logo sigue llevando al inicio y las rutas no cambian. Ecosistema económico pasa al quinto lugar.
- **Portada de Panorama:** fotografía real de la bahía de Santiago, Manzanillo (Ale Ramos M, Wikimedia Commons, CC BY-SA 4.0; recortada y convertida a WebP en `web/public/img/`, atribución en `web/public/img/ATRIBUCION.md`), con capa azul semitransparente. Las páginas analíticas conservan fondos limpios.
- **Pie de página:** descripción profesional del observatorio, atribuciones y licencias; se retiran «MVP» y «demo».
- **Territorio → Capacidad de alojamiento registrada (2021):** Anuario de Colima 2022, con filtros por tipo/categoría y cuartos/promedio, tabla, fuente, licencia y diccionario.
- **Transparencia → seguimiento del Sello:** disponibilidad de 14 días, desde la reparación, fecha estimada al 95 % (escenario recalculado en cada publicación), días restantes y próxima captura (calculados en el navegador), última captura, evolución diaria y los seis criterios.
- Verificado: 8 secciones en escritorio y a 375 px sin desbordes ni errores de consola; menú contraíble y desplegable probados.
- **Diagnóstico «Sin datos todavía» en Ecosistema público:** el sitio publicado sigue en el esquema 1.0.0 porque el PR #44 aún no está fusionado; no es un error de exportación ni de carga.

## 13. Revisión de diseño y experiencia de usuario (B, 2026-12-03)
Cambios de interfaz solamente: no cambian los datos, los cálculos, las fuentes, las métricas ni los rótulos observado, pronóstico histórico, REAL y ESCENARIO. Streamlit y el pipeline no se tocan.

- **Dos paneles con un selector visible** (menú lateral y barra del celular; la preferencia se recuerda en el navegador). Comparten componentes, datos y rutas: no son dos aplicaciones.
  - **Comercial** (predeterminado): resumen ejecutivo con indicadores que explican qué significan, por qué importan y para qué sirven; «Oportunidades que sugieren los datos», cada una con su dato observado y una lectura rotulada **Interpretación** (no certeza ni recomendación de inversión); la metodología de cada gráfica a un clic.
  - **Analítico**: todo el contenido, con la metodología abierta.
  - En el comercial se ocultan el Laboratorio (del menú), la tabla completa del ranking, los destinos parecidos, la descomposición STL y los meses atípicos, los índices HHI y Gini, el error de los modelos, el método del intervalo y el escenario de estrés. Cada sección lo avisa con un botón «Cambiar al panel analítico». La clasificación de las 27 preguntas no cambia ([`cobertura-preguntas-negocio.md`](cobertura-preguntas-negocio.md)): 25 respondidas, 1 respondida en parte (16) y 1 pendiente (17). De las respondidas, las 5, 10, 12, 21, 22, 23 y 25 se consultan en el panel analítico.
  - Transparencia y fuentes están en el menú de ambos paneles y enlazadas en el pie de página.
- **Modo claro y oscuro**: el claro es el predeterminado y la preferencia se recuerda. Los colores son tokens de CSS; las gráficas y el mapa se traducen en un solo lugar (`web/src/lib/tema.ts`, con prueba). La escala del calendario de calor conserva sus colores para que «más oscuro = más ocupación» siga siendo cierto.
- **Observación de B sobre el calendario de calor**: sin rayas, color liso por celda, borde entre celdas y la celda señalada se resalta. Se retiraron las tramas de todas las gráficas.
- **Correcciones de la revisión del manual:**
  - la etiqueta «No cumple» ya no se parte;
  - la tarjeta «11 de 19» aclara que el percentil es nacional;
  - las gráficas de DataTur dicen «Datos observados hasta diciembre de 2024» y aparte la fecha de actualización de la plataforma;
  - el indicador de estacionalidad separa el perfil sin COVID (pico en julio) del de 2022-2024 (pico en diciembre), que es el de la amplitud de 16.5 pp.
- **Accesibilidad y uso:**
  - un `h1` por sección y título de pestaña propio;
  - el menú del celular se cierra con Escape o al tocar fuera;
  - burbuja con el nombre en el menú contraído;
  - mensaje de error para el público, con el detalle técnico en un desplegable.
- **Uso en el celular:**
  - el ranking del Comparador muestra los 15 primeros, Manzanillo y los seleccionados, con «Ver los 63 destinos»;
  - el selector de Demanda queda fijo al desplazarse;
  - el selector de Ecosistema ya no desborda a 390 px.
- **Verificado** (Windows 11, Node 24.13.0, Chrome sin interfaz):
  - `tsc` y `eslint` sin hallazgos; 6 archivos y 66 pruebas pasan; build y prueba de humo correctos.
  - 64 capturas (2 paneles × 2 temas × 1366 y 390 px × 8 secciones): sin errores de consola, sin desborde horizontal, un `h1` por página, tema correcto y mapa dibujado en Territorio y Ecosistema en todas.
  - El mapa ausente de la figura 18 del manual fue de la captura (navegación antes de que cargara), no de la plataforma.
