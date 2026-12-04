import { useEffect, type ReactNode } from 'react'
import { cn } from '../lib/cn'
import { rotuloTipo, type TipoDato } from '../lib/format'
import { usePreferencias } from '../lib/preferencias'
import { useDataturHasta } from '../lib/useCorte'

// Componentes de interfaz propios, escritos con la misma convención de shadcn/ui (variantes + cn).

const ESTILO_TIPO: Record<TipoDato, string> = {
  observado: 'bg-marca text-white',
  pronostico_historico: 'bg-calido-fondo text-calido border border-calido border-dashed',
  REAL: 'bg-marca text-white',
  ESCENARIO: 'bg-calido-fondo text-calido border border-calido border-dashed',
}
const MARCA_TIPO: Record<TipoDato, string> = { observado: '●', pronostico_historico: '◌', REAL: '●', ESCENARIO: '◌' }

/** Etiqueta visible que distingue observado/pronóstico y REAL/ESCENARIO con texto y marca (no solo con color). */
export function Etiqueta({ tipo, className }: { tipo: TipoDato; className?: string }) {
  return (
    <span className={cn('inline-flex items-center gap-1 whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-semibold', ESTILO_TIPO[tipo], className)}>
      <span aria-hidden="true">{MARCA_TIPO[tipo]}</span>
      {rotuloTipo(tipo)}
    </span>
  )
}

export function Aviso({ children, tono = 'calido', titulo }: { children: ReactNode; tono?: 'calido' | 'azul'; titulo?: string }) {
  return (
    <div role="note" className={cn('rounded-lg border-l-4 px-4 py-3 text-sm', tono === 'calido' ? 'border-calido bg-alerta-fondo' : 'border-azul bg-arena-suave')}>
      {titulo && <p className="mb-1 font-semibold text-azul">{titulo}</p>}
      <div>{children}</div>
    </div>
  )
}

export function Tarjeta({ className, children }: { className?: string; children: ReactNode }) {
  return <div className={cn('min-w-0 rounded-xl border border-linea bg-superficie p-4 shadow-sm sm:p-5', className)}>{children}</div>
}

/** Interpretación de un indicador para el panel comercial: qué significa, por qué importa y para qué sirve. */
export interface Interpretacion {
  significa: string
  importa: string
  sirve: string
}

export function Indicador({ etiqueta, valor, nota, tipo, interpretacion }: { etiqueta: string; valor: string; nota?: string; tipo?: TipoDato; interpretacion?: Interpretacion }) {
  const { panel } = usePreferencias()
  return (
    <div className="flex flex-col rounded-xl border border-linea bg-superficie p-4 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-x-2 gap-y-1">
        <p className="min-w-[9rem] flex-1 text-sm font-medium text-suave">{etiqueta}</p>
        {tipo && <Etiqueta tipo={tipo} className="shrink-0" />}
      </div>
      <p className="mt-1 text-2xl font-bold tracking-tight text-azul sm:text-3xl">{valor}</p>
      {nota && <p className="mt-1 text-sm text-suave">{nota}</p>}
      {interpretacion && panel === 'comercial' && (
        <dl className="mt-3 space-y-1 border-t border-linea pt-3 text-sm">
          <div>
            <dt className="inline font-semibold text-azul">Qué significa: </dt>
            <dd className="inline">{interpretacion.significa}</dd>
          </div>
          <div>
            <dt className="inline font-semibold text-azul">Por qué importa: </dt>
            <dd className="inline">{interpretacion.importa}</dd>
          </div>
          <div>
            <dt className="inline font-semibold text-azul">Para qué sirve: </dt>
            <dd className="inline">{interpretacion.sirve}</dd>
          </div>
        </dl>
      )}
    </div>
  )
}

interface ChartCardProps {
  /** Título que dice la conclusión de la gráfica. */
  titulo: string
  /** Qué se mide y en qué unidad. */
  unidad: string
  fuente: string
  /** Fecha de la última actualización de la plataforma (meta.json > generado_utc) o de referencia de la fuente. */
  actualizacion: string
  como: string
  limite: string
  tipo?: TipoDato
  children: ReactNode
  acciones?: ReactNode
}

/** Marco de toda gráfica: conclusión, unidades, fuente, fecha, «cómo se calcula» y «límite de esta cifra».
 *  En el panel comercial la metodología queda a un clic (desplegable); en el analítico se muestra abierta. */
