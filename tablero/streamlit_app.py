"""Tablero de E1 · Observatorio de Ocupación Hotelera de Colima — Manzanillo.

    streamlit run tablero/streamlit_app.py

Solo LEE archivos versionados del repositorio (capa oro y resultados del laboratorio de pronósticos): no reentrena modelos, no ejecuta el
pipeline, no usa red ni secretos y no muestra datos de DENUE. Ver docs/E1/tablero.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # los módulos hermanos se importan sin depender del directorio de trabajo

import streamlit as st  # noqa: E402

# Streamlit Community Cloud actualiza el código EN CALIENTE (registros: «Pulling code changes from Github... Updated app!») sin reiniciar el proceso de Python:
# el script de la app se vuelve a leer, pero los módulos hermanos ya importados siguen en memoria (sys.modules) con su versión ANTERIOR. Así, tras el
# merge del 2026-12-01 el script nuevo ejecutó un `cargador` viejo y falló con ModuleNotFoundError. Se descartan para importarlos siempre desde el disco.
for _modulo in ("cargador", "graficas"):
    sys.modules.pop(_modulo, None)

import cargador as cg  # noqa: E402
import graficas as gr  # noqa: E402

TITULO = "Observatorio de Ocupación Hotelera de Colima — Manzanillo"

st.set_page_config(page_title=TITULO, layout="wide", initial_sidebar_state="collapsed")
st.markdown(
    """
<style>
  [data-testid="stMainBlockContainer"] { max-width: 1180px; }
  @media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] { padding-left: .9rem; padding-right: .9rem; padding-top: 1.2rem; }
    h1 { font-size: 1.45rem !important; line-height: 1.25 !important; }
    h2, h3 { font-size: 1.15rem !important; }
  }
  div[data-testid="stMetricValue"] { font-size: 1.6rem; }
