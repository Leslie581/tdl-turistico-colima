// Constructor de las diapositivas del pitch de E4 (fuente editable).
// Genera docs/E4/presentacion/diapositivas-e4.pptx con gráficas nativas (editables en PowerPoint)
// a partir de los datos reales del repositorio. Uso (desde la raíz del repositorio):
//   npm install --no-save pptxgenjs   (o NODE_PATH apuntando a una instalación existente)
//   node docs/E4/presentacion/construir.js
// El PDF se exporta después con PowerPoint (ver README.md de esta carpeta).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const RAIZ = path.resolve(__dirname, "..", "..", "..");
const R = (...p) => path.join(RAIZ, ...p);
const leer = (p) => JSON.parse(fs.readFileSync(R(p), "utf-8"));

// ---------- Datos reales ----------
const comp = leer("web/public/data/comparador.json");
const hall = leer("laboratorio/hallazgos/resultados/hallazgos.json");
const cal = leer("web/public/data/calidad.json");
const i2024 = comp.anios.indexOf(2024);
const NOMBRES = {
  "nuevo-nayarit": "Nuevo Nayarit", "riviera-maya": "Riviera Maya", "cancun": "Cancún", "los-cabos": "Los Cabos",
  "puerto-vallarta": "Puerto Vallarta", "la-paz": "La Paz", "bahias-de-huatulco": "Huatulco", "mazatlan": "Mazatlán",
  "ixtapa-zihuatanejo": "Ixtapa-Zihuatanejo", "veracruz-boca-del-rio": "Veracruz-Boca del Río", "manzanillo": "Manzanillo",
  "cozumel": "Cozumel", "isla-mujeres": "Isla Mujeres", "puerto-escondido": "Puerto Escondido", "loreto": "Loreto",
  "playas-de-rosarito": "Playas de Rosarito", "tonala-puerto-arista": "Tonalá-Puerto Arista", "acapulco": "Acapulco",
  "san-felipe": "San Felipe",
};
const playa = Object.entries(comp.destinos)
  .filter(([, v]) => v.ranking_playa[i2024] !== null)
  .map(([k, v]) => ({ k, n: NOMBRES[k] || k, o: v.ocupacion_pct[i2024] }))
  .sort((a, b) => a.o - b.o); // ascendente: en barras horizontales el mayor queda arriba
const man = comp.destinos.manzanillo;
const perfil = hall.h3_estacionalidad.perfil_2022_2024_pct;
const meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];
const perfilV = meses.map((_, i) => +perfil[String(i + 1)].toFixed(1));
const promedio = +(perfilV.reduce((a, b) => a + b, 0) / 12).toFixed(2);
const seg = cal.seguimiento_sello;
const v14 = cal.disponibilidad.ventana_14_dias;
const pct = (x) => (x * 100).toFixed(2).replace(/\.?0+$/, "") + " %";

// ---------- Paleta ----------
const HEX = { azul: "103B56", turquesa: "078B95", arena: "E9DCC6", rojo: "C0392B", ambar: "D68910", gris: "5D6D7E", rejilla: "D5DBDF", claro: "F3F6F8" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.title = "Observatorio Turístico Colima-Manzanillo: pitch de E4";
pres.author = "Leslie Valadez Macías y Eimy Melissa Urbina Meza";
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
// Colores en hexadecimal (paleta del producto) para que el archivo no dependa de un tema externo.
const C = { text1: "1B2631", text2: "103B56", background1: "FFFFFF", background2: "F3F6F8", accent2: "078B95", accent4: "C0392B", accent5: "D68910", accent6: "5D6D7E" };

pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "titulo", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 1.0, fontSize: 34, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Observatorio Turístico Colima-Manzanillo · E4 · leslie581.github.io/tdl-turistico-colima", options: { x: 0.6, y: 7.0, w: 9.5, h: 0.3, fontSize: 11, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 11, color: "5D6D7E", align: "right" },
});
pres.defineSlideMaster({ title: "PORTADA", background: { color: "FFFFFF" } });

