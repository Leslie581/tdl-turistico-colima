import { describe, expect, it } from 'vitest'
import { alinearSeries, cambioPct, construirRanking, filtrarDestinos, matrizAnioMes, ordenarFilas, participacionMensual, perfilMensual, rangoPeriodos, sumaAnual, ultimoDato, valoresUnicos } from '../src/lib/analytics'
import { separarProyeccion } from '../src/pages/Transparencia'
import { tituloAnual } from '../src/pages/Panorama'
import type { ComparadorFile, Destino } from '../src/lib/types'

const d = (id: string, nombre: string, tipo: string, subtipo: string, man = false): Destino => ({ id, nombre, tipo, subtipo, meses_cobertura: 108, periodo_inicio: '2016-01', periodo_fin: '2024-12', anios_completos: [2023, 2024], es_manzanillo: man })
const DESTINOS = [d('cancun', 'Cancún', 'Centros de Playa', 'Integralmente Planeados'), d('manzanillo', 'Manzanillo', 'Centros de Playa', 'Tradicionales', true), d('cdmx', 'Ciudad de México', 'Ciudades', 'Grandes'), d('queretaro', 'Querétaro', 'Ciudades', 'Interior')]
const cdest = (oc: (number | null)[], r: (number | null)[]) => ({
  ocupacion_pct: oc, meses_con_dato: [12, 12], ranking: r, n_ranking: [4, 4], percentil: [100, 50], ranking_playa: r, n_ranking_playa: [2, 2],
  cambio_2019_2024_pp: 1, meses_a_recuperar: 3, recuperado: true, amplitud_estacional_pp: 10, cv_estacional_pct: 5, crecimiento_cuartos_pct_2016_2024: 1, pct_no_residentes_2024: 7,
})
const COMP: ComparadorFile = {
  anios: [2023, 2024],
  reglas: {},
  destinos: { cancun: cdest([70, 75], [1, 1]), manzanillo: cdest([55, 54.7], [2, 3]), cdmx: cdest([60, 66], [2, 2]), queretaro: cdest([50, null], [4, null]) },
  resumen_nacional: { mediana_cambio_2019_2024_pp: 1.2, n_destinos_cambio: 4, mediana_ocupacion_2024: 60 },
}

describe('filtros de destinos', () => {
  it('filtra por tipo, subtipo y búsqueda sin acentos', () => {
    expect(filtrarDestinos(DESTINOS, { tipo: 'Ciudades', subtipo: 'todos', busqueda: '' }).map((x) => x.id)).toEqual(['cdmx', 'queretaro'])
    expect(filtrarDestinos(DESTINOS, { tipo: 'todos', subtipo: 'Tradicionales', busqueda: '' }).map((x) => x.id)).toEqual(['manzanillo'])
    expect(filtrarDestinos(DESTINOS, { tipo: 'todos', subtipo: 'todos', busqueda: 'cancun' }).map((x) => x.id)).toEqual(['cancun'])
    expect(filtrarDestinos(DESTINOS, { tipo: 'todos', subtipo: 'todos', busqueda: 'QUERETARO' }).map((x) => x.id)).toEqual(['queretaro'])
  })
  it('subtipos dependen del tipo elegido', () => {
    expect(valoresUnicos(DESTINOS, 'subtipo', 'Ciudades')).toEqual(['Grandes', 'Interior'])
    expect(valoresUnicos(DESTINOS, 'tipo')).toEqual(['Centros de Playa', 'Ciudades'])
  })
})

describe('ranking', () => {
  it('ordena por ocupación y excluye destinos sin los 12 meses', () => {
    const r2024 = construirRanking(DESTINOS, COMP, 2024)
    expect(r2024.map((f) => f.id)).toEqual(['cancun', 'cdmx', 'manzanillo'])
    expect(construirRanking(DESTINOS, COMP, 2023).map((f) => f.id)).toEqual(['cancun', 'cdmx', 'manzanillo', 'queretaro'])
    expect(construirRanking(DESTINOS, COMP, 1999)).toEqual([])
  })
  it('ordena por otras claves', () => {
    const r = construirRanking(DESTINOS, COMP, 2024)
    expect(ordenarFilas(r, 'nombre').map((f) => f.id)).toEqual(['cancun', 'cdmx', 'manzanillo'])
  })
})

