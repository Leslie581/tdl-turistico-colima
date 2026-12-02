import { useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES, PALETA, SIMBOLOS, TRAZOS } from '../charts/echarts'
import { cargarCategorias } from '../lib/archivosE4'
import { useArchivos } from '../lib/data'
import { fmtPct } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'
import type { CategoriaSerie, CategoriasDestino } from '../lib/tiposE4'
import { Lectura, TablaDatos } from './Lectura'
import { Aviso, ChartCard, Estado } from './ui'

type Metrica = 'ocupacion' | 'participacion'

const VACIA: CategoriaSerie = { ocupacion_pct: [], participacion_cuartos_pct: [], cuartos_disponibles_anual: [], meses_con_dato: [] }
const serieDe = (d: CategoriasDestino, c: string): CategoriaSerie => d.categorias[c] ?? VACIA

function titulo(d: CategoriasDestino, categorias: string[], i: number, anio: number): string {
  const v = categorias.map((c) => ({ c, v: serieDe(d, c).ocupacion_pct[i] ?? null })).filter((x): x is { c: string; v: number } => x.v != null)
  if (v.length < 2) return `Ocupación por categoría de hotel en ${d.nombre}`
  v.sort((a, b) => b.v - a.v)
  const alta = v[0]
  const baja = v[v.length - 1]
  if (!alta || !baja) return `Ocupación por categoría de hotel en ${d.nombre}`
  return `En ${anio}, ${d.nombre} ocupó más sus hoteles de ${alta.c} (${fmtPct(alta.v)}) que los de ${baja.c} (${fmtPct(baja.v)})`
}

function cobertura(d: CategoriasDestino, categorias: string[], anios: number[]): string[] {
  const notas: string[] = []
  for (const c of categorias) {
    const ok = anios.filter((_, i) => serieDe(d, c).ocupacion_pct[i] != null)
    if (ok.length === 0) notas.push(`${c}: sin ningún año completo.`)
    else if (ok.length < anios.length) notas.push(`${c}: solo hay datos completos en ${ok.length === 1 ? ok[0] : `${ok[0]} a ${ok[ok.length - 1]}`}.`)
  }
  return notas
}

