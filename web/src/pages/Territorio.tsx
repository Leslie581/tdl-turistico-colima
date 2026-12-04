import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { MapaAgeb, RANGOS } from '../components/MapaAgeb'
import { CapacidadAlojamiento } from '../components/CapacidadAlojamiento'
import { MunicipiosColima } from '../components/MunicipiosColima'
import { PerfilOferta } from '../components/PerfilOferta'
import { Aviso, ChartCard, Estado, Indicador, MasEnAnalitico, SeccionTitulo, SoloAnalitico, Tarjeta } from '../components/ui'
import { usePanel } from '../lib/preferencias'
import { cargarGeoAgeb, cargarMeta, cargarOfertaResumen } from '../lib/archivos'
import { useArchivos } from '../lib/data'
import { fmtEntero, fmtFecha } from '../lib/format'

const FUENTE = 'DENUE (INEGI), establecimientos de hospedaje en Manzanillo; límites del Marco Geoestadístico 2020 (INEGI); agregado propio'

export function Territorio() {
  const s = useArchivos([cargarGeoAgeb, cargarOfertaResumen, cargarMeta])
  const comercial = usePanel() === 'comercial'
  return (
    <>
      <SeccionTitulo
        titulo={comercial ? 'Oferta de alojamiento' : 'Inteligencia territorial'}
        lead="Dónde se concentra la oferta de hospedaje registrada en el DENUE, por AGEB (área geoestadística básica). No hay puntos de establecimientos ni mapa base: solo polígonos con rangos."
      />
      <Estado s={s}>
        {([geo, res, meta]) => {
          const corte = fmtFecha(res.fecha_referencia || meta.generado_utc)
          const con = res.concentracion
          const opt = {
            aria: { enabled: true },
            grid: { left: 140, right: 40, top: 8, bottom: 24 },
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, valueFormatter: (v: unknown) => `${v} AGEB` },
            xAxis: { type: 'value', minInterval: 1 },
            yAxis: { type: 'category', inverse: true, data: RANGOS.map((r) => r.etiqueta.replace(' (celda oculta: solo rango)', '')) },
            series: [{ name: 'AGEB por rango (observado)', type: 'bar', barMaxWidth: 22, data: RANGOS.map((r) => ({ value: res.conteo_por_rango[r.rango] ?? 0, itemStyle: { color: r.color, borderColor: COLORES.azul, borderWidth: 1 } })), label: { show: true, position: 'right' } }],
          }
          const conEstab = res.agebs_con_establecimientos
          return (
            <div className="space-y-5">
              <div className={`grid grid-cols-1 gap-3 sm:grid-cols-2 ${comercial ? '' : 'lg:grid-cols-4'}`}>
                <Indicador etiqueta="Establecimientos de hospedaje" valor={fmtEntero(res.total_establecimientos)} nota={`Referencia DENUE: ${fmtFecha(res.fecha_referencia)}`} tipo="observado" />
                <Indicador etiqueta="AGEB analizadas" valor={fmtEntero(res.agebs)} nota={`${conEstab} con al menos un establecimiento`} tipo="observado" />
                <SoloAnalitico>
                <Indicador etiqueta="Concentración (índice HHI)" valor={con.hhi == null ? 'sin dato' : con.hhi.toLocaleString('es-MX', { maximumFractionDigits: 0 })} nota="0 a 10 000; más alto = más concentrada. Orientativo." tipo="observado" />
                <Indicador etiqueta="Desigualdad entre AGEB (Gini)" valor={con.gini == null ? 'sin dato' : con.gini.toFixed(2)} nota="0 = reparto parejo; 1 = todo en una AGEB." tipo="observado" />
                </SoloAnalitico>
              </div>

              <Aviso titulo="Privacidad (RNF-PRI-03)" tono="azul">
                Las AGEB con menos de 3 establecimientos ({res.agebs_suprimidas} celdas) se publican solo como rango, con borde discontinuo cálido. Este sitio no contiene ubicaciones, nombres ni
                direcciones de establecimientos.
              </Aviso>

              <ChartCard
                titulo={`${conEstab} de ${res.agebs} AGEB tienen hospedaje registrado en el DENUE`}
                unidad="Rango de establecimientos de hospedaje por AGEB (cantidad de establecimientos, no de cuartos)"
                fuente={FUENTE}
                actualizacion={corte}
                como="Se cuentan los establecimientos del DENUE de la clase hospedaje dentro de cada polígono AGEB y se asigna un rango. Más oscuro = más establecimientos; la leyenda nombra cada rango."
                limite="Mide oferta registrada en el DENUE, no cuartos ni ocupación. Solo hay 134 establecimientos: pocos datos por AGEB; las altas no incluyen bajas (sesgo de supervivencia)."
                tipo="observado"
              >
                <MapaAgeb geo={geo} />
                <ul className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-sm" aria-label="Leyenda del mapa">
                  {RANGOS.map((r) => (
                    <li key={r.rango} className="flex items-center gap-2">
                      <span className="inline-block h-4 w-6 rounded-sm border border-suave" style={{ background: r.color }} aria-hidden="true" />
                      {r.etiqueta}
                    </li>
                  ))}
                </ul>
              </ChartCard>

              <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                <ChartCard
                  titulo={`${res.conteo_por_rango['0'] ?? 0} AGEB no tienen ningún establecimiento de hospedaje`}
                  unidad="Número de AGEB por rango de establecimientos"
                  fuente={FUENTE}
                  actualizacion={corte}
                  como="Conteo de polígonos AGEB en cada rango. Es la versión en cifras del mapa, útil para lectores de pantalla."
                  limite="Una AGEB de rango «1 a 2» puede tener 1 o 2 establecimientos: el conteo exacto no se publica."
                  tipo="observado"
                >
                  <Chart option={opt} etiqueta="Número de AGEB por rango de establecimientos" alto={240} />
                </ChartCard>
                <Tarjeta>
                  <h3 className="text-lg font-bold text-azul">Concentración y límites</h3>
                  <p className="mt-2 text-sm">{con.aviso}</p>
                  <p className="mt-2 text-sm text-suave">
                    Base del cálculo: {con.n_agebs_base} AGEB y {con.establecimientos_base} establecimientos.
                  </p>
                  <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-suave">
                    {res.limitaciones.map((l) => (
                      <li key={l}>{l}</li>
                    ))}
                  </ul>
                </Tarjeta>
              </div>

              <MasEnAnalitico temas="los índices de concentración de la oferta entre AGEB (HHI y Gini)" />

              <section aria-labelledby="perfil-t" className="space-y-3">
                <h2 id="perfil-t" className="text-xl font-bold text-azul">
                  Perfil de los establecimientos: tamaño, tipo y antigüedad en el directorio
                </h2>
                <PerfilOferta />
              </section>

              <section aria-labelledby="cap-t" className="space-y-3">
                <h2 id="cap-t" className="text-xl font-bold text-azul">
                  Capacidad de alojamiento registrada (2021)
                </h2>
                <CapacidadAlojamiento />
              </section>

              <section aria-labelledby="mun-t" className="space-y-3">
                <h2 id="mun-t" className="text-xl font-bold text-azul">
                  Manzanillo frente a los demás municipios de Colima
                </h2>
                <MunicipiosColima />
              </section>
            </div>
          )
        }}
      </Estado>
    </>
  )
}
