import { Chart } from '../charts/Chart'
import { COLORES, PALETA, SIMBOLOS } from '../charts/echarts'
import { Aviso, ChartCard, Estado, SeccionTitulo, Tarjeta } from '../components/ui'
import { cargarExperimento, cargarMeta, cargarMultivariado } from '../lib/archivos'
import { useArchivos } from '../lib/data'
import { fmtFecha } from '../lib/format'

// Lectura defensiva de estructuras abiertas: si una llave falta, la sección muestra «sin dato» en vez de romperse.
type Obj = Record<string, unknown>
const obj = (x: unknown): Obj => (typeof x === 'object' && x !== null && !Array.isArray(x) ? (x as Obj) : {})
const arr = (x: unknown): Obj[] => (Array.isArray(x) ? x.map(obj) : [])
const num = (x: unknown): number | null => (typeof x === 'number' && Number.isFinite(x) ? x : null)
const txt = (x: unknown): string => (typeof x === 'string' ? x : '')
const f = (x: unknown, d = 3): string => (num(x) == null ? '—' : (num(x) as number).toFixed(d))
const pv = (x: unknown): string => (num(x) == null ? '—' : (num(x) as number) < 0.001 ? '< 0.001' : (num(x) as number).toFixed(3))

const FUENTE_MV = 'DataTur Base70 (SECTUR, CC BY 4.0): 19 centros de playa, 171 observaciones centro-año 2016-2024; laboratorio multivariado de E3'
const FUENTE_EXP = 'Mediciones propias del proyecto (laboratorio de E2 y E3); no son datos turísticos'

