import { describe, expect, it } from 'vitest'
import { avisoSinDesglose } from '../src/lib/ecosistema'
import type { GrupoEcosistema } from '../src/lib/tiposE4'

const g = (over: Partial<GrupoEcosistema>): GrupoEcosistema => ({
  grupo: 'recreacion', nombre: 'Recreación (balnearios, golf, marinas)', clases: ['713113'], establecimientos: null, minimo: 4, maximo: 5, agebs_con_presencia: 0, ...over,
})

describe('aviso de Ecosistema cuando un grupo no tiene desglose por AGEB', () => {
  it('explica que solo hay total municipal y no inventa un número exacto', () => {
    const t = avisoSinDesglose(g({}))
    expect(t).toContain('entre 4 y 5')
    expect(t).toContain('solo se publica el total municipal')
    expect(t).toContain('No significa que no existan')
  })
  it('usa el total exacto cuando es publicable', () => {
    expect(avisoSinDesglose(g({ establecimientos: 7, minimo: 7, maximo: 7 }))).toContain('registra 7 establecimientos')
  })
  it('distingue un grupo sin establecimientos', () => {
    expect(avisoSinDesglose(g({ grupo: 'cultura', nombre: 'Cultura y patrimonio', establecimientos: 0, minimo: 0, maximo: 0 }))).toContain('No hay establecimientos de cultura')
  })
  it('no muestra aviso si el grupo tiene AGEB que resaltar', () => {
    expect(avisoSinDesglose(g({ agebs_con_presencia: 9 }))).toBeNull()
    expect(avisoSinDesglose(undefined)).toBeNull()
  })
})
