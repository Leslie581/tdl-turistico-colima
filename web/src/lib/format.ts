// Funciones puras de formato y rotulado. Todas toleran null/undefined (el contrato usa null para «sin dato»).
// Convención: coma decimal y espacio fino como separador de miles (es-MX), cifras con redondeo fijo por tipo de unidad.

export type Num = number | null | undefined

export const SIN_DATO = 'sin dato'

/** Redondea a `d` decimales sin los errores de coma flotante habituales (p. ej. 1.005). */
export function redondear(x: number, d = 2): number {
  const f = 10 ** d
  const r = Math.round((Math.abs(x) + Number.EPSILON) * f) / f
  return x < 0 ? -r : r
}

function esNumero(x: Num): x is number {
  return typeof x === 'number' && Number.isFinite(x)
}

function formatoNumero(x: number, d: number): string {
  return redondear(x, d).toLocaleString('es-MX', { minimumFractionDigits: d, maximumFractionDigits: d })
}

/** Porcentaje con 1 decimal por omisión: `54.7 %`. */
export function fmtPct(x: Num, d = 1): string {
  return esNumero(x) ? `${formatoNumero(x, d)} %` : SIN_DATO
}

/** Puntos porcentuales con signo explícito: `+8.3 pp`, `−1.2 pp`. */
export function fmtPp(x: Num, d = 1): string {
  if (!esNumero(x)) return SIN_DATO
  const r = redondear(x, d)
  const signo = r > 0 ? '+' : r < 0 ? '−' : ''
  return `${signo}${formatoNumero(Math.abs(r), d)} pp`
}

/** Entero con separador de miles: `1 580 000`. */
export function fmtEntero(x: Num): string {
  return esNumero(x) ? Math.round(x).toLocaleString('es-MX') : SIN_DATO
}

/** Cantidad con unidad y decimales opcionales: `3.4 noches`. */
export function fmtUnidad(x: Num, unidad: string, d = 1): string {
  return esNumero(x) ? `${formatoNumero(x, d)} ${unidad}` : SIN_DATO
}

/** Cantidad grande en millones: `1.58 millones`. */
export function fmtMillones(x: Num, d = 2): string {
  return esNumero(x) ? `${formatoNumero(x / 1_000_000, d)} millones` : SIN_DATO
}

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
const MESES_CORTOS = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

export function nombreMes(m: number): string {
  return MESES[m - 1] ?? String(m)
}

/** `2024-09` -> `sep 2024` (o `septiembre de 2024` con `largo`). */
export function fmtPeriodo(p: string, largo = false): string {
  const m = /^(\d{4})-(\d{2})$/.exec(p)
  if (!m) return p
  const mes = Number(m[2])
  return largo ? `${nombreMes(mes)} de ${m[1]}` : `${MESES_CORTOS[mes - 1] ?? m[2]} ${m[1]}`
}

/** `2026-11-30` o `2026-11-30T00:00:00Z` -> `30 de noviembre de 2026`. */
export function fmtFecha(iso: string | null | undefined): string {
  if (!iso) return SIN_DATO
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso)
  if (!m) return iso
  return `${Number(m[3])} de ${nombreMes(Number(m[2]))} de ${m[1]}`
}

export type TipoDato = 'observado' | 'pronostico_historico' | 'REAL' | 'ESCENARIO'

/** Rótulo visible de cada tipo de dato. El pronóstico nunca se presenta como dato observado ni como predicción actual. */
export function rotuloTipo(tipo: TipoDato): string {
  switch (tipo) {
    case 'observado':
      return 'Observado'
    case 'pronostico_historico':
      return 'Pronóstico histórico (datos hasta 2024-12)'
    case 'REAL':
      return 'REAL (medición)'
    case 'ESCENARIO':
      return 'ESCENARIO (no es medición)'
  }
}

export const AVISO_PRONOSTICO =
  'Pronóstico histórico generado con datos hasta diciembre de 2024. No es una predicción hecha en diciembre de 2026 ni un dato observado.'

/** Posición en un ranking: `30 de 63`. */
export function fmtLugar(lugar: Num, de: Num): string {
  return esNumero(lugar) && esNumero(de) ? `${lugar} de ${de}` : SIN_DATO
}

/** Texto del intervalo: `51.2 % a 58.1 %`. */
export function fmtIntervalo(li: Num, ls: Num, d = 1): string {
  return esNumero(li) && esNumero(ls) ? `${formatoNumero(li, d)} % a ${formatoNumero(ls, d)} %` : SIN_DATO
}
