import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { CategoriasHotel } from '../components/CategoriasHotel'
import { Descomposicion } from '../components/Descomposicion'
import { ChartCard, Estado, MasEnAnalitico, SeccionTitulo, SoloAnalitico } from '../components/ui'
import { cargarDestinos, cargarMeta, cargarSeries } from '../lib/archivos'
import { matrizAnioMes, participacionMensual, perfilMensual, sumaAnual } from '../lib/analytics'
import { useArchivos } from '../lib/data'
import { fmtEntero, fmtFecha, fmtPct, fmtUnidad, nombreMes } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'
import type { Destino, SerieDestino, SeriesDestinosFile } from '../lib/types'

const MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
const ANIOS_RECIENTES = [2022, 2023, 2024]
// Destinos de Colima que reporta DataTur con 108 meses completos (2016-2024); el selector se limita a ellos y el resto vive en el Comparador.
const DESTINOS_COLIMA = ['manzanillo', 'colima'] as const
const COVID = [['2020-03', '2021-06']] as const

function indiceMax(v: (number | null)[]): number {
  let k = -1
  v.forEach((x, i) => {
    if (x != null && (k < 0 || x > (v[k] ?? -Infinity))) k = i
  })
  return k
}
function indiceMin(v: (number | null)[]): number {
  let k = -1
  v.forEach((x, i) => {
    if (x != null && (k < 0 || x < (v[k] ?? Infinity))) k = i
  })
  return k
}