describe('series y agregación ponderada', () => {
  const per = rangoPeriodos('2023-11', '2024-02')
  it('rango de periodos', () => {
    expect(per).toEqual(['2023-11', '2023-12', '2024-01', '2024-02'])
  })
  it('perfil mensual pondera (no promedia porcentajes)', () => {
    // enero 2023: 50/100 ; enero 2024: 30/300 -> ponderado 80/400 = 20 %, no (50+10)/2 = 30 %
    const p = ['2023-01', '2024-01']
    const perfil = perfilMensual(p, [50, 30], [100, 300], [2023, 2024])
    expect(perfil[0]).toBeCloseTo(20, 6)
    expect(perfil[1]).toBeNull()
  })
  it('suma anual exige los 12 meses', () => {
    const p = rangoPeriodos('2024-01', '2024-12')
    expect(sumaAnual(p, p.map(() => 1), 2024)).toBe(12)
    expect(sumaAnual(p.slice(1), p.slice(1).map(() => 1), 2024)).toBeNull()
  })
  it('matriz año×mes y participación mensual', () => {
    const p = ['2023-01', '2023-02', '2024-01']
    const m = matrizAnioMes(p, [1, 2, 3])
    expect(m.anios).toEqual([2023, 2024])
    expect(m.valores[0]?.slice(0, 3)).toEqual([1, 2, null])
    expect(m.valores[1]?.[0]).toBe(3)
    const part = participacionMensual(p, [10, 30, 60], [2023, 2024])
    expect(part[0]).toBeCloseTo(70, 6)
    expect(part[1]).toBeCloseTo(30, 6)
  })
  it('alinea observado y pronóstico sobre un eje común sin mezclarlos', () => {
    const eje = rangoPeriodos('2024-11', '2025-02')
    const a = alinearSeries(eje, { periodos: ['2024-11', '2024-12'], valores: [50, 52] }, { periodos: ['2025-01', '2025-02'], media: [48, 49], li: [40, 41], ls: [56, 57] })
    expect(a.obs).toEqual([50, 52, null, null])
    expect(a.media).toEqual([null, null, 48, 49])
    expect(a.li).toEqual([null, null, 40, 41])
    expect(a.ancho).toEqual([null, null, 16, 16])
  })
  it('último dato y cambio porcentual', () => {
    expect(ultimoDato([1, null, 3, null])).toEqual({ i: 2, v: 3 })
    expect(ultimoDato([null])).toBeNull()
    expect(cambioPct(100, 128)).toBeCloseTo(28, 6)
    expect(cambioPct(null, 3)).toBeNull()
    expect(cambioPct(0, 3)).toBeNull()
  })
})

describe('rotulado en la interfaz', () => {
  it('separa REAL de ESCENARIO y conecta el escenario con el último punto real', () => {
    const fila = (fecha: string, tipo: 'REAL' | 'ESCENARIO', tasa: number) => ({ fecha, tipo, tasa, exitos: 1, fallos: 0, ejecuciones_validas: 1, cumple: false })
    const r = separarProyeccion([fila('2026-11-29', 'REAL', 0.4), fila('2026-11-30', 'REAL', 0.4375), fila('2026-12-01', 'ESCENARIO', 0.5), fila('2026-12-02', 'ESCENARIO', 0.6)])
    expect(r.real).toEqual([40, 43.75, null, null])
    expect(r.escenario).toEqual([null, 43.75, 50, 60])
  })
  it('el título anual usa los datos y distingue si 2024 supera a 2019', () => {
    const anios = [2019, 2020, 2024]
    expect(tituloAnual(anios, [46.45, 23.23, 54.72])).toContain('por encima de')
    expect(tituloAnual(anios, [60, 23.23, 54.72])).toContain('por debajo de')
    expect(tituloAnual([2024], [54])).toBe('Ocupación anual de Manzanillo')
  })
})
