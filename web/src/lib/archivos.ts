import { cargarArchivo } from './data'
import type {
  CalidadFile,
  ComparadorFile,
  DestinosFile,
  EcosistemaFile,
  EstacionalidadFile,
  ExperimentoFile,
  GeoJsonAgeb,
  Meta,
  MultivariadoFile,
  OfertaResumen,
  PronosticoFile,
  SeriesDestinosFile,
} from './types'

// Un cargador por archivo del contrato (web/CONTRATO.md). Cada uno valida lo mínimo en tiempo de ejecución.
export const cargarMeta = () => cargarArchivo<Meta>('meta.json', { campos: { fuentes: 'array', limites: 'array', corte: 'object' } })
export const cargarDestinos = () => cargarArchivo<DestinosFile>('destinos.json', { campos: { destinos: 'array' } })
export const cargarSeries = () => cargarArchivo<SeriesDestinosFile>('series_destinos.json', { campos: { periodos: 'array', series: 'object' } })
export const cargarComparador = () => cargarArchivo<ComparadorFile>('comparador.json', { campos: { anios: 'array', destinos: 'object', resumen_nacional: 'object' } })
export const cargarPronostico = () =>
  cargarArchivo<PronosticoFile>('pronostico_manzanillo.json', { campos: { observado: 'object', retrospectiva_2024: 'object', proyeccion_2025_2027: 'object', errores_modelos_2024: 'array' } })
export const cargarEstacionalidad = () =>
  cargarArchivo<EstacionalidadFile>('estacionalidad_manzanillo.json', { campos: { perfil_mensual: 'array', matriz_anio_mes: 'object' } })
export const cargarGeoAgeb = () => cargarArchivo<GeoJsonAgeb>('oferta_ageb.geojson', { geojson: true })
export const cargarOfertaResumen = () => cargarArchivo<OfertaResumen>('oferta_resumen.json', { campos: { concentracion: 'object', conteo_por_rango: 'object' } })
export const cargarMultivariado = () => cargarArchivo<MultivariadoFile>('multivariado.json')
export const cargarExperimento = () => cargarArchivo<ExperimentoFile>('experimento.json')
export const cargarCalidad = () => cargarArchivo<CalidadFile>('calidad.json')
export const cargarEcosistema = () => cargarArchivo<EcosistemaFile>('ecosistema.json')