function Tabla({ cabeceras, filas, titulo }: { cabeceras: string[]; filas: (string | number)[][]; titulo: string }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[420px] text-left text-sm">
        <caption className="sr-only">{titulo}</caption>
        <thead className="bg-arena-suave">
          <tr>{cabeceras.map((h) => <th key={h} scope="col" className="px-2 py-2 font-semibold text-azul">{h}</th>)}</tr>
        </thead>
        <tbody>
          {filas.map((r, i) => (
            <tr key={i} className="border-t border-linea">
              {r.map((c, j) => <td key={j} className="px-2 py-1.5">{c}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function Laboratorio() {
  const s = useArchivos([cargarMultivariado, cargarExperimento, cargarMeta])
  return (
    <>
      <SeccionTitulo
        titulo="Laboratorio analítico"
        lead="PCA y MANOVA sobre los destinos de playa, y el experimento de ingeniería de E2. Cada análisis va con sus supuestos y sus límites: son resultados exploratorios, no causales."
      />
      <Estado s={s}>
        {([mv, ex, meta]) => {
          const corte = fmtFecha(meta.generado_utc)
          const puntos = arr(mv.puntajes_centros)
          const grupos = [...new Set(puntos.map((p) => txt(p.grupo)))]
          const cargas = arr(mv.cargas)
          const varianza = arr(mv.varianza)
          const lectura = obj(mv.lectura_componentes)
          const manova = obj(mv.manova)
          const principal = obj(manova.principal_medias_por_centro_n19)
          const perm = obj(manova.permutacion_pillai_medias_por_centro)
          const sup = obj(mv.supuestos)
          const mardia = obj(obj(sup.mardia).matriz_7_variables_171_centro_anio)
          const v1 = num(varianza[0]?.varianza_explicada)
          const v2 = num(varianza[1]?.varianza_explicada)

          const optPca = {
            aria: { enabled: true, decal: { show: true } },
            grid: { left: 48, right: 14, top: 40, bottom: 44 },
            legend: { top: 0 },
            tooltip: { formatter: (p: { data: { value: [number, number]; centro: string }; seriesName: string }) => `<b>${p.data.centro}</b><br/>${p.seriesName}<br/>PC1 ${p.data.value[0].toFixed(2)} · PC2 ${p.data.value[1].toFixed(2)}` },
            xAxis: { type: 'value', name: `PC1${v1 != null ? ` (${(v1 * 100).toFixed(0)} % de la varianza)` : ''}`, nameLocation: 'middle', nameGap: 28, splitLine: { show: true } },
            yAxis: { type: 'value', name: `PC2${v2 != null ? ` (${(v2 * 100).toFixed(0)} %)` : ''}`, nameLocation: 'middle', nameGap: 34 },
            series: grupos.map((g, k) => ({
              name: g,
              type: 'scatter',
              symbol: SIMBOLOS[k % SIMBOLOS.length],
              symbolSize: 13,
              itemStyle: { color: PALETA[k % PALETA.length] },
              data: puntos.filter((p) => txt(p.grupo) === g).map((p) => ({ value: [num(p.PC1) ?? 0, num(p.PC2) ?? 0], centro: txt(p.centro) })),
              label: { show: true, formatter: (q: { data: { centro: string } }) => q.data.centro, fontSize: 9, position: 'right', color: COLORES.textoSuave },
            })),
          }
          const optCargas = {
            aria: { enabled: true, decal: { show: true } },
            grid: { left: 200, right: 20, top: 30, bottom: 24 },
            legend: { top: 0 },
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            xAxis: { type: 'value', min: -1, max: 1 },
            yAxis: { type: 'category', inverse: true, data: cargas.map((c) => txt(c.variable)), axisLabel: { fontSize: 11, width: 190, overflow: 'truncate' } },
            series: [
              { name: 'PC1', type: 'bar', data: cargas.map((c) => num(c.PC1)), itemStyle: { color: COLORES.azul } },
              { name: 'PC2', type: 'bar', data: cargas.map((c) => num(c.PC2)), itemStyle: { color: COLORES.turquesa } },
            ],
          }

          const e23 = obj(ex.experimento_2x3)
          const e32 = obj(ex.experimento_3x2)
          const conf = obj(ex.confirmacion)
          const crit = obj(conf.criterios)

          return (
            <div className="space-y-6">
              {mv.aviso && <Aviso tono="azul">{txt(mv.aviso)}</Aviso>}
              <h3 className="text-xl font-bold text-azul">Perfil multivariado de los destinos de playa (PCA)</h3>
              <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                <ChartCard
                  titulo={`Dos componentes resumen ${v1 != null && v2 != null ? `${((v1 + v2) * 100).toFixed(0)} %` : 'buena parte'} de la variación entre destinos de playa`}
                  unidad="Puntajes de cada centro en los componentes principales PC1 y PC2 (sin unidad: variables estandarizadas)"
                  fuente={FUENTE_MV}
                  actualizacion={corte}
                  como="Análisis de componentes principales de 7 variables estandarizadas (ocupación, estadía, tamaño de la oferta, estacionalidad, entre otras), con medias por centro. Cada grupo usa color y forma distintos."
                  limite="Es descriptivo: muestra qué destinos se parecen, no por qué. Con 19 centros, los puntajes cambian si se agregan o quitan destinos."
                  tipo="observado"
                >
                  <Chart option={optPca} etiqueta="Dispersión de los 19 centros de playa en los componentes PC1 y PC2" alto={380} />
                  <ul className="mt-2 space-y-1 text-sm text-suave">
                    {Object.entries(lectura).map(([k, v]) => (
                      <li key={k}><b className="text-azul">{k}: {txt(obj(v).nombre)}.</b> {txt(obj(v).lectura)}</li>
                    ))}
                  </ul>
                </ChartCard>
                <ChartCard
                  titulo="Qué variables definen cada componente"
                  unidad="Carga de cada variable en PC1 y PC2 (de −1 a 1)"
                  fuente={FUENTE_MV}
                  actualizacion={corte}
                  como="Correlación entre cada variable original y el componente. Cerca de 1 o −1 = pesa mucho; cerca de 0 = casi no influye."
                  limite="Las cargas tienen incertidumbre (intervalos bootstrap 95 % en el archivo de datos) y cambian si cambian las variables incluidas."
                  tipo="observado"
                >
                  <Chart option={optCargas} etiqueta="Cargas de las variables en PC1 y PC2" alto={340} />
                </ChartCard>
              </div>

              <Tarjeta>
                <h3 className="text-lg font-bold text-azul">Varianza explicada por componente</h3>
                <Tabla titulo="Varianza explicada" cabeceras={['Componente', 'Valor propio', 'Varianza explicada', 'Acumulada', 'Retenido (Kaiser)']} filas={varianza.map((v) => [txt(v.componente), f(v.valor_propio, 2), `${f((num(v.varianza_explicada) ?? NaN) * 100, 1)} %`, `${f((num(v.varianza_acumulada) ?? NaN) * 100, 1)} %`, v.retenido_kaiser ? 'sí' : 'no'])} />
              </Tarjeta>

              <Tarjeta>
                <h3 className="text-lg font-bold text-azul">MANOVA: ¿se distinguen los tres grupos de centros de playa?</h3>
                <p className="mt-2 font-semibold text-azul">{txt(manova.conclusion) || 'Sin conclusión disponible.'}</p>
                <Tabla
                  titulo="Resultados de la MANOVA"
                  cabeceras={['Prueba', 'Estadístico', 'Valor p']}
                  filas={[
                    ['Pillai (medias por centro, n = 19)', f(principal.pillai), pv(principal.p_pillai)],
                    ['Wilks (medias por centro, n = 19)', f(principal.wilks), pv(principal.p_wilks)],
                    ['Pillai por permutación (9 999)', f(perm.pillai_observado), pv(perm.p_permutacion)],
                  ]}
                />
                <h4 className="mt-4 font-semibold text-azul">Supuestos y límites</h4>
                <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-suave">
                  <li>{txt(sup.nota) || 'Normalidad multivariada no verificada.'} (Mardia con 171 observaciones: {mardia.rechaza_normalidad_5pct ? 'rechaza normalidad' : 'no rechaza'}.)</li>
                  <li>El análisis válido usa las medias por centro (n = 19) para no repetir centros; con tres grupos la potencia es baja.</li>
                  <li>«Sin diferencia detectable» no es «sin diferencia»: con tan pocos centros no se puede descartar una diferencia real.</li>
                </ul>
              </Tarjeta>

              <h3 className="text-xl font-bold text-azul">Experimento E2: ingeniería del pipeline (no es turismo)</h3>
              {ex.aviso && <Aviso tono="azul">{txt(ex.aviso)}</Aviso>}
              <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                <Tarjeta>
                  <h4 className="font-bold text-azul">Diseño 2³ con bloques: efectos sobre el tiempo de ejecución</h4>
                  <p className="text-sm text-suave">Observacional-experimental; n = {String(e23.n ?? '—')}. Unidades: segundos. Dato: {FUENTE_EXP}. Corte: {corte}.</p>
                  <Tabla titulo="Efectos del experimento 2^3" cabeceras={['Término', 'Efecto (s)', 'IC 95 %', 'Valor p']} filas={arr(e23.efectos).map((e) => [txt(e.termino), f(e.efecto_s, 2), `${f(e.ic95_inf, 2)} a ${f(e.ic95_sup, 2)}`, pv(e.p)])} />
                  <p className="mt-2 text-sm text-suave">{arr(e23.efectos).filter((e) => (num(e.p) ?? 1) < 0.05).length} de {arr(e23.efectos).length} efectos tienen valor p menor que 0.05 (un intervalo que incluye el cero no es distinguible del azar). Cómo se calcula: ANOVA con bloque, R² = {f(e23.r2, 2)}. Límite: 16 corridas en un solo equipo.</p>
                </Tarjeta>
                <Tarjeta>
                  <h4 className="font-bold text-azul">Diseño 3×2: carga y procesos</h4>
                  <p className="text-sm text-suave">n = {String(e32.n ?? '—')}. Unidades: segundos.</p>
                  <Tabla titulo="ANOVA del diseño 3x2" cabeceras={['Término', 'gl', 'F', 'Valor p', 'η² parcial']} filas={arr(e32.anova).map((a) => [txt(a.termino), String(a.gl ?? '—'), f(a.F, 2), pv(a.p), f(a.eta2_parcial, 2)])} />
                  <p className="mt-2 text-sm text-suave">Cómo se lee: un valor p menor que 0.05 indica un efecto distinguible del azar bajo los supuestos del ANOVA (normalidad de residuos y varianzas parecidas, verificadas en el archivo de datos). Límite: tiempos de un equipo personal.</p>
                </Tarjeta>
              </div>
              <Tarjeta>
                <h4 className="font-bold text-azul">Corrida de confirmación (12 corridas): {conf.confirmada ? 'confirmada' : 'no confirmada'}</h4>
                <ul className="mt-2 space-y-1 text-sm">
                  {Object.entries(crit).map(([k, v]) => (
                    <li key={k}>{obj(v).cumple ? '✔ cumple' : '✘ no cumple'} · {k.replace(/_/g, ' ')}</li>
                  ))}
                </ul>
                <p className="mt-2 text-sm text-suave">La mejora relativa observada fue de {f((num(conf.mejora_relativa) ?? NaN) * 100, 1)} % en el tiempo medio. Es una medición en un equipo y no se extrapola al servidor de GitHub Actions.</p>
              </Tarjeta>
            </div>
          )
        }}
      </Estado>
    </>
  )
}
