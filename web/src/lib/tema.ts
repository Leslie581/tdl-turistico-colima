// Adaptación de colores al modo oscuro para ECharts y MapLibre.
// Las gráficas y el mapa se escriben con los colores del modo claro (COLORES); en modo oscuro se
// traducen aquí, en un solo lugar, para no duplicar cada opción de gráfica.

import type { Tema } from './preferencias'

/** Color del modo claro (en mayúsculas) → color equivalente del modo oscuro. */
export const OSCURO: Record<string, string> = {
  '#103B56': '#7CC4E4', // azul de marca (series principales)
  '#078B95': '#2BB3BC', // turquesa
  '#066A72': '#5FD0D6', // turquesa para texto
  '#253746': '#E3EAF0', // texto
  '#4A5D6C': '#A9B8C4', // texto suave
  '#5B6F82': '#8FA3B5', // gris de ejes y series
  '#CFD8E0': '#3A4F60', // líneas
  '#E3E9EE': '#243644', // líneas de cuadrícula
  '#B4530F': '#F0A060', // cálido (pronóstico, COVID, alertas)
  '#7A4E9E': '#B98AE0', // violeta
  '#2E7D4F': '#5CC48A', // verde
  '#B7C3CD': '#4A5D6C', // barras no seleccionadas
  '#E9DCC6': '#3B3326', // arena
  '#F4EEE2': '#1C2C39', // arena suave
  '#F7F9FC': '#0E1A24', // fondo
  '#FFFFFF': '#15232F', // superficie (tarjetas, tooltip, bordes de celdas)
  '#FFF': '#15232F',
  '#E6EEF4': '#1A2A36', // fondo del mapa
}

// Las escalas continuas (visualMap) conservan sus colores: el texto de la gráfica las describe
// («más oscuro = más ocupación») y los rótulos de cada celda eligen su contraste automáticamente.
const CLAVES_SIN_ADAPTAR = new Set(['visualMap'])

/** Copia profunda de una opción con los colores traducidos al tema. Las funciones (formatters) se conservan. */
export function adaptarColores<T>(valor: T, tema: Tema): T {
  if (tema === 'claro') return valor
  const recorrer = (v: unknown, clave?: string): unknown => {
    if (clave && CLAVES_SIN_ADAPTAR.has(clave)) return v
    if (typeof v === 'string') return OSCURO[v.toUpperCase()] ?? v
    if (Array.isArray(v)) return v.map((x) => recorrer(x))
    if (v && typeof v === 'object' && Object.getPrototypeOf(v) === Object.prototype) {
      const salida: Record<string, unknown> = {}
      for (const [k, x] of Object.entries(v)) salida[k] = recorrer(x, k)
      return salida
    }
    return v
  }
  return recorrer(valor) as T
}

/** Un color suelto traducido al tema (para el mapa y elementos SVG). */
export const colorTema = (color: string, tema: Tema): string => (tema === 'oscuro' ? (OSCURO[color.toUpperCase()] ?? color) : color)
