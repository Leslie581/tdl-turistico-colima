import type { ComparadorFile, Destino, Serie } from './types'

export interface FilaRanking {
  id: string
  nombre: string
  tipo: string
  subtipo: string
  ocupacion: number
  lugar: number | null
  de: number | null
  percentil: number | null
  cambio: number | null
  amplitud: number | null
  esManzanillo: boolean
}

export interface Filtros {
  tipo: string // 'todos' o el tipo
  subtipo: string // 'todos' o el subtipo
  busqueda: string
}

function sinAcentos(s: string): string {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

export function filtrarDestinos(destinos: Destino[], f: Filtros): Destino[] {
  const q = sinAcentos(f.busqueda.trim())
  return destinos.filter(
    (d) => (f.tipo === 'todos' || d.tipo === f.tipo) && (f.subtipo === 'todos' || d.subtipo === f.subtipo) && (q === '' || sinAcentos(d.nombre).includes(q)),
  )
}

export function valoresUnicos(destinos: Destino[], campo: 'tipo' | 'subtipo', tipo?: string): string[] {
  const s = new Set<string>()
  for (const d of destinos) if (!tipo || tipo === 'todos' || d.tipo === tipo) s.add(d[campo])
  return [...s].sort((a, b) => a.localeCompare(b, 'es'))
}

/** Ranking de un año: solo destinos con ocupación comparable (12 meses). Orden descendente por ocupación; desempate por nombre. */
export function construirRanking(destinos: Destino[], comp: ComparadorFile, anio: number): FilaRanking[] {
  const i = comp.anios.indexOf(anio)
  if (i < 0) return []
  const filas: FilaRanking[] = []
  for (const d of destinos) {
    const c = comp.destinos[d.id]
    const oc = c?.ocupacion_pct[i]
    if (!c || oc == null) continue
    filas.push({
      id: d.id,
      nombre: d.nombre,
      tipo: d.tipo,
      subtipo: d.subtipo,
      ocupacion: oc,
      lugar: c.ranking[i] ?? null,
      de: c.n_ranking[i] ?? null,
      percentil: c.percentil[i] ?? null,
      cambio: c.cambio_2019_2024_pp,
      amplitud: c.amplitud_estacional_pp,
      esManzanillo: d.es_manzanillo,
    })
  }
  return filas.sort((a, b) => b.ocupacion - a.ocupacion || a.nombre.localeCompare(b.nombre, 'es'))
}

export type ClaveOrden = 'ocupacion' | 'cambio' | 'amplitud' | 'nombre'
export function ordenarFilas(filas: FilaRanking[], clave: ClaveOrden): FilaRanking[] {
  const v = (f: FilaRanking): number => (clave === 'ocupacion' ? f.ocupacion : clave === 'cambio' ? (f.cambio ?? -Infinity) : clave === 'amplitud' ? (f.amplitud ?? -Infinity) : 0)
  return [...filas].sort((a, b) => (clave === 'nombre' ? a.nombre.localeCompare(b.nombre, 'es') : v(b) - v(a) || a.nombre.localeCompare(b.nombre, 'es')))
}

/** Promedio anual (ponderado por el denominador si se da; si no, simple) de una serie mensual; null si falta algún dato. */
export function promedioAnual(valores: Serie, periodos: string[], anio: number): number | null {
  let suma = 0
  let n = 0
  for (let i = 0; i < periodos.length; i++) {
    if (periodos[i]?.startsWith(`${anio}-`)) {
      const v = valores[i]
      if (v == null) return null
      suma += v
      n++
    }
  }
  return n === 12 ? suma / 12 : null
}

/** Separa una serie en tramo observado y pronosticado alineados con un eje común (null donde no aplica). */
export function alinearSeries(
  periodos: string[],
  observado: { periodos: string[]; valores: Serie },
  pronostico: { periodos: string[]; media: Serie; li: Serie; ls: Serie },
): { obs: Serie; media: Serie; li: Serie; ancho: Serie } {
  const idx = new Map(periodos.map((p, i) => [p, i]))
  const n = periodos.length
  const obs: Serie = Array<number | null>(n).fill(null)
  const media: Serie = Array<number | null>(n).fill(null)
  const li: Serie = Array<number | null>(n).fill(null)
  const ancho: Serie = Array<number | null>(n).fill(null)
  observado.periodos.forEach((p, k) => {
    const i = idx.get(p)
    if (i !== undefined) obs[i] = observado.valores[k] ?? null
  })
  pronostico.periodos.forEach((p, k) => {
    const i = idx.get(p)
    if (i === undefined) return
    const m = pronostico.media[k] ?? null
    const a = pronostico.li[k] ?? null
    const b = pronostico.ls[k] ?? null
    media[i] = m
    li[i] = a
    ancho[i] = a != null && b != null ? b - a : null
  })
  return { obs, media, li, ancho }
}

/** Eje de periodos mensual continuo desde `desde` hasta `hasta` (AAAA-MM). */
export function rangoPeriodos(desde: string, hasta: string): string[] {
  const out: string[] = []
  let [y, m] = desde.split('-').map(Number) as [number, number]
  const [yf, mf] = hasta.split('-').map(Number) as [number, number]
  while (y < yf || (y === yf && m <= mf)) {
    out.push(`${y}-${String(m).padStart(2, '0')}`)
    m++
    if (m > 12) {
      m = 1
      y++
    }
  }
  return out
}

/** Último valor no nulo de una serie con su índice. */
export function ultimoDato(s: Serie): { i: number; v: number } | null {
  for (let i = s.length - 1; i >= 0; i--) {
    const v = s[i]
    if (v != null) return { i, v }
  }
  return null
}

/** Cambio porcentual entre el primer y último valor no nulo. */
export function cambioPct(a: number | null, b: number | null): number | null {
  return a != null && b != null && a !== 0 ? 100 * (b / a - 1) : null
}

/** Matriz año × mes (valores en el orden de `anios`, 12 columnas; null si falta). */
export function matrizAnioMes(periodos: string[], serie: Serie): { anios: number[]; valores: Serie[] } {
  const anios = [...new Set(periodos.map((p) => Number(p.slice(0, 4))))].sort((a, b) => a - b)
  const valores = anios.map(() => Array<number | null>(12).fill(null))
  periodos.forEach((p, i) => {
    const fila = valores[anios.indexOf(Number(p.slice(0, 4)))]
    if (fila) fila[Number(p.slice(5, 7)) - 1] = serie[i] ?? null
  })
  return { anios, valores }
}

/**
 * Perfil mensual ponderado: para cada mes calendario, 100 × Σ numerador / Σ denominador en los años dados
 * (agregación ponderada, nunca promedio de porcentajes). null si el mes no tiene denominador.
 */
export function perfilMensual(periodos: string[], numerador: Serie, denominador: Serie, anios: number[], factor = 100): Serie {
  const num = Array<number>(12).fill(0)
  const den = Array<number>(12).fill(0)
  periodos.forEach((p, i) => {
    if (!anios.includes(Number(p.slice(0, 4)))) return
    const n = numerador[i]
    const d = denominador[i]
    if (n == null || d == null) return
    const m = Number(p.slice(5, 7)) - 1
    num[m] = (num[m] ?? 0) + n
    den[m] = (den[m] ?? 0) + d
  })
  return num.map((n, m) => ((den[m] ?? 0) > 0 ? (factor * n) / (den[m] ?? 1) : null))
}

/** Suma anual de una serie mensual; null si falta algún mes del año. */
export function sumaAnual(periodos: string[], serie: Serie, anio: number): number | null {
  let s = 0
  let n = 0
  periodos.forEach((p, i) => {
    if (p.startsWith(`${anio}-`)) {
      const v = serie[i]
      if (v != null) {
        s += v
        n++
      }
    }
  })
  return n === 12 ? s : null
}

/** Participación (%) de cada mes calendario en el total de la serie sobre los años dados. */
export function participacionMensual(periodos: string[], serie: Serie, anios: number[]): Serie {
  const acum = Array<number>(12).fill(0)
  periodos.forEach((p, i) => {
    const v = serie[i]
    if (v != null && anios.includes(Number(p.slice(0, 4)))) {
      const m = Number(p.slice(5, 7)) - 1
      acum[m] = (acum[m] ?? 0) + v
    }
  })
  const total = acum.reduce((a, b) => a + b, 0)
  return acum.map((v) => (total > 0 ? (100 * v) / total : null))
}
