import { useEffect, useRef } from 'react'
import { echarts, type EChartsCoreOption } from './echarts'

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

  useEffect(() => {
    const el = ref.current
    if (!el) return
    const chart = echarts.init(el, 'colima', { renderer: 'canvas' })
    inst.current = chart
    const ro = new ResizeObserver(() => chart.resize())
    ro.observe(el)
    return () => {
      ro.disconnect()
      chart.dispose()
      inst.current = null
    }
  }, [])

  useEffect(() => {
    inst.current?.setOption(option, true)
  }, [option])

  return <div ref={ref} role="img" aria-label={etiqueta} style={{ height: alto, width: '100%' }} />
}