export function ChartCard({ titulo, unidad, fuente, actualizacion, como, limite, tipo, children, acciones }: ChartCardProps) {
  const { panel } = usePreferencias()
  const dataturHasta = useDataturHasta()
  const esDatatur = fuente.includes('DataTur')
  return (
    <Tarjeta>
      <header className="mb-3 flex flex-wrap items-start justify-between gap-2">
        <div className="min-w-0 flex-1">
          <h3 className="text-lg font-bold leading-snug text-azul">{titulo}</h3>
          <p className="text-sm text-suave">{unidad}</p>
        </div>
        {tipo && <Etiqueta tipo={tipo} />}
      </header>
      {acciones && <div className="mb-3">{acciones}</div>}
      {children}
      <details key={panel} open={panel === 'analitico'} className="group mt-3 border-t border-linea pt-3 text-sm">
        <summary className="cursor-pointer select-none font-semibold text-turquesa-texto">
          <span className="group-open:hidden">Ver cómo se calcula y el límite de esta cifra</span>
          <span className="hidden group-open:inline">Cómo se calcula y límite de esta cifra</span>
        </summary>
        <dl className="mt-2 grid gap-2 sm:grid-cols-2">
          <div>
            <dt className="font-semibold text-azul">Cómo se calcula</dt>
            <dd className="text-suave">{como}</dd>
          </div>
          <div>
            <dt className="font-semibold text-calido">Límite de esta cifra</dt>
            <dd className="text-suave">{limite}</dd>
          </div>
        </dl>
      </details>
      <p className="mt-2 text-xs text-suave">
        Fuente: {fuente}.{esDatatur && dataturHasta ? ` Datos observados hasta ${dataturHasta}.` : ''} Actualización de la plataforma: {actualizacion}.
      </p>
    </Tarjeta>
  )
}

export function Cargando({ texto = 'Cargando datos…' }: { texto?: string }) {
  return (
    <div role="status" aria-live="polite" className="rounded-xl border border-linea bg-superficie p-6 text-suave">
      <span className="mr-2 inline-block h-3 w-3 animate-pulse rounded-full bg-turquesa" aria-hidden="true" />
      {texto}
    </div>
  )
}

export function ErrorCarga({ error, onReintentar }: { error: Error; onReintentar?: () => void }) {
  return (
    <div role="alert" className="rounded-xl border border-calido bg-alerta-fondo p-5">
      <p className="font-bold text-calido">No se pudieron cargar los datos de esta sección</p>
      <p className="mt-1 text-sm">Revisa tu conexión e inténtalo de nuevo. Las demás secciones siguen disponibles.</p>
      {onReintentar && (
        <button type="button" onClick={onReintentar} className="mt-3 rounded-lg bg-marca px-4 py-2 text-sm font-semibold text-white hover:opacity-90">
          Reintentar
        </button>
      )}
      <details className="mt-3 text-sm text-suave">
        <summary className="cursor-pointer">Detalle técnico</summary>
        <p className="mt-1">{error.message}</p>
        <p className="mt-1">
          Los datos son archivos JSON generados por el pipeline de Python (<code>web/public/data/</code>). Si el archivo no existe, hay que ejecutar{' '}
          <code>python -m pipeline.exportar_web</code>.
        </p>
      </details>
    </div>
  )
}

export function Vacio({ titulo, children }: { titulo: string; children: ReactNode }) {
  return (
    <div className="rounded-xl border border-dashed border-suave bg-arena-suave p-6">
      <p className="font-bold text-azul">{titulo}</p>
      <div className="mt-1 text-sm text-suave">{children}</div>
    </div>
  )
}

const NOMBRE_SITIO = 'Observatorio Turístico Colima-Manzanillo'

/** Pone el título de la pestaña del navegador según la sección. */
export function useTituloPagina(titulo: string) {
  useEffect(() => {
    document.title = titulo ? `${titulo} · ${NOMBRE_SITIO}` : NOMBRE_SITIO
  }, [titulo])
}

/** Encabezado principal (h1) de cada sección; también pone el título de la pestaña. */
export function SeccionTitulo({ titulo, lead }: { titulo: string; lead: string }) {
  useTituloPagina(titulo)
  return (
    <div className="mb-5">
      <h1 className="text-2xl font-extrabold tracking-tight text-azul sm:text-3xl">{titulo}</h1>
      <p className="mt-1 max-w-3xl text-suave">{lead}</p>
    </div>
  )
}

/** Contenido que solo se muestra en el panel analítico. */
export function SoloAnalitico({ children }: { children: ReactNode }) {
  return usePreferencias().panel === 'analitico' ? <>{children}</> : null
}

/** Aviso del panel comercial: qué contenido adicional ofrece el panel analítico en esta sección, con un botón para cambiar. */
export function MasEnAnalitico({ temas }: { temas: string }) {
  const { panel, setPanel } = usePreferencias()
  if (panel !== 'comercial') return null
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-dashed border-linea bg-arena-suave px-4 py-3 text-sm">
      <p>
        <strong className="text-azul">Más detalle en el panel analítico: </strong>
        {temas}.
      </p>
      <button
        type="button"
        onClick={() => {
          setPanel('analitico')
          window.scrollTo({ top: 0 })
        }}
        className="rounded-lg border border-azul px-3 py-1.5 font-semibold text-azul hover:bg-superficie"
      >
        Cambiar al panel analítico
      </button>
    </div>
  )
}

/** Atajo para cargar datos de una sección con sus tres estados. */
export function Estado<T>({ s, children }: { s: { estado: 'cargando' } | { estado: 'error'; error: Error; reintentar: () => void } | { estado: 'listo'; datos: T }; children: (d: T) => ReactNode }) {
  if (s.estado === 'cargando') return <Cargando />
  if (s.estado === 'error') return <ErrorCarga error={s.error} onReintentar={s.reintentar} />
  return <>{children(s.datos)}</>
}
