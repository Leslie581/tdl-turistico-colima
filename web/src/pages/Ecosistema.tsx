import { Chart } from '../charts/Chart'
import { COLORES } from '../charts/echarts'
import { Lectura, TablaDatos } from '../components/Lectura'
import { MapaAgeb, RANGOS } from '../components/MapaAgeb'
import { Aviso, ChartCard, Estado, Indicador, SeccionTitulo, Tarjeta, Vacio } from '../components/ui'
import { cargarEcosistema, cargarGeoAgeb } from '../lib/archivos'
import { useArchivos } from '../lib/data'
import { fmtFecha } from '../lib/format'
import type { EcosistemaPiloto } from '../lib/tiposE4'

const FUENTE = 'DENUE (INEGI), piloto de servicios turísticos del municipio de Manzanillo; límites del Marco Geoestadístico 2020 (INEGI); agregado propio'

const cuenta = (c: { establecimientos: number | null; minimo: number; maximo: number }) =>
  c.establecimientos != null ? String(c.establecimientos) : c.minimo === c.maximo ? String(c.minimo) : `${c.minimo} a ${c.maximo}`

function Piloto({ e, geo }: { e: EcosistemaPiloto; geo: Parameters<typeof MapaAgeb>[0]['geo'] }) {
  const corte = fmtFecha(e.fecha_referencia)
  const x = e.cruce_hospedaje
  const agencias = e.clases.find((c) => c.scian === '561510')
  const resaltar = e.agebs_con_servicios.map((a) => a.cvegeo)
  const opcion = {
    aria: { enabled: true, decal: { show: true } },
    grid: { left: 190, right: 40, top: 8, bottom: 24 },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }, valueFormatter: (v: unknown) => `${v} AGEB` },
    xAxis: { type: 'value', minInterval: 1 },
    yAxis: { type: 'category', inverse: true, data: ['Con hospedaje y con agencia', 'Con hospedaje y sin agencia', 'Con agencia y sin hospedaje'], axisLabel: { width: 180, overflow: 'break' } },
    series: [
      {
        name: 'AGEB (observado)',
        type: 'bar',
        barMaxWidth: 26,
        data: [
          { value: x.con_hospedaje_y_agencia, itemStyle: { color: COLORES.violeta } },
          { value: x.con_hospedaje_sin_agencia, itemStyle: { color: COLORES.turquesa } },
          { value: x.con_agencia_sin_hospedaje, itemStyle: { color: COLORES.gris } },
        ],
        label: { show: true, position: 'right', color: COLORES.texto },
      },
    ],
  }
  return (
    <div className="space-y-5">
      <Aviso titulo="Piloto: solo servicios de viaje" tono="azul">
        Esta primera captura ampliada cubre agencias de viajes, operadores de tours y otros servicios de reservaciones. Restaurantes, recreación, transporte turístico y cultura aún no se capturan: no
        se muestran cifras de ellos.
      </Aviso>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        {e.clases.map((c) => (
          <Indicador
            key={c.scian}
            etiqueta={`${c.clase} (SCIAN ${c.scian})`}
            valor={cuenta(c)}
            nota={
              c.nivel === 'sin_establecimientos'
                ? 'Ningún establecimiento registrado en el municipio.'
                : c.establecimientos == null
                  ? 'Solo rango: el número exacto revelaría una celda protegida.'
                  : `En ${c.agebs_con_presencia} AGEB del municipio.`
            }
            tipo="observado"
          />
        ))}
      </div>

      <ChartCard
        titulo={`Las ${agencias?.establecimientos ?? 'pocas'} agencias de viajes están en ${x.con_hospedaje_y_agencia} AGEB que también tienen hospedaje; ${x.con_hospedaje_sin_agencia} de ${x.agebs_con_hospedaje} AGEB con hospedaje no tienen agencia`}
        unidad="AGEB con establecimientos de hospedaje y agencias de viajes registrados en el DENUE (contorno violeta = AGEB con agencia)"
        fuente={FUENTE}
        actualizacion={corte}
        como="Se cruza, por AGEB, la oferta de hospedaje del observatorio con la presencia de agencias de viajes del piloto. Cada AGEB con agencia tiene 1 o 2: solo se publica la presencia, no el número."
        limite="Una agencia puede vender a distancia: su ausencia en una AGEB no significa que el turista no tenga acceso al servicio. Faltan restaurantes, recreación, transporte y cultura para hablar de «zonas sin servicios»."
        tipo="observado"
      >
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
            AGEB con agencia de viajes
          </li>
        </ul>
        <div className="mt-4">
          <Chart option={opcion} etiqueta="Número de AGEB según tengan hospedaje, agencia de viajes o ambos" alto={180} />
        </div>
        <Lectura
          significa="Dónde coinciden el hospedaje y las agencias de viajes registradas en el directorio."
          interpretar="Las agencias se concentran en AGEB que ya tienen hoteles (todas las AGEB con agencia tienen hospedaje). Las AGEB con hospedaje y sin agencia son candidatas a revisar, no zonas desatendidas confirmadas."
          sirve="Ubicar posibles huecos de servicios de viaje cerca del alojamiento y priorizar qué clases capturar a continuación para medir el acceso real del turista."
        />
        <TablaDatos
          titulo="AGEB con agencias de viajes y su rango de hospedaje"
          columnas={['AGEB', 'Hospedaje (rango)', 'Agencias']}
          filas={e.agebs_con_servicios.map((a) => [a.cve_ageb, a.rango_hospedaje, '1 a 2 (rango protegido)'])}
        />
      </ChartCard>

      <Tarjeta>
        <h3 className="text-lg font-bold text-azul">Qué falta para responder «zonas con alojamiento y sin servicios»</h3>
        <p className="mt-2 text-sm">{e.pendiente_pregunta_19}</p>
        <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-suave">
          {e.limitaciones.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
        <p className="mt-3 text-xs text-suave">
          Procedencia: flujo {e.procedencia.flujo}, ejecución {e.procedencia.github_run_id} ({corte}); SHA-256 del agregado {e.procedencia.sha256_csv.slice(0, 12)}…. {e.atribucion}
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
        lead="Servicios turísticos alrededor del hospedaje, con datos reales del DENUE ampliado. Empieza con un piloto de servicios de viaje en el municipio de Manzanillo; las demás clases se añadirán cuando se capturen."
      />
      <Estado s={s}>
        {([e, geo]) =>
          e.disponible ? (
            <Piloto e={e as unknown as EcosistemaPiloto} geo={geo} />
          ) : (
            <Vacio titulo="Sin datos todavía">
              <p>{e.motivo ?? 'Aún no hay datos reales del piloto de DENUE ampliado.'}</p>
            </Vacio>
          )
        }
      </Estado>
    </>
  )
}
