import { describe, expect, it } from 'vitest'
import { AVISO_PRONOSTICO, fmtEntero, fmtFecha, fmtIntervalo, fmtLugar, fmtMillones, fmtPct, fmtPeriodo, fmtPp, fmtUnidad, redondear, rotuloTipo } from '../src/lib/format'

describe('redondeo', () => {
  it('redondea sin errores de coma flotante', () => {
    expect(redondear(1.005, 2)).toBe(1.01)
    expect(redondear(54.715, 2)).toBe(54.72)
    expect(redondear(-1.005, 2)).toBe(-1.01)
    expect(redondear(2.5, 0)).toBe(3)
  })
})

describe('porcentajes y puntos porcentuales', () => {
  it('formatea % con un decimal y coma/punto es-MX', () => {
    expect(fmtPct(54.72)).toBe('54.7 %')
    expect(fmtPct(43.75, 2)).toBe('43.75 %')
    expect(fmtPct(0)).toBe('0.0 %')
  })
  it('usa «sin dato» para null, undefined y no finitos', () => {
    expect(fmtPct(null)).toBe('sin dato')
    expect(fmtPct(undefined)).toBe('sin dato')
    expect(fmtPct(Number.NaN)).toBe('sin dato')
    expect(fmtPp(Infinity)).toBe('sin dato')
  })
  it('pp con signo explícito', () => {
    expect(fmtPp(8.27)).toBe('+8.3 pp')
    expect(fmtPp(-1.23)).toBe('−1.2 pp')
    expect(fmtPp(0)).toBe('0.0 pp')
    expect(fmtPp(-0.04)).toBe('0.0 pp')
  })
})

describe('cantidades', () => {
  it('enteros con separador de miles', () => {
    expect(fmtEntero(1580000)).toBe((1580000).toLocaleString('es-MX'))
    expect(fmtEntero(null)).toBe('sin dato')
  })
  it('unidades y millones', () => {
    expect(fmtUnidad(3.456, 'noches', 2)).toBe('3.46 noches')
    expect(fmtMillones(1_580_000)).toBe('1.58 millones')
  })
  it('lugar e intervalo', () => {
    expect(fmtLugar(30, 63)).toBe('30 de 63')
    expect(fmtLugar(null, 63)).toBe('sin dato')
    expect(fmtIntervalo(51.234, 58.19)).toBe('51.2 % a 58.2 %')
    expect(fmtIntervalo(null, 58)).toBe('sin dato')
  })
})

describe('fechas y periodos', () => {
  it('periodos AAAA-MM', () => {
    expect(fmtPeriodo('2024-09')).toBe('sep 2024')
    expect(fmtPeriodo('2024-09', true)).toBe('septiembre de 2024')
    expect(fmtPeriodo('raro')).toBe('raro')
  })
  it('fechas ISO', () => {
    expect(fmtFecha('2026-11-30')).toBe('30 de noviembre de 2026')
    expect(fmtFecha('2026-11-30T00:00:00Z')).toBe('30 de noviembre de 2026')
    expect(fmtFecha(null)).toBe('sin dato')
  })
})

describe('rotulado observado / pronóstico', () => {
  it('cada tipo tiene un rótulo distinto y explícito', () => {
    expect(rotuloTipo('observado')).toBe('Observado')
    expect(rotuloTipo('pronostico_historico')).toContain('Pronóstico histórico')
    expect(rotuloTipo('pronostico_historico')).toContain('2024-12')
    expect(rotuloTipo('REAL')).toContain('REAL')
    expect(rotuloTipo('ESCENARIO')).toContain('no es medición')
    const todos = new Set(['observado', 'pronostico_historico', 'REAL', 'ESCENARIO'].map((t) => rotuloTipo(t as never)))
    expect(todos.size).toBe(4)
  })
  it('el aviso aclara que no es una predicción actual ni un dato observado', () => {
    expect(AVISO_PRONOSTICO).toMatch(/No es una predicci/)
    expect(AVISO_PRONOSTICO).toMatch(/diciembre de 2026/)
    expect(AVISO_PRONOSTICO).toMatch(/dato observado/)
  })
})
