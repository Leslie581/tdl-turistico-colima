import { describe, expect, it } from 'vitest'
import { cajaDe, descripcionAgeb } from '../src/lib/mapa'

const poli = (x: number, y: number) => ({
  type: 'Feature' as const,
  properties: {} as never,
  geometry: { type: 'Polygon', coordinates: [[[x, y], [x + 0.01, y], [x + 0.01, y + 0.01], [x, y]]] },
})

describe('encuadre del mapa', () => {
  it('excluye AGEB insulares lejanas del encuadre', () => {
    const geo = { type: 'FeatureCollection' as const, features: [poli(-104.3, 19.0), poli(-104.2, 19.1), poli(-104.25, 19.05), poli(-110.9, 18.8)] }
    const r = cajaDe(geo)
    expect(r?.fuera).toBe(1)
    expect(r?.caja[0]).toBeCloseTo(-104.3, 5)
    expect(r?.caja[2]).toBeCloseTo(-104.19, 5)
  })
  it('sin polígonos no hay caja', () => {
    expect(cajaDe({ type: 'FeatureCollection', features: [] })).toBeNull()
  })
})

describe('descripción de una AGEB', () => {
  it('con celda oculta solo dice el rango', () => {
    const t = descripcionAgeb({ cvegeo: 'X', tipo_ageb: 'urbana', area_km2: 1, rango: '1-2', n_establecimientos: null, establecimientos_por_km2: null, suprimida: true })
    expect(t).toContain('Rango 1-2')
    expect(t).toContain('oculto por privacidad')
    expect(t).not.toMatch(/por km²/)
  })
  it('con conteo publicado lo muestra', () => {
    const t = descripcionAgeb({ cvegeo: 'Y', tipo_ageb: 'urbana', area_km2: 0.78, rango: '11 o más', n_establecimientos: 22, establecimientos_por_km2: 28.11, suprimida: false })
    expect(t).toContain('22 establecimientos')
    expect(t).toContain('28.11 por km²')
  })
})
