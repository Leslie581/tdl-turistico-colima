import { Link } from 'react-router-dom'
import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { ChartCard, Estado, Indicador, Tarjeta, Aviso } from '../components/ui'
import { cargarComparador, cargarDestinos, cargarEstacionalidad, cargarMeta, cargarPronostico } from '../lib/archivos'
import { useArchivos } from '../lib/data'
import { AVISO_PRONOSTICO, fmtLugar, fmtPct, fmtPp, nombreMes, fmtFecha } from '../lib/format'
import { FUENTE_DATATUR } from '../lib/useCorte'

// Bahía de Santiago, Manzanillo (Ale Ramos M, Wikimedia Commons, CC BY-SA 4.0; ver public/img/ATRIBUCION.md)
const FOTO = `${import.meta.env.BASE_URL}img/manzanillo-bahia-santiago`

const MODULOS = [
  {
    ruta: '/demanda',
    titulo: 'Demanda turística histórica',
    preguntas: 'Estacionalidad, temporada baja, meses con más llegadas, estadía, peso de la demanda extranjera, oferta frente a demanda, ocupación por categoría de hotel, estación frente a tendencia, meses atípicos.',
  },
  {
    ruta: '/comparador',
    titulo: 'Comparador de destinos',
    preguntas: 'Posición de Manzanillo entre 63 destinos y 19 de playa, recuperación tras el COVID, destinos de perfil parecido, peso de la playa frente a las ciudades.',
  },
  {
    ruta: '/territorio',
    titulo: 'Inteligencia territorial',
    preguntas: 'Dónde se concentra la oferta de hospedaje, qué tan concentrada está, qué tamaño y tipo tienen los establecimientos y cuándo se incorporaron al directorio (siempre con privacidad).',
  },
  {
    ruta: '/pronosticos',
    titulo: 'Pronósticos con intervalos',
    preguntas: 'Ocupación esperada con su margen, qué tan buenos fueron los pronósticos pasados, qué incertidumbre hay y un escenario de estrés como el de 2020.',
  },
  {
    ruta: '/laboratorio',
    titulo: 'Laboratorio analítico',
    preguntas: 'PCA, MANOVA y experimento E2 con sus supuestos y límites: qué se puede y qué no se puede concluir.',
  },
  {
    ruta: '/transparencia',
    titulo: 'Transparencia, calidad y procedencia',
    preguntas: 'Qué tan confiables son los datos, de dónde salen, cuándo se actualizaron y cuál es la disponibilidad real de la captura.',
  },
  {
    ruta: '/ecosistema',
    titulo: 'Ecosistema económico',
    preguntas: 'Agencias de viajes y operadores de tours frente al hospedaje (piloto del DENUE) y qué falta capturar para medir los servicios turísticos.',
  },
]

/** Título con la conclusión, construido con los datos (no con cifras escritas a mano). */
export function tituloAnual(anios: number[], oc: (number | null)[]): string {
  const v = (a: number) => oc[anios.indexOf(a)] ?? null
  const a19 = v(2019)
  const a20 = v(2020)
  const a24 = v(2024)
  if (a19 == null || a20 == null || a24 == null) return 'Ocupación anual de Manzanillo'
  const rel = a24 > a19 ? 'por encima de' : a24 < a19 ? 'por debajo de' : 'igual a'
  return `La ocupación de Manzanillo cayó a ${fmtPct(a20)} en 2020 y en 2024 fue de ${fmtPct(a24)}, ${rel} la de 2019 (${fmtPct(a19)})`
}

