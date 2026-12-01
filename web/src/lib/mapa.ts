import type { GeoJsonAgeb, PropiedadesAgeb } from './types'

type Pt = [number, number]
export type Caja = [number, number, number, number]

function recorrer(coords: unknown, f: (p: Pt) => void): void {
  if (Array.isArray(coords) && typeof coords[0] === 'number') f(coords as Pt)
  else if (Array.isArray(coords)) coords.forEach((c) => recorrer(c, f))
}

function cajaGeom(g: unknown): Caja | null {
  let o = Infinity, s = Infinity, e = -Infinity, n = -Infinity
  recorrer((g as { coordinates?: unknown } | null)?.coordinates, ([x, y]) => {
    o = Math.min(o, x); e = Math.max(e, x); s = Math.min(s, y); n = Math.max(n, y)
  })
  return Number.isFinite(o) ? [o, s, e, n] : null
}

const mediana = (v: number[]): number => {
  const a = [...v].sort((x, y) => x - y)
  return a[Math.floor(a.length / 2)] ?? 0
}

/**
 * Caja envolvente [oeste, sur, este, norte] del territorio continental. Se descartan las AGEB cuyo centro queda a más de
 * `maxGrados` de la mediana (p. ej. las islas Revillagigedo, que pertenecen al municipio pero están a cientos de km y harían
 * que el mapa quedara casi vacío). Devuelve también cuántas AGEB quedaron fuera del encuadre.
 */
export function cajaDe(geo: GeoJsonAgeb, maxGrados = 1): { caja: Caja; fuera: number } | null {
  const cajas = geo.features.map((f) => cajaGeom(f.geometry)).filter((c): c is Caja => c !== null)
  if (cajas.length === 0) return null
  const cx = cajas.map((c) => (c[0] + c[2]) / 2)
  const cy = cajas.map((c) => (c[1] + c[3]) / 2)
  const mx = mediana(cx)
  const my = mediana(cy)
  const cerca = cajas.filter((_, i) => Math.abs((cx[i] ?? 0) - mx) <= maxGrados && Math.abs((cy[i] ?? 0) - my) <= maxGrados)
  const caja: Caja = [Math.min(...cerca.map((c) => c[0])), Math.min(...cerca.map((c) => c[1])), Math.max(...cerca.map((c) => c[2])), Math.max(...cerca.map((c) => c[3]))]
  return { caja, fuera: cajas.length - cerca.length }
}

export function descripcionAgeb(p: PropiedadesAgeb): string {
  const n = p.suprimida || p.n_establecimientos == null ? `Rango ${p.rango} (conteo exacto oculto por privacidad)` : `${p.n_establecimientos} establecimientos`
  const d = p.establecimientos_por_km2 == null ? '' : `; ${p.establecimientos_por_km2} por km²`
  return `AGEB ${p.cvegeo} (${p.tipo_ageb}): ${n}${d}; ${p.area_km2} km²`
}