const texto = (s, t, o) => s.addText(t, Object.assign({ isTextBox: true, margin: 0, fontSize: 18, color: C.text1, valign: "top" }, o));
const fuente = (s, t) => texto(s, t, { x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 11, color: C.accent6, objectName: "Fuente" });
const titulo = (s, t) => s.addText(t, { placeholder: "titulo" });
const cifra = (s, x, y, w, grande, chica, color) => {
  texto(s, grande, { x, y, w, h: 0.95, fontSize: 48, bold: true, color: color || C.accent2, objectName: "Cifra" });
  texto(s, chica, { x, y: y + 0.95, w, h: 0.75, fontSize: 16, color: C.text1, objectName: "Pie de cifra" });
};
const circulo = (s, x, y, n, color) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.62, h: 0.62, fill: { color: color || C.accent2 }, line: { type: "none" }, objectName: "Marca" });
  texto(s, String(n), { x, y, w: 0.62, h: 0.62, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle" });
};
const tarjeta = (s, x, y, w, h, fill) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill || C.background2 }, line: { type: "none" }, objectName: "Tarjeta" });
const ejes = () => ({
  catAxisLabelColor: "5D6D7E", valAxisLabelColor: "5D6D7E", catAxisLabelFontSize: 13, valAxisLabelFontSize: 12,
  catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", dataLabelFontFace: "Calibri",
  valGridLine: { color: HEX.rejilla, size: 0.75 }, catGridLine: { style: "none" },
});

// ---------- 1. Problemática y cliente ----------
pres.addSection({ title: "Problema y propuesta" });
let s = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Problema y propuesta" });
s.addImage({ path: R("docs/E4/presentacion/img/bahia-santiago.jpg"), x: 0, y: 0, w: 13.333, h: 4.18, altText: "Bahía de Santiago, Manzanillo" });
texto(s, "Foto: Ale Ramos M, Wikimedia Commons, CC BY-SA 4.0 (recortada)", { x: 8.3, y: 3.85, w: 4.85, h: 0.28, fontSize: 10, color: C.background1, align: "right" });
texto(s, "¿Cuándo y cuánto se llena Manzanillo?", { x: 0.6, y: 4.45, w: 12.1, h: 0.85, fontSize: 40, bold: true, color: C.text2 });
texto(s, "Hoteleros, asociación hotelera y dependencia de turismo planean personal, compras y promociones sin una referencia oficial y verificable de la ocupación del destino", { x: 0.6, y: 5.3, w: 11.6, h: 0.9, fontSize: 20, color: C.text1 });
texto(s, "Observatorio Turístico Colima-Manzanillo · Leslie Valadez Macías y Eimy Melissa Urbina Meza · Trusted Data Lab, E4", { x: 0.6, y: 6.55, w: 12.1, h: 0.4, fontSize: 14, color: C.accent6 });
s.addNotes("0:00-0:30 (A). Quién decide y qué decide. Promesa: tres preguntas con evidencia: de dónde salen los datos, cómo sabemos que es cierto y por qué confiar.");

// ---------- 2. Propuesta de valor ----------
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Problema y propuesta" });
titulo(s, "Datos oficiales convertidos en decisiones, con calidad visible");
[
  ["Ocupación oficial comparada", "DataTur (SECTUR): 64 centros turísticos, mensual 2016-2024"],
  ["Pronóstico con su margen", "Siempre rotulado como pronóstico histórico"],
  ["Oferta en el territorio", "DENUE (INEGI) capturado dos veces al día, por AGEB"],
  ["Calidad medida y publicada", "Incluida la que no se cumple"],
].forEach(([a, b], i) => {
  const y = 1.65 + i * 1.18;
  circulo(s, 0.6, y, i + 1);
  texto(s, a, { x: 1.4, y: y - 0.05, w: 4.6, h: 0.45, fontSize: 20, bold: true, color: C.text2 });
  texto(s, b, { x: 1.4, y: y + 0.4, w: 4.6, h: 0.6, fontSize: 15, color: C.text1 });
});
s.addImage({ path: R("docs/reporte-final/figuras/react-comercial.jpg"), x: 6.35, y: 1.55, w: 6.4, h: 4.5, altText: "Plataforma publicada, panel comercial" });
texto(s, "Plataforma publicada (React, GitHub Pages) · respaldo en Streamlit", { x: 6.35, y: 6.1, w: 6.4, h: 0.35, fontSize: 12, color: C.accent6 });
s.addNotes("0:30-0:55 (A). Qué obtiene el cliente: ocupación comparada, pronóstico con margen, oferta territorial y calidad visible. Captura real de la plataforma publicada.");

