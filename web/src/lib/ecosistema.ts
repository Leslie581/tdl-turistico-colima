import type { GrupoEcosistema } from './tiposE4'

const cuenta = (g: GrupoEcosistema) =>
  g.establecimientos != null ? `${g.establecimientos}` : g.minimo === g.maximo ? `${g.minimo}` : `entre ${g.minimo} y ${g.maximo}`

/**
 * Explicación para el mapa cuando un grupo no tiene AGEB que resaltar. `null` si el grupo sí tiene presencia por AGEB.
 * No cambia ni estima datos: solo dice por qué el mapa no marca nada para ese grupo.
 */
export function avisoSinDesglose(g: GrupoEcosistema | undefined): string | null {
  if (!g || g.agebs_con_presencia > 0) return null
  if (g.maximo === 0) return `No hay establecimientos de ${g.nombre.toLowerCase()} registrados en el DENUE del municipio, por eso el mapa no resalta ninguna AGEB.`
  return (
    `${g.nombre}: el DENUE registra ${cuenta(g)} establecimientos en todo el municipio. Son tan pocos que mostrar en qué AGEB están permitiría ` +
    'identificarlos, así que solo se publica el total municipal y el mapa no resalta ninguna AGEB para este grupo. No significa que no existan.'
  )
}
