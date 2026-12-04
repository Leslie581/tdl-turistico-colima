// ECharts con importación selectiva (solo los componentes que se usan) y tema de la marca.
import * as echarts from 'echarts/core'
import { BarChart, HeatmapChart, LineChart, ScatterChart } from 'echarts/charts'
import { AriaComponent, GridComponent, LegendComponent, MarkAreaComponent, MarkLineComponent, TooltipComponent, VisualMapComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { adaptarColores } from '../lib/tema'

echarts.use([BarChart, HeatmapChart, LineChart, ScatterChart, AriaComponent, GridComponent, LegendComponent, MarkAreaComponent, MarkLineComponent, TooltipComponent, VisualMapComponent, CanvasRenderer])

export const COLORES = {
  azul: '#103B56',
  turquesa: '#078B95',
  turquesaTexto: '#066A72',
  arena: '#E9DCC6',
  fondo: '#F7F9FC',
  texto: '#253746',
  textoSuave: '#4A5D6C',
  linea: '#CFD8E0',
  calido: '#B4530F', // acento cálido para pronóstico y alertas (contraste AA sobre fondo claro)
  gris: '#5B6F82',
  violeta: '#7A4E9E',
  verde: '#2E7D4F',
} as const

// Paleta de series. Cada serie lleva además un segundo canal no cromático (forma de símbolo y estilo de trazo).
export const PALETA = [COLORES.azul, COLORES.turquesa, COLORES.calido, COLORES.gris, COLORES.violeta, COLORES.verde]
export const SIMBOLOS = ['circle', 'rect', 'triangle', 'diamond', 'pin', 'arrow'] as const
export const TRAZOS = ['solid', 'dashed', 'dotted'] as const

const fuente = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'

const TEMA_CLARO = {
  color: PALETA,
  backgroundColor: 'transparent',
  textStyle: { fontFamily: fuente, color: COLORES.texto },
  title: { textStyle: { color: COLORES.azul } },
  legend: { textStyle: { color: COLORES.texto }, itemWidth: 22, itemHeight: 10 },
  tooltip: {
    backgroundColor: '#FFFFFF',
    borderColor: COLORES.linea,
    textStyle: { color: COLORES.texto, fontSize: 13 },
    extraCssText: 'box-shadow:0 4px 14px rgba(16,59,86,.18);max-width:min(320px,86vw);white-space:normal;',
  },
  categoryAxis: {
    axisLine: { lineStyle: { color: COLORES.gris } },
    axisTick: { lineStyle: { color: COLORES.gris } },
    axisLabel: { color: COLORES.textoSuave },
    splitLine: { show: false },
  },
  valueAxis: {
    axisLine: { show: false },
    axisLabel: { color: COLORES.textoSuave },
    nameTextStyle: { color: COLORES.textoSuave },
    splitLine: { lineStyle: { color: '#E3E9EE' } },
  },
  line: { symbolSize: 6, lineStyle: { width: 2.4 } },
  visualMap: { textStyle: { color: COLORES.textoSuave } },
}

// Mismo tema con los colores traducidos al modo oscuro (lib/tema.ts).
echarts.registerTheme('colima', TEMA_CLARO)
const temaOscuro = adaptarColores(TEMA_CLARO, 'oscuro')
// En fondo oscuro, los rótulos de barras y líneas van en texto claro y sin el contorno blanco que ECharts añade por omisión.
const rotuloOscuro = { color: '#E3EAF0', textBorderWidth: 0 }
echarts.registerTheme('colima-oscuro', { ...temaOscuro, bar: { label: rotuloOscuro }, line: { ...temaOscuro.line, label: rotuloOscuro }, scatter: { label: rotuloOscuro } })

export { echarts }
export type { EChartsCoreOption } from 'echarts/core'
