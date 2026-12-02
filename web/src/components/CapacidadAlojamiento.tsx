import { useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { cargarArchivo, useArchivos } from '../lib/data'
import { fmtFecha } from '../lib/format'
import type { Abierto } from '../lib/types'
import { Lectura, TablaDatos } from './Lectura'
import { Aviso, ChartCard, Estado, Indicador, Tarjeta } from './ui'

interface Fila {
  valor: string
  establecimientos: number
  cuartos: number
  promedio_cuartos: number | null
  participacion_cuartos_pct: number
}
interface Ambito {
  establecimientos: number
  cuartos: number
  promedio_cuartos: number
  tipo: Fila[]
  categoria: Fila[]
}
interface CapacidadFile extends Abierto {
  fecha_corte: string
  fecha_consulta: string
  fuente: string
  fuente_primaria: string
  urls: Record<string, string>
  licencia: string
  diccionario: Record<string, string>
  notas: string[]
  ambitos: { Manzanillo: Ambito; Estado: Ambito }
  participacion_manzanillo_pct: number
  aviso_temporal: string
  promedio_nota: string
}

const cargarCapacidad = () => cargarArchivo<CapacidadFile>('capacidad_alojamiento.json', { campos: { ambitos: 'object', urls: 'object' } })
const n = (x: number | null, d = 0) => (x == null ? '—' : x.toLocaleString('es-MX', { minimumFractionDigits: d, maximumFractionDigits: d }))
const FUENTE = 'Anuario Estadístico y Geográfico de Colima 2022 (INEGI y Gobierno del Estado), cuadros 21.1 a 21.4'

/** Capacidad de alojamiento registrada al 31-dic-2021 (pregunta 16, respondida en parte con agregados oficiales). */
export function CapacidadAlojamiento() {
  const s = useArchivos([cargarCapacidad])
  const [dim, setDim] = useState<'tipo' | 'categoria'>('categoria')
  const [metrica, setMetrica] = useState<'cuartos' | 'promedio'>('cuartos')
  return (
    <Estado s={s}>
      {([c]) => {
        const man = c.ambitos.Manzanillo
        const est = c.ambitos.Estado
        const filas = man[dim].filter((f) => f.cuartos > 0)
        const estPor = (v: string) => est[dim].find((f) => f.valor === v)
        const corte = fmtFecha(c.fecha_corte)
        const opcion = {
          aria: { enabled: true, decal: { show: true } },
          legend: { top: 0 },
          grid: { left: 170, right: 40, top: 36, bottom: 24 },
          tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
          xAxis: { type: 'value' },
          yAxis: { type: 'category', inverse: true, data: filas.map((f) => f.valor), axisLabel: { width: 160, overflow: 'break' } },
          series:
            metrica === 'cuartos'
              ? [
                  { name: 'Manzanillo', type: 'bar', barMaxWidth: 18, data: filas.map((f) => f.cuartos), itemStyle: { color: COLORES.turquesa } },
                  { name: 'Estado de Colima', type: 'bar', barMaxWidth: 18, data: filas.map((f) => estPor(f.valor)?.cuartos ?? null), itemStyle: { color: COLORES.azul } },
                ]
              : [
                  { name: 'Manzanillo', type: 'bar', barMaxWidth: 18, data: filas.map((f) => f.promedio_cuartos), itemStyle: { color: COLORES.turquesa } },
                  { name: 'Estado de Colima', type: 'bar', barMaxWidth: 18, data: filas.map((f) => estPor(f.valor)?.promedio_cuartos ?? null), itemStyle: { color: COLORES.azul } },
                ],
        }
        const boton = (activo: boolean) =>
          `rounded-lg border px-3 py-1.5 text-sm font-semibold ${activo ? 'border-azul bg-azul text-white' : 'border-suave bg-white text-azul hover:bg-arena-suave'}`
        return (
          <div className="space-y-4">
            <Aviso titulo="Registro de 2021, no de hoy" tono="azul">
              {c.aviso_temporal}
            </Aviso>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <Indicador etiqueta="Cuartos registrados en Manzanillo" valor={n(man.cuartos)} nota={`${n(man.establecimientos)} establecimientos al ${corte}.`} tipo="observado" />
              <Indicador etiqueta="Cuartos registrados en el estado" valor={n(est.cuartos)} nota={`${n(est.establecimientos)} establecimientos en los 10 municipios.`} tipo="observado" />
              <Indicador etiqueta="Participación de Manzanillo" valor={`${n(c.participacion_manzanillo_pct, 1)} %`} nota="De los cuartos registrados en el estado." tipo="observado" />
              <Indicador etiqueta="Cuartos por establecimiento (promedio)" valor={n(man.promedio_cuartos, 1)} nota={`Estado: ${n(est.promedio_cuartos, 1)}. Promedio agregado, no el tamaño de un hotel.`} tipo="observado" />
            </div>
            <ChartCard
              titulo={
                metrica === 'cuartos'
                  ? `Manzanillo concentra ${n(c.participacion_manzanillo_pct, 1)} % de los cuartos del estado; la mayor parte, en hoteles de 4 y 5 estrellas`
                  : 'Los hoteles de 5 estrellas de Manzanillo tienen, en promedio, más cuartos por establecimiento que en el resto del estado'
              }
              unidad={metrica === 'cuartos' ? 'Cuartos y unidades de hospedaje registrados al 31 de diciembre de 2021' : 'Cuartos por establecimiento (promedio agregado del grupo)'}
              fuente={FUENTE}
              actualizacion={corte}
              como={
                metrica === 'cuartos'
                  ? 'Cuartos registrados por la Subsecretaría de Turismo del estado, por tipo de alojamiento o por categoría turística.'
                  : `${c.promedio_nota}`
              }
              limite="Registro administrativo agregado por municipio: no da cuartos por establecimiento ni ocupación. Corte de 2021, distinto del DENUE capturado en 2026; no se suman ni se comparan como contemporáneos."
              tipo="observado"
              acciones={
                <div className="flex flex-wrap gap-2" role="group" aria-label="Opciones de la gráfica">
                  <button type="button" aria-pressed={dim === 'categoria'} onClick={() => setDim('categoria')} className={boton(dim === 'categoria')}>
                    Por categoría
                  </button>
                  <button type="button" aria-pressed={dim === 'tipo'} onClick={() => setDim('tipo')} className={boton(dim === 'tipo')}>
                    Por tipo de alojamiento
                  </button>
                  <button type="button" aria-pressed={metrica === 'cuartos'} onClick={() => setMetrica('cuartos')} className={boton(metrica === 'cuartos')}>
                    Cuartos
                  </button>
                  <button type="button" aria-pressed={metrica === 'promedio'} onClick={() => setMetrica('promedio')} className={boton(metrica === 'promedio')}>
                    Promedio por establecimiento
                  </button>
                </div>
              }
            >
              <Chart option={opcion} etiqueta={`Cuartos de hospedaje registrados en 2021 por ${dim === 'tipo' ? 'tipo de alojamiento' : 'categoría turística'}`} alto={300} />
              <Lectura
                significa="Cuántas habitaciones tenía registradas la oferta de hospedaje y cómo se repartían entre tipos de alojamiento y categorías de estrellas."
                interpretar="Las barras turquesa son Manzanillo y las azules el estado completo. El promedio por establecimiento muestra el tamaño típico de cada grupo, no el de un hotel concreto."
                sirve="Dimensionar la capacidad instalada del destino (por ejemplo, cuántos turistas puede alojar una noche) y su peso dentro del estado."
              />
              <TablaDatos
                titulo="Cuartos y establecimientos registrados al 31 de diciembre de 2021"
                columnas={[dim === 'tipo' ? 'Tipo de alojamiento' : 'Categoría', 'Establecimientos', 'Cuartos', 'Promedio', '% de Manzanillo', 'Estado: cuartos']}
                filas={man[dim].map((f) => [f.valor, n(f.establecimientos), n(f.cuartos), n(f.promedio_cuartos, 1), `${n(f.participacion_cuartos_pct, 1)} %`, n(estPor(f.valor)?.cuartos ?? null)])}
              />
            </ChartCard>
            <Tarjeta>
              <h3 className="text-lg font-bold text-azul">Fuente, licencia y diccionario</h3>
              <p className="mt-1 text-sm">
                {c.fuente}. Elaborado por: {c.fuente_primaria}. Corte: {corte}; consulta: {fmtFecha(c.fecha_consulta)}. Licencia: {c.licencia}.
              </p>
              <ul className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-sm">
                {Object.entries(c.urls).map(([k, u]) => (
                  <li key={k}>
                    <a className="font-semibold text-turquesa-texto underline" href={u}>
                      Cuadro {k}
                    </a>
                  </li>
                ))}
              </ul>
              <dl className="mt-3 grid gap-1 text-sm sm:grid-cols-2">
                {Object.entries(c.diccionario).map(([k, v]) => (
                  <div key={k}>
                    <dt className="font-semibold text-azul">{k}</dt>
                    <dd className="text-suave">{v}</dd>
                  </div>
                ))}
              </dl>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-suave">
                {c.notas.map((x) => (
                  <li key={x}>{x}</li>
                ))}
              </ul>
            </Tarjeta>
          </div>
        )
      }}
    </Estado>
  )
}
