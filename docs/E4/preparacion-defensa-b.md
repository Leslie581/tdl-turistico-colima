# Preparación para la defensa individual y las preguntas cruzadas

Respuestas cortas con su evidencia. Apréndete el razonamiento, no el texto.

## Análisis Estadístico
1. **¿Por qué SARIMA y no el método ingenuo, si este gana en MAE?**
   - El criterio se fijó antes de comparar: menor RMSE en 2024 (2.64 frente a 2.75) y residuos sin autocorrelación (Ljung-Box p = 0.273 y 0.685).
   - Se reporta que no gana en MAE (2.38 frente a 2.20) ni en MAPE. Con 12 meses de prueba, el orden entre modelos puede cambiar.
   - Evidencia: `docs/E1/pronostico.md` §4 y §5.
2. **¿Los residuos no son normales: los intervalos sirven?**
   - Jarque-Bera rechaza la normalidad por tres meses extremos (2020-04, 2017-04 y 2021-07). Por eso se agregaron intervalos bootstrap, que no suponen normalidad.
   - El bootstrap no mejora la cobertura, pero quita ese supuesto.
3. **¿Qué es la indicadora de COVID?**
   - Una variable exógena para 2020-03 a 2021-06, para que esa caída no deforme la estacionalidad.
   - Se construyó sin fuga de información.
4. **¿Por qué el pronóstico de 2025 no es una predicción?**
   - Se entrenó con datos hasta 2024-12 y no conoce nada posterior.
   - Es un pronóstico histórico y así se rotula en todo el proyecto.
5. **El 2³ no salió significativo. ¿Fracasó?**
   - No. El diseño solo detectaba efectos mayores de 2.42 s (3.34 s con 80 % de potencia): un resultado no significativo no prueba que no haya efecto.
   - La confirmación fijada de antemano (T8 frente a T1, 12 corridas) mostró una mejora de 36.8 % (IC 95 % [0.51, 7.19] s, Welch p = 0.0143).
6. **Supuestos del 2³.**
   - Normalidad sin indicios en contra (Shapiro p = 0.994, con poca potencia por 7 gl).
   - La varianza difiere entre los niveles de procesos (Brown-Forsythe p = 0.0008). Se trató con log(t), MCP y una prueba de permutación dentro de bloques; nada resulta significativo.
   - Es el error R1 del reporte, que yo detecté.
7. **¿Por qué bloques?**
   - Cada día era una fuente de variación (carga de la máquina). El bloque la separa del error.
   - La homogeneidad por bloque no se puede probar, porque los residuos de un bloque son los del otro con el signo cambiado.
8. **Interacción del 3×2.**
   - Carga × procesos: p = 0.0002, η² parcial = 0.67.
   - Los efectos principales no se interpretan solos: 4 procesos son más lentos con carga 1× y 5× y empatan con 10×.
   - Se leyó con efectos simples y corrección de Holm, y es robusta con log(t) y HC3.
9. **¿Completo o fraccionado?**
   - El 2⁴⁻¹ con D = ABC usa la mitad de las corridas (resolución IV): los efectos principales quedan confundidos solo con interacciones triples, y las dobles se confunden entre sí.
   - Conviene si se suponen despreciables las interacciones de orden alto.
10. **¿Qué resume el PCA?**
    - 7 variables estandarizadas en 171 centro-año. PC1 explica 42.7 % (dominada por la ocupación, con carga de 0.81; revisa en `docs/E3/multivariado.md` §3 el nombre de negocio de cada componente) y PC2 25.4 % (rotación de llegadas y estabilidad estacional); juntos, 68.1 %.
    - Se estandarizó porque las unidades son distintas.
11. **¿Por qué la MANOVA usa 19 y no 171 observaciones?**
    - Los 9 años de un mismo centro no son independientes: usar las 171 filas sería pseudorreplicación y daría una p falsamente pequeña (la ingenua da p ≈ 5e-14).
    - Con las 19 medias: Wilks 0.434, p = 0.150, y permutación p = 0.151.
    - No se detecta diferencia entre subtipos, pero eso no prueba que sean iguales, porque la potencia es baja.
