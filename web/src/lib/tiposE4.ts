// Tipos de los archivos añadidos en el esquema 1.1.0 (web/CONTRATO.md §12 a §15).
import type { Abierto } from './types'

type Nulo = number | null

export interface CategoriaSerie {
  ocupacion_pct: Nulo[]
  participacion_cuartos_pct: Nulo[]
  cuartos_disponibles_anual: Nulo[]
  meses_con_dato: number[]
}
export interface CategoriasDestino {
  nombre: string
  categorias: Record<string, CategoriaSerie>
  meses_con_dato_destino: number[]
  ocupacion_total_pct: Nulo[]
}
export interface CategoriasHotelFile extends Abierto {
  anios: number[]
  categorias: string[]
  destinos: Record<string, CategoriasDestino>
  notas: string[]
}

export interface Anomalia {
  periodo: string
  observado_pct: number
  esperado_pct: number
  residuo_pp: number
  z_robusto: number
  sentido: 'por encima' | 'por debajo'
  en_ventana_covid: boolean
}
export interface DescomposicionDestino {
  nombre: string
  observado: number[]
  tendencia: number[]
  estacional: number[]
  residuo: number[]
  fuerza_tendencia: number
  fuerza_estacional: number
  fuerza_estacional_sin_covid: number
  desviacion_residuo_pp: number
  anomalias: Anomalia[]
  n_categorias: number[] | null
}
export interface DescomposicionFile extends Abierto {
  periodos: string[]
  metodo: string
  umbral_z_robusto: number
  ventana_covid: { inicio: string; fin: string }
  destinos: Record<string, DescomposicionDestino>
  lectura: { fuerza: string; anomalia: string; covid: string }
}

export interface Intervalo {
  minimo: number
  maximo: number
  exacto: boolean
}
export interface CeldaCruce {
  clase: string
  scian: string
  estrato: string
  establecimientos: number | null
  rango: string | null
}
export interface PeriodoAlta {
  periodo: string
  desde: number
  hasta: number
  establecimientos: number
  pct: number
}
export interface OfertaPerfilFile extends Abierto {
  municipio: string
  fecha_referencia: string
  total_establecimientos: number
  por_estrato: (Intervalo & { estrato: string })[]
  por_clase: (Intervalo & { clase: string; scian: string })[]
  cruce_clase_estrato: CeldaCruce[]
  incorporacion_al_directorio: {
    periodos: PeriodoAlta[]
    anio_con_mas_altas: { anio: number; establecimientos: number; pct: number }
    campo: string
    significado: string
    limitaciones: string[]
  }
  limitaciones: string[]
  atribucion: string
}

export interface GrupoPlayaCiudad {
  n_destinos: number[]
  cuartos_disponibles: Nulo[]
  llegadas_turistas: Nulo[]
  ocupacion_pct: Nulo[]
}
export interface PlayaCiudadesFile extends Abierto {
  anios: number[]
  grupos: Record<string, GrupoPlayaCiudad>
  peso_playa_pct: { cuartos_disponibles: Nulo[]; llegadas_turistas: Nulo[] }
  notas: string[]
}

export interface Parecido {
  centro: string
  grupo: string
  distancia: number
}

export interface ClaseEcosistema {
  scian: string
  clase: string
  grupo: string
  establecimientos: number | null
  minimo: number
  maximo: number
  nivel: 'ageb' | 'municipio' | 'sin_establecimientos'
  agebs_con_presencia: number
  motivo_sin_total: string | null
}
export interface GrupoEcosistema {
  grupo: string
  nombre: string
  clases: string[]
  establecimientos: number | null
  minimo: number
  maximo: number
  agebs_con_presencia: number
}
export interface EcosistemaPiloto {
  disponible: true
  piloto: boolean
  municipio: string
  fecha_referencia: string
  procedencia: { flujo: string; github_run_id: string; ejecucion: string; sha256_csv: string; conjunto: string; controles: Record<string, unknown> }
  clases: ClaseEcosistema[]
  grupos: GrupoEcosistema[]
  grupos_capturados: string[]
  grupos_pendientes: string[]
  agebs_con_servicios: { cvegeo: string; cve_ageb: string; rango_hospedaje: string; grupos: string[] }[]
  cruce_hospedaje: {
    agebs_con_hospedaje: number
    con_hospedaje_y_servicios: number
    con_hospedaje_sin_servicios: number
    con_servicios_sin_hospedaje: number
    por_grupo: Record<string, { con_hospedaje: number; sin_hospedaje: number }>
  }
  limitaciones: string[]
  pendiente_pregunta_19: string
  atribucion: string
}
export interface MunicipiosColimaFile {
  disponible: boolean
  motivo?: string
  fecha_referencia?: string
  grupos?: { grupo: string; nombre: string }[]
  municipios?: { clave: string; nombre: string; es_manzanillo: boolean; grupos: Record<string, { establecimientos: number | null; rango: string | null }> }[]
  procedencia?: { github_run_id: string; ejecucion: string; sha256_csv: string }
  limitaciones?: string[]
  atribucion?: string
}
