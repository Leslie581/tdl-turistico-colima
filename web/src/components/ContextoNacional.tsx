import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { cargarMeta, cargarMultivariado } from '../lib/archivos'
import { cargarPlayaCiudades } from '../lib/archivosE4'
import { useArchivos } from '../lib/data'
import { fmtFecha, fmtPct } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'
import type { Parecido } from '../lib/tiposE4'
import { Lectura, TablaDatos } from './Lectura'
import { ChartCard, Estado, Tarjeta } from './ui'

/** Peso de los destinos de playa frente a las ciudades, por año. Pregunta de negocio 27. */
export function PlayaCiudades() {
  const s = useArchivos([cargarPlayaCiudades, cargarMeta])
  return (
    <Estado s={s}>
      {([p, meta]) => {
        const fin = p.anios.length - 1
        const cuartos = p.peso_playa_pct.cuartos_disponibles
        const llegadas = p.peso_playa_pct.llegadas_turistas
        const nDest = (g: string, i: number) => p.grupos[g]?.n_destinos[i] ?? 0
        const opcion = {
          aria: { enabled: true, decal: { show: true } },
          legend: { top: 0 },
          grid: { left: 48, right: 16, top: 40, bottom: 28 },
          tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
          xAxis: { type: 'category', data: p.anios.map(String) },
          yAxis: { type: 'value', scale: true, axisLabel: { formatter: '{value} %' } },
          series: [
            { name: 'Peso de los destinos de playa en cuartos disponibles', type: 'line', symbol: 'circle', symbolSize: 8, data: cuartos, itemStyle: { color: COLORES.azul }, lineStyle: { color: COLORES.azul } },
            {
              name: 'Peso de los destinos de playa en llegadas de turistas',
              type: 'line',
              symbol: 'rect',
              symbolSize: 8,
              data: llegadas,
              itemStyle: { color: COLORES.turquesa },
              lineStyle: { color: COLORES.turquesa, type: 'dashed' },
              markArea: { silent: true, itemStyle: { color: 'rgba(180,83,15,0.12)' }, label: { color: COLORES.calido, fontSize: 11 }, data: [[{ name: 'COVID', xAxis: '2020' }, { xAxis: '2021' }]] },
            },
          ],
        }
        return (
          <ChartCard
            titulo={`En ${p.anios[fin]}, los destinos de playa tuvieron ${fmtPct(cuartos[fin])} de los cuartos y ${fmtPct(llegadas[fin])} de las llegadas de los destinos monitoreados`}
            unidad="Participación de los destinos de playa en la suma de playa y ciudades de DataTur, % (cuartos disponibles y llegadas de turistas)"
            fuente={FUENTE_DATATUR}
            actualizacion={fmtFecha(meta.generado_utc)}
            como="Para cada año se suman los destinos con los 12 meses del año y se divide lo de los destinos de playa entre el total de playa y ciudades. Se muestra cuántos destinos entran cada año."
            limite="Es la participación dentro de los destinos que monitorea DataTur, no el total del país. El eje no empieza en cero para ver el cambio. 2020 y 2021 están afectados por el COVID."
            tipo="observado"
          >
            <Chart option={opcion} etiqueta="Peso de los destinos de playa frente a las ciudades, por año" alto={300} />
            <Lectura
              significa="Qué parte de las habitaciones y de los turistas del conjunto de destinos monitoreados corresponde a los de playa, y qué parte a las ciudades."
              interpretar="Si el peso de playa en llegadas sube más que en cuartos, la playa atrae más turistas por cuarto disponible. Si ambas líneas se separan, la oferta y la demanda se están moviendo en direcciones distintas."
              sirve="Ubicar a Manzanillo en su segmento y ver si el mercado de playa crece más o menos que el de ciudades."
            />
            <TablaDatos
              titulo="Peso de los destinos de playa y destinos considerados por año"
              columnas={['Año', 'Playa: cuartos', 'Playa: llegadas', 'Destinos de playa', 'Destinos de ciudad']}
              filas={p.anios.map((a, i) => [a, fmtPct(cuartos[i]), fmtPct(llegadas[i]), nDest('Centros de Playa', i), nDest('Ciudades', i)])}
            />
          </ChartCard>
        )
      }}
    </Estado>
  )
}

/** Centros de playa con un perfil parecido al de Manzanillo (cercanía en el plano PC1-PC2). Pregunta de negocio 5. */
export function ParecidosManzanillo() {
  const s = useArchivos([cargarMultivariado])
  return (
    <Estado s={s}>
      {([m]) => {
        const lista = (m as { parecidos_a_manzanillo?: Parecido[] }).parecidos_a_manzanillo
        if (!lista || lista.length === 0) return null
        return (
          <Tarjeta>
            <h3 className="text-lg font-bold text-azul">Destinos de playa con un perfil parecido al de Manzanillo</h3>
            <p className="mt-1 text-sm text-suave">
              Ordenados por cercanía en el plano de los dos primeros componentes del análisis multivariado de 19 centros de playa (7 variables de ocupación, oferta y estadía).
            </p>
            <ol className="mt-3 divide-y divide-linea text-sm">
              {lista.map((p, i) => (
                <li key={p.centro} className="flex flex-wrap items-baseline justify-between gap-2 py-1.5">
                  <span>
                    <span className="font-semibold text-azul">{i + 1}. {p.centro}</span> <span className="text-suave">({p.grupo})</span>
                  </span>
                  <span className="text-suave">distancia {p.distancia.toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</span>
                </li>
              ))}
            </ol>
            <Lectura
              significa="Los centros de playa cuyo conjunto de indicadores (ocupación, oferta, llegadas, estadía) se parece más al de Manzanillo."
              interpretar="Una distancia pequeña significa un perfil parecido; no significa que sean competidores directos ni que se comporten igual en el futuro. Con 19 centros y dos componentes que resumen solo una parte de la variación, la cercanía es orientativa."
              sirve="Elegir con quién compararse al fijar metas: un destino de perfil parecido es una referencia más justa que el líder nacional."
            />
          </Tarjeta>
        )
      }}
    </Estado>
  )
}
