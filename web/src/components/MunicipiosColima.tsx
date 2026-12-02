import { useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { cargarMunicipios } from '../lib/archivosE4'
import { useArchivos } from '../lib/data'
import { fmtFecha } from '../lib/format'
import { Lectura, TablaDatos } from './Lectura'
import { ChartCard, Estado, Vacio } from './ui'

type Celda = { establecimientos: number | null; rango: string | null }
/** Valor para dibujar: el conteo exacto o el mínimo del rango (la barra discontinua indica que es rango). */
const base = (v?: Celda) => (v == null ? 0 : (v.establecimientos ?? Number((v.rango ?? '1').split(/[^0-9]+/)[0] || 1)))
const valor = (v?: Celda) => (v == null ? '—' : v.establecimientos != null ? v.establecimientos.toLocaleString('es-MX') : `${v.rango} (rango)`)

/** Manzanillo frente a los demás municipios de Colima, por grupo de actividad (DENUE, Cuantificar). */
export function MunicipiosColima() {
  const s = useArchivos([cargarMunicipios])
  const [grupo, setGrupo] = useState('hospedaje')
  return (
    <Estado s={s}>
      {([m]) => {
        if (!m.disponible || !m.municipios || !m.grupos) {
          return (
            <Vacio titulo="Comparación municipal sin datos todavía">
              <p>{m.motivo}</p>
            </Vacio>
          )
        }
        const grupos = m.grupos
        const sel = grupos.some((g) => g.grupo === grupo) ? grupo : (grupos[0]?.grupo ?? 'hospedaje')
        const nombreSel = grupos.find((g) => g.grupo === sel)?.nombre ?? sel
        const orden = [...m.municipios].sort((a, b) => base(b.grupos[sel]) - base(a.grupos[sel]))
        const man = m.municipios.find((x) => x.es_manzanillo)
        const lugar = orden.findIndex((x) => x.es_manzanillo) + 1
        const opcion = {
          aria: { enabled: true, decal: { show: true } },
          grid: { left: 120, right: 48, top: 8, bottom: 24 },
          tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, formatter: (p: { dataIndex: number }[]) => { const x = orden[p[0]?.dataIndex ?? 0]; return x ? `${x.nombre}: ${valor(x.grupos[sel])}` : '' } },
          xAxis: { type: 'value', minInterval: 1 },
          yAxis: { type: 'category', inverse: true, data: orden.map((x) => x.nombre) },
          series: [
            {
              name: `${nombreSel} (observado)`,
              type: 'bar',
              barMaxWidth: 22,
              data: orden.map((x) => ({
                value: base(x.grupos[sel]),
                itemStyle: x.grupos[sel]?.establecimientos == null ? { color: 'rgba(180,83,15,0.25)', borderColor: COLORES.calido, borderType: 'dashed' } : { color: x.es_manzanillo ? COLORES.calido : COLORES.azul },
              })),
              label: { show: true, position: 'right', fontSize: 11, formatter: (p: { dataIndex: number }) => valor(orden[p.dataIndex]?.grupos[sel]) },
            },
          ],
        }
        return (
          <ChartCard
            titulo={`En ${nombreSel.toLowerCase()}, Manzanillo ocupa el lugar ${lugar} de ${orden.length} municipios de Colima (${man?.grupos[sel]?.establecimientos != null ? man.grupos[sel]?.establecimientos?.toLocaleString('es-MX') : `entre ${(man?.grupos[sel]?.rango ?? '').replace(' a ', ' y ').replace('-', ' y ')}`} establecimientos)`}
            unidad="Establecimientos registrados en el DENUE por municipio del estado de Colima"
            fuente="DENUE (INEGI), API de consulta (Cuantificar); agregado propio"
            actualizacion={fmtFecha(m.fecha_referencia)}
            como="Un conteo del DENUE por municipio y grupo de actividad. Los valores de 1 o 2 se muestran como rango (barra discontinua); no se publican totales del estado ni por municipio."
            limite={(m.limitaciones ?? []).join(' ')}
            tipo="observado"
            acciones={
              <label className="flex flex-wrap items-center gap-2 text-sm">
                <span className="font-semibold text-azul">Actividad</span>
                <select value={sel} onChange={(ev) => setGrupo(ev.target.value)} className="rounded-lg border border-suave bg-white px-3 py-1.5">
                  {grupos.map((g) => (
                    <option key={g.grupo} value={g.grupo}>
                      {g.nombre}
                    </option>
                  ))}
                </select>
              </label>
            }
          >
            <Chart option={opcion} etiqueta={`Establecimientos de ${nombreSel.toLowerCase()} por municipio de Colima`} alto={340} />
            <Lectura
              significa="Cuántos establecimientos de cada actividad turística registra el DENUE en cada municipio del estado."
              interpretar="Compara la escala de Manzanillo con Colima, Villa de Álvarez, Tecomán y el resto. Es oferta registrada, no demanda ni ocupación."
              sirve="Ubicar a Manzanillo dentro del estado y detectar municipios con poca oferta complementaria para proyectos regionales."
            />
            <TablaDatos
              titulo="Establecimientos por municipio y actividad"
              columnas={['Municipio', ...grupos.map((g) => g.nombre)]}
              filas={m.municipios.map((x) => [x.nombre, ...grupos.map((g) => valor(x.grupos[g.grupo]))])}
            />
          </ChartCard>
        )
      }}
    </Estado>
  )
}