export function Panorama() {
  const s = useArchivos([cargarDestinos, cargarComparador, cargarEstacionalidad, cargarPronostico, cargarMeta])
  return (
    <>
      <section
        aria-labelledby="portada-t"
        className="relative mb-6 overflow-hidden rounded-2xl bg-azul bg-cover bg-center text-white shadow-sm"
        style={{ backgroundImage: `image-set(url("${FOTO}-800.webp") 1x, url("${FOTO}.webp") 2x)` }}
      >
        <div className="bg-azul/75 px-5 py-10 sm:px-8 sm:py-14">
          <p className="text-sm font-semibold uppercase tracking-wide text-arena">Observatorio Turístico Colima-Manzanillo</p>
          <h2 id="portada-t" className="mt-2 max-w-3xl text-2xl font-extrabold leading-tight sm:text-4xl">
            Panorama turístico de Manzanillo
          </h2>
          <p className="mt-3 max-w-3xl text-base text-white/90 sm:text-lg">
            Ocupación hotelera de Manzanillo (hoteles de 2 a 5 estrellas) comparada con 63 destinos de México, oferta y servicios turísticos del municipio y calidad de los datos. Observado
            hasta diciembre de 2024; lo posterior es pronóstico histórico, rotulado como tal.
          </p>
        </div>
        <p className="absolute bottom-1 right-2 text-[11px] text-white/80">
          Foto: Ale Ramos M,{' '}
          <a className="underline" href="https://commons.wikimedia.org/wiki/File:Bah%C3%ADa_De_Santiago_en_Manzanillo,_Colima,_M%C3%A9xico.jpg">
            Wikimedia Commons
          </a>
          , CC BY-SA 4.0 (recortada)
        </p>
      </section>
      <Estado s={s}>
        {([dest, comp, est, pron, meta]) => {
          const man = dest.destinos.find((d) => d.es_manzanillo)
          const c = man ? comp.destinos[man.id] : undefined
          if (!man || !c) return <Aviso>No se encontró Manzanillo en el contrato de datos.</Aviso>
          const i24 = comp.anios.indexOf(2024)
          const col = comp.destinos['colima']
          const corte = fmtFecha(meta.generado_utc)
          const media25 = pron.proyeccion_2025_2027.media.slice(0, 12)
          const prom25 = media25.every((v) => v != null) ? (media25 as number[]).reduce((a, b) => a + b, 0) / 12 : null
          const ocup24 = c.ocupacion_pct[i24] ?? null
          const medianaNac = comp.resumen_nacional.mediana_ocupacion_2024
          const diffNac = ocup24 != null && medianaNac != null ? ocup24 - medianaNac : null

          const opcion = {
            aria: { enabled: true, decal: { show: true } },
            grid: { left: 44, right: 12, top: 16, bottom: 28 },
            tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => fmtPct(v as number | null) },
            xAxis: { type: 'category', data: comp.anios.map(String) },
            yAxis: { type: 'value', min: 0, max: 100, axisLabel: { formatter: '{value} %' } },
            series: [
              {
                name: 'Ocupación de Manzanillo (observado)',
                type: 'bar',
                data: c.ocupacion_pct.map((v, k) => ({ value: v, itemStyle: { color: comp.anios[k] === 2020 || comp.anios[k] === 2021 ? COLORES.calido : COLORES.azul } })),
                label: { show: true, position: 'top', formatter: (p: { value: number | null }) => (p.value == null ? '' : p.value.toFixed(1)), color: COLORES.texto, fontSize: 11 },
              },
            ],
          }
          return (
            <div className="space-y-6">
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <Indicador
                  etiqueta="Ocupación hotelera 2024"
                  valor={fmtPct(ocup24)}
                  nota={`Lugar ${fmtLugar(c.ranking[i24], c.n_ranking[i24])} destinos; ${diffNac != null ? `${fmtPp(diffNac)} frente a la mediana nacional (${fmtPct(medianaNac)})` : ''}`}
                  tipo="observado"
                />
                <Indicador
                  etiqueta="Posición entre destinos de playa"
                  valor={fmtLugar(c.ranking_playa[i24], c.n_ranking_playa[i24])}
                  nota={`Percentil ${c.percentil[i24] ?? '—'} entre destinos comparables`}
                  tipo="observado"
                />
                <Indicador
                  etiqueta="Cambio de ocupación 2019 a 2024"
                  valor={fmtPp(c.cambio_2019_2024_pp)}
                  nota={`Mediana de ${comp.resumen_nacional.n_destinos_cambio ?? '—'} destinos: ${fmtPp(comp.resumen_nacional.mediana_cambio_2019_2024_pp)}. Recuperó el nivel previo al COVID ${c.recuperado ? `en ${c.meses_a_recuperar} meses` : 'no'}.`}
                  tipo="observado"
                />
                <Indicador
                  etiqueta="Crecimiento de cuartos disponibles 2016 a 2024"
                  valor={fmtPct(c.crecimiento_cuartos_pct_2016_2024, 0)}
                  nota="La oferta creció; la ocupación debe leerse junto con este dato."
                  tipo="observado"
                />
                <Indicador
                  etiqueta="Estacionalidad"
                  valor={`Pico en ${nombreMes(est.mes_pico ?? 0)}`}
                  nota={`Valle en ${nombreMes(est.mes_valle ?? 0)}; amplitud de ${fmtPp(est.amplitud_pp_2022_2024, 1).replace('+', '')} (perfil 2022-2024).`}
                  tipo="observado"
                />
                <Indicador
                  etiqueta="Ocupación media 2025 (pronóstico histórico)"
                  valor={fmtPct(prom25)}
                  nota="Promedio simple de los 12 pronósticos mensuales; no es una predicción actual."
                  tipo="pronostico_historico"
                />
              </div>

              {col && (
                <section aria-labelledby="col-t" className="space-y-3">
                  <h3 id="col-t" className="text-xl font-bold text-azul">
                    Colima (ciudad capital) en el mismo periodo
                  </h3>
                  <p className="max-w-3xl text-sm text-suave">
                    DataTur reporta a Colima como destino de ciudad, distinto del centro de playa de Manzanillo; ninguno de los dos representa por sí solo al estado.{' '}
                    <Link to="/comparador" className="font-semibold text-turquesa-texto underline">
                      Ver ambos frente a los otros destinos
                    </Link>
                    .
                  </p>
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                    <Indicador
                      etiqueta="Ocupación hotelera 2024, Colima"
                      valor={fmtPct(col.ocupacion_pct[i24] ?? null)}
                      nota={`Lugar ${fmtLugar(col.ranking[i24], col.n_ranking[i24])} destinos`}
                      tipo="observado"
                    />
                    <Indicador
                      etiqueta="Cambio 2019 a 2024, Colima"
                      valor={fmtPp(col.cambio_2019_2024_pp)}
                      nota={`Recuperó el nivel previo al COVID ${col.recuperado ? `en ${col.meses_a_recuperar} meses` : 'no'}.`}
                      tipo="observado"
                    />
                    <Indicador
                      etiqueta="Crecimiento de cuartos 2016 a 2024, Colima"
                      valor={fmtPct(col.crecimiento_cuartos_pct_2016_2024, 0)}
                      nota="Oferta de hoteles de 2 a 5 estrellas."
                      tipo="observado"
                    />
                  </div>
                </section>
              )}

              <ChartCard
                titulo={tituloAnual(comp.anios, c.ocupacion_pct)}
                unidad="Ocupación hotelera anual, % de cuartos disponibles que se ocuparon"
                fuente={FUENTE_DATATUR}
                actualizacion={corte}
                como="100 × cuartos ocupados (residentes y no residentes) ÷ cuartos disponibles, sumados de los 12 meses y de las categorías de 2 a 5 estrellas (agregación ponderada, no promedio de porcentajes)."
                limite="Solo hay observaciones hasta diciembre de 2024. Las barras de 2020 y 2021 (color cálido) incluyen los meses de COVID (2020-03 a 2021-06) y no son comparables con el resto."
                tipo="observado"
              >
                <Chart option={opcion} etiqueta="Gráfica de barras de ocupación anual de Manzanillo de 2016 a 2024" alto={300} />
              </ChartCard>

              <Aviso titulo="Cómo leer los pronósticos de este sitio" tono="azul">
                {AVISO_PRONOSTICO} Se muestran siempre con trazo discontinuo y franja de incertidumbre.
              </Aviso>

              <section aria-labelledby="mod-t">
                <h3 id="mod-t" className="mb-3 text-xl font-bold text-azul">
                  Qué responde cada módulo
                </h3>
                <p className="mb-3 max-w-3xl text-suave">
                  Las 27 preguntas de negocio del observatorio se agrupan en siete módulos. Las que requieren datos que aún no existen (precios y cuartos por establecimiento) no se
                  responden con cifras inventadas: se declaran en cada módulo.
                </p>
                <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                  {MODULOS.map((m) => (
                    <li key={m.ruta}>
                      <Tarjeta className="h-full">
                        <h4 className="font-bold text-azul">
                          <Link to={m.ruta} className="underline decoration-turquesa decoration-2 underline-offset-4 hover:text-turquesa-texto">
                            {m.titulo}
                          </Link>
                        </h4>
                        <p className="mt-1 text-sm text-suave">{m.preguntas}</p>
                      </Tarjeta>
                    </li>
                  ))}
                </ul>
              </section>
            </div>
          )
        }}
      </Estado>
    </>
  )
}
