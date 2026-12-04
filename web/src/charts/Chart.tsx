import { useEffect, useRef } from 'react'
import { echarts, type EChartsCoreOption } from './echarts'
import { useTema } from '../lib/preferencias'
import { adaptarColores } from '../lib/tema'

interface Props {
  option: EChartsCoreOption
  /** Descripción textual de la gráfica para lectores de pantalla. */
  etiqueta: string
  alto?: number
}

/** Envoltorio mínimo de ECharts: crea la instancia, aplica la opción y se ajusta al ancho del contenedor. */
export function Chart({ option, etiqueta, alto = 320 }: Props) {
  const ref = useRef<HTMLDivElement>(null)
  const inst = useRef<ReturnType<typeof echarts.init> | null>(null)
  const tema = useTema()

  useEffect(() => {
    const el = ref.current
    if (!el) return
    // Al cambiar de tema se vuelve a crear la instancia con el tema de ECharts correspondiente;
    // el efecto siguiente (declarado después, corre después) le aplica la opción.
    const chart = echarts.init(el, tema === 'oscuro' ? 'colima-oscuro' : 'colima', { renderer: 'canvas' })
    inst.current = chart
    const ro = new ResizeObserver(() => chart.resize())
    ro.observe(el)
    return () => {
      ro.disconnect()
      chart.dispose()
      inst.current = null
    }
  }, [tema])

  useEffect(() => {
    inst.current?.setOption(adaptarColores(option, tema), true)
  }, [option, tema])

  return <div ref={ref} role="img" aria-label={etiqueta} style={{ height: alto, width: '100%' }} />
}
