import { useMemo, useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES, PALETA } from '../charts/echarts'
import { Lectura, TablaDatos } from '../components/Lectura'
import { MapaAgeb, RANGOS } from '../components/MapaAgeb'
import { Aviso, ChartCard, Estado, Indicador, SeccionTitulo, Tarjeta, Vacio } from '../components/ui'
import { cargarEcosistema, cargarGeoAgeb } from '../lib/archivos'
import { useArchivos } from '../lib/data'
import { avisoSinDesglose } from '../lib/ecosistema'
import { fmtFecha } from '../lib/format'
import type { EcosistemaPiloto } from '../lib/tiposE4'
import type { GeoJsonAgeb } from '../lib/types'

const FUENTE = 'DENUE (INEGI), servicios turísticos del municipio de Manzanillo; límites del Marco Geoestadístico 2020 (INEGI); agregado propio'

const cuenta = (c: { establecimientos: number | null; minimo: number; maximo: number }) =>
  c.establecimientos != null ? c.establecimientos.toLocaleString('es-MX') : c.minimo === c.maximo ? String(c.minimo) : `${c.minimo} a ${c.maximo}`

function Contenido({ e, geo }: { e: EcosistemaPiloto; geo: GeoJsonAgeb }) {
  const corte = fmtFecha(e.fecha_referencia)
  const x = e.cruce_hospedaje
  const [grupo, setGrupo] = useState('todos')
  const nombre = (g: string) => e.grupos.find((y) => y.grupo === g)?.nombre ?? g
  const resaltar = useMemo(
    () => e.agebs_con_servicios.filter((a) => grupo === 'todos' || a.grupos.includes(grupo)).map((a) => a.cvegeo),
    [e.agebs_con_servicios, grupo],
  )
  const servicioTxt = e.grupos_capturados.length === 1 ? nombre(e.grupos_capturados[0] ?? '').toLowerCase() : 'algún servicio turístico capturado'
  const opcion = {
    aria: { enabled: true },
    legend: { top: 0 },
    grid: { left: 200, right: 40, top: 36, bottom: 24 },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, valueFormatter: (v: unknown) => `${v} AGEB` },
    xAxis: { type: 'value', minInterval: 1 },
    yAxis: { type: 'category', inverse: true, data: e.grupos.map((g) => g.nombre), axisLabel: { width: 190, overflow: 'break' } },
    series: [
      { name: 'AGEB con hospedaje', type: 'bar', stack: 'g', barMaxWidth: 24, data: e.grupos.map((g) => x.por_grupo[g.grupo]?.con_hospedaje ?? 0), itemStyle: { color: COLORES.violeta } },
      { name: 'AGEB sin hospedaje', type: 'bar', stack: 'g', barMaxWidth: 24, data: e.grupos.map((g) => x.por_grupo[g.grupo]?.sin_hospedaje ?? 0), itemStyle: { color: COLORES.gris } },
    ],
  }
  return (
    <div className="space-y-5">
      {e.grupos_pendientes.length > 0 && (
        <Aviso titulo="Captura parcial" tono="azul">
          Grupos capturados: {e.grupos_capturados.map(nombre).join(', ')}. {e.pendiente_pregunta_19} No se muestran cifras de los grupos sin captura.
        </Aviso>
      )}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {e.grupos.map((g) => (
          <Indicador
            key={g.grupo}
            etiqueta={g.nombre}
            valor={cuenta(g)}
            nota={
              g.maximo === 0
                ? 'Ningún establecimiento registrado en el municipio.'
                : `${g.agebs_con_presencia > 0 ? `Presente en ${g.agebs_con_presencia} AGEB.` : 'Solo total municipal: el desglose por AGEB no se puede proteger.'} ${g.establecimientos == null ? 'Rango: un total exacto revelaría una celda protegida.' : ''}`
            }
            tipo="observado"
          />
        ))}
        <Indicador
          etiqueta="AGEB con hospedaje y sin servicios capturados"
          valor={`${x.con_hospedaje_sin_servicios} de ${x.agebs_con_hospedaje}`}
          nota="Sin ningún servicio turístico de los grupos capturados en la misma AGEB."
          tipo="observado"
        />
      </div>

      <ChartCard
        titulo={`${x.con_hospedaje_y_servicios} de ${x.agebs_con_hospedaje} AGEB con hospedaje tienen ${servicioTxt}; ${x.con_hospedaje_sin_servicios} no`}
        unidad="AGEB con hospedaje (color de relleno) y con servicios turísticos registrados en el DENUE (contorno violeta)"
        fuente={FUENTE}
        actualizacion={corte}
        como="Se cruza, por AGEB, la oferta de hospedaje del observatorio con la presencia de cada grupo de servicios. Donde una AGEB tiene 1 o 2 establecimientos de una clase solo se publica la presencia, no el número."
        limite="Una AGEB sin un servicio puede estar junto a otra que sí lo tiene; las agencias venden también a distancia. Son zonas candidatas a revisar, no zonas desatendidas confirmadas."
        tipo="observado"
        acciones={
          <label className="flex flex-wrap items-center gap-2 text-sm">
            <span className="font-semibold text-azul">Resaltar en el mapa</span>
            <select value={grupo} onChange={(ev) => setGrupo(ev.target.value)} className="w-full min-w-0 max-w-full rounded-lg border border-suave bg-superficie px-3 py-1.5 sm:w-auto">
              <option value="todos">Todos los servicios capturados</option>
              {e.grupos.map((g) => (
                <option key={g.grupo} value={g.grupo}>
                  {g.nombre}
                  {g.agebs_con_presencia === 0 ? ' (sin desglose por AGEB)' : ''}
                </option>
              ))}
            </select>
          </label>
        }
      >
        {avisoSinDesglose(e.grupos.find((g) => g.grupo === grupo)) && (
          <div className="mb-3">
            <Aviso titulo="Sin desglose por AGEB para este grupo" tono="azul">
              {avisoSinDesglose(e.grupos.find((g) => g.grupo === grupo))}
            </Aviso>
          </div>
        )}
        <MapaAgeb geo={geo} resaltar={resaltar} />
        <ul className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-sm" aria-label="Leyenda del mapa">
          {RANGOS.map((r) => (
            <li key={r.rango} className="flex items-center gap-2">
              <span className="inline-block h-4 w-6 rounded-sm border border-suave" style={{ background: r.color }} aria-hidden="true" />
              Hospedaje: {r.etiqueta}
            </li>
          ))}
          <li className="flex items-center gap-2">
            <span className="inline-block h-4 w-6 rounded-sm border-[3px]" style={{ borderColor: COLORES.violeta }} aria-hidden="true" />
            AGEB con {grupo === 'todos' ? 'servicios capturados' : nombre(grupo).toLowerCase()}
          </li>
        </ul>
        <div className="mt-4">
          <Chart option={opcion} etiqueta="AGEB con presencia de cada grupo de servicios, con y sin hospedaje" alto={Math.max(160, 70 + e.grupos.length * 40)} />
        </div>
        <Lectura
          significa="Dónde coinciden el alojamiento y los servicios que usa el turista (agencias, restaurantes, recreación, transporte y cultura, según lo capturado)."
          interpretar="Las AGEB con hospedaje y sin servicios son candidatas a revisar con trabajo de campo; las barras grises muestran servicios fuera de las zonas de hospedaje."
          sirve="Orientar dónde abrir un negocio complementario o dónde una autoridad podría reforzar servicios cerca del alojamiento."
        />
        <TablaDatos
          titulo="AGEB con servicios turísticos y su rango de hospedaje"
          columnas={['AGEB', 'Hospedaje (rango)', 'Grupos presentes']}
          filas={e.agebs_con_servicios.map((a) => [a.cve_ageb, a.rango_hospedaje, a.grupos.map(nombre).join(', ')])}
        />
      </ChartCard>

      <Tarjeta>
        <h3 className="text-lg font-bold text-azul">Clases SCIAN capturadas</h3>
        <div className="mt-2 overflow-x-auto">
          <table className="w-full min-w-[520px] text-left text-sm">
            <caption className="sr-only">Establecimientos por clase SCIAN</caption>
            <thead className="bg-arena-suave">
              <tr>
                {['Grupo', 'Clase', 'Establecimientos', 'AGEB'].map((h) => (
                  <th key={h} scope="col" className="px-2 py-1.5 font-semibold text-azul">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {e.clases.map((c, i) => (
                <tr key={c.scian} className="border-t border-linea">
                  <td className="px-2 py-1">
                    <span className="mr-1 inline-block h-2.5 w-2.5 rounded-full" style={{ background: PALETA[i % PALETA.length] }} aria-hidden="true" />
                    {nombre(c.grupo)}
                  </td>
                  <td className="px-2 py-1">
                    {c.clase} <span className="text-suave">({c.scian})</span>
                  </td>
                  <td className="px-2 py-1">{c.nivel === 'sin_establecimientos' ? '0' : cuenta(c)}</td>
                  <td className="px-2 py-1">{c.agebs_con_presencia}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-suave">
          {e.limitaciones.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
        <p className="mt-3 text-xs text-suave">
          Procedencia: flujo {e.procedencia.flujo}, conjunto «{e.procedencia.conjunto}», ejecución {e.procedencia.github_run_id} ({corte}); SHA-256 del agregado{' '}
          {e.procedencia.sha256_csv.slice(0, 12)}…. {e.atribucion}
        </p>
      </Tarjeta>
    </div>
  )
}

export function Ecosistema() {
  const s = useArchivos([cargarEcosistema, cargarGeoAgeb])
  return (
    <>
      <SeccionTitulo
        titulo="Ecosistema económico turístico"
        lead="Servicios turísticos alrededor del hospedaje en el municipio de Manzanillo, con datos reales del DENUE: agencias de viajes, restaurantes, recreación, transporte turístico y cultura, según lo capturado."
      />
      <Estado s={s}>
        {([e, geo]) =>
          e.disponible ? (
            <Contenido e={e as unknown as EcosistemaPiloto} geo={geo} />
          ) : (
            <Vacio titulo="Sin datos todavía">
              <p>{e.motivo ?? 'Aún no hay datos reales del DENUE ampliado.'}</p>
            </Vacio>
          )
        }
      </Estado>
    </>
  )
}
