import { cargarArchivo } from './data'
import type { CategoriasHotelFile, DescomposicionFile, MunicipiosColimaFile, OfertaPerfilFile, PlayaCiudadesFile } from './tiposE4'

// Cargadores de los archivos del esquema 1.1.0 (web/CONTRATO.md §12 a §15).
export const cargarCategorias = () => cargarArchivo<CategoriasHotelFile>('categorias_hotel.json', { campos: { anios: 'array', destinos: 'object' } })
export const cargarDescomposicion = () => cargarArchivo<DescomposicionFile>('descomposicion.json', { campos: { periodos: 'array', destinos: 'object' } })
export const cargarOfertaPerfil = () =>
  cargarArchivo<OfertaPerfilFile>('oferta_perfil.json', { campos: { por_estrato: 'array', por_clase: 'array', cruce_clase_estrato: 'array', incorporacion_al_directorio: 'object' } })
export const cargarPlayaCiudades = () => cargarArchivo<PlayaCiudadesFile>('playa_ciudades.json', { campos: { anios: 'array', grupos: 'object', peso_playa_pct: 'object' } })
export const cargarMunicipios = () => cargarArchivo<MunicipiosColimaFile>('municipios_colima.json', { campos: {} })