// ---------- 3. Arquitectura ----------
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Problema y propuesta" });
titulo(s, "Una cadena automática: de la fuente oficial a la plataforma");
const pasos = [
  ["Fuentes", "DataTur, DENUE, Anuario de Colima"],
  ["Captura", "GitHub Actions, 2 veces al día"],
  ["Puerta de calidad", "Rechazos a cuarentena con su motivo"],
  ["Bronce, plata, oro", "Más agregado por AGEB"],
  ["Publicación", "React (Pages) y Streamlit"],
];
pasos.forEach(([a, b], i) => {
  const x = 0.6 + i * 2.5;
  tarjeta(s, x, 2.0, 2.1, 2.3, i === 2 ? C.accent2 : C.background2);
  const col = i === 2 ? C.background1 : C.text2;
  texto(s, a, { x: x + 0.15, y: 2.2, w: 1.8, h: 0.8, fontSize: 20, bold: true, color: col });
  texto(s, b, { x: x + 0.15, y: 3.05, w: 1.8, h: 1.1, fontSize: 15, color: i === 2 ? C.background1 : C.text1 });
  if (i < 4) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.13, y: 2.95, w: 0.34, h: 0.4, fill: { color: C.accent6 }, line: { type: "none" }, objectName: "Flecha" });
});
cifra(s, 0.6, 4.75, 3.8, "2 al día", "capturas programadas del DENUE (07:17 y 13:17)");
cifra(s, 4.75, 4.75, 3.8, "4-dic", "cadena completa validada en producción");
cifra(s, 8.9, 4.75, 3.8, "0", "secretos expuestos (gitleaks en el CI)");
fuente(s, "Fuente: docs/E4/automatizacion-flujos.md; ejecuciones 47428923010, 47429270427 y 47429576803 de GitHub Actions");
s.addNotes("0:55-1:25 (A). Bronce intacto con su hash; lo rechazado va a cuarentena; si la puerta falla, no se publica. La cadena captura, actualizar-datos y web quedó validada en producción el 4-dic.");

