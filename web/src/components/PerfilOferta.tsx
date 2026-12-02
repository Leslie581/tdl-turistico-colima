import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { cargarOfertaPerfil } from '../lib/archivosE4'
import { useArchivos } from '../lib/data'
import { fmtFecha } from '../lib/format'
import type { Intervalo } from '../lib/tiposE4'
import { Lectura } from './Lectura'
import { Aviso, ChartCard, Estado, Tarjeta } from './ui'

const FUENTE = 'DENUE (INEGI), establecimientos de hospedaje del municipio de Manzanillo; agregado propio'

const cuenta = (i: Intervalo) => (i.exacto ? String(i.minimo) : `${i.minimo} a ${i.maximo}`)

/** Barras horizontales con el conteo publicado y, apilado, lo que pueden añadir las celdas protegidas (1 o 2 establecimientos). */
function opcionBarras(nombres: string[], filas: Intervalo[], ancho: number) {
  return {
    aria: { enabled: true, decal: { show: true } },
    grid: { left: ancho, right: 44, top: 8, bottom: 24 },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (p: unknown) => {
        const i = (p as { dataIndex: number }[])[0]?.dataIndex ?? 0
        const f = filas[i]
        if (!f) return ''
        return `${nombres[i]}<br/>${cuenta(f)} establecimientos${f.exacto ? '' : ' (rango por celdas protegidas)'}`
      },
    },
    xAxis: { type: 'value', minInterval: 1 },
    yAxis: { type: 'category', inverse: true, data: nombres, axisLabel: { width: ancho - 12, overflow: 'break' } },
    series: [
      {
        name: 'Con conteo publicado',
        type: 'bar',
        stack: 'n',
        barMaxWidth: 24,
        data: filas.map((f) => f.minimo),
        itemStyle: { color: COLORES.azul },
        label: { show: true, position: 'insideRight', color: '#fff', fontSize: 11, formatter: (p: { dataIndex: number }) => {
          const f = filas[p.dataIndex]
          return f && f.minimo > 0 ? cuenta(f) : ''
        },
      },
      },
      {
        name: 'Posible aporte de celdas protegidas',
        type: 'bar',
        stack: 'n',
        barMaxWidth: 24,
        data: filas.map((f) => f.maximo - f.minimo),
        itemStyle: { color: 'rgba(180,83,15,0.25)', borderColor: COLORES.calido, borderType: 'dashed', borderWidth: 1 },
      },
    ],
  }
}

function esAnchoPequeno(): boolean {
  return typeof window !== 'undefined' && window.innerWidth < 640
}

