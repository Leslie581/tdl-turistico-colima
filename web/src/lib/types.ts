// Tipos escritos a mano a partir de web/CONTRATO.md (esquema 1.0.0). Los archivos de estructura abierta
// (multivariado, experimento, calidad) se tipan con lo mínimo que la interfaz usa y se leen de forma defensiva.

export interface Fuente {
  id: string
  nombre: string
  licencia: string
  url: string
  atribucion: string
}

export interface Meta {
  archivo: string
  esquema_version: string
  generado_utc: string
  corte: { datatur_hasta: string; denue_referencia: string; calidad_corte: string }
  fuentes: Fuente[]
  limites: string[]
  definiciones: Record<string, string>
  entradas: Record<string, string>
  salidas: Record<string, { sha256: string; bytes: number }>
  tamanos: Record<string, number | string[]>
}

export interface Destino {
  id: string
  nombre: string
  tipo: 'Ciudades' | 'Centros de Playa' | string
  subtipo: string
  meses_cobertura: number
  periodo_inicio: string
  periodo_fin: string
  anios_completos: number[]
  es_manzanillo: boolean
}
export interface DestinosFile {
  destinos: Destino[]
}

export type Serie = (number | null)[]
export interface SerieDestino {
  ocupacion_pct: Serie
  cuartos_disponibles: Serie
  cuartos_ocupados: Serie
  pct_no_residentes: Serie
  estadia_promedio: Serie
  llegadas_turistas: Serie
  n_categorias: Serie
  bandera: number[]
}
export interface SeriesDestinosFile {
  periodos: string[]
  bandera_codigos: Record<string, string>
  series: Record<string, SerieDestino>
}

export interface ComparadorDestino {
  ocupacion_pct: Serie
  meses_con_dato: number[]
  ranking: Serie
  n_ranking: Serie
  percentil: Serie
  ranking_playa: Serie
  n_ranking_playa: Serie
  cambio_2019_2024_pp: number | null
  meses_a_recuperar: number | null
  recuperado: boolean | null
  amplitud_estacional_pp: number | null
  cv_estacional_pct: number | null
  crecimiento_cuartos_pct_2016_2024: number | null
  pct_no_residentes_2024: number | null
}
export interface ComparadorFile {
  anios: number[]
  reglas: unknown
  destinos: Record<string, ComparadorDestino>
  resumen_nacional: {
    mediana_cambio_2019_2024_pp: number | null
    n_destinos_cambio: number | null
    mediana_ocupacion_2024: number | null
  }
}

export interface PronosticoFile {
  aviso: string
  modelo: { especificacion: string; elegido_por: string; entrenado_con: string }
  observado: { periodos: string[]; ocupacion_pct: Serie }
  retrospectiva_2024: {
    tipo: string
    periodos: string[]
    observado: Serie
    media: Serie
    li: Serie
    ls: Serie
  }
  proyeccion_2025_2027: {
    tipo: string
    entrenado_con: string
    periodos: string[]
    media: Serie
    li_gauss: Serie
    ls_gauss: Serie
    media_bootstrap: Serie
    li_bootstrap: Serie
    ls_bootstrap: Serie
  }
  errores_modelos_2024: ErrorModelo[]
}
export interface ErrorModelo {
  familia: string
  especificacion: string
  mae: number | null
  rmse: number | null
  mape: number | null
  sesgo_medio: number | null
  cobertura_ip95: number | null
  elegido: boolean
}

export interface PerfilMes {
  mes: number
  nombre: string
  media_2022_2024_pct: number | null
  media_sin_covid_pct: number | null
  indice: number | null
  indice_aditivo_e1_pp: number | null
}
export interface EstacionalidadFile {
  perfil_mensual: PerfilMes[]
  matriz_anio_mes: { anios: number[]; valores: Serie[] }
  amplitud_pp_2022_2024: number | null
  amplitud_pp_sin_covid: number | null
  mes_pico: number | null
  mes_valle: number | null
  mes_valle_2022_2024?: number | null
  periodo_perfil: string
  nota?: string
}

export interface PropiedadesAgeb {
  cvegeo: string
  tipo_ageb: string
  area_km2: number
  rango: string
  n_establecimientos: number | null
  establecimientos_por_km2: number | null
  suprimida: boolean
}
export interface GeoJsonAgeb {
  type: 'FeatureCollection'
  features: { type: 'Feature'; properties: PropiedadesAgeb; geometry: unknown }[]
}
export interface OfertaResumen {
  fecha_referencia: string
  total_establecimientos: number | null
  agebs: number
  agebs_con_establecimientos: number
  agebs_suprimidas: number
  conteo_por_rango: Record<string, number>
  concentracion: {
    hhi: number | null
    gini: number | null
    n_agebs_base: number
    establecimientos_base: number
    establecimientos_excluidos_por_supresion?: unknown
    aviso: string
  }
  limitaciones: string[]
}

export interface EcosistemaFile {
  disponible: boolean
  motivo?: string
  [clave: string]: unknown
}

// Estructura abierta: la interfaz solo lee lo que existe y muestra el resto de forma genérica.
export type Abierto = Record<string, unknown>
export interface MultivariadoFile extends Abierto {
  aviso?: string
  supuestos?: unknown
  manova?: unknown
  variables?: Record<string, string>
  varianza?: Record<string, unknown>[]
  cargas?: Record<string, unknown>[]
  puntajes_centros?: { centro: string; grupo: string; PC1: number; PC2: number }[]
}
export interface ExperimentoFile extends Abierto {
  aviso?: string
  experimento?: unknown
  optimizacion?: unknown
}
export interface FilaProyeccion {
  fecha: string
  tipo: 'REAL' | 'ESCENARIO'
  tasa: number
  exitos: number
  fallos: number
  ejecuciones_validas: number
  cumple: boolean
}
export interface Disponibilidad {
  criterio: string
  estado: string
  acumulada: { exitos: number; tasa: number; validas: number }
  ventana_14_dias: { cumple: boolean; exitos: number; fallos: number; fecha_fin: string; objetivo: number; tasa: number; validas: number }
  regla?: { formula?: string; objetivo?: number; ventana_dias_locales_completos?: number; zona_horaria?: string }
}
export interface CalidadFile extends Abierto {
  corte?: string
  disponibilidad?: Disponibilidad
  proyeccion?: { etiqueta?: string; escenario?: string; advertencia?: string; fecha_cumplimiento_escenario?: string; filas?: FilaProyeccion[] }
  frescura?: { capas?: Record<string, { nota?: string; ultimo_periodo?: string; dias_de_atraso?: number; fecha_referencia?: string; vigente?: boolean; limite_dias?: number }> }
  linaje?: { entradas?: Record<string, string>; transformaciones?: string[] }
  sello_tdl?: { obtenido: boolean; nota?: string }
  seguimiento_sello?: unknown
  criterios_sello?: unknown[]
}
