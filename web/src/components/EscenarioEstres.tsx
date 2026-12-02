import { useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { cargarArchivo, useArchivos } from '../lib/data'
import { fmtPct, nombreMes } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'
import type { Abierto } from '../lib/types'
import { Lectura, TablaDatos } from './Lectura'
import { Aviso, ChartCard, Estado, Indicador } from './ui'

interface Paso {
  mes_del_choque: number
  mes_calendario: number
  analogo: string
  razon_frente_a_2019: number
  base_2024_pct: number
  escenario_pct: number
  cuartos_noche_ocupados_perdidos: number
}
interface DestinoEscenario {
  nombre: string
  trayectoria: Paso[]
  minimo_pct: number
  meses_bajo_la_mitad_de_la_base: number
  cuartos_noche_ocupados_perdidos_16_meses: number
  pct_de_los_ocupados_de_2024_primeros_12_meses: number
}
interface EscenarioFile extends Abierto {
  tipo: 'ESCENARIO'
  metodo: string
  destinos: Record<string, DestinoEscenario>
  limitaciones: string[]
}

const cargarEscenario = () => cargarArchivo<EscenarioFile>('escenario_estres.json', { campos: { destinos: 'object', limitaciones: 'array' } })
const entero = (x: number) => x.toLocaleString('es-MX', { maximumFractionDigits: 0 })

/** Escenario de estrés por analogía histórica (pregunta de negocio 25). Nunca se presenta como pronóstico. */
export function EscenarioEstres({ corte }: { corte: string }) {
  const s = useArchivos([cargarEscenario])
  const [id, setId] = useState('manzanillo')
  return (
    <Estado s={s}>
      {([e]) => {
        const d = e.destinos[id] ?? Object.values(e.destinos)[0]
        if (!d) return null
        const etiquetas = d.trayectoria.map((p) => `M${p.mes_del_choque} (${nombreMes(p.mes_calendario).slice(0, 3)})`)
        const opcion = {
          aria: { enabled: true, decal: { show: true } },
          legend: { top: 0 },
          grid: { left: 44, right: 12, top: 40, bottom: 40 },
          tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number) },
          xAxis: { type: 'category', data: etiquetas, axisLabel: { interval: 'auto', rotate: 30 } },
          yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
          series: [
            { name: 'Ocupación de 2024 (observada, base)', type: 'line', symbol: 'circle', data: d.trayectoria.map((p) => p.base_2024_pct), lineStyle: { color: COLORES.azul }, itemStyle: { color: COLORES.azul } },
            {
              name: 'ESCENARIO: con una caída como la de 2020-2021',
              type: 'line',
              symbol: 'triangle',
              data: d.trayectoria.map((p) => p.escenario_pct),
              lineStyle: { color: COLORES.calido, type: 'dashed' },
              itemStyle: { color: COLORES.calido },
              areaStyle: { color: 'rgba(180,83,15,0.10)' },
            },
          ],
        }
        return (
          <div className="space-y-4">
            <Aviso titulo="Esto es un ESCENARIO, no un pronóstico">
              Responde «¿qué pasaría si se repitiera una caída con el perfil de 2020-2021?». No estima si ocurrirá ni cuándo. {e.metodo}
            </Aviso>
            <div className="flex flex-wrap items-center gap-2 text-sm" role="group" aria-label="Destino del escenario">
              {Object.entries(e.destinos).map(([k, v]) => (
                <button
                  key={k}
                  type="button"
                  aria-pressed={k === id}
                  onClick={() => setId(k)}
                  className={`rounded-lg border px-3 py-1.5 font-semibold ${k === id ? 'border-azul bg-azul text-white' : 'border-suave bg-white text-azul hover:bg-arena-suave'}`}
                >
                  {v.nombre}
                </button>
              ))}
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <Indicador etiqueta="Ocupación mínima del escenario" valor={fmtPct(d.minimo_pct)} nota="El peor mes de los 16 de la analogía." tipo="ESCENARIO" />
              <Indicador
                etiqueta="Cuartos-noche ocupados que se perderían"
                valor={entero(d.cuartos_noche_ocupados_perdidos_16_meses)}
                nota={`En 16 meses. Los primeros 12 equivalen a ${fmtPct(d.pct_de_los_ocupados_de_2024_primeros_12_meses)} de los ocupados de 2024.`}
                tipo="ESCENARIO"
              />
              <Indicador etiqueta="Meses por debajo de la mitad de lo normal" valor={String(d.meses_bajo_la_mitad_de_la_base)} nota="Meses en que la ocupación caería a menos de la mitad de la de 2024." tipo="ESCENARIO" />
            </div>
            <ChartCard
              titulo={`${d.nombre}: con una caída como la de 2020-2021, la ocupación bajaría a ${fmtPct(d.minimo_pct)} en el peor mes`}
              unidad="Ocupación hotelera mensual, %: 2024 observado frente al escenario (meses desde el inicio del choque)"
              fuente={FUENTE_DATATUR}
              actualizacion={corte}
              como="Para cada mes de 2020-03 a 2021-06 se calcula su ocupación dividida entre la del mismo mes de 2019 y se multiplica por la ocupación del mismo mes de 2024. Los cuartos-noche perdidos usan los cuartos disponibles de 2024."
              limite={e.limitaciones.join(' ')}
              tipo="ESCENARIO"
            >
              <Chart option={opcion} etiqueta={`Escenario de estrés de la ocupación de ${d.nombre}`} alto={320} />
              <Lectura
                significa="Una prueba de estrés: aplica a la ocupación de hoy la caída relativa que se observó en la pandemia, mes por mes."
                interpretar="La distancia entre las dos líneas es la ocupación que se perdería. La recuperación del escenario sigue el ritmo observado entonces."
                sirve="Dimensionar reservas de caja, plantilla y compromisos de un hotel o de un programa público ante un choque severo, sin suponer que vaya a ocurrir."
              />
              <TablaDatos
                titulo={`Trayectoria del escenario de ${d.nombre}`}
                columnas={['Mes del choque', 'Mes análogo', 'Razón frente a 2019', 'Base 2024', 'Escenario']}
                filas={d.trayectoria.map((p) => [p.mes_del_choque, p.analogo, p.razon_frente_a_2019.toLocaleString('es-MX', { maximumFractionDigits: 2 }), fmtPct(p.base_2024_pct), fmtPct(p.escenario_pct)])}
              />
            </ChartCard>
          </div>
        )
      }}
    </Estado>
  )
}
