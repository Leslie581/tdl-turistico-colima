import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { Aviso, ChartCard, Estado, Etiqueta, Indicador, SeccionTitulo, Tarjeta } from '../components/ui'
import { cargarCalidad, cargarMeta } from '../lib/archivos'
import { SeguimientoSello, type CriterioSello, type Seguimiento } from '../components/SeguimientoSello'
import { useArchivos } from '../lib/data'
import { fmtFecha, fmtPct } from '../lib/format'
import type { CalidadFile, FilaProyeccion, Meta } from '../lib/types'

/** Parte la proyección en tramo REAL y tramo ESCENARIO; el escenario arranca en el último punto real para que la línea no tenga hueco. */
export function separarProyeccion(filas: FilaProyeccion[]): { fechas: string[]; real: (number | null)[]; escenario: (number | null)[] } {
  const fechas = filas.map((x) => x.fecha)
  const real = filas.map((x) => (x.tipo === 'REAL' ? x.tasa * 100 : null))
  const escenario = filas.map((x) => (x.tipo === 'ESCENARIO' ? x.tasa * 100 : null))
  const ultimoReal = real.reduce<number>((k, v, i) => (v != null ? i : k), -1)
  if (ultimoReal >= 0 && ultimoReal + 1 < escenario.length) escenario[ultimoReal] = real[ultimoReal] ?? null
  return { fechas, real, escenario }
}

function Disponibilidad({ c, corte }: { c: CalidadFile; corte: string }) {
  const d = c.disponibilidad
  const pr = c.proyeccion
  if (!d) return <Aviso>El archivo de calidad no trae la sección de disponibilidad.</Aviso>
  const filas = pr?.filas ?? []
  const { fechas, real, escenario } = separarProyeccion(filas)
  const obj = (d.ventana_14_dias.objetivo ?? 0.95) * 100
  const opt = {
    aria: { enabled: true, decal: { show: true } },
    grid: { left: 48, right: 14, top: 44, bottom: 56 },
    legend: { top: 0 },
    tooltip: {
      trigger: 'axis',
      formatter: (ps: { dataIndex: number }[]) => {
        const fila = filas[ps[0]?.dataIndex ?? 0]
        if (!fila) return ''
        return `<b>${fmtFecha(fila.fecha)}</b><br/>${fila.tipo === 'REAL' ? 'REAL (medición)' : 'ESCENARIO (no es medición)'}<br/>Disponibilidad en 14 días: ${fmtPct(fila.tasa * 100, 2)}<br/>${fila.exitos} éxitos de ${fila.ejecuciones_validas} ejecuciones válidas`
      },
    },
    xAxis: { type: 'category', data: fechas, axisLabel: { formatter: (v: string) => v.slice(5), rotate: 45 } },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    series: [
      {
        name: 'REAL (medición)',
        type: 'line',
        data: real,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { color: COLORES.azul, type: 'solid', width: 2.8 },
        itemStyle: { color: COLORES.azul },
        markLine: { silent: true, symbol: 'none', lineStyle: { color: COLORES.verde, type: 'dotted' }, label: { formatter: `Objetivo ${obj.toFixed(0)} %`, position: 'insideStartTop', color: COLORES.verde }, data: [{ yAxis: obj }] },
      },
      { name: 'ESCENARIO (no es medición)', type: 'line', data: escenario, symbol: 'rect', symbolSize: 6, lineStyle: { color: COLORES.calido, type: 'dashed', width: 2.4 }, itemStyle: { color: COLORES.calido } },
    ],
  }
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <Indicador etiqueta="Disponibilidad de la captura, últimos 14 días" valor={fmtPct(d.ventana_14_dias.tasa * 100, 2)} nota={`${d.ventana_14_dias.exitos} éxitos y ${d.ventana_14_dias.fallos} fallos en ${d.ventana_14_dias.validas} ejecuciones válidas. Objetivo: ${fmtPct(obj, 0)}.`} tipo="REAL" />
        <Indicador etiqueta="Disponibilidad acumulada" valor={fmtPct(d.acumulada.tasa * 100, 2)} nota={`${d.acumulada.exitos} éxitos en ${d.acumulada.validas} ejecuciones válidas desde el inicio de la captura.`} tipo="REAL" />
        <Indicador etiqueta="Estado frente al criterio" valor={d.estado === 'no_cumple' ? 'NO CUMPLE' : d.estado.toUpperCase()} nota={d.criterio} tipo="REAL" />
      </div>
      <ChartCard
        titulo={`La disponibilidad real es de ${fmtPct(d.ventana_14_dias.tasa * 100, 2)} y todavía no alcanza el objetivo de ${fmtPct(obj, 0)}`}
        unidad="Disponibilidad de la captura en una ventana móvil de 14 días, % de ejecuciones válidas exitosas"
        fuente="Registro de ejecuciones de GitHub Actions del repositorio (conciliación propia)"
        actualizacion={corte}
        como={`${d.regla?.formula ?? 'éxitos ÷ (éxitos + fallos) de las ejecuciones válidas'}; ventana de ${d.regla?.ventana_dias_locales_completos ?? 14} días, zona horaria ${d.regla?.zona_horaria ?? 'UTC-6'}.`}
        limite="Solo el trazo azul continuo (REAL) es una medición. El trazo cálido discontinuo (ESCENARIO) supone una captura exitosa cada día: es una proyección condicionada, no un resultado."
        tipo="REAL"
      >
        <Chart option={opt} etiqueta="Disponibilidad real de la captura y escenario de recuperación proyectado" alto={320} />
        <div className="mt-2 flex flex-wrap gap-2">
          <Etiqueta tipo="REAL" />
          <Etiqueta tipo="ESCENARIO" />
        </div>
      </ChartCard>
      {pr?.advertencia && <Aviso titulo="Advertencia sobre el escenario">{pr.advertencia}</Aviso>}
      {pr?.escenario && (
        <p className="text-sm text-suave">
          Supuesto del escenario: {pr.escenario}. {pr.fecha_cumplimiento_escenario && `Fecha en que se cumpliría solo si el supuesto se sostiene: ${fmtFecha(pr.fecha_cumplimiento_escenario)}.`}
        </p>
      )}
    </div>
  )
}