/** Ocupación anual por categoría de hotel (preguntas de negocio 26 y complemento de la oferta). Datos de DataTur, 2 a 5 estrellas. */
export function CategoriasHotel({ destino, corte }: { destino: string; corte: string }) {
  const s = useArchivos([cargarCategorias])
  const [metrica, setMetrica] = useState<Metrica>('ocupacion')
  return (
    <Estado s={s}>
      {([cat]) => {
        const d = cat.destinos[destino]
        if (!d) return <Aviso>Este destino no tiene desglose por categoría en el contrato de datos.</Aviso>
        const iFin = cat.anios.length - 1
        const visibles = cat.categorias.filter((c) => serieDe(d, c).ocupacion_pct.some((v) => v != null))
        const notas = cobertura(d, cat.categorias, cat.anios)
        const clave = metrica === 'ocupacion' ? 'ocupacion_pct' : 'participacion_cuartos_pct'
        const series: Record<string, unknown>[] = visibles.map((c, k) => ({
          name: c,
          type: 'line',
          connectNulls: false,
          symbol: SIMBOLOS[k % SIMBOLOS.length],
          symbolSize: 8,
          lineStyle: { type: TRAZOS[k % TRAZOS.length], color: PALETA[k % PALETA.length] },
          itemStyle: { color: PALETA[k % PALETA.length] },
          data: serieDe(d, c)[clave],
          ...(k === 0
            ? {
                markArea: {
                  silent: true,
                  itemStyle: { color: 'rgba(180,83,15,0.12)' },
                  label: { color: COLORES.calido, fontSize: 11 },
                  data: [[{ name: 'COVID', xAxis: '2020' }, { xAxis: '2021' }]],
                },
              }
            : {}),
        }))
        if (metrica === 'ocupacion') {
          series.push({
            name: 'Total del destino (2 a 5 estrellas)',
            type: 'line',
            symbol: 'none',
            lineStyle: { type: 'dotted', width: 2, color: COLORES.gris },
            itemStyle: { color: COLORES.gris },
            data: d.ocupacion_total_pct,
          })
        }
        const opcion = {
          aria: { enabled: true, decal: { show: true } },
          legend: { top: 0, type: 'scroll' },
          grid: { left: 48, right: 16, top: 44, bottom: 28 },
          tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => (v == null ? 'sin año completo' : fmtPct(v as number)) },
          xAxis: { type: 'category', data: cat.anios.map(String) },
          yAxis: { type: 'value', min: 0, max: metrica === 'ocupacion' ? 100 : undefined, axisLabel: { formatter: '{value} %' } },
          series,
        }
        const encabezado = metrica === 'ocupacion' ? 'Ocupación hotelera anual por categoría, %' : 'Participación de cada categoría en los cuartos disponibles, %'
        return (
          <div className="space-y-4">
            {notas.length > 0 && (
              <Aviso titulo="DataTur no reporta todas las categorías en todos los años">
                <ul className="list-disc space-y-0.5 pl-5">
                  {notas.map((n) => (
                    <li key={n}>{n}</li>
                  ))}
                </ul>
                <p className="mt-1">Un año solo se muestra si la categoría tiene los 12 meses; los huecos de la línea son años sin dato, no ocupación cero.</p>
              </Aviso>
            )}
            <ChartCard
              titulo={titulo(d, visibles, iFin, cat.anios[iFin] ?? 0)}
              unidad={encabezado}
              fuente={FUENTE_DATATUR}
              actualizacion={corte}
              como="Para cada categoría y año: 100 × suma de cuartos ocupados (residentes y no residentes) ÷ suma de cuartos disponibles, con los 12 meses del año. Es un cociente de sumas, no un promedio de porcentajes. La participación es la parte de los cuartos disponibles del destino que corresponde a la categoría."
              limite={`Solo categorías de 2 a 5 estrellas con año completo. 2020 y 2021 (franja cálida) están afectados por el COVID. Los resultados describen a ${d.nombre} según DataTur y no representan a todo el estado de Colima.`}
              tipo="observado"
              acciones={
                <div role="group" aria-label="Qué mostrar" className="flex flex-wrap gap-2 text-sm">
                  {(['ocupacion', 'participacion'] as const).map((m) => (
                    <button
                      key={m}
                      type="button"
                      aria-pressed={metrica === m}
                      onClick={() => setMetrica(m)}
                      className={`rounded-lg border px-3 py-1.5 font-semibold ${metrica === m ? 'border-azul bg-azul text-white' : 'border-suave bg-white text-azul hover:bg-arena-suave'}`}
                    >
                      {m === 'ocupacion' ? 'Ocupación por categoría' : 'Peso de cada categoría en la oferta'}
                    </button>
                  ))}
                </div>
              }
            >
              <Chart option={opcion} etiqueta={`${encabezado} en ${d.nombre}, de ${cat.anios[0]} a ${cat.anios[iFin]}`} alto={340} />
              <Lectura
                significa="Qué tan llenos estuvieron, en promedio ponderado del año, los hoteles de cada categoría de estrellas."
                interpretar="Una línea más alta significa que, de cada 100 cuartos disponibles de esa categoría, se ocuparon más. Si la línea de una categoría queda por encima de la del total, esa categoría vende mejor que el promedio del destino."
                sirve="Decidir qué segmento conviene (por ejemplo, abrir o remodelar un hotel de 3 o de 4 estrellas) y comparar cada hotel contra su propia categoría, no contra el destino entero."
              />
              <TablaDatos
                titulo={`${encabezado} de ${d.nombre}`}
                columnas={['Año', ...visibles, ...(metrica === 'ocupacion' ? ['Total'] : [])]}
                filas={cat.anios.map((a, i) => [
                  a,
                  ...visibles.map((c) => (serieDe(d, c)[clave][i] == null ? 'sin año completo' : fmtPct(serieDe(d, c)[clave][i] as number))),
                  ...(metrica === 'ocupacion' ? [fmtPct(d.ocupacion_total_pct[i])] : []),
                ])}
              />
            </ChartCard>
          </div>
        )
      }}
    </Estado>
  )
}
