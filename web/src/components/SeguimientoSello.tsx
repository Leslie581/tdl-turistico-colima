import { useMemo } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { fmtFecha, fmtPct } from '../lib/format'
import { Lectura, TablaDatos } from './Lectura'
import { Aviso, ChartCard, Indicador, Tarjeta } from './ui'

interface Ventana {
  validas: number
  exitos: number
  fallos: number
  tasa: number | null
  cumple: boolean
}
interface FilaDia {
  fecha: string
  tipo: 'REAL' | 'ESCENARIO'
  tasa: number | null
  exitos: number
  fallos: number
}
export interface Seguimiento {
  corte: string
  metricas_actualizadas_utc: string
  ultima_captura_exitosa_utc: string | null
  ultimo_intento_utc: string
  horarios_programados_utc: string[]
  regla: { objetivo: number; ventana_dias: number; formula: string }
  ventana_14_dias: Ventana
  posterior_a_la_reparacion: { ultimo_fallo_real: string | null; validas: number; exitos: number; fallos: number; tasa: number | null }
  dias_sin_ejecucion_valida: string[]
  historia: FilaDia[]
  escenario: { supuesto: string; advertencia: string; fecha_estimada_95: string | null; filas: FilaDia[] }
  estado: 'cumple' | 'no_cumple'
  limitacion: string
}
export interface CriterioSello {
  n: number
  criterio: string
  umbral: string
  estado: 'cumple' | 'no_cumple' | 'parcial'
  medicion: string
  fuente: string
}

const LOCAL = new Intl.DateTimeFormat('es-MX', { dateStyle: 'long', timeStyle: 'short', timeZone: 'America/Mexico_City' })
const fechaHora = (iso: string | null) => (iso ? `${LOCAL.format(new Date(iso))} (hora del centro de México)` : 'sin registro')

/** Próxima ejecución programada a partir de ahora, con los horarios UTC del flujo de captura. */
export function proximaCaptura(horarios: string[], ahora: Date): Date | null {
  const cands: Date[] = []
  for (const d of [0, 1]) {
    for (const h of horarios) {
      const [hh, mm] = h.split(':').map(Number)
      const t = new Date(Date.UTC(ahora.getUTCFullYear(), ahora.getUTCMonth(), ahora.getUTCDate() + d, hh ?? 0, mm ?? 0))
      if (t > ahora) cands.push(t)
    }
  }
  return cands.sort((a, b) => a.getTime() - b.getTime())[0] ?? null
}

/** Días naturales entre hoy (hora de Colima) y la fecha estimada; negativo si ya pasó. */
export function diasRestantes(fechaIso: string, ahora: Date): number {
  const hoy = new Date(ahora.toLocaleString('en-US', { timeZone: 'America/Mexico_City' }))
  const a = Date.UTC(hoy.getFullYear(), hoy.getMonth(), hoy.getDate())
  const [y, m, d] = fechaIso.split('-').map(Number)
  return Math.round((Date.UTC(y ?? 0, (m ?? 1) - 1, d ?? 1) - a) / 86400000)
}

const ESTADO: Record<CriterioSello['estado'], { txt: string; cls: string }> = {
  cumple: { txt: 'Cumple', cls: 'bg-azul text-white' },
  parcial: { txt: 'Parcial', cls: 'bg-arena text-azul' },
  no_cumple: { txt: 'No cumple', cls: 'bg-calido text-white' },
}