// ---------- 4-6. Hallazgos ----------
pres.addSection({ title: "Hallazgos" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Hallazgos" });
titulo(s, "1 · Manzanillo está a media tabla entre los destinos de playa");
const esM = playa.map((d) => d.k === "manzanillo");
s.addChart(pres.charts.BAR, [
  { name: "Otros destinos de playa", labels: playa.map((d) => d.n), values: playa.map((d, i) => (esM[i] ? 0 : d.o)) },
  { name: "Manzanillo", labels: playa.map((d) => d.n), values: playa.map((d, i) => (esM[i] ? d.o : 0)) },
], Object.assign(ejes(), {
  x: 0.6, y: 1.45, w: 7.9, h: 5.15, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 40,
  chartColors: ["9FB3C1", HEX.turquesa], showLegend: false, catAxisLabelFontSize: 11,
  showValue: true, dataLabelPosition: "inEnd", dataLabelFormatCode: "0.0;;;", dataLabelColor: "FFFFFF", dataLabelFontSize: 10,
  valAxisMinVal: 0, valAxisMaxVal: 80, valAxisLabelFormatCode: "0", valAxisHidden: true,
  showTitle: true, title: "Ocupación hotelera 2024 (%), 19 destinos de playa", titleFontSize: 14, titleColor: "5D6D7E", titleFontFace: "Calibri",
}));
cifra(s, 9.0, 1.7, 3.7, "54.7 %", "ocupación de Manzanillo en 2024");
cifra(s, 9.0, 3.4, 3.7, `${man.ranking_playa[i2024]} de ${man.n_ranking_playa[i2024]}`, `entre destinos de playa; lugar ${man.ranking[i2024]} de ${man.n_ranking[i2024]} nacional (margen 24 a 32)`);
texto(s, "3.2 puntos bajo la mediana de playa (57.9 %); estable 2022-2024", { x: 9.0, y: 5.25, w: 3.7, h: 0.9, fontSize: 16, color: C.text1 });
fuente(s, "Fuente: DataTur Base70 (SECTUR, CC BY 4.0); web/public/data/comparador.json y laboratorio/hallazgos/resultados/hallazgos.json");
s.addNotes("1:25-1:50 (B). Lugar 30 de 63 con margen de 24 a 32: el lugar exacto no es preciso, la posición media sí. Qué no podemos decir: por qué, sin tarifas ni datos por hotel.");

s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Hallazgos" });
titulo(s, "2 · De los +8.3 puntos, 2.6 vienen de menos cuartos");
const h2 = hall.h2_recuperacion;
s.addChart(pres.charts.BAR, [{
  name: "Ocupación anual (%)",
  labels: ["2019", "2024 con la oferta de 2019", "2024 observado"],
  values: [h2.ocupacion_2019_pct, h2.ocupacion_2024_con_oferta_2019_pct, h2.ocupacion_2024_pct].map((v) => +v.toFixed(2)),
}], Object.assign(ejes(), {
  x: 0.6, y: 1.45, w: 7.4, h: 5.1, barDir: "col", barGapWidthPct: 60, chartColors: ["9FB3C1", HEX.arena, HEX.turquesa],
  invertedColors: ["9FB3C1", HEX.arena, HEX.turquesa], showLegend: false,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", dataLabelColor: "1B2631", dataLabelFontSize: 16,
  valAxisMinVal: 0, valAxisMaxVal: 60, valAxisHidden: true,
  showTitle: true, title: "Ocupación hotelera anual de Manzanillo (%)", titleFontSize: 14, titleColor: "5D6D7E", titleFontFace: "Calibri",
}));
cifra(s, 8.5, 1.7, 4.2, "+8.3 pp", "de 46.45 % (2019) a 54.72 % (2024); 8.27 sin redondear");
cifra(s, 8.5, 3.4, 4.2, "+12.2 %", "cuartos ocupados; los disponibles bajaron 4.8 %");
texto(s, "Con la oferta de 2019, la ocupación de 2024 habría sido 52.1 %", { x: 8.5, y: 5.25, w: 4.2, h: 0.9, fontSize: 16, color: C.text1 });
fuente(s, "Fuente: DataTur Base70 (SECTUR, CC BY 4.0); laboratorio/hallazgos/resultados/hallazgos.json (h2)");
s.addNotes("1:50-2:15 (B). La demanda creció 12 %, pero parte del alza de la tasa viene de menos cuartos disponibles. No sabemos la causa (cierres o remodelaciones) con estos datos.");

s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Hallazgos" });
titulo(s, "3 · Septiembre es el valle predecible del año");
s.addChart(pres.charts.LINE, [
  { name: "Perfil mensual 2022-2024", labels: meses, values: perfilV },
  { name: `Promedio (${promedio.toFixed(1)} %)`, labels: meses, values: meses.map(() => promedio) },
], Object.assign(ejes(), {
  x: 0.6, y: 1.45, w: 8.1, h: 5.1, chartColors: [HEX.turquesa, HEX.gris], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 8,
  showLegend: true, legendPos: "b", legendFontSize: 13, legendColor: "5D6D7E", legendFontFace: "Calibri",
  valAxisMinVal: 40, valAxisMaxVal: 62, valAxisLabelFormatCode: "0", valAxisMajorUnit: 5,
  showTitle: true, title: "Ocupación hotelera de Manzanillo por mes, promedio 2022-2024 (%)", titleFontSize: 14, titleColor: "5D6D7E", titleFontFace: "Calibri",
}));
cifra(s, 9.2, 1.7, 3.5, "43.3 %", "septiembre, el mes más bajo");
cifra(s, 9.2, 3.4, 3.5, "−9.4 pp", "bajo el promedio; diciembre es el pico (59.9 %)");
texto(s, "Amplitud estacional: 16.5 puntos", { x: 9.2, y: 5.25, w: 3.5, h: 0.9, fontSize: 16, color: C.text1 });
fuente(s, "Fuente: DataTur Base70 (SECTUR, CC BY 4.0); laboratorio/hallazgos/resultados/hallazgos.json (h3)");
s.addNotes("2:15-2:40 (B). Patrón repetido 2022-2024: sirve para planear personal y promociones. Es observación hasta 2024, no predicción de 2026.");

// ---------- 7. Incertidumbre y limitaciones ----------
pres.addSection({ title: "Incertidumbre y demo" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Incertidumbre y demo" });
titulo(s, "Decimos cuánto sabemos y cuánto no");
s.addImage({ path: R("docs/E4/presentacion/img/pronostico-recorte.jpg"), x: 0.6, y: 1.5, w: 6.9, h: 3.61, altText: "Pronóstico histórico con franja de incertidumbre" });
texto(s, "Pronóstico histórico con datos hasta 2024 y su intervalo de 95 %", { x: 0.6, y: 5.15, w: 6.9, h: 0.35, fontSize: 12, color: C.accent6 });
cifra(s, 8.0, 1.5, 4.7, "2.64 vs 2.75", "error (RMSE, pp) del modelo frente al ingenuo: ventaja pequeña");
cifra(s, 8.0, 3.25, 4.7, "n = 19", "MANOVA: no se detecta diferencia, que no es lo mismo que «son iguales»");
tarjeta(s, 0.6, 5.65, 12.1, 0.85, C.background2);
texto(s, "No tenemos:  tarifas  ·  cuartos por establecimiento  ·  ocupación posterior a 2024", { x: 0.85, y: 5.65, w: 11.6, h: 0.85, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
s.addNotes("2:40-3:10 (B). Criterio de elección fijado antes de comparar; ventaja pequeña y se dice. MANOVA con 19 centros: poca potencia. Lo posterior a 2024 es pronóstico histórico, no observación.");

// ---------- 8. Demo ----------
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Incertidumbre y demo" });
titulo(s, "Demo: captura, puerta de calidad y publicación");
[
  ["Captura", "captura-diaria-denue en GitHub Actions"],
  ["Puerta de calidad", "Leídos, aceptados y rechazados a cuarentena"],
  ["Actualización", "actualizar-datos: plata, oro, AGEB y JSON"],
  ["Publicación", "web publica React; Streamlit lee los mismos datos"],
].forEach(([a, b], i) => {
  const x = 0.6 + i * 3.1;
  circulo(s, x, 1.75, i + 1);
  texto(s, a, { x, y: 2.55, w: 2.8, h: 0.5, fontSize: 22, bold: true, color: C.text2 });
  texto(s, b, { x, y: 3.1, w: 2.8, h: 1.0, fontSize: 16, color: C.text1 });
});
tarjeta(s, 0.6, 4.55, 12.1, 1.75, C.background2);
texto(s, "En vivo", { x: 0.9, y: 4.75, w: 5.5, h: 0.45, fontSize: 20, bold: true, color: C.accent2 });
texto(s, "Ejecución del día en Actions, bitácora y plataforma con la fecha de la última captura", { x: 0.9, y: 5.2, w: 5.5, h: 0.95, fontSize: 16, color: C.text1 });
texto(s, "Plan B", { x: 6.9, y: 4.75, w: 5.5, h: 0.45, fontSize: 20, bold: true, color: C.accent5 });
texto(s, "Video grabado del mismo flujo; si se usa, se dice", { x: 6.9, y: 5.2, w: 5.5, h: 0.95, fontSize: 16, color: C.text1 });
s.addNotes("3:10-5:25 (A conduce, B narra). Señal de entrada: «mostramos cómo llegan los datos». Una captura omitida_duplicada no es falla. Señal de salida a las 5:25 aunque la demo no termine.");

// ---------- 9. Modelo de negocio ----------
pres.addSection({ title: "Negocio y cierre" });
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Negocio y cierre" });
titulo(s, "Quién pagaría, cuánto cuesta operar y qué falta validar");
const cols = [
  ["Cliente y valor", "Asociación hotelera o dependencia de turismo: un reporte de tres hallazgos y el tablero, compartidos"],
  ["Costo de operar", "Infraestructura hoy: $0 (Actions, Pages, Streamlit, APIs abiertas). Costo real: tiempo humano de mantenimiento"],
  ["Precio (hipótesis)", "650 a 1,733 MXN al mes por cliente: 10 h/mes a 150-400 MXN/h, 30 % de margen, 3 clientes"],
];
cols.forEach(([a, b], i) => {
  const x = 0.6 + i * 4.1;
  tarjeta(s, x, 1.6, 3.8, 3.2, C.background2);
  texto(s, a, { x: x + 0.25, y: 1.8, w: 3.3, h: 0.5, fontSize: 22, bold: true, color: C.text2 });
  texto(s, b, { x: x + 0.25, y: 2.4, w: 3.3, h: 2.3, fontSize: 17, color: C.text1 });
});
texto(s, "SUPUESTOS · sin venta ni precio aceptado", { x: 0.6, y: 5.05, w: 12.1, h: 0.6, fontSize: 26, bold: true, color: C.accent4 });
texto(s, "Interés: la persona entrevistada en E0 vio una versión demo y quiere darle seguimiento (sin carta ni video). Pages no admite un servicio comercial: al venderlo hay que pagar alojamiento.", { x: 0.6, y: 5.65, w: 12.1, h: 0.9, fontSize: 16, color: C.text1 });
fuente(s, "Fuente: docs/E4/modelo-negocio.md §0, §4 y §5; encuesta de E0 (n = 10)");
s.addNotes("5:25-6:10 (B y A). Una frase de valor y una de lo que falta: preguntar a clientes reales cuánto vale su decisión. El precio sale de una fórmula con supuestos; no hay cliente validado.");

// ---------- 10. Resultados y cierre ----------
s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: "Negocio y cierre" });
titulo(s, "Resultado: un observatorio que muestra también lo que falla");
const crit = cal.criterios_sello.map((c) => ({ n: c.criterio, e: c.estado, m: c.medicion }));
crit.forEach((c, i) => {
  const y = 1.55 + i * 0.66;
  const col = c.e === "cumple" ? C.accent2 : c.e === "parcial" ? C.accent5 : C.accent4;
  s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.1, w: 0.36, h: 0.36, fill: { color: col }, line: { type: "none" }, objectName: "Semáforo" });
  const med = c.n.startsWith("Disponibilidad") ? `${pct(v14.tasa)} en 14 días (objetivo 95 %)` : c.m.split(";")[0];
  texto(s, [{ text: c.n.replace(" (ISO/IEC 25012)", "") + ": ", options: { bold: true, color: C.text2 } }, { text: med }], { x: 1.15, y, w: 6.6, h: 0.56, fontSize: 15, valign: "middle" });
});
cifra(s, 8.3, 1.55, 4.4, pct(seg.acumulada.tasa), `disponibilidad acumulada (${seg.acumulada.exitos} de ${seg.acumulada.validas}); 5 de 7 días desde la reparación`, C.accent4);
texto(s, "Sello TDL no obtenido · corte 4-dic", { x: 8.3, y: 3.45, w: 4.4, h: 0.9, fontSize: 22, bold: true, color: C.accent4 });
texto(s, "El 14-dic es un escenario si la captura corre cada día, no un resultado", { x: 8.3, y: 4.3, w: 4.4, h: 0.9, fontSize: 15, color: C.text1 });
tarjeta(s, 0.6, 5.65, 12.1, 0.85, C.text2);
texto(s, "Datos oficiales, cadena automática validada en producción y calidad publicada: listo para crecer con clientes reales", { x: 0.85, y: 5.65, w: 11.6, h: 0.85, fontSize: 19, bold: true, color: C.background1, valign: "middle" });
fuente(s, "Fuente: web/public/data/calidad.json (seguimiento del Sello, corte 2026-12-04); docs/E3/solicitud-sello-tdl.md");
s.addNotes("6:10-7:00 (A y B). Seis criterios: cuatro en verde, reproducibilidad parcial, disponibilidad en rojo por siete capturas perdidas por un defecto nuestro, ya corregido. Frase final: qué se lleva el cliente. Se corta al minuto 7.");

const SALIDA = R("docs/E4/presentacion/diapositivas-e4.pptx");
// pptxgenjs guarda entradas de carpeta en el ZIP; se quitan para que el archivo abra bien en servicios en la nube.
const JSZip = require("jszip");
pres.write({ outputType: "nodebuffer" }).then(async (buf) => {
  const zin = await JSZip.loadAsync(buf);
  const zout = new JSZip();
  for (const [nombre, e] of Object.entries(zin.files)) if (!e.dir) zout.file(nombre, await e.async("nodebuffer"), { createFolders: false });
  fs.writeFileSync(SALIDA, await zout.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("Escrito:", SALIDA);
});
