import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { ErrorDatos, exigirCampos, urlDatos, validarEnvoltura } from '../src/lib/data'

const DIR = join(__dirname, '..', 'public', 'data')

describe('validación en tiempo de ejecución', () => {
  it('acepta una envoltura válida', () => {
    expect(validarEnvoltura({ archivo: 'x.json', esquema_version: '1.2.0' }, 'x.json')).toBeTruthy()
  })
  it.each([
    ['no es objeto', [1, 2]],
    ['otro archivo', { archivo: 'y.json', esquema_version: '1.0.0' }],
    ['versión mayor distinta', { archivo: 'x.json', esquema_version: '2.0.0' }],
    ['sin versión', { archivo: 'x.json' }],
    ['null', null],
  ])('rechaza: %s', (_t, v) => {
    expect(() => validarEnvoltura(v, 'x.json')).toThrow(ErrorDatos)
  })
  it('exige campos con su tipo', () => {
    expect(() => exigirCampos({ a: [] }, 'x', { a: 'array' })).not.toThrow()
    expect(() => exigirCampos({ a: {} }, 'x', { a: 'array' })).toThrow(/falta el campo/)
    expect(() => exigirCampos({ a: [] }, 'x', { a: 'object' })).toThrow()
    expect(() => exigirCampos({}, 'x', { a: 'string' })).toThrow()
  })
  it('construye la URL respetando la base de GitHub Pages', () => {
    expect(urlDatos('meta.json', '/tdl-turistico-colima/')).toBe('/tdl-turistico-colima/data/meta.json')
    expect(urlDatos('meta.json', '/')).toBe('/data/meta.json')
    expect(urlDatos('meta.json', './')).toBe('./data/meta.json')
  })
})

describe('datos reales de web/public/data frente al contrato', () => {
  const archivos = readdirSync(DIR).filter((f) => f.endsWith('.json'))
  it('hay archivos de datos', () => {
    expect(archivos.length).toBeGreaterThanOrEqual(10)
  })
  it.each(archivos)('%s cumple la envoltura del contrato', (f) => {
    const obj = JSON.parse(readFileSync(join(DIR, f), 'utf8')) as unknown
    expect(() => validarEnvoltura(obj, f)).not.toThrow()
  })
  it('ningún archivo publica coordenadas, CLEE ni nombres de establecimientos (RNF-PRI-03)', () => {
    for (const f of readdirSync(DIR)) {
      const texto = readFileSync(join(DIR, f), 'utf8')
      expect(texto, f).not.toMatch(/"(latitud|longitud|clee|nom_estab|raz_social)"/i)
    }
  })
  it('el Sello TDL figura como no obtenido', () => {
    const c = JSON.parse(readFileSync(join(DIR, 'calidad.json'), 'utf8')) as { sello_tdl: { obtenido: boolean } }
    expect(c.sello_tdl.obtenido).toBe(false)
  })
  it('el pronóstico lleva el rótulo de pronóstico histórico', () => {
    const p = JSON.parse(readFileSync(join(DIR, 'pronostico_manzanillo.json'), 'utf8')) as { proyeccion_2025_2027: { tipo: string }; retrospectiva_2024: { tipo: string } }
    expect(p.proyeccion_2025_2027.tipo).toBe('pronostico_historico')
    expect(p.retrospectiva_2024.tipo).toBe('pronostico_historico')
  })
  it('las series de destinos están alineadas con los periodos', () => {
    const s = JSON.parse(readFileSync(join(DIR, 'series_destinos.json'), 'utf8')) as { periodos: string[]; series: Record<string, { ocupacion_pct: unknown[] }> }
    expect(Object.keys(s.series).length).toBe(64)
    for (const v of Object.values(s.series)) expect(v.ocupacion_pct.length).toBe(s.periodos.length)
  })
})
