import { describe, expect, it } from 'vitest'
import { adaptarColores, colorTema } from '../src/lib/tema'

describe('adaptarColores (modo oscuro de gráficas y mapa)', () => {
  const formatter = (v: number) => `${v} %`
  const opcion = {
    series: [{ itemStyle: { color: '#103B56', borderColor: '#ffffff' }, label: { color: '#253746', formatter } }],
    visualMap: { inRange: { color: ['#F4EEE2', '#103B56'] } },
    markArea: { itemStyle: { color: 'rgba(180,83,15,0.12)' } },
  }

  it('en modo claro devuelve la misma opción', () => {
    expect(adaptarColores(opcion, 'claro')).toBe(opcion)
  })

  it('en modo oscuro traduce colores de marca, conserva funciones y no muta el original', () => {
    const o = adaptarColores(opcion, 'oscuro')
    expect(o.series[0]!.itemStyle.color).toBe('#7CC4E4')
    expect(o.series[0]!.itemStyle.borderColor).toBe('#15232F')
    expect(o.series[0]!.label.color).toBe('#E3EAF0')
    expect(o.series[0]!.label.formatter).toBe(formatter)
    expect(o.markArea.itemStyle.color).toBe('rgba(180,83,15,0.12)')
    expect(opcion.series[0]!.itemStyle.color).toBe('#103B56')
  })

  it('conserva la escala continua (visualMap) para que «más oscuro = más ocupación» siga siendo cierto', () => {
    expect(adaptarColores(opcion, 'oscuro').visualMap.inRange.color).toEqual(['#F4EEE2', '#103B56'])
  })

  it('colorTema traduce colores sueltos y deja pasar los desconocidos', () => {
    expect(colorTema('#E6EEF4', 'oscuro')).toBe('#1A2A36')
    expect(colorTema('#123456', 'oscuro')).toBe('#123456')
    expect(colorTema('#E6EEF4', 'claro')).toBe('#E6EEF4')
  })
})