/** Seguimiento dinámico del criterio de disponibilidad y estado de los seis criterios del Sello TDL. */
export function SeguimientoSello({ s, criterios }: { s: Seguimiento; criterios: CriterioSello[] }) {
  const ahora = useMemo(() => new Date(), [])
  const prox = proximaCaptura(s.horarios_programados_utc, ahora)
  const fecha = s.escenario.fecha_estimada_95
  const restantes = fecha ? diasRestantes(fecha, ahora) : null
  const v = s.ventana_14_dias
  const post = s.posterior_a_la_reparacion
  const fechas = [...s.historia, ...s.escenario.filas].map((f) => f.fecha)
  const opcion = {
    aria: { enabled: true, decal: { show: true } },
    legend: { top: 0 },
    grid: { left: 44, right: 16, top: 40, bottom: 36 },
    tooltip: { trigger: 'axis', valueFormatter: (x: unknown) => (x == null ? 'sin ejecuciones' : fmtPct((x as number) * 100, 1)) },
    xAxis: { type: 'category', data: fechas, axisLabel: { formatter: (x: string) => x.slice(5) } },
    yAxis: { type: 'value', min: 0, max: 1, axisLabel: { formatter: (x: number) => `${Math.round(x * 100)} %` } },
    series: [
      {
        name: 'REAL: disponibilidad de 14 días',
        type: 'line',
        symbol: 'circle',
        data: [...s.historia.map((f) => f.tasa), ...s.escenario.filas.map(() => null)],
        lineStyle: { color: COLORES.azul },
        itemStyle: { color: COLORES.azul },
        markLine: { silent: true, symbol: 'none', lineStyle: { color: COLORES.verde, type: 'dashed' }, label: { formatter: 'Objetivo 95 %' }, data: [{ yAxis: s.regla.objetivo }] },
      },
      {
        name: 'ESCENARIO: una captura exitosa por día',
        type: 'line',
        symbol: 'triangle',
        data: [...s.historia.map((f, i) => (i === s.historia.length - 1 ? f.tasa : null)), ...s.escenario.filas.map((f) => f.tasa)],
        lineStyle: { color: COLORES.calido, type: 'dashed' },
        itemStyle: { color: COLORES.calido },
      },
    ],
  }
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        <Indicador etiqueta="Disponibilidad de los últimos 14 días" valor={v.tasa == null ? 'sin datos' : fmtPct(v.tasa * 100, 2)} nota={`${v.exitos} de ${v.validas} ejecuciones válidas al ${fmtFecha(s.corte)}. Objetivo: ${fmtPct(s.regla.objetivo * 100, 0)}.`} tipo="REAL" />
        <Indicador
          etiqueta="Desde la reparación"
          valor={post.tasa == null ? 'sin ejecuciones' : fmtPct(post.tasa * 100, 1)}
          nota={`${post.exitos} exitosas y ${post.fallos} fallidas después del último fallo real (${post.ultimo_fallo_real ? fmtFecha(post.ultimo_fallo_real) : 'ninguno'}).`}
          tipo="REAL"
        />
        <Indicador
          etiqueta="Fecha estimada para el 95 %"
          valor={fecha ? fmtFecha(fecha) : 'ya se cumple'}
          nota={
            fecha
              ? `${restantes != null && restantes >= 0 ? `Faltan ${restantes} días` : 'La fecha ya pasó: se recalcula en la próxima publicación'} si hay una captura exitosa por día y ningún fallo.`
              : 'La ventana de 14 días ya alcanza el objetivo.'
          }
          tipo="ESCENARIO"
        />
        <Indicador etiqueta="Última captura exitosa" valor={s.ultima_captura_exitosa_utc ? fmtFecha(s.ultima_captura_exitosa_utc.slice(0, 10)) : 'sin registro'} nota={fechaHora(s.ultima_captura_exitosa_utc)} tipo="REAL" />
        <Indicador etiqueta="Próxima captura programada" valor={prox ? fmtFecha(prox.toISOString().slice(0, 10)) : 'sin horario'} nota={prox ? fechaHora(prox.toISOString()) : ''} />
        <Indicador etiqueta="Métricas actualizadas con" valor="la bitácora real" nota={`Último registro: ${fechaHora(s.metricas_actualizadas_utc)}. Se recalcula en cada publicación.`} />
      </div>

      {s.dias_sin_ejecucion_valida.length > 0 && (
        <Aviso titulo="Días sin ninguna ejecución válida">Sin registro en: {s.dias_sin_ejecucion_valida.map((d) => fmtFecha(d)).join(', ')}. No cuentan como éxito.</Aviso>
      )}

      <ChartCard
        titulo={
          v.cumple
            ? 'La ventana de 14 días ya alcanza el 95 %'
            : `Con una captura exitosa por día, la ventana alcanzaría el 95 % el ${fecha ? fmtFecha(fecha) : '—'} (escenario)`
        }
        unidad="Disponibilidad de la captura en la ventana móvil de 14 días locales, por día: REAL hasta el último registro; ESCENARIO después"
        fuente="Bitácora de capturas del observatorio (calidad/bitacora_capturas.jsonl) conciliada con GitHub Actions"
        actualizacion={fmtFecha(s.corte)}
        como={s.regla.formula + '. La fecha estimada se recalcula con cada publicación a partir de la bitácora real.'}
        limite={`${s.escenario.advertencia} ${s.limitacion}`}
        tipo="ESCENARIO"
      >
        <Chart option={opcion} etiqueta="Evolución de la disponibilidad de 14 días y escenario de recuperación" alto={300} />
        <Lectura
          significa="Qué proporción de las capturas de los últimos 14 días terminó bien, día por día, y cuándo llegaría al 95 % si no vuelve a fallar."
          interpretar="La línea azul es medición; la línea discontinua cálida es un escenario que supone capturas futuras exitosas. Un solo fallo nuevo retrasa la fecha 14 días."
          sirve="Saber cuándo se podría volver a solicitar el Sello TDL y qué tan frágil es esa fecha."
        />
        <TablaDatos
          titulo="Disponibilidad por día"
          columnas={['Fecha', 'Tipo', 'Disponibilidad', 'Éxitos', 'Fallos']}
          filas={[...s.historia, ...s.escenario.filas].map((f) => [fmtFecha(f.fecha), f.tipo, f.tasa == null ? 'sin datos' : fmtPct(f.tasa * 100, 2), f.exitos, f.fallos])}
        />
      </ChartCard>

      <Tarjeta>
        <h3 className="text-lg font-bold text-azul">Criterios del Sello TDL</h3>
        <div className="mt-2 overflow-x-auto">
          <table className="w-full min-w-[560px] text-left text-sm">
            <caption className="sr-only">Estado de los criterios del Sello TDL</caption>
            <thead className="bg-arena-suave">
              <tr>
                {['#', 'Criterio', 'Umbral', 'Medición', 'Estado'].map((h) => (
                  <th key={h} scope="col" className="px-2 py-1.5 font-semibold text-azul">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {criterios.map((c) => (
                <tr key={c.n} className="border-t border-linea">
                  <td className="px-2 py-1">{c.n}</td>
                  <td className="px-2 py-1">{c.criterio}</td>
                  <td className="px-2 py-1">{c.umbral}</td>
                  <td className="px-2 py-1">{c.medicion}</td>
                  <td className="px-2 py-1">
                    <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${ESTADO[c.estado].cls}`}>{ESTADO[c.estado].txt}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-sm text-suave">
          El Sello se declara obtenido solo cuando los seis criterios cumplen. El criterio 1 se mide automáticamente en cada publicación; los demás vienen de la solicitud documentada en E3.
        </p>
      </Tarjeta>
    </div>
  )
}
