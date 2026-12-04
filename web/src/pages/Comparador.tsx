import { useMemo, useState } from 'react'
import { Chart } from '../charts/Chart'
import { COLORES, PALETA, SIMBOLOS, TRAZOS } from '../charts/echarts'
import { PlayaCiudades, ParecidosManzanillo } from '../components/ContextoNacional'
import { Aviso, ChartCard, Estado, MasEnAnalitico, SeccionTitulo, SoloAnalitico, Tarjeta } from '../components/ui'
import { cargarComparador, cargarDestinos, cargarMeta } from '../lib/archivos'
import { construirRanking, filtrarDestinos, ordenarFilas, valoresUnicos, type ClaveOrden } from '../lib/analytics'
import { useArchivos } from '../lib/data'
import { fmtFecha, fmtLugar, fmtPct, fmtPp } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'
import type { ComparadorFile, Destino } from '../lib/types'

const MAX_SELECCION = 6
/** Con más destinos que esto, la gráfica del ranking muestra los primeros, Manzanillo y los seleccionados (con botón para ver todos). */
const MAX_BARRAS = 20
const PRIMEROS = 15

function Contenido({ destinos, comp, corte }: { destinos: Destino[]; comp: ComparadorFile; corte: string }) {
  const [tipo, setTipo] = useState('todos')
  const [subtipo, setSubtipo] = useState('todos')
  const [busqueda, setBusqueda] = useState('')
  const [anio, setAnio] = useState(2024)
  const [orden, setOrden] = useState<ClaveOrden>('ocupacion')
  const [verTodos, setVerTodos] = useState(false)
  const [sel, setSel] = useState<string[]>(() => {
    const man = destinos.find((d) => d.es_manzanillo)
    const i = comp.anios.indexOf(2024)
    const playa = destinos
      .filter((d) => d.tipo === 'Centros de Playa' && !d.es_manzanillo && comp.destinos[d.id]?.ocupacion_pct[i] != null)
      .sort((a, b) => (comp.destinos[b.id]?.ocupacion_pct[i] ?? 0) - (comp.destinos[a.id]?.ocupacion_pct[i] ?? 0))
      .slice(0, 2)
    return [man?.id, ...playa.map((d) => d.id)].filter((x): x is string => !!x)
  })

  const filtrados = useMemo(() => filtrarDestinos(destinos, { tipo, subtipo, busqueda }), [destinos, tipo, subtipo, busqueda])
  const idsFiltrados = useMemo(() => new Set(filtrados.map((d) => d.id)), [filtrados])
  const ranking = useMemo(() => ordenarFilas(construirRanking(destinos, comp, anio).filter((f) => idsFiltrados.has(f.id)), orden), [destinos, comp, anio, idsFiltrados, orden])
  const sinAnio = filtrados.length - ranking.length
  const porId = useMemo(() => new Map(destinos.map((d) => [d.id, d])), [destinos])
  const selSet = new Set(sel)
  const recortado = !verTodos && ranking.length > MAX_BARRAS
  const barras = recortado ? ranking.filter((f, i) => i < PRIMEROS || f.esManzanillo || selSet.has(f.id)) : ranking

  function alternar(id: string) {
    setSel((p) => (p.includes(id) ? p.filter((x) => x !== id) : p.length >= MAX_SELECCION ? p : [...p, id]))
  }

  const subtipos = valoresUnicos(destinos, 'subtipo', tipo)
  const manFila = ranking.find((f) => f.esManzanillo)

  const optRanking = {
    aria: { enabled: true },
    grid: { left: 130, right: 44, top: 8, bottom: 24 },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (ps: { dataIndex: number }[]) => {
        const f = barras[barras.length - 1 - (ps[0]?.dataIndex ?? 0)]
        if (!f) return ''
        return `<b>${f.nombre}</b><br/>${f.tipo} · ${f.subtipo}<br/>Ocupación ${anio}: ${fmtPct(f.ocupacion)}<br/>Lugar ${fmtLugar(f.lugar, f.de)}`
      },
    },
    xAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    yAxis: { type: 'category', data: [...barras].reverse().map((f) => f.nombre), axisLabel: { fontSize: 11, width: 120, overflow: 'truncate' } },
    series: [
      {
        name: `Ocupación ${anio} (observado)`,
        type: 'bar',
        barMaxWidth: 14,
        data: [...barras].reverse().map((f) => ({
          value: f.ocupacion,
          itemStyle: f.esManzanillo
            ? { color: COLORES.azul, borderColor: COLORES.calido, borderWidth: 2 }
            : selSet.has(f.id)
              ? { color: COLORES.turquesa }
              : { color: '#B7C3CD' },
        })),
        label: { show: true, position: 'right', fontSize: 10, formatter: (p: { value: number }) => p.value.toFixed(1) },
      },
    ],
  }

  const idsLineas = sel.filter((id) => comp.destinos[id])
  const optEvolucion = {
    aria: { enabled: true },
    grid: { left: 46, right: 12, top: 56, bottom: 28 },
    legend: { top: 0, type: 'scroll' },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
    xAxis: { type: 'category', data: comp.anios.map(String) },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    series: idsLineas.map((id, k) => ({
      name: porId.get(id)?.nombre ?? id,
      type: 'line',
      data: comp.destinos[id]?.ocupacion_pct,
      symbol: SIMBOLOS[k % SIMBOLOS.length],
      symbolSize: 8,
      lineStyle: { color: PALETA[k % PALETA.length], type: TRAZOS[k % TRAZOS.length], width: 2.4 },
      itemStyle: { color: PALETA[k % PALETA.length] },
    })),
  }

  const optPendiente = {
    aria: { enabled: true },
    grid: { left: 46, right: 130, top: 16, bottom: 28 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
    xAxis: { type: 'category', data: ['2019', '2024'], boundaryGap: false },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    series: idsLineas.map((id, k) => {
      const c = comp.destinos[id]
      const a = c?.ocupacion_pct[comp.anios.indexOf(2019)] ?? null
      const b = c?.ocupacion_pct[comp.anios.indexOf(2024)] ?? null
      return {
        name: porId.get(id)?.nombre ?? id,
        type: 'line',
        data: [a, b],
        symbol: SIMBOLOS[k % SIMBOLOS.length],
        symbolSize: 9,
        lineStyle: { color: PALETA[k % PALETA.length], type: TRAZOS[k % TRAZOS.length], width: 2.4 },
        itemStyle: { color: PALETA[k % PALETA.length] },
        endLabel: { show: true, formatter: `${porId.get(id)?.nombre ?? id} ${c?.cambio_2019_2024_pp != null ? fmtPp(c.cambio_2019_2024_pp) : ''}`, fontSize: 11, color: COLORES.texto },
      }
    }),
  }

  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-[320px_1fr]">
      <aside aria-label="Filtros y selección de destinos" className="space-y-3 lg:sticky lg:top-3 lg:self-start">
        <Tarjeta>
          <h3 className="mb-2 font-bold text-azul">Filtros</h3>
          <div className="space-y-3 text-sm">
            <div>
              <label htmlFor="f-tipo" className="block font-semibold">Tipo de destino</label>
              <select id="f-tipo" value={tipo} onChange={(e) => { setTipo(e.target.value); setSubtipo('todos') }} className="mt-1 w-full rounded-lg border border-suave bg-superficie px-3 py-2">
                <option value="todos">Todos</option>
                {valoresUnicos(destinos, 'tipo').map((t) => <option key={t} value={t}>{t}</option>)}
              </select>
            </div>
            <div>
              <label htmlFor="f-sub" className="block font-semibold">Subtipo</label>
              <select id="f-sub" value={subtipo} onChange={(e) => setSubtipo(e.target.value)} className="mt-1 w-full rounded-lg border border-suave bg-superficie px-3 py-2">
                <option value="todos">Todos</option>
                {subtipos.map((t) => <option key={t} value={t}>{t}</option>)}
              </select>
            </div>
            <div>
              <label htmlFor="f-anio" className="block font-semibold">Año del ranking</label>
              <select id="f-anio" value={anio} onChange={(e) => setAnio(Number(e.target.value))} className="mt-1 w-full rounded-lg border border-suave bg-superficie px-3 py-2">
                {comp.anios.map((a) => <option key={a} value={a}>{a}</option>)}
              </select>
            </div>
            <div>
              <label htmlFor="f-q" className="block font-semibold">Buscar destino</label>
              <input id="f-q" type="search" value={busqueda} onChange={(e) => setBusqueda(e.target.value)} placeholder="Ej. Cancún" className="mt-1 w-full rounded-lg border border-suave bg-superficie px-3 py-2" />
            </div>
          </div>
        </Tarjeta>
        <Tarjeta>
          <fieldset>
            <legend className="mb-1 font-bold text-azul">Destinos a comparar ({sel.length} de {MAX_SELECCION})</legend>
            <p className="mb-2 text-xs text-suave">Marca hasta {MAX_SELECCION}. Se resaltan en el ranking y se grafican abajo.</p>
            <ul className="max-h-72 overflow-y-auto pr-1 text-sm">
              {filtrados.map((d) => {
                const marcado = selSet.has(d.id)
                const bloqueado = !marcado && sel.length >= MAX_SELECCION
                return (
                  <li key={d.id}>
                    <label className={`flex items-start gap-2 rounded px-1 py-1 ${bloqueado ? 'opacity-50' : 'hover:bg-arena-suave'}`}>
                      <input type="checkbox" checked={marcado} disabled={bloqueado} onChange={() => alternar(d.id)} className="mt-1 h-4 w-4 accent-turquesa" />
                      <span>{d.nombre}<span className="block text-xs text-suave">{d.subtipo}</span></span>
                    </label>
                  </li>
                )
              })}
              {filtrados.length === 0 && <li className="text-suave">Ningún destino coincide con los filtros.</li>}
            </ul>
            {sel.length > 0 && (
              <button type="button" onClick={() => setSel([])} className="mt-2 text-sm font-semibold text-turquesa-texto underline">Quitar selección</button>
            )}
          </fieldset>
        </Tarjeta>
      </aside>

      <div className="min-w-0 space-y-5">
        <Aviso tono="azul" titulo="Cómo se arma el ranking">
          Solo entran destinos con los 12 meses del año, para que la ocupación sea comparable. Los lugares son nacionales (entre {ranking[0]?.de ?? '—'} destinos), aunque se filtre la lista.
          {sinAnio > 0 && ` ${sinAnio} destino(s) del filtro no tienen los 12 meses de ${anio} y no aparecen.`}
        </Aviso>

        <ChartCard
          titulo={manFila ? `En ${anio}, Manzanillo ocupa el lugar ${fmtLugar(manFila.lugar, manFila.de)} con ${fmtPct(manFila.ocupacion)} de ocupación` : `Ranking de ocupación hotelera ${anio}`}
          unidad={`Ocupación hotelera ${anio}, %; ${ranking.length} destinos en el filtro actual`}
          fuente={FUENTE_DATATUR}
          actualizacion={corte}
          como="100 × cuartos ocupados ÷ cuartos disponibles del año, ponderado, categorías de 2 a 5 estrellas. Azul con borde cálido: Manzanillo; turquesa: seleccionados; gris: el resto."
          limite="Las categorías presentes cambian entre destinos y meses, así que la comparación entre destinos es aproximada, no una medición idéntica."
          tipo="observado"
          acciones={
            <div className="flex flex-wrap items-center gap-2 text-sm">
              <label htmlFor="orden" className="font-semibold">Ordenar por</label>
              <select id="orden" value={orden} onChange={(e) => setOrden(e.target.value as ClaveOrden)} className="rounded-lg border border-suave bg-superficie px-2 py-1">
                <option value="ocupacion">Ocupación</option>
                <option value="cambio">Cambio 2019 a 2024</option>
                <option value="amplitud">Amplitud estacional</option>
                <option value="nombre">Nombre</option>
              </select>
            </div>
          }
        >
          {ranking.length === 0 ? <p className="py-8 text-center text-suave">Sin destinos comparables con estos filtros.</p> : (
            <>
              <Chart option={optRanking} etiqueta={`Ranking de ocupación ${anio}: ${barras.length} de ${ranking.length} destinos`} alto={Math.max(220, barras.length * 22 + 40)} />
              {ranking.length > MAX_BARRAS && (
                <div className="mt-2 flex flex-wrap items-center gap-3 text-sm text-suave">
                  <span>{recortado ? `Se muestran los ${PRIMEROS} primeros, Manzanillo y los seleccionados (${barras.length} de ${ranking.length}).` : `Se muestran los ${ranking.length} destinos.`}</span>
                  <button type="button" onClick={() => setVerTodos((v) => !v)} aria-expanded={!recortado} className="rounded-lg border border-linea px-3 py-1 font-semibold text-turquesa-texto hover:bg-arena-suave">
                    {recortado ? `Ver los ${ranking.length} destinos` : 'Ver menos'}
                  </button>
                </div>
              )}
            </>
          )}
        </ChartCard>

        <ChartCard
          titulo={idsLineas.length ? 'Cómo evolucionó la ocupación de los destinos seleccionados' : 'Selecciona destinos para ver su evolución'}
          unidad="Ocupación hotelera anual, %"
          fuente={FUENTE_DATATUR}
          actualizacion={corte}
          como="Ocupación anual ponderada de cada destino; los años sin los 12 meses se omiten."
          limite="2020 y 2021 incluyen meses de COVID (2020-03 a 2021-06). Cada línea usa un color, un símbolo y un trazo distintos."
          tipo="observado"
        >
          <Chart option={optEvolucion} etiqueta="Evolución de la ocupación anual de los destinos seleccionados" />
        </ChartCard>

        <ChartCard
          titulo="Recuperación frente a 2019: qué destinos subieron o bajaron su ocupación"
          unidad="Ocupación anual de 2019 y 2024, %; entre paréntesis, cambio en puntos porcentuales (pp)"
          fuente={FUENTE_DATATUR}
          actualizacion={corte}
          como="Diferencia de ocupación 2024 menos 2019 en pp, para destinos con ambos años completos. La mediana nacional se muestra en el panorama."
          limite="Los puntos porcentuales no son porcentajes: pasar de 46 % a 54 % son +8 pp. No mide si la oferta de cuartos cambió."
          tipo="observado"
        >
          <Chart option={optPendiente} etiqueta="Gráfica de pendiente de ocupación 2019 a 2024 de los destinos seleccionados" alto={300} />
          <p className="mt-2 text-sm text-suave">Mediana de {comp.resumen_nacional.n_destinos_cambio} destinos: {fmtPp(comp.resumen_nacional.mediana_cambio_2019_2024_pp)}.</p>
        </ChartCard>

        <SoloAnalitico>
        <Tarjeta>
          <h3 className="text-lg font-bold text-azul">Tabla del ranking {anio}</h3>
          <p className="mb-2 text-sm text-suave">Observado. Ordenada según el selector del ranking. Los lugares y percentiles son nacionales; el cambio y la amplitud son del destino.</p>
          <div className="max-h-96 overflow-auto">
            <table className="w-full min-w-[560px] text-left text-sm">
              <caption className="sr-only">Ranking de ocupación hotelera por destino</caption>
              <thead className="sticky top-0 bg-arena-suave">
                <tr>
                  {['Lugar', 'Destino', 'Subtipo', 'Ocupación', 'Percentil', 'Cambio 2019-24', 'Amplitud estac.'].map((h) => <th key={h} scope="col" className="px-2 py-2 font-semibold text-azul">{h}</th>)}
                </tr>
              </thead>
              <tbody>
                {ranking.map((f) => (
                  <tr key={f.id} className={`border-t border-linea ${f.esManzanillo ? 'bg-calido-fondo font-semibold' : selSet.has(f.id) ? 'bg-arena-suave' : ''}`}>
                    <td className="px-2 py-1.5">{f.lugar ?? '—'}</td>
                    <td className="px-2 py-1.5">{f.nombre}{f.esManzanillo && ' ★'}</td>
                    <td className="px-2 py-1.5">{f.subtipo}</td>
                    <td className="px-2 py-1.5">{fmtPct(f.ocupacion)}</td>
                    <td className="px-2 py-1.5">{f.percentil ?? '—'}</td>
                    <td className="px-2 py-1.5">{fmtPp(f.cambio)}</td>
                    <td className="px-2 py-1.5">{fmtPp(f.amplitud).replace('+', '')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Tarjeta>
        </SoloAnalitico>
      </div>
    </div>
  )
}

export function Comparador() {
  const s = useArchivos([cargarDestinos, cargarComparador, cargarMeta])
  return (
    <>
      <SeccionTitulo
        titulo="Comparador de destinos"
        lead="64 destinos de DataTur: ranking por año, filtros por tipo y subtipo, selección múltiple y recuperación frente a 2019. Todo es observado; ningún valor es pronóstico."
      />
      <Estado s={s}>{([d, c, m]) => <Contenido destinos={d.destinos} comp={c} corte={fmtFecha(m.generado_utc)} />}</Estado>
      <div className="mt-8 space-y-6">
        <section aria-labelledby="playa-t" className="space-y-3">
          <h2 id="playa-t" className="text-xl font-bold text-azul">
            ¿Cuánto pesan los destinos de playa frente a las ciudades?
          </h2>
          <PlayaCiudades />
        </section>
        <MasEnAnalitico temas="la tabla completa del ranking con percentiles nacionales y los destinos de playa con un perfil parecido al de Manzanillo (análisis multivariado)" />
        <SoloAnalitico>
        <section aria-labelledby="par-t" className="space-y-3">
          <h2 id="par-t" className="text-xl font-bold text-azul">
            ¿Con quién conviene compararse?
          </h2>
          <ParecidosManzanillo />
        </section>
        </SoloAnalitico>
      </div>
    </>
  )
}
