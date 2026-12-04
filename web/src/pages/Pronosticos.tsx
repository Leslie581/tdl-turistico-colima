import { useMemo, useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { EscenarioEstres } from '../components/EscenarioEstres'
import { Aviso, ChartCard, Estado, MasEnAnalitico, SeccionTitulo, SoloAnalitico, Tarjeta } from '../components/ui'
import { usePanel } from '../lib/preferencias'
import { cargarMeta, cargarPronostico } from '../lib/archivos'
import { alinearSeries, rangoPeriodos } from '../lib/analytics'
import { useArchivos } from '../lib/data'
import { AVISO_PRONOSTICO, fmtFecha, fmtIntervalo, fmtPct, fmtPeriodo } from '../lib/format'
import type { PronosticoFile } from '../lib/types'

const FUENTE = 'DataTur Base70 (SECTUR, CC BY 4.0), oro de Manzanillo; modelo y pronóstico del laboratorio de E1'

function Contenido({ p, corte }: { p: PronosticoFile; corte: string }) {
  const [metodo, setMetodo] = useState<'gauss' | 'bootstrap'>('gauss')
  const comercial = usePanel() === 'comercial'
  const calc = useMemo(() => {
    const periodos = rangoPeriodos('2016-01', '2027-12')
    const pr = p.proyeccion_2025_2027
    const obs = alinearSeries(periodos, { periodos: p.observado.periodos, valores: p.observado.ocupacion_pct }, { periodos: p.retrospectiva_2024.periodos, media: p.retrospectiva_2024.media, li: p.retrospectiva_2024.li, ls: p.retrospectiva_2024.ls })
    const proy = alinearSeries(
      periodos,
      { periodos: [], valores: [] },
      metodo === 'gauss'
        ? { periodos: pr.periodos, media: pr.media, li: pr.li_gauss, ls: pr.ls_gauss }
        : { periodos: pr.periodos, media: pr.media_bootstrap, li: pr.li_bootstrap, ls: pr.ls_bootstrap },
    )
    return { periodos, obs, proy }
  }, [p, metodo])
  const { periodos, obs, proy } = calc
  const iPron = periodos.indexOf('2025-01')
  const iRetro = periodos.indexOf('2024-01')

  const tooltip = (ps: { dataIndex: number }[]) => {
    const i = ps[0]?.dataIndex ?? 0
    const per = periodos[i] ?? ''
    const li = (a: (number | null)[], b: (number | null)[]) => (a[i] != null && b[i] != null ? (a[i] as number) + (b[i] as number) : null)
    if (obs.obs[i] != null && obs.media[i] == null) return `<b>${fmtPeriodo(per, true)}</b><br/>Observado: ${fmtPct(obs.obs[i])}`
    if (obs.media[i] != null) {
      const ls = li(obs.li, obs.ancho)
      return `<b>${fmtPeriodo(per, true)}</b><br/>Observado: ${fmtPct(obs.obs[i])}<br/>Pronóstico histórico (modelo con datos hasta 2023-12): ${fmtPct(obs.media[i])}<br/>Intervalo 95 %: ${fmtIntervalo(obs.li[i], ls)}`
    }
    if (proy.media[i] != null) {
      const ls = li(proy.li, proy.ancho)
      return `<b>${fmtPeriodo(per, true)}</b><br/>Pronóstico histórico (datos hasta 2024-12): ${fmtPct(proy.media[i])}<br/>Intervalo 95 %: ${fmtIntervalo(proy.li[i], ls)}<br/><i>No es una predicción actual.</i>`
    }
    return `<b>${fmtPeriodo(per, true)}</b>`
  }

  const banda = (nombre: string, serie: { li: (number | null)[]; ancho: (number | null)[] }, stack: string) => [
    { name: `${nombre} (base)`, type: 'line', stack, data: serie.li, symbol: 'none', lineStyle: { opacity: 0 }, areaStyle: { opacity: 0 }, silent: true, tooltip: { show: false } },
    { name: nombre, type: 'line', stack, data: serie.ancho, symbol: 'none', lineStyle: { opacity: 0 }, areaStyle: { color: COLORES.calido, opacity: 0.2 }, silent: true },
  ]

  const opcion = {
    aria: { enabled: true },
    grid: { left: 46, right: 14, top: 64, bottom: 44 },
    legend: { top: 0, data: ['Observado', 'Pronóstico histórico 2024 (modelo con datos hasta 2023-12)', 'Pronóstico histórico 2025-2027 (datos hasta 2024-12)', 'Intervalo de 95 %'], type: 'scroll' },
    tooltip: { trigger: 'axis', formatter: tooltip },
    xAxis: { type: 'category', data: periodos, boundaryGap: false, axisLabel: { formatter: (v: string) => (v.endsWith('-01') ? v.slice(0, 4) : ''), interval: 0 }, axisTick: { interval: 11 } },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    series: [
      {
        name: 'Observado',
        type: 'line',
        data: obs.obs,
        showSymbol: false,
        lineStyle: { color: COLORES.azul, type: 'solid', width: 2.6 },
        itemStyle: { color: COLORES.azul },
        markArea: {
          silent: true,
          data: [
            [{ name: 'Retrospectiva 2024', xAxis: periodos[iRetro], itemStyle: { color: 'rgba(7,139,149,0.08)' }, label: { color: COLORES.turquesaTexto, fontSize: 11, position: 'insideTop' } }, { xAxis: periodos[iPron - 1] }],
            [{ name: 'Pronóstico histórico (datos hasta 2024-12)', xAxis: periodos[iPron], itemStyle: { color: 'rgba(180,83,15,0.08)' }, label: { color: COLORES.calido, fontSize: 11, position: 'insideTop', fontWeight: 'bold' } }, { xAxis: periodos[periodos.length - 1] }],
          ],
        },
      },
      ...banda('Intervalo de 95 %', obs, 'b1'),
      ...banda('Intervalo de 95 % (2025-2027)', proy, 'b2'),
      { name: 'Pronóstico histórico 2024 (modelo con datos hasta 2023-12)', type: 'line', data: obs.media, symbol: 'circle', symbolSize: 5, lineStyle: { color: COLORES.turquesa, type: 'dotted', width: 2.4 }, itemStyle: { color: COLORES.turquesa } },
      { name: 'Pronóstico histórico 2025-2027 (datos hasta 2024-12)', type: 'line', data: proy.media, symbol: 'rect', symbolSize: 5, lineStyle: { color: COLORES.calido, type: 'dashed', width: 2.6 }, itemStyle: { color: COLORES.calido } },
    ],
  }

  const errores = [...p.errores_modelos_2024].sort((a, b) => (a.rmse ?? Infinity) - (b.rmse ?? Infinity))
  const optErr = {
    aria: { enabled: true },
    grid: { left: 190, right: 40, top: 8, bottom: 24 },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, valueFormatter: (v: unknown) => `${v} pp` },
    xAxis: { type: 'value', name: 'RMSE (pp)', nameLocation: 'middle', nameGap: 24 },
    yAxis: { type: 'category', inverse: true, data: errores.map((e) => `${e.especificacion}${e.elegido ? ' ★' : ''}`), axisLabel: { fontSize: 11, width: 180, overflow: 'truncate' } },
    series: [{ name: 'RMSE 2024', type: 'bar', barMaxWidth: 18, data: errores.map((e) => ({ value: e.rmse, itemStyle: { color: e.elegido ? COLORES.azul : '#9AA9B5' } })), label: { show: true, position: 'right', fontSize: 11 } }],
  }
  const elegido = p.errores_modelos_2024.find((e) => e.elegido)
  const pr = p.proyeccion_2025_2027
  const m12 = pr.media.slice(0, 12).filter((v): v is number => v != null)
  const prom25 = m12.length === 12 ? m12.reduce((a, b) => a + b, 0) / 12 : null

  return (
    <div className="space-y-5">
      <Aviso titulo="Esto es un pronóstico histórico, no una predicción actual">
        {AVISO_PRONOSTICO} El modelo no conoce nada ocurrido después de 2024. Observado = trazo continuo azul; pronóstico = trazos discontinuos, con franja de incertidumbre.
      </Aviso>
      <ChartCard
        titulo={`El modelo situó la ocupación media de 2025 en ${fmtPct(prom25)}, con un intervalo amplio que crece al alejarse de 2024`}
        unidad="Ocupación hotelera mensual de Manzanillo, % de cuartos disponibles"
        fuente={FUENTE}
        actualizacion={corte}
        como={`${p.modelo.especificacion}. Intervalo de 95 %: ${metodo === 'gauss' ? 'aproximación gaussiana' : 'bootstrap'}. La retrospectiva de 2024 entrena con datos hasta 2023-12 y se compara con lo observado en 2024; el pronóstico 2025-2027 entrena con datos hasta 2024-12.`}
        limite="El intervalo cubre el 95 % de los casos solo si el modelo es adecuado; los meses de COVID se tratan con una variable indicadora y no hay nada posterior a 2024. No sustituye datos observados."
        tipo="pronostico_historico"
        acciones={
          comercial ? undefined : <fieldset className="flex flex-wrap items-center gap-3 text-sm">
            <legend className="sr-only">Método del intervalo</legend>
            <span className="font-semibold">Intervalo:</span>
            {(['gauss', 'bootstrap'] as const).map((m) => (
              <label key={m} className="flex items-center gap-1">
                <input type="radio" name="metodo" checked={metodo === m} onChange={() => setMetodo(m)} className="accent-turquesa" /> {m === 'gauss' ? 'Gaussiano' : 'Bootstrap'}
              </label>
            ))}
          </fieldset>
        }
      >
        <Chart option={opcion} etiqueta="Serie de ocupación observada de Manzanillo de 2016 a 2024 y pronóstico histórico de 2025 a 2027 con intervalos" alto={380} />
      </ChartCard>

      <SoloAnalitico>
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <ChartCard
          titulo={elegido ? `El modelo elegido tuvo un error de ${elegido.rmse} pp en 2024 (RMSE)` : 'Error de los modelos en 2024'}
          unidad="Raíz del error cuadrático medio en la prueba de 2024, puntos porcentuales (pp); menos es mejor"
          fuente={FUENTE}
          actualizacion={corte}
          como="Cada modelo se entrenó hasta 2023-12 y se comparó con los 12 meses observados de 2024. ★ marca el modelo elegido en E1."
          limite="Doce meses de prueba son pocos: la ordenación entre modelos puede cambiar con otro año. El error de 2024 no garantiza el error de 2025-2027."
          tipo="pronostico_historico"
        >
          <Chart option={optErr} etiqueta="Error RMSE de cada modelo en la prueba de 2024" alto={240} />
        </ChartCard>
        <Tarjeta>
          <h3 className="text-lg font-bold text-azul">Errores por modelo, prueba 2024</h3>
          <div className="mt-2 overflow-x-auto">
            <table className="w-full min-w-[420px] text-left text-sm">
              <caption className="sr-only">Errores de los modelos de pronóstico en 2024</caption>
              <thead className="bg-arena-suave">
                <tr>{['Modelo', 'MAE (pp)', 'RMSE (pp)', 'MAPE (%)', 'Sesgo (pp)', 'Cobertura IP 95 %'].map((h) => <th key={h} scope="col" className="px-2 py-2 font-semibold text-azul">{h}</th>)}</tr>
              </thead>
              <tbody>
                {errores.map((e) => (
                  <tr key={e.especificacion} className={`border-t border-linea ${e.elegido ? 'bg-calido-fondo font-semibold' : ''}`}>
                    <td className="px-2 py-1.5">{e.especificacion}{e.elegido && ' ★ elegido'}</td>
                    <td className="px-2 py-1.5">{e.mae}</td>
                    <td className="px-2 py-1.5">{e.rmse}</td>
                    <td className="px-2 py-1.5">{e.mape}</td>
                    <td className="px-2 py-1.5">{e.sesgo_medio}</td>
                    <td className="px-2 py-1.5">{e.cobertura_ip95 == null ? '—' : fmtPct(e.cobertura_ip95 * 100, 0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-2 text-sm text-suave">{p.modelo.elegido_por}.</p>
        </Tarjeta>
      </div>
      </SoloAnalitico>
    </div>
  )
}

export function Pronosticos() {
  const s = useArchivos([cargarPronostico, cargarMeta])
  return (
    <>
      <SeccionTitulo titulo="Pronósticos con intervalos" lead="Qué esperaría el modelo de E1 para la ocupación de Manzanillo, con qué margen y qué tan bien acertó en el pasado. Rotulado siempre como pronóstico histórico." />
      <Estado s={s}>{([p, m]) => <Contenido p={p} corte={fmtFecha(m.generado_utc)} />}</Estado>
      <div className="mt-8">
        <MasEnAnalitico temas="el error de cada modelo en la prueba de 2024, el método del intervalo y un escenario de estrés como el de 2020" />
      </div>
      <SoloAnalitico>
      <section aria-labelledby="estres-t" className="mt-8 space-y-3">
        <h2 id="estres-t" className="text-xl font-bold text-azul">
          ¿Qué pasaría si se repitiera un choque como el de 2020?
        </h2>
        <Estado s={s}>{([, m]) => <EscenarioEstres corte={fmtFecha(m.generado_utc)} />}</Estado>
      </section>
      </SoloAnalitico>
    </>
  )
}
