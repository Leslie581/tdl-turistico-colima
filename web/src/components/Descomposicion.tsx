import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { cargarDescomposicion } from '../lib/archivosE4'
import { useArchivos } from '../lib/data'
import { fmtPct, fmtPeriodo } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'
import type { DescomposicionDestino } from '../lib/tiposE4'
import { Lectura } from './Lectura'
import { Aviso, ChartCard, Estado, Indicador, Tarjeta } from './ui'

const nivel = (x: number) => (x < 0.3 ? 'débil' : x < 0.6 ? 'moderada' : 'marcada')
const num = (x: number, d = 1) => x.toLocaleString('es-MX', { minimumFractionDigits: d, maximumFractionDigits: d })

function cambiosDeComposicion(d: DescomposicionDestino, periodos: string[]): string[] {
  const n = d.n_categorias
  if (!n) return []
  const out: string[] = []
  for (let i = 1; i < n.length; i++) if (n[i] !== n[i - 1]) out.push(`${fmtPeriodo(periodos[i] ?? '', true)} (de ${n[i - 1]} a ${n[i]} categorías)`)
  return out
}

/** Descomposición de la serie mensual (tendencia, estacionalidad y residuo) y meses atípicos. Preguntas de negocio 21 y 22. */
export function Descomposicion({ destino, corte }: { destino: string; corte: string }) {
  const s = useArchivos([cargarDescomposicion])
  return (
    <Estado s={s}>
      {([r]) => {
        const d = r.destinos[destino]
        if (!d) return <Aviso>Este destino no tiene descomposición en el contrato de datos.</Aviso>
        const etiquetas = r.periodos
        const marcadas = new Set(d.anomalias.map((a) => a.periodo))
        const comp = cambiosDeComposicion(d, etiquetas)
        const eje = (i: number, mostrar: boolean) => ({
          type: 'category' as const,
          gridIndex: i,
          data: etiquetas,
          axisLabel: { show: mostrar, interval: typeof window !== 'undefined' && window.innerWidth < 640 ? 23 : 11, formatter: (v: string) => v.slice(0, 4) },
          axisTick: { show: mostrar },
        })
        const ejeY = (i: number, nombre: string) => ({ type: 'value' as const, gridIndex: i, name: nombre, nameGap: 8, axisLabel: { formatter: '{value}' } })
        const opcion = {
          aria: { enabled: true, decal: { show: true } },
          legend: { top: 0, type: 'scroll' },
          axisPointer: { link: [{ xAxisIndex: 'all' }] },
          tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => (v == null ? 'sin dato' : num(v as number, 1)) },
          grid: [
            { left: 52, right: 14, top: 48, height: '32%' },
            { left: 52, right: 14, top: '51%', height: '17%' },
            { left: 52, right: 14, top: '75%', height: '15%' },
          ],
          xAxis: [eje(0, false), eje(1, false), eje(2, true)],
          yAxis: [ejeY(0, '% ocupación'), ejeY(1, 'pp'), ejeY(2, 'pp')],
          series: [
            { name: 'Observado', type: 'line', xAxisIndex: 0, yAxisIndex: 0, symbol: 'none', data: d.observado, lineStyle: { color: COLORES.azul, width: 1.6 } },
            { name: 'Tendencia', type: 'line', xAxisIndex: 0, yAxisIndex: 0, symbol: 'none', data: d.tendencia, lineStyle: { color: COLORES.turquesa, width: 3, type: 'dashed' } },
            { name: 'Estacionalidad (puntos sobre o bajo la tendencia)', type: 'line', xAxisIndex: 1, yAxisIndex: 1, symbol: 'none', data: d.estacional, lineStyle: { color: COLORES.violeta, width: 1.6 } },
            {
              name: 'Residuo (lo que no explican tendencia ni estación)',
              type: 'bar',
              xAxisIndex: 2,
              yAxisIndex: 2,
              data: d.residuo.map((v, i) => ({ value: v, itemStyle: { color: marcadas.has(etiquetas[i] ?? '') ? COLORES.calido : COLORES.gris } })),
            },
          ],
        }
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <Indicador
                etiqueta="Fuerza de la estacionalidad"
                valor={num(d.fuerza_estacional, 2)}
                nota={`Índice de 0 a 1: qué tan regular es el patrón que se repite cada año. No es un porcentaje. Sin los meses de COVID: ${num(d.fuerza_estacional_sin_covid, 2)}.`}
                tipo="observado"
              />
              <Indicador
                etiqueta="Fuerza de la tendencia"
                valor={num(d.fuerza_tendencia, 2)}
                nota="Índice de 0 a 1: qué tan marcado es el movimiento de fondo (sube o baja a lo largo de los años). No es un porcentaje."
                tipo="observado"
              />
              <Indicador
                etiqueta="Meses atípicos"
                valor={String(d.anomalias.length)}
                nota={`De ${etiquetas.length} meses; el residuo típico es de ±${num(d.desviacion_residuo_pp, 1)} puntos.`}
                tipo="observado"
              />
            </div>

            {comp.length > 0 && (
              <Aviso titulo="La composición de DataTur cambió en este destino">
                El número de categorías de hotel que reportan pasó de un valor a otro en: {comp.join('; ')}. Parte de los cambios de nivel de la tendencia puede deberse a esa composición y no a la demanda.
              </Aviso>
            )}

            <ChartCard
              titulo={`${d.nombre}: la estacionalidad es ${nivel(d.fuerza_estacional)} (${nivel(d.fuerza_estacional_sin_covid)} sin los meses de COVID) y la tendencia es ${nivel(d.fuerza_tendencia)}`}
              unidad="Ocupación hotelera mensual descompuesta en tendencia, estacionalidad y residuo (puntos porcentuales; 2016 a 2024)"
              fuente={FUENTE_DATATUR}
              actualizacion={corte}
              como="Descomposición STL robusta (período de 12 meses) de la ocupación mensual: observado = tendencia + estacionalidad + residuo, exactamente. La fuerza es max(0, 1 − Var(residuo) / Var(componente + residuo)); no son porcentajes de la varianza y no suman 100 %."
              limite="El residuo mezcla el ruido de medición con variación real. Las barras cálidas son meses atípicos: son una marca para revisar, no una causa ni un error. 2020 a 2021 incluyen el COVID."
              tipo="observado"
            >
              <Chart option={opcion} etiqueta={`Descomposición de la ocupación mensual de ${d.nombre}: serie con tendencia, estacionalidad y residuo`} alto={520} />
              <Lectura
                significa="La línea de arriba es la ocupación real del mes; se separa en lo que sube o baja con los años (tendencia), lo que se repite cada año (estacionalidad) y lo que queda (residuo)."
                interpretar="Si el residuo es chico, el mes se explica bien por la estación y la tendencia. Barras grandes del residuo marcan meses que se alejaron de lo esperado."
                sirve="Distinguir un mes flojo normal (temporada baja) de un cambio de fondo o de un mes realmente fuera de lo común, antes de reaccionar con precios o gasto."
              />
            </ChartCard>

            <Tarjeta>
              <h3 className="text-lg font-bold text-azul">Meses atípicos de {d.nombre}</h3>
              <p className="mt-1 text-sm text-suave">
                {r.lectura.anomalia} Umbral: |puntaje z robusto| mayor que {r.umbral_z_robusto}. «Dentro de la ventana COVID» compara solo la fecha con {fmtPeriodo(r.ventana_covid.inicio, true)} a{' '}
                {fmtPeriodo(r.ventana_covid.fin, true)}; no prueba que el COVID sea la causa.
              </p>
              {d.anomalias.length === 0 ? (
                <p className="mt-2 text-sm">Ningún mes supera el umbral.</p>
              ) : (
                <div className="mt-2 overflow-x-auto">
                  <table className="w-full min-w-[520px] text-left text-sm">
                    <caption className="sr-only">Meses atípicos de la ocupación mensual</caption>
                    <thead className="bg-arena-suave">
                      <tr>
                        {['Mes', 'Ocupación observada', 'Esperada', 'Diferencia', 'Sentido', 'Ventana COVID'].map((h) => (
                          <th key={h} scope="col" className="px-2 py-1.5 font-semibold text-azul">
                            {h}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {d.anomalias.map((a) => (
                        <tr key={a.periodo} className="border-t border-linea">
                          <td className="px-2 py-1">{fmtPeriodo(a.periodo, true)}</td>
                          <td className="px-2 py-1">{fmtPct(a.observado_pct)}</td>
                          <td className="px-2 py-1">{fmtPct(a.esperado_pct)}</td>
                          <td className="px-2 py-1">{`${a.residuo_pp > 0 ? '+' : '−'}${num(Math.abs(a.residuo_pp), 1)} pp`}</td>
                          <td className="px-2 py-1">{a.sentido}</td>
                          <td className="px-2 py-1">{a.en_ventana_covid ? 'dentro' : 'fuera'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
              <Lectura
                significa="Meses cuya ocupación quedó muy lejos de lo que el patrón de ese mes y la tendencia permitían esperar."
                interpretar="«Esperada» es tendencia más estacionalidad. Una diferencia grande hacia abajo es un mes peor de lo normal; hacia arriba, mejor de lo normal. Los meses fuera de la ventana COVID no tienen una causa documentada aquí."
                sirve="Saber qué meses revisar con datos propios del hotel (calendario, cierres, eventos) antes de usarlos para fijar metas o presupuestos."
              />
            </Tarjeta>
          </div>
        )
      }}
    </Estado>
  )
}