</style>
""",
    unsafe_allow_html=True,
)


# Toda función en caché recibe la huella de los datos: si un archivo cambia (p. ej., tras una captura), la caché se renueva sola.
HUELLA = cg.huella_datos()


@st.cache_data(show_spinner="Cargando datos…")
def _cargar(huella: str) -> cg.Datos:
    return cg.cargar_todo()


@st.cache_data(show_spinner=False)
def _proyeccion(huella: str) -> "dict | None":
    return cg.cargar_proyeccion_recuperacion()


@st.cache_data(show_spinner=False)
def _grafica_mapa_oferta(huella: str):
    """El GeoJSON de las AGEB (~1,7 MB en la especificación) se convierte en gráfica UNA vez, no en cada interacción; ``huella`` cambia con los datos."""
    return gr.mapa_oferta_ageb(_cargar(HUELLA).mapa["geojson"])


try:
    d = _cargar(HUELLA)
except cg.ErrorDatos as error:
    st.title(TITULO)
    st.error(f"No se pueden mostrar los resultados: {error}")
    st.stop()

oro, comp, por_modelo, elegido = d.oro, d.comparacion, d.por_modelo, d.elegido
retro = elegido[elegido["tipo"] == cg.TIPO_RETRO]
proy = elegido[elegido["tipo"] == cg.TIPO_PROYECCION]
textos = cg.textos_cliente(d)
generacion = cg.fecha_generacion(d.ejecucion)
fechas = cg.fechas_clave(d)
meses_dentro, meses_eval = cg.cobertura_ip95(retro)
sar = comp.set_index("familia").loc["SARIMA"]

st.title(TITULO)
st.caption("TDL de Ocupación Hotelera de Colima · Ocupación mensual de hoteles de 2 a 5 estrellas · Datos de DataTur (Secretaría de Turismo) hasta diciembre de 2024")
st.info(
    f"Los datos observados llegan hasta **{fechas['ultimo_observado']}**. "
    "La proyección de 2025 es una **proyección histórica** calculada con la información disponible hasta diciembre de 2024; "
    "**no es un pronóstico vigente**."
)
with st.container(border=True):
    st.markdown("#### Resumen ejecutivo")
    st.markdown(textos["ejecutivo"])
    f1, f2, f3 = st.columns(3)
    f1.markdown(f"**Último mes con datos observados**  \n{fechas['ultimo_observado']}")
    f2.markdown(f"**Resultados estadísticos generados**  \n{fechas['resultados']}")
    if "capa_oro" in fechas:
        f3.markdown(f"**Capa oro generada**  \n{fechas['capa_oro']}")
    st.caption("Fechas tomadas de los archivos versionados. El tablero no muestra una fecha de actualización propia porque no puede verificarla "
               "desde sus archivos.")

tab_resumen, tab_2024, tab_modelos, tab_2025, tab_mapa, tab_multi, tab_leer, tab_fuentes = st.tabs(
    ["Resumen", "Pronóstico 2024", "Comparación de modelos", "Proyección 2025–2027", "Mapa de oferta", "Mapa multivariado", "Cómo leerlo", "Fuentes y datos"])

def seccion_sin_normalidad(df, con_observado: bool, titulo: str):
    """Intervalo sin supuesto de normalidad (bootstrap de bloques) junto al gaussiano; la cobertura sale del origen móvil versionado."""
    st.markdown(f"#### {titulo}")
    om = d.intervalos["origen_movil"].set_index(["metodo", "meses"])
    g, b = om.loc[("gaussiano (E1)", "sin meses COVID")], om.loc[("bootstrap de bloques", "sin meses COVID")]
    st.markdown(
        "Los residuos del SARIMA **no son normales** (Jarque-Bera, p < 0,001), así que el intervalo gaussiano es aproximado. Se calculó también un intervalo "
        "que **no supone normalidad** (bootstrap de bloques de residuos). **No es más preciso:** en una validación de origen móvil (17 orígenes, 2018-2022) "
        f"cubrió {b['cobertura']:.0%} de los meses sin COVID frente a {g['cobertura']:.0%} del gaussiano, y es más ancho ({b['ancho_medio_pp']:.0f} frente a "
        f"{g['ancho_medio_pp']:.0f} puntos). Se publica para mostrar la incertidumbre sin ese supuesto, no porque lo sustituya.")
    st.altair_chart(gr.grafica_intervalos_comparados(df, con_observado), width="stretch")
    st.caption("Franja azul: intervalo gaussiano (el de arriba). Líneas moradas discontinuas: límites del bootstrap de bloques. Línea azul: pronóstico central.")
    with st.expander("Ver los límites mes por mes"):
        tabla = df[["mes_texto", "li_gauss", "ls_gauss", "li_bootstrap", "ls_bootstrap"]].rename(columns={
            "mes_texto": "Mes", "li_gauss": "Gauss inf. (%)", "ls_gauss": "Gauss sup. (%)", "li_bootstrap": "Bootstrap inf. (%)", "ls_bootstrap": "Bootstrap sup. (%)"})
        st.dataframe(tabla, hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.1f") for c in tabla.columns if c != "Mes"})


# ------------------------------------------------------------------ Resumen
with tab_resumen:
    st.subheader("Ocupación hotelera mensual de Manzanillo, 2016–2024")
    y = oro["ocupacion_pct"]
    minimo = oro.loc[y.idxmin()]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ocupación media 2016–2024", f"{y.mean():.1f} %", help="Promedio de los 108 meses, incluidos los de COVID.")
    c2.metric("Ocupación media 2024", f"{oro[oro['periodo'] >= '2024-01']['ocupacion_pct'].mean():.1f} %")
    c3.metric(f"Mes más bajo ({minimo['mes_texto']})", f"{minimo['ocupacion_pct']:.1f} %", help="El valor mensual más bajo de toda la serie.")
    c4.metric("Meses de 2024 dentro del intervalo", f"{meses_dentro} de {meses_eval}",
              help="Meses en que el valor real cayó dentro del intervalo de predicción del 95 % del SARIMA.")
    clave = st.radio("Periodo que se muestra en la gráfica", options=list(cg.PERIODOS_HISTORICOS),
                     format_func=lambda k: cg.PERIODOS_HISTORICOS[k][0], horizontal=True, key="periodo_historico",
                     help="Solo cambia lo que se dibuja. No modifica el entrenamiento, los parámetros ni los resultados de los modelos.")
    vista = cg.filtrar_periodo(oro, clave)
    rp = cg.resumen_periodo(vista)
    p1, p2, p3 = st.columns(3)
    p1.metric("Media del periodo seleccionado", f"{rp['media']:.1f} %", help=f"{rp['n']} meses, de {rp['desde']} a {rp['hasta']}.")
    p2.metric(f"Mínimo del periodo ({rp['mes_min']})", f"{rp['min']:.1f} %")
    p3.metric(f"Máximo del periodo ({rp['mes_max']})", f"{rp['max']:.1f} %")
    st.altair_chart(gr.grafica_historica(vista), width="stretch")
    st.caption("Franja naranja: periodo de COVID (marzo de 2020 a junio de 2021). Franja gris: 2024, el año que se usó para probar los modelos. "
               "Enero y febrero de 2020 solo aparecen en «Toda la serie».")
    st.markdown(
        "**Qué se ve.** La ocupación sigue un patrón anual, con julio y diciembre como meses altos y septiembre como el más bajo, "
        "y una caída excepcional en 2020.")
    st.markdown(textos["historia"])
    with st.expander("Ver los datos del periodo en tabla"):
        st.dataframe(vista[["mes_texto", "ocupacion_pct", "conjunto"]].rename(columns={"mes_texto": "Mes", "ocupacion_pct": "Ocupación (%)", "conjunto": "Uso en el análisis"}),
                     hide_index=True, column_config={"Ocupación (%)": st.column_config.NumberColumn(format="%.1f")})

# ------------------------------------------------------------------ Pronóstico 2024
with tab_2024:
    st.subheader("Pronóstico SARIMA para 2024 frente a lo que ocurrió")
    st.markdown(textos["resultado_2024"])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("MAE del SARIMA", f"{sar['MAE']:.2f} pp", help="Error absoluto medio en 2024, en puntos porcentuales de ocupación.")
    m2.metric("RMSE del SARIMA", f"{sar['RMSE']:.2f} pp", help="Raíz del error cuadrático medio: castiga más los errores grandes.")
    m3.metric("MAPE del SARIMA", f"{sar['MAPE']:.2f} %", help="Error medio como porcentaje del valor observado.")
    m4.metric("Meses dentro del intervalo del 95 %", f"{meses_dentro} de {meses_eval}")
    st.altair_chart(gr.grafica_retrospectiva(retro), width="stretch")
    st.caption("Línea negra: ocupación observada. Línea azul discontinua: pronóstico del SARIMA, entrenado solo con datos hasta diciembre de 2023. "
               "Franja azul: intervalo de predicción del 95 %.")
    st.markdown(
        "**Limitaciones de esta evaluación.** Es un solo año de prueba (12 meses), así que las métricas tienen mucha incertidumbre propia. "
        "Que los 12 meses cayeran dentro del intervalo indica que la franja es **conservadora** (amplia, por la variación que dejó el COVID en el "
        "entrenamiento), no que el modelo acierte con precisión. Los errores son de un pronóstico hecho de una vez para todo 2024, desde diciembre de 2023.")
    tabla = retro[["mes_texto", "observado", "media", "li", "ls"]].copy()
    tabla["dentro"] = ((tabla["observado"] >= tabla["li"]) & (tabla["observado"] <= tabla["ls"])).map({True: "Sí", False: "No"})
    with st.expander("Ver los valores mes por mes"):
        st.dataframe(tabla.rename(columns={"mes_texto": "Mes", "observado": "Observado (%)", "media": "Pronóstico (%)", "li": "Límite inferior 95 % (%)",
                                           "ls": "Límite superior 95 % (%)", "dentro": "¿Observado dentro del intervalo?"}),
                     hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.1f") for c in
                                                     ["Observado (%)", "Pronóstico (%)", "Límite inferior 95 % (%)", "Límite superior 95 % (%)"]})

    seccion_sin_normalidad(d.intervalos["mensual_2024"], True, "Intervalo del 95 % sin suponer normalidad")

# ------------------------------------------------------------------ Comparación de modelos
with tab_modelos:
    st.subheader("Comparación de modelos en 2024")
    st.markdown(
        "Se compararon cuatro modelos estadísticos (SES, Holt, Holt-Winters y SARIMA) y una **referencia ingenua estacional**, "
        "que simplemente repite el valor del mismo mes del año anterior. Todos se entrenaron con datos de 2016 a 2023 y se evaluaron en 2024. "
        "**Menor error es mejor.**")
    st.info(textos["destacado"])
    col_a, col_b, col_c = st.columns(3)
    col_a.altair_chart(gr.barras_metrica(comp, "MAE", "MAE (puntos porcentuales)"), width="stretch")
    col_b.altair_chart(gr.barras_metrica(comp, "RMSE", "RMSE (puntos porcentuales)"), width="stretch")
    col_c.altair_chart(gr.barras_metrica(comp, "MAPE", "MAPE (%)"), width="stretch")
    st.caption("Azul: modelo elegido (SARIMA). Gris oscuro: referencia ingenua estacional. Gris claro: los otros modelos.")
    st.markdown(textos["comparacion"])
    st.markdown("#### ¿El resultado de 2024 es estable? Validación de origen móvil")
    mo = d.intervalos["modelos_origen_movil"]
    mo = mo[mo["meses"] == "sin meses COVID"].set_index("modelo").loc[list(cg.FAMILIAS)]
    mejor = mo["RMSE"].idxmin()
    st.markdown(
        "Con **un solo año** de prueba el ganador puede cambiar. Se repitió la comparación con 17 orígenes de pronóstico (2018-2022, a 12 meses, sin los meses de COVID; "
        f"nunca se usó 2024). **Aquí el menor RMSE es de {mejor}** ({mo.loc[mejor, 'RMSE']:.2f} frente a {mo.loc['SARIMA', 'RMSE']:.2f} del SARIMA); el SARIMA tiene el menor MAE. "
        "El modelo publicado sigue siendo el elegido con la regla fijada de antemano (menor RMSE en 2024), pero **la elección no es firme**.")
    st.dataframe(mo[["MAE", "RMSE", "MAPE_pct"]].rename(index=cg.NOMBRES, columns={"MAPE_pct": "MAPE (%)"}).reset_index().rename(columns={"modelo": "Modelo"}),
                 hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.2f") for c in ["MAE", "RMSE", "MAPE (%)"]})
    tabla = comp[["modelo", "MAE", "RMSE", "MAPE", "sesgo_medio"]].rename(columns={
        "modelo": "Modelo", "MAE": "MAE (pp)", "RMSE": "RMSE (pp)", "MAPE": "MAPE (%)", "sesgo_medio": "Sesgo medio (pp)"})
    st.dataframe(tabla, hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.2f") for c in tabla.columns if c != "Modelo"})
    st.markdown("**Proyección de 2024 por modelo.** Elija qué modelos comparar con lo observado.")
    nombres = {f: cg.NOMBRES[f] for f in (*cg.FAMILIAS, cg.FAMILIA_REFERENCIA)}
    elegidos = st.multiselect("Modelos", options=list(nombres), default=["SARIMA", cg.FAMILIA_REFERENCIA], format_func=lambda f: nombres[f])
    if elegidos:
        observado = retro[["fecha", "mes_texto", "observado"]]
        st.altair_chart(gr.grafica_modelos_2024(por_modelo, observado, elegidos), width="stretch")
    else:
        st.info("Seleccione al menos un modelo para ver su proyección.")
    with st.expander("Qué significan MAE, RMSE y MAPE"):
        st.markdown(
            "- **MAE**: el error promedio, en puntos porcentuales de ocupación.\n"
            "- **RMSE**: parecido al MAE, pero castiga más los errores grandes.\n"
            "- **MAPE**: el error promedio como porcentaje del valor real.")

# ------------------------------------------------------------------ Proyección 2025
with tab_2025:
    st.subheader("Proyección histórica para 2025")
    st.warning(
        "**Esto es una proyección histórica, no un pronóstico vigente.** Se calculó con la información disponible hasta diciembre de 2024. "
        "La fuente de datos no incluye valores observados de 2025, por lo que esta proyección no puede compararse con valores observados.", icon=None)
    st.altair_chart(gr.grafica_proyeccion(oro, proy), width="stretch")
    st.caption("Línea negra: ocupación observada en 2023 y 2024. Línea morada discontinua: proyección del SARIMA para 2025. Franja morada: intervalo de predicción del 95 %.")
    st.markdown(textos["proyeccion_2025"])
    st.dataframe(
        proy[["mes_texto", "media", "li", "ls"]].rename(columns={"mes_texto": "Mes", "media": "Proyección (%)", "li": "Límite inferior 95 % (%)", "ls": "Límite superior 95 % (%)"}),
        hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.1f") for c in ["Proyección (%)", "Límite inferior 95 % (%)", "Límite superior 95 % (%)"]})

    st.markdown("**2026 y 2027.** Con datos hasta diciembre de 2024, la franja se ensancha con el horizonte (en diciembre de 2027 ya abarca más de 60 puntos porcentuales): "
                "es lo que el modelo puede decir sin información posterior, **no un pronóstico vigente**. No hay datos oficiales de 2025 en adelante en la fuente utilizada.")
    seccion_sin_normalidad(d.intervalos["proyeccion"], False, "Proyección histórica 2025–2027 con ambos intervalos")

# ------------------------------------------------------------------ Mapa multivariado (E3)
with tab_multi:
    st.subheader("Mapa de los centros de playa: ¿en qué se parecen y en qué se distinguen?")
    try:
        mv = cg.cargar_multivariado()
    except cg.ErrorDatos as error:
        mv = None
        st.info(f"El mapa multivariado no está disponible: {error}")
    if mv is not None:
        tm = cg.textos_multivariado(mv)
        comp = mv["componentes"]["componentes"]
        res = mv["resumen"]
        st.info(
            "**Qué muestra.** Cada punto es un centro turístico de playa en un año (19 centros, 2016 a 2024, 171 puntos), descrito a la vez por siete variables "
            "(ocupación, estadía, llegadas por cuarto, proporción de no residentes, densidad, tamaño de la oferta y estacionalidad) resumidas en **dos ejes**. "
            "Dos puntos cercanos son centros-año con perfiles parecidos; dos puntos lejanos, perfiles distintos. Los ejes no tienen unidades. "
            f"Los dos ejes conservan **{tm['varianza']}** de la variación total: el resto no se ve en este plano.", icon=None)
        vista = st.radio("Qué dibujar", ["Promedio de cada centro (19 puntos)", "Cada centro y año (171 puntos)"], horizontal=True, key="vista_multivariado")
        por_centro = vista.startswith("Promedio")
        st.altair_chart(gr.mapa_multivariado(mv["puntajes"], mv["centros"], por_centro, tm["eje_x"], tm["eje_y"]), width="stretch")
        st.caption("Colores y formas: tipo de centro definido en E0 (Integralmente Planeados, 5 centros; Tradicionales, 7; Otros, 7). "
                   "Las cruces marcan el promedio de cada tipo. Las líneas punteadas son el promedio de todos los centros (cero en cada eje). "
                   "Fuente: Base70 de DataTur (SECTUR). Archivos del laboratorio versionados; el tablero no recalcula nada.")
        st.markdown("#### Cómo leer los ejes")
        for k in ("PC1", "PC2"):
            st.markdown(f"- **Eje horizontal, {comp[k]['nombre']}**" if k == "PC1" else f"- **Eje vertical, {comp[k]['nombre']}**")
            st.markdown(f"  {comp[k]['lectura']}")
        st.markdown("#### Qué concluir, y con qué cautela")
        st.markdown(
            f"- **Comparación entre tipos.** {tm['veredicto']} Con solo 5, 7 y 7 centros la prueba tiene poca capacidad para detectar "
            "diferencias; **no encontrar diferencia no demuestra que no la haya**.\n"
            "- **Los años de un mismo centro no son independientes**, por eso la comparación entre tipos se hizo con el promedio de cada centro y con una "
            "prueba de permutación a nivel de centro. Una prueba que tratara los 171 puntos como independientes saldría «muy significativa», pero sería engañosa.\n"
            f"- **Normalidad:** {'los datos no son normales (prueba de Mardia)' if res['mardia_rechaza_normalidad'] else 'la prueba de Mardia no rechaza la normalidad'}; "
            "las pruebas basadas en normalidad son aproximadas y la de permutación no la necesita.\n"
            f"- **Los dos años de COVID (2020 y 2021) están incluidos**; en una prueba aparte sin esos años la conclusión no cambia ({'significativa' if mv['manova']['sensibilidad_sin_covid_medias_por_centro_n19']['p_pillai'] < 0.05 else 'no significativa'}).\n"
            "- Los centros con rasgos propios (por ejemplo, de oferta muy grande o muy estacional) pueden verse aislados en el mapa sin que eso defina un tipo.")
        with st.expander("Ver las cargas de cada variable en los dos ejes"):
            etiquetas = {k: v for k, v in res["variables"].items()}
            t = mv["cargas"][["variable", "PC1", "PC2"]].assign(variable=lambda x: x["variable"].map(etiquetas)).rename(
                columns={"variable": "Variable", "PC1": "Eje horizontal", "PC2": "Eje vertical"})
            st.dataframe(t, hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.2f") for c in ("Eje horizontal", "Eje vertical")})
            st.caption("Carga = correlación de la variable con el eje (de −1 a 1). Cargas altas en valor absoluto son las que definen el eje.")

# ------------------------------------------------------------------ Cómo leerlo
with tab_leer:
    st.subheader("Cómo leer este tablero")
    st.markdown(textos["historia"])
    st.markdown(textos["intervalo"])
    st.markdown(textos["resultado_2024"])
    st.markdown(textos["comparacion"])
    st.markdown(textos["proyeccion_2025"])
    st.markdown("**Limitaciones**")
    st.markdown("\n".join(f"- {t}" for t in cg.LIMITACIONES))

# ------------------------------------------------------------------ Mapa de oferta (E2)
with tab_mapa:
    mp = d.mapa
    ficha = mp["ficha"]
    st.subheader("Oferta de hospedaje por AGEB, Manzanillo")
    st.info(
        "**Qué muestra.** Cuántos establecimientos del subsector 721 (alojamiento temporal) registra el DENUE del INEGI en cada AGEB "
        "(área geoestadística básica) de Manzanillo. **Es oferta registrada, no ocupación hotelera ni demanda.** Una AGEB con más "
        "establecimientos no tiene necesariamente más huéspedes. Las AGEB con 1 o 2 establecimientos, y algunas AGEB adicionales (supresión complementaria que evita deducir esos conteos por diferencia con el total), no muestran el conteo exacto sino su rango.", icon=None)
    fr = mp.get("frescura") or {}
    if fr.get("vigente") is False:
        st.warning(f"**Mapa desactualizado.** {fr['mensaje']}")
    st.altair_chart(_grafica_mapa_oferta(ficha["sha256_csv"]), width="stretch")
    m1, m2, m3 = st.columns(3)
    m1.metric("Establecimientos ubicados", f"{ficha['establecimientos_con_ageb']} de {ficha['establecimientos_en_plata']}")
    m2.metric("AGEB con establecimientos", f"{ficha['agebs_con_establecimientos']} de {ficha['filas']}")
    m3.metric("Fecha de referencia", ficha["fecha_referencia"])
    st.caption(
        f"Fuentes: establecimientos, captura del DENUE del {ficha['fecha_referencia']} (INEGI); polígonos, Marco Geoestadístico, Censo de Población y Vivienda 2020 (INEGI). "
        "Unión espacial propia (punto dentro de polígono, GeoPandas); el agregado no incluye nombres ni coordenadas de establecimientos. "
        "No es un producto del INEGI ni está avalado por él. El mapa se centra en la zona urbana de Manzanillo; el municipio incluye además AGEB rurales y las islas oceánicas, fuera de este encuadre.")
    with st.expander("Ver la tabla por AGEB"):
        t = mp["agebs"][["cve_ageb", "tipo_ageb", "rango", "n_establecimientos", "area_km2"]].rename(columns={
            "cve_ageb": "AGEB", "tipo_ageb": "Tipo", "rango": "Rango", "n_establecimientos": "Establecimientos", "area_km2": "Área (km²)"})
        st.dataframe(t[t["Rango"] != "0"], hide_index=True)

# ------------------------------------------------------------------ Fuentes y datos
with tab_fuentes:
    st.subheader("Fuentes de datos y cobertura")
    meta, ej = d.meta_oro, d.ejecucion
    st.markdown(
        "| Elemento | Detalle |\n|---|---|\n"
        "| **Fuente de los datos** | DataTur, Secretaría de Turismo (SECTUR): *Ocupación hotelera en los 70 destinos principales monitoreados* |\n"
        "| **Licencia** | Creative Commons Atribución 4.0 (CC BY 4.0) |\n"
        f"| **Cobertura temporal** | {meta['periodo_min']} a {meta['periodo_max']} ({meta['filas']} meses) |\n"
        "| **Cobertura geográfica y de categorías** | Manzanillo; hoteles de 2 a 5 estrellas en conjunto |\n"
        "| **Variable** | Ocupación (%): cuartos ocupados entre cuartos disponibles, calculada con sumas del conjunto (no un promedio de porcentajes) |\n"
        f"| **Resultados generados** | {generacion} |\n"
        f"| **Modelo elegido** | {d.resumen['elegido']['especificacion']}, seleccionado por menor RMSE en 2024 entre los modelos cuyos residuos no muestran autocorrelación |\n"
        f"| **Entrenamiento y prueba** | Entrenamiento 2016-01 a 2023-12 (96 meses); prueba 2024-01 a 2024-12 (12 meses); la proyección de 2025 usa 2016-01 a 2024-12 |\n"
        f"| **Versión del contrato de datos** | {meta['version_contrato']} |\n"
        f"| **Software de los resultados** | Python {ej['versiones']['python']}, statsmodels {ej['versiones']['statsmodels']} |")
    st.markdown("**Atribución.** " + meta["atribucion"].split(", licencia")[0] + ". Los datos se redistribuyen con la misma licencia (CC BY 4.0), "
                "agregados por mes y sin información de establecimientos individuales.")
    st.markdown("#### Calidad de la captura")
    try:
        cap = cg.cargar_calidad_captura()
    except cg.ErrorDatos as error:
        cap = None
        st.info(f"La calidad de la captura no está disponible: {error}")
    if cap is not None:
        ac, so, ve = cap["acumulada"], cap["solo_bitacora"], cap["ventana"]
        q1, q2, q3 = st.columns(3)
        q1.markdown(f"**Disponibilidad conciliada, acumulada**  \n{100 * ac['tasa']:.2f} % ({ac['exitos']} de {ac['validas']} ejecuciones)")
        q2.markdown(f"**Solo la bitácora (incompleta)**  \n{100 * so['tasa']:.2f} % ({so['exitos']} de {so['validas']} ejecuciones)")
        q3.markdown(f"**Últimos {ve['dias']} días ({ve['desde']} a {ve['hasta']})**  \n{100 * ve['tasa']:.2f} % ({ve['exitos']} de {ve['validas']} ejecuciones)")
        objetivo = f"{100 * cap['objetivo']:.0f} %"
        if ac["cumple"] and ve["cumple"]:
            st.success(f"Objetivo de disponibilidad de {objetivo}: CUMPLIDO.")
        else:
            st.warning(f"Objetivo de disponibilidad de {objetivo}: **NO CUMPLIDO** (acumulada conciliada, {100 * ac['tasa']:.2f} %; últimos {ve['dias']} días, {100 * ve['tasa']:.2f} %).")
        pr = cap["posterior_a_la_reparacion"]
        st.markdown(
            f"**Posterior a la reparación** (desde {pr['desde'][:10]}, **medida aparte, no sustituye a la histórica**): "
            + (f"{pr['exitos']} de {pr['validas']} ejecuciones exitosas. Muestra insuficiente para concluir." if pr["validas"] else "sin ejecuciones todavía."))
        st.caption(
            f"La **bitácora sola** da una cifra más alta porque no registra {cap['fallos_sin_registro']} ejecuciones que fallaron antes de que la captura escribiera su resultado; "
            f"por eso se concilia con la lista real de ejecuciones del servicio de automatización (instantánea consultada el {cap['consultado_el']}). "
            "El cálculo no usa la hora actual: la ventana termina en el último día con ejecuciones registradas.")
        proyeccion = _proyeccion(HUELLA)
        if proyeccion is None:
            st.caption("La proyección de recuperación no está disponible (faltan los registros de la captura).")
        else:
            fecha_p = proyeccion.get("fecha_cumplimiento_escenario")
            st.markdown("**Proyección de recuperación (ventana de 14 días): ESCENARIO, NO un resultado**")
            st.warning(
                f"Esta fecha **no es un resultado**: es aritmética sobre el escenario «{proyeccion.get('escenario', '')}». "
                + (f"Bajo ese supuesto, la ventana de 14 días llegaría a 95 % el **{fecha_p}**. " if fecha_p else "Bajo ese supuesto no se llega a 95 % en el horizonte calculado. ")
                + "Un solo fallo nuevo la retrasa 14 días desde ese fallo. El criterio sigue NO CUMPLIDO hasta que ocurran las capturas programadas.")
            st.dataframe(
                [{"Fecha": f["fecha"], "Tipo": f["tipo"], "Ejecuciones válidas en la ventana": f["ejecuciones_validas"], "Éxitos": f["exitos"],
                  "Fallos": f["fallos"], "Tasa": "—" if f["tasa"] is None else f"{100 * f['tasa']:.2f} %"} for f in proyeccion["tabla"]],
                hide_index=True)
            st.caption(f"REAL = datos observados hasta {proyeccion.get('corte')}; ESCENARIO = supuesto, aún no ocurrido. Calculada con la bitácora real en cada carga (`pipeline.sello`, el mismo cálculo que la plataforma web).")

    with st.expander("Qué archivos lee este tablero"):
        st.markdown(
            "- `data/oro/manzanillo_ocupacion_mensual.csv` y su ficha `.meta.json` (capa oro)\n"
            "- `laboratorio/pronosticos/resultados/`: `comparacion_modelos_2024.csv`, `pronosticos_2024_por_modelo.csv`, "
            "`pronostico_modelo_elegido.csv`, `resumen.json` y `ejecucion.json`\n\n"
            "El tablero **no** reentrena modelos, no ejecuta el procesamiento de datos, no consulta servicios externos y no muestra establecimientos individuales (solo conteos por AGEB).\n\n"
            "Mapa de oferta: `data/oro/manzanillo_oferta_ageb.csv` y `data/oro/manzanillo_ageb_poligonos.geojson`, con sus fichas.\n\n"
            "Mapa multivariado: `laboratorio/multivariado/resultados/` (puntajes, cargas, varianza, MANOVA y Mardia). "
            "Calidad de la captura: `calidad/bitacora_capturas.jsonl` y `calidad/ejecuciones_actions.json`.")

st.divider()
st.caption("Observatorio de Ocupación Hotelera de Colima — Manzanillo · Proyecto Integrador Trusted Data Lab · Entrega E1 · Los modelos son estadísticos y las proyecciones no son datos observados.")