function Fuentes({ m }: { m: Meta }) {
  return (
    <Tarjeta>
      <h3 className="text-lg font-bold text-azul">Fuentes, licencias y fechas de corte</h3>
      <ul className="mt-2 space-y-3 text-sm">
        {m.fuentes.map((f) => (
          <li key={f.id} className="border-t border-linea pt-2 [overflow-wrap:anywhere]">
            <p className="font-semibold text-azul">{f.nombre}</p>
            <p>Licencia: {f.licencia}</p>
            <p className="text-suave">{f.atribucion}</p>
            <a href={f.url} target="_blank" rel="noopener noreferrer" className="break-all text-turquesa-texto underline">{f.url}</a>
          </li>
        ))}
      </ul>
      <dl className="mt-3 grid gap-1 text-sm sm:grid-cols-3">
        <div><dt className="font-semibold">DataTur hasta</dt><dd>{m.corte.datatur_hasta}</dd></div>
        <div><dt className="font-semibold">DENUE (referencia)</dt><dd>{fmtFecha(m.corte.denue_referencia)}</dd></div>
        <div><dt className="font-semibold">Calidad (corte)</dt><dd>{fmtFecha(m.corte.calidad_corte)}</dd></div>
      </dl>
    </Tarjeta>
  )
}

export function Transparencia() {
  const s = useArchivos([cargarCalidad, cargarMeta])
  return (
    <>
      <SeccionTitulo
        titulo="Transparencia, calidad y procedencia"
        lead="De dónde salen los datos, cómo se sabe que son ciertos y por qué se puede (o todavía no se puede) confiar. Aquí se muestra la verdad completa, incluidas las cifras que no cumplen."
      />
      <Estado s={s}>
        {([c, m]) => {
          const corte = fmtFecha(c.corte ?? m.generado_utc)
          const sello = c.sello_tdl
          return (
            <div className="space-y-6">
              <Aviso titulo="Sello TDL: no obtenido" tono="calido">
                {sello?.nota ?? 'El Sello TDL no está obtenido.'} Este sitio no lo presenta como obtenido mientras alguno de sus seis criterios no se cumpla.
              </Aviso>
              {c.seguimiento_sello ? (
                <SeguimientoSello s={c.seguimiento_sello as Seguimiento} criterios={(c.criterios_sello ?? []) as CriterioSello[]} />
              ) : (
                <Disponibilidad c={c} corte={corte} />
              )}
              <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                <Fuentes m={m} />
                <Tarjeta>
                  <h3 className="text-lg font-bold text-azul">Límites que hay que conocer</h3>
                  <ul className="mt-2 list-disc space-y-1.5 pl-5 text-sm text-suave">
                    {m.limites.map((l) => <li key={l}>{l}</li>)}
                  </ul>
                </Tarjeta>
              </div>
              <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                <Tarjeta>
                  <h3 className="text-lg font-bold text-azul">Frescura de las capas</h3>
                  <ul className="mt-2 space-y-2 text-sm">
                    {Object.entries(c.frescura?.capas ?? {}).map(([k, v]) => (
                      <li key={k} className="border-t border-linea pt-2">
                        <b>{k === 'datatur_base70' ? 'DataTur (histórico)' : k === 'oferta_ageb' ? 'Oferta DENUE por AGEB' : k}</b>
                        {v.nota && <span> · {v.nota}</span>}
                        {v.fecha_referencia && <span> · referencia {fmtFecha(v.fecha_referencia)}</span>}
                        {v.dias_de_atraso != null && <span> · atraso de {v.dias_de_atraso} días (límite {v.limite_dias ?? '—'}) · {v.vigente ? 'vigente' : 'desactualizada'}</span>}
                      </li>
                    ))}
                  </ul>
                </Tarjeta>
                <Tarjeta>
                  <h3 className="text-lg font-bold text-azul">Privacidad</h3>
                  <p className="mt-2 text-sm text-suave">
                    Ningún archivo de este sitio contiene coordenadas, identificadores, nombres ni direcciones de establecimientos. Las AGEB con menos de 3 establecimientos se muestran solo como
                    rango (RNF-PRI-03). Los datos de DataTur son agregados por destino y mes. Más detalle en el documento de ética de datos del repositorio.
                  </p>
                </Tarjeta>
              </div>
              <Tarjeta>
                <h3 className="text-lg font-bold text-azul">Procedencia verificable (linaje)</h3>
                <p className="mt-1 text-sm text-suave">Cada archivo de entrada tiene una huella SHA-256; cualquiera puede recalcularla desde el repositorio.</p>
                <details className="mt-2 text-sm">
                  <summary className="cursor-pointer font-semibold text-turquesa-texto">Ver huellas de las entradas ({Object.keys(c.linaje?.entradas ?? {}).length})</summary>
                  <ul className="mt-2 space-y-1 break-all">
                    {Object.entries(c.linaje?.entradas ?? {}).map(([k, v]) => <li key={k}><code>{k}</code><br /><span className="text-suave">{v}</span></li>)}
                  </ul>
                </details>
                {(c.linaje?.transformaciones ?? []).length > 0 && (
                  <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-suave">{c.linaje?.transformaciones?.map((t) => <li key={t}>{t}</li>)}</ul>
                )}
              </Tarjeta>
              <Tarjeta>
                <h3 className="text-lg font-bold text-azul">Cómo se define cada indicador</h3>
                <dl className="mt-2 space-y-2 text-sm">
                  {Object.entries(m.definiciones).map(([k, v]) => (
                    <div key={k}><dt className="font-semibold text-azul">{k.replace(/_/g, ' ')}</dt><dd className="text-suave">{v}</dd></div>
                  ))}
                </dl>
              </Tarjeta>
            </div>
          )
        }}
      </Estado>
    </>
  )
}