12. **Supuestos de la MANOVA.**
    - Mardia rechaza la normalidad en las 171 filas y no la rechaza en los residuos de las 19 medias, con poca potencia.
    - La M de Box no es fiable con 5 a 7 centros por grupo; por eso se confirma con permutación.
13. **Los tres hallazgos de inteligencia.**
    - **H1:** 54.7 %, lugar 30 de 63 (IC 24 a 32).
    - **H2:** +8.3 pp desde 2019, de los que 2.6 pp se deben a la menor oferta: la oferta bajó 4.8 % y los cuartos ocupados subieron 12.1 %.
    - **H3:** septiembre es el valle, con 43.3 %, 9.4 pp bajo el promedio, y fue el mínimo en 6 de 7 años sin COVID.
    - Todos usan datos observados hasta 2024 con intervalo por remuestreo.

## Calidad en los Sistemas de Información
14. **¿Por qué no se obtuvo el Sello?**
    - Disponibilidad de 43.75 % en 14 días (7 de 16) frente a 95 %, por capturas perdidas del 23 al 29 de noviembre.
    - El 14-dic es un escenario, no un resultado.
15. **¿Cómo se mide un defecto en el PSP?**
    - Con tipo, fase en que se introdujo y fase en que se eliminó; los minutos solo si son humanos y no duplicados.
    - Los tiempos se separan en cronometrados y estimados retrospectivamente, y el tiempo autónomo de la IA no se cuenta.
16. **¿Qué aporta la revisión recíproca?**
    - Detecta lo que la autora no ve. Ejemplos: el `confiable` engañoso de la M de Box (E3) y el pico de estacionalidad (E4).
    - El uso de IA no cuenta como revisión independiente.
17. **ISO/IEC 25010 frente a 25012.**
    - 25010 mide el producto: ocho características, una métrica por cada una.
    - 25012 mide los datos de la capa oro: completitud de 100 % y 108 de 108 periodos.
18. **Reproducibilidad.**
    - Tu clon limpio de `59b9ae0`: 628 pruebas y multivariado idéntico byte a byte. El oro iba una captura atrás, lo que se corrigió después.
    - Es parcial porque no lo verificó un tercero ajeno.

## Ingeniería de Datos (aunque no fue tu responsabilidad principal)
19. **Capas.**
    - **Bronce:** la respuesta intacta con su hash SHA-256; es el respaldo.
    - **Plata:** limpia y tipada, y se regenera.
    - **Oro:** agregados publicados.
    - La regla `leídos = aceptados + rechazados` y la cuarentena con motivo.
20. **Cadena automática.** `captura-diaria-denue` → `actualizar-datos` (`actualizar`, `agebs`, `web-datos` y `alerta`) → `web` (GitHub Pages). Si una puerta falla, se restaura la última publicación válida y se abre un issue.
21. **Privacidad.** Las celdas con menos de 3 establecimientos se publican como rango, con supresión complementaria (RNF-PRI-03). No se publican puntos ni nombres en los agregados.
22. **El defecto de `agebs` (PR #48).** El trabajo partía del commit del disparo y no de la punta de la rama, y fallaba en `git pull --rebase`. Se validó en producción el 4-dic.
23. **¿Por qué una plataforma estática?** Los datos cambian por lotes y son de solo lectura. Un servidor añadiría costo, superficie de ataque y un punto de falla.

## Plataforma y tu rediseño
24. **¿Por qué dos paneles?**
    - Públicos distintos: el comercial es para quien decide sin formación técnica y el analítico conserva toda la metodología.
    - Comparten datos y componentes; las oportunidades se rotulan como interpretación, no como certeza.
25. **¿Por qué quitaste las rayas del calendario de calor?**
    - La trama competía con el color, que es lo que codifica la ocupación.
    - Las celdas con color liso, borde entre ellas y resaltado al señalar se leen mejor; el número de cada celda sigue siendo un segundo canal.