function Panel({ destino, datos, corte }: { destino: Destino; datos: SeriesDestinosFile; corte: string }) {
  const s: SerieDestino | undefined = datos.series[destino.id]
  const per = datos.periodos
  const calc = useMemo(() => {
    if (!s) return null
    const perfil = perfilMensual(per, s.cuartos_ocupados, s.cuartos_disponibles, ANIOS_RECIENTES)
    const llegadas = participacionMensual(per, s.llegadas_turistas, ANIOS_RECIENTES)
    const heat = matrizAnioMes(per, s.ocupacion_pct)
    const anios = heat.anios
    const disp = anios.map((a) => sumaAnual(per, s.cuartos_disponibles, a))
    const ocup = anios.map((a) => sumaAnual(per, s.cuartos_ocupados, a))
    // estadía anual ponderada: Σ turistas-noche / Σ llegadas; se reconstruye como media ponderada por llegadas
    const estadia = anios.map((a) => {
      let num = 0
      let den = 0
      per.forEach((p, i) => {
        const e = s.estadia_promedio[i]
        const l = s.llegadas_turistas[i]
        if (p.startsWith(`${a}-`) && e != null && l != null) {
          num += e * l
          den += l
        }
      })
      return den > 0 ? num / den : null
    })
    return { perfil, llegadas, heat, anios, disp, ocup, estadia }
  }, [s, per])
  if (!s || !calc) return null
  const { perfil, llegadas, heat, anios, disp, ocup, estadia } = calc
  const kMax = indiceMax(perfil)
  const kMin = indiceMin(perfil)
  const fuente = FUENTE_DATATUR
  const aria = { enabled: true }

  const optSerie = {
    aria,
    grid: { left: 46, right: 12, top: 16, bottom: 56 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
    xAxis: { type: 'category', data: per, axisLabel: { formatter: (v: string) => (v.endsWith('-01') ? v.slice(0, 4) : ''), interval: 0 }, axisTick: { interval: 11 } },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    series: [
      {
        name: `${destino.nombre}: ocupación mensual (observado)`,
        type: 'line',
        data: s.ocupacion_pct,
        showSymbol: false,
        lineStyle: { color: COLORES.azul, width: 2.4 },
        itemStyle: { color: COLORES.azul },
        connectNulls: false,
        markArea: { silent: true, itemStyle: { color: 'rgba(180,83,15,0.12)' }, label: { color: COLORES.calido, fontSize: 11 }, data: COVID.map(([a, b]) => [{ name: 'COVID', xAxis: a }, { xAxis: b }]) },
      },
    ],
  }

  const optHeat = {
    aria,
    grid: { left: 48, right: 16, top: 8, bottom: 56 },
    tooltip: { formatter: (p: { value: [number, number, number | null] }) => `${heat.anios[p.value[1]]} · ${MESES[p.value[0]]}: ${fmtPct(p.value[2])}` },
    xAxis: { type: 'category', data: MESES, axisTick: { show: false } },
    yAxis: { type: 'category', data: heat.anios.map(String), inverse: true },
    visualMap: { min: 0, max: 90, calculable: false, orient: 'horizontal', left: 'center', bottom: 0, itemWidth: 14, itemHeight: 140, text: ['90 %', '0 %'], inRange: { color: ['#F4EEE2', '#9FD3D6', '#078B95', '#103B56'] } },
    series: [
      {
        name: 'Ocupación mensual (observado)',
        type: 'heatmap',
        data: heat.valores.flatMap((fila, y) => fila.map((v, x) => [x, y, v])),
        label: { show: true, fontSize: 10, formatter: (p: { value: [number, number, number | null] }) => (p.value[2] == null ? '' : String(Math.round(p.value[2]))) },
        // Color liso por celda (sin tramas) separado por un borde del color de la tarjeta; la celda señalada se resalta.
        itemStyle: { borderColor: '#FFFFFF', borderWidth: 2, borderRadius: 3 },
        emphasis: { itemStyle: { borderColor: COLORES.calido, borderWidth: 3, shadowBlur: 10, shadowColor: 'rgba(16,59,86,0.35)' }, label: { fontWeight: 'bold', fontSize: 12 } },
      },
    ],
  }

  const optPerfil = {
    aria,
    grid: { left: 44, right: 12, top: 16, bottom: 28 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
    xAxis: { type: 'category', data: MESES },
    yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
    series: [
      {
        name: 'Ocupación media por mes, 2022 a 2024 (observado)',
        type: 'bar',
        data: perfil.map((v, k) => ({ value: v, itemStyle: { color: k === kMax ? COLORES.azul : k === kMin ? COLORES.calido : COLORES.turquesa } })),
        label: { show: true, position: 'top', fontSize: 10, formatter: (p: { value: number | null }) => (p.value == null ? '' : p.value.toFixed(0)) },
      },
    ],
  }

  const optLlegadas = {
    aria,
    grid: { left: 44, right: 12, top: 16, bottom: 28 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
    xAxis: { type: 'category', data: MESES },
    yAxis: { type: 'value', axisLabel: { formatter: '{value} %' } },
    series: [{ name: 'Participación mensual de las llegadas, 2022 a 2024 (observado)', type: 'bar', data: llegadas, itemStyle: { color: COLORES.turquesa }, label: { show: true, position: 'top', fontSize: 10, formatter: (p: { value: number | null }) => (p.value == null ? '' : p.value.toFixed(1)) } }],
  }

  const optOferta = {
    aria,
    grid: { left: 64, right: 12, top: 36, bottom: 28 },
    legend: { top: 0 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => `${fmtEntero(v as number | null)} cuartos-noche` },
    xAxis: { type: 'category', data: anios.map(String) },
    yAxis: { type: 'value', axisLabel: { formatter: (v: number) => `${v / 1_000_000} M` }, name: 'cuartos-noche', nameTextStyle: { align: 'left' } },
    series: [
      { name: 'Cuartos disponibles (oferta)', type: 'line', data: disp, symbol: 'circle', lineStyle: { color: COLORES.azul, type: 'solid' }, itemStyle: { color: COLORES.azul } },
      { name: 'Cuartos ocupados (demanda)', type: 'line', data: ocup, symbol: 'rect', lineStyle: { color: COLORES.turquesa, type: 'dashed' }, itemStyle: { color: COLORES.turquesa } },
    ],
  }

  const optNoRes = {
    aria,
    grid: { left: 44, right: 12, top: 16, bottom: 36 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
    xAxis: { type: 'category', data: per, axisLabel: { formatter: (v: string) => (v.endsWith('-01') ? v.slice(0, 4) : ''), interval: 0 }, axisTick: { interval: 11 } },
    yAxis: { type: 'value', min: 0, axisLabel: { formatter: '{value} %' } },
    series: [{ name: 'Cuartos ocupados por no residentes (observado)', type: 'line', data: s.pct_no_residentes, showSymbol: false, lineStyle: { color: COLORES.calido }, itemStyle: { color: COLORES.calido } }],
  }

  const optEstadia = {
    aria,
    grid: { left: 44, right: 12, top: 16, bottom: 28 },
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtUnidad(v as number | null, 'noches', 2) },
    xAxis: { type: 'category', data: anios.map(String) },
    yAxis: { type: 'value', min: 0, axisLabel: { formatter: '{value}' }, name: 'noches', nameTextStyle: { align: 'left' } },
    series: [{ name: 'Estadía promedio (observado)', type: 'line', data: estadia, symbol: 'diamond', symbolSize: 8, lineStyle: { color: COLORES.violeta }, itemStyle: { color: COLORES.violeta }, label: { show: true, position: 'top', fontSize: 10, formatter: (p: { value: number | null }) => (p.value == null ? '' : p.value.toFixed(2)) } }],
  }

  const nombrePico = nombreMes(kMax + 1)
  const nombreValle = nombreMes(kMin + 1)
  const ultOc = s.ocupacion_pct.filter((v) => v != null)
  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
      <div className="lg:col-span-2">
        <ChartCard
          titulo={`${destino.nombre}: la ocupación mensual varía entre ${fmtPct(Math.min(...(ultOc as number[])), 0)} y ${fmtPct(Math.max(...(ultOc as number[])), 0)}`}
          unidad="Ocupación hotelera mensual, % de cuartos disponibles que se ocuparon (2 a 5 estrellas)"
          fuente={fuente}
          actualizacion={corte}
          como="100 × cuartos ocupados (residentes y no residentes) ÷ cuartos disponibles de cada mes, sumando las categorías de 2 a 5 estrellas."
          limite="Hay meses sin dato donde el destino no reportó (la línea se interrumpe; no se imputa). La franja cálida marca el periodo de COVID (2020-03 a 2021-06)."
          tipo="observado"
        >
          <Chart option={optSerie} etiqueta={`Serie mensual de ocupación de ${destino.nombre}, de 2016 a 2024`} alto={300} />
        </ChartCard>
      </div>
      <ChartCard
        titulo={`La temporada baja es ${nombreValle} y la alta es ${nombrePico} (promedio 2022 a 2024)`}
        unidad="Ocupación media por mes calendario, %"
        fuente={fuente}
        actualizacion={corte}
        como="Para cada mes: 100 × suma de cuartos ocupados ÷ suma de cuartos disponibles de ese mes en 2022, 2023 y 2024."
        limite="Tres años de perfil reciente; no incluye el efecto de eventos puntuales. Azul: mes más alto; cálido: mes más bajo."
        tipo="observado"
      >
        <Chart option={optPerfil} etiqueta={`Barras de ocupación media por mes de ${destino.nombre}`} />
      </ChartCard>
      <ChartCard
        titulo="Calendario de calor: cada celda es la ocupación de un mes de un año"
        unidad="Ocupación mensual, % (más oscuro = más ocupación)"
        fuente={fuente}
        actualizacion={corte}
        como="Misma ocupación mensual de la primera gráfica, ordenada por año (filas) y mes (columnas). El número de cada celda es el valor redondeado."
        limite="Las celdas vacías son meses sin dato. 2020 y 2021 reflejan el COVID."
        tipo="observado"
      >
        <Chart option={optHeat} etiqueta={`Mapa de calor año por mes de la ocupación de ${destino.nombre}`} alto={380} />
      </ChartCard>
      <ChartCard
        titulo="Los meses que concentran las llegadas de turistas"
        unidad="Participación de cada mes en las llegadas anuales, % (2022 a 2024)"
        fuente={fuente}
        actualizacion={corte}
        como="Suma de llegadas de turistas del mes en 2022 a 2024 ÷ suma total de llegadas de esos años."
        limite="Las llegadas son personas registradas en hoteles de 2 a 5 estrellas; no incluyen otros tipos de alojamiento."
        tipo="observado"
      >
        <Chart option={optLlegadas} etiqueta={`Participación mensual de llegadas de turistas en ${destino.nombre}`} />
      </ChartCard>
      <ChartCard
        titulo="Oferta y demanda de cuartos: cuántos se ofrecen y cuántos se ocupan por año"
        unidad="Cuartos-noche al año, millones (M)"
        fuente={fuente}
        actualizacion={corte}
        como="Suma de los 12 meses de cuartos disponibles y de cuartos ocupados. Solo se grafican años con los 12 meses."
        limite="Un cuarto-noche es un cuarto disponible durante una noche. Si la oferta crece más que la demanda, la ocupación baja aunque haya más turistas."
        tipo="observado"
      >
        <Chart option={optOferta} etiqueta={`Cuartos disponibles y ocupados por año en ${destino.nombre}`} />
      </ChartCard>
      <ChartCard
        titulo="Dependencia de turistas no residentes en el país"
        unidad="% de cuartos ocupados por no residentes, mensual"
        fuente={fuente}
        actualizacion={corte}
        como="100 × cuartos ocupados por no residentes ÷ cuartos ocupados totales de cada mes."
        limite="«No residente» aproxima, pero no equivale a, turista extranjero. Sirve como señal de exposición a la demanda internacional y al tipo de cambio."
        tipo="observado"
      >
        <Chart option={optNoRes} etiqueta={`Porcentaje de no residentes en ${destino.nombre}`} />
      </ChartCard>
      <ChartCard
        titulo="Cuánto dura la estancia y cómo cambia con los años"
        unidad="Noches promedio por turista, por año"
        fuente={fuente}
        actualizacion={corte}
        como="Turistas-noche ÷ llegadas de turistas; el valor anual pondera cada mes por sus llegadas."
        limite="Un mes sin turistas-noche reportados queda fuera del cálculo (no se imputa). Las cifras de 2020 y 2021 están afectadas por el COVID."
        tipo="observado"
      >
        <Chart option={optEstadia} etiqueta={`Estadía promedio anual en ${destino.nombre}`} />
      </ChartCard>
    </div>
  )
}

export function Demanda() {
  const s = useArchivos([cargarDestinos, cargarSeries, cargarMeta])
  const [id, setId] = useState('manzanillo')
  return (
    <>
      <SeccionTitulo
        titulo="Demanda turística histórica"
        lead="Estacionalidad, oferta y demanda de cuartos, estadía y peso de los turistas no residentes. Solo datos observados de DataTur (2016 a 2024); aquí no hay pronósticos."
      />
      <Estado s={s}>
        {([dest, series, meta]) => {
          const locales = DESTINOS_COLIMA.map((k) => dest.destinos.find((d) => d.id === k)).filter((d): d is Destino => d != null)
          const actual = locales.find((d) => d.id === id) ?? locales[0]
          return (
            <div className="space-y-5">
              <div className="sticky top-[7.5rem] z-10 flex flex-wrap items-center gap-3 rounded-xl border border-linea bg-superficie/95 p-3 shadow-sm backdrop-blur lg:top-3">
                <label htmlFor="destino" className="font-semibold text-azul">
                  Destino
                </label>
                <select id="destino" value={actual?.id} onChange={(e) => setId(e.target.value)} className="min-w-0 max-w-full rounded-lg border border-suave bg-superficie px-3 py-2">
                  {locales.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.nombre} ({d.tipo === 'Centros de Playa' ? 'centro de playa' : 'ciudad'})
                    </option>
                  ))}
                </select>
                <span className="text-sm text-suave">Cobertura: {actual?.periodo_inicio} a {actual?.periodo_fin}</span>
              </div>
              <p className="rounded-xl border border-linea bg-superficie p-4 text-sm text-suave">
                DataTur reporta destinos turísticos, no el estado completo: <strong>Colima</strong> es la ciudad capital (hoteles de 2 a 5 estrellas) y{' '}
                <strong>Manzanillo</strong> es un centro de playa. Ninguno representa por sí solo a todo el estado de Colima.{' '}
                <Link to="/comparador" className="font-semibold text-turquesa-texto underline">
                  Compara ambos con los otros 62 destinos de México en el Comparador
                </Link>
                .
              </p>
              {actual && <Panel destino={actual} datos={series} corte={fmtFecha(meta.generado_utc)} />}
              {actual && (
                <>
                  <section aria-labelledby="cat-t" className="space-y-3">
                    <h2 id="cat-t" className="text-xl font-bold text-azul">
                      ¿Qué categoría de hotel se llena más?
                    </h2>
                    <CategoriasHotel destino={actual.id} corte={fmtFecha(meta.generado_utc)} />
                  </section>
                  <MasEnAnalitico temas="la descomposición de la serie en estación, tendencia y ruido, y los meses que se salieron de lo normal" />
                  <SoloAnalitico>
                  <section aria-labelledby="des-t" className="space-y-3">
                    <h2 id="des-t" className="text-xl font-bold text-azul">
                      ¿Cuánto es estación, cuánto tendencia y qué meses se salieron de lo normal?
                    </h2>
                    <Descomposicion destino={actual.id} corte={fmtFecha(meta.generado_utc)} />
                  </section>
                  </SoloAnalitico>
                </>
              )}
            </div>
          )
        }}
      </Estado>
    </>
  )
}