/** Tamaño, tipo e incorporación al directorio de los establecimientos de hospedaje. Preguntas de negocio 13, 14 y 15. */
export function PerfilOferta() {
  const s = useArchivos([cargarOfertaPerfil])
  return (
    <Estado s={s}>
      {([o]) => {
        const corte = fmtFecha(o.fecha_referencia)
        const total = o.total_establecimientos
        const nombresE = o.por_estrato.map((e) => e.estrato)
        const nombresC = [...o.por_clase].sort((a, b) => b.maximo - a.maximo).map((c) => c.clase)
        const clasesOrd = nombresC.map((n) => o.por_clase.find((c) => c.clase === n)!)
        const micro = o.por_estrato[0]
        const topClase = clasesOrd[0]
        const piso = Math.max(...o.por_clase.map((c) => c.minimo))
        const lideres = clasesOrd.filter((c) => c.maximo >= piso)
        if (!micro || !topClase) return <Aviso>No hay datos suficientes para el perfil de la oferta.</Aviso>
        const inc = o.incorporacion_al_directorio
        const estratos = o.por_estrato.map((e) => e.estrato)
        const clases = o.por_clase
        const celda = (scian: string, estrato: string) => o.cruce_clase_estrato.find((c) => c.scian === scian && c.estrato === estrato)
        const anchoE = esAnchoPequeno() ? 112 : 150
        const anchoC = esAnchoPequeno() ? 150 : 250
        const optAlta = {
          aria: { enabled: true, decal: { show: true } },
          grid: { left: 48, right: 12, top: 28, bottom: 36 },
          tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => `${v} establecimientos` },
          xAxis: { type: 'category', data: inc.periodos.map((p) => p.periodo), axisLabel: { interval: 0, width: 70, overflow: 'break' } },
          yAxis: { type: 'value', minInterval: 1 },
          series: [
            {
              name: 'Establecimientos actuales por periodo de incorporación',
              type: 'bar',
              barMaxWidth: 46,
              data: inc.periodos.map((p) => ({ value: p.establecimientos, itemStyle: { color: p.desde <= inc.anio_con_mas_altas.anio && inc.anio_con_mas_altas.anio <= p.hasta ? COLORES.calido : COLORES.azul } })),
              label: { show: true, position: 'top', fontSize: 11, color: COLORES.texto, formatter: (p: { dataIndex: number }) => {
                  const q = inc.periodos[p.dataIndex]
                  return q ? `${q.establecimientos} (${q.pct.toLocaleString('es-MX', { maximumFractionDigits: 1 })} %)` : ''
                },
              },
            },
          ],
        }
        return (
          <div className="space-y-5">
            <ChartCard
              titulo={`${micro.exacto ? micro.minimo : `Entre ${micro.minimo} y ${micro.maximo}`} de los ${total} establecimientos de hospedaje tienen de 0 a 5 personas ocupadas`}
              unidad="Número de establecimientos de hospedaje por tamaño de personal ocupado (rango del DENUE)"
              fuente={FUENTE}
              actualizacion={corte}
              como="Se cuentan los establecimientos del DENUE por su estrato de personal ocupado. Donde una celda tiene 1 o 2 establecimientos no se publica el número exacto: el total del estrato se muestra como rango (azul = conteo publicado; cálido discontinuo = lo que pueden añadir esas celdas)."
              limite="Mide establecimientos, no cuartos ni ocupación; el estrato es el personal declarado en el directorio. Es el municipio de Manzanillo, que no equivale al centro de playa de DataTur."
              tipo="observado"
            >
              <Chart option={opcionBarras(nombresE, o.por_estrato, anchoE)} etiqueta="Establecimientos de hospedaje por tamaño de personal ocupado" alto={300} />
              <Lectura
                significa="Cuántos negocios de hospedaje hay de cada tamaño, medido por las personas que emplean."
                interpretar="Las barras más largas son los tamaños más comunes. Los hoteles con más de 100 personas ocupadas son pocos frente a los negocios de hasta 10 personas."
                sirve="Entender con qué tipo de empresa se trata: una asociación, un programa de capacitación o un crédito no se diseña igual para microhoteles que para hoteles grandes."
              />
            </ChartCard>

            <ChartCard
              titulo={
                lideres.length > 1
                  ? `Las clases con más establecimientos son ${lideres.map((c) => `${c.clase} (${cuenta(c)})`).join(' y ')}, de ${total} en total`
                  : `${topClase.clase} es la clase con más establecimientos (${cuenta(topClase)} de ${total})`
              }
              unidad="Número de establecimientos de hospedaje por tipo de alojamiento (clase de actividad SCIAN)"
              fuente={FUENTE}
              actualizacion={corte}
              como="Se cuentan los establecimientos por la clase de actividad que registra el DENUE. Igual que en el gráfico anterior, 1 o 2 establecimientos en una celda se publican solo como rango."
              limite="Es la clasificación del directorio: no distingue hoteles de cadena de independientes ni dice cuántos cuartos tiene cada uno."
              tipo="observado"
            >
              <Chart option={opcionBarras(nombresC, clasesOrd, anchoC)} etiqueta="Establecimientos de hospedaje por tipo de alojamiento" alto={300} />
              <Lectura
                significa="Qué tipos de alojamiento forman la oferta: hoteles con y sin otros servicios, departamentos amueblados, cabañas, pensiones y moteles."
                interpretar="Compara las barras para ver la mezcla; los departamentos y casas amueblados y las cabañas muestran cuánto pesa el alojamiento no hotelero."
                sirve="Segmentar la oferta (quién compite con quién) y detectar si la regulación, la promoción o la inversión deben dirigirse a hoteles o a alojamiento alternativo."
              />
              <details className="mt-3 text-sm">
                <summary className="cursor-pointer font-semibold text-turquesa-texto">Ver el cruce de tipo y tamaño</summary>
                <div className="mt-2 overflow-x-auto">
                  <table className="w-full min-w-[640px] text-left">
                    <caption className="sr-only">Establecimientos por tipo de alojamiento y tamaño de personal</caption>
                    <thead className="bg-arena-suave">
                      <tr>
                        <th scope="col" className="px-2 py-1.5 font-semibold text-azul">
                          Tipo de alojamiento
                        </th>
                        {estratos.map((e) => (
                          <th key={e} scope="col" className="px-2 py-1.5 font-semibold text-azul">
                            {e.replace(' personas', '')}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {clases.map((c) => (
                        <tr key={c.scian} className="border-t border-linea">
                          <th scope="row" className="px-2 py-1 font-medium">
                            {c.clase}
                          </th>
                          {estratos.map((e) => {
                            const x = celda(c.scian, e)
                            return (
                              <td key={e} className={`px-2 py-1 ${x && x.establecimientos == null ? 'bg-calido-fondo text-calido' : ''}`}>
                                {!x ? '0' : x.establecimientos != null ? x.establecimientos : x.rango}
                              </td>
                            )
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className="mt-1 text-suave">Las celdas con fondo cálido tienen 1 o 2 establecimientos y se publican como rango (RNF-PRI-03).</p>
              </details>
            </ChartCard>

            <ChartCard
              titulo={`${inc.anio_con_mas_altas.pct.toLocaleString('es-MX', { maximumFractionDigits: 1 })} % de los establecimientos actuales (${inc.anio_con_mas_altas.establecimientos} de ${total}) se incorporaron al directorio en ${inc.anio_con_mas_altas.anio}`}
              unidad="Número de establecimientos que figuran hoy en el DENUE, por periodo en que se incorporaron al directorio"
              fuente={FUENTE}
              actualizacion={corte}
              como="Se agrupa el campo Fecha_Alta del DENUE en periodos fijos. Si un periodo tuviera 1 o 2 establecimientos se fusiona con el vecino para proteger la privacidad."
              limite="Fecha_Alta es la fecha de incorporación al directorio, no la de apertura del negocio, y solo se ven los establecimientos que siguen en el directorio (sesgo de supervivencia)."
              tipo="observado"
            >
              <Aviso titulo="Cómo leer esta gráfica" tono="azul">
                {inc.significado} Una concentración en un solo periodo indica cuándo el directorio incorporó esos registros, no que ese año se hayan abierto muchos negocios.
              </Aviso>
              <div className="mt-3">
                <Chart option={optAlta} etiqueta="Establecimientos por periodo de incorporación al DENUE" alto={300} />
              </div>
              <Lectura
                significa="Cuántos de los negocios que existen hoy fueron registrados en el directorio en cada periodo."
                interpretar="La barra cálida es el periodo con más incorporaciones. Una barra alta puede reflejar una incorporación masiva de registros al directorio, no necesariamente muchas aperturas."
                sirve="Saber qué tan reciente es el registro de los negocios actuales; para medir cuántos abren y cuántos cierran haría falta una fuente con bajas."
              />
              <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-suave">
                {inc.limitaciones.map((l) => (
                  <li key={l}>{l}</li>
                ))}
              </ul>
            </ChartCard>

            <Tarjeta>
              <h3 className="text-lg font-bold text-azul">Límites de esta sección</h3>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-suave">
                {o.limitaciones.map((l) => (
                  <li key={l}>{l}</li>
                ))}
              </ul>
              <p className="mt-2 text-xs text-suave">{o.atribucion}</p>
            </Tarjeta>
          </div>
        )
      }}
    </Estado>
  )
}
