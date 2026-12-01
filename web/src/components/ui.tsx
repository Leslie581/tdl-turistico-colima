import type { ReactNode } from 'react'
import { cn } from '../lib/cn'
import { rotuloTipo, type TipoDato } from '../lib/format'

// Componentes de interfaz propios, escritos con la misma convención de shadcn/ui (variantes + cn).

const ESTILO_TIPO: Record<TipoDato, string> = {
  observado: 'bg-azul text-white',
  pronostico_historico: 'bg-calido-fondo text-calido border border-calido border-dashed',
  REAL: 'bg-azul text-white',
  ESCENARIO: 'bg-calido-fondo text-calido border border-calido border-dashed',
}
const MARCA_TIPO: Record<TipoDato, string> = { observado: '●', pronostico_historico: '◌', REAL: '●', ESCENARIO: '◌' }

/** Etiqueta visible que distingue observado/pronóstico y REAL/ESCENARIO con texto y marca (no solo con color). */
export function Etiqueta({ tipo, className }: { tipo: TipoDato; className?: string }) {
  return (
    <span className={cn('inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold', ESTILO_TIPO[tipo], className)}>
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
  return <div className={cn('min-w-0 rounded-xl border border-linea bg-white p-4 shadow-sm sm:p-5', className)}>{children}</div>
}

export function Indicador({ etiqueta, valor, nota, tipo }: { etiqueta: string; valor: string; nota?: string; tipo?: TipoDato }) {
  return (
    <div className="rounded-xl border border-linea bg-white p-4 shadow-sm">
      <p className="text-sm font-medium text-suave">{etiqueta}</p>
      <p className="mt-1 text-3xl font-bold tracking-tight text-azul">{valor}</p>
      {nota && <p className="mt-1 text-sm text-suave">{nota}</p>}
      {tipo && <Etiqueta tipo={tipo} className="mt-2" />}
    </div>
  )
}

interface ChartCardProps {
  /** Título que dice la conclusión de la gráfica. */
  titulo: string
  /** Qué se mide y en qué unidad. */
  unidad: string
  fuente: string
  actualizacion: string
  como: string
  limite: string
  tipo?: TipoDato
  children: ReactNode
  acciones?: ReactNode
}

/** Marco de toda gráfica: conclusión, unidades, fuente, fecha, «cómo se calcula» y «límite de esta cifra». */
export function ChartCard({ titulo, unidad, fuente, actualizacion, como, limite, tipo, children, acciones }: ChartCardProps) {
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
      <dl className="mt-3 grid gap-2 border-t border-linea pt-3 text-sm sm:grid-cols-2">
        <div>
          <dt className="font-semibold text-azul">Cómo se calcula</dt>
          <dd className="text-suave">{como}</dd>
        </div>
        <div>
          <dt className="font-semibold text-calido">Límite de esta cifra</dt>
          <dd className="text-suave">{limite}</dd>
        </div>
      </dl>
      <p className="mt-2 text-xs text-suave">
        Fuente: {fuente}. Datos al corte: {actualizacion}.
      </p>
    </Tarjeta>
  )
}

export function Cargando({ texto = 'Cargando datos…' }: { texto?: string }) {
  return (
    <div role="status" aria-live="polite" className="rounded-xl border border-linea bg-white p-6 text-suave">
      <span className="mr-2 inline-block h-3 w-3 animate-pulse rounded-full bg-turquesa" aria-hidden="true" />
      {texto}
    </div>
  )
}

export function ErrorCarga({ error, onReintentar }: { error: Error; onReintentar?: () => void }) {
  return (
    <div role="alert" className="rounded-xl border border-calido bg-alerta-fondo p-5">
      <p className="font-bold text-calido">No se pudieron cargar los datos</p>
      <p className="mt-1 text-sm">{error.message}</p>
      <p className="mt-2 text-sm text-suave">
        Los datos son archivos JSON generados por el pipeline de Python (<code>web/public/data/</code>). Si el archivo no existe, hay que ejecutar{' '}
        <code>python -m pipeline.exportar_web</code>.
      </p>
      {onReintentar && (
        <button type="button" onClick={onReintentar} className="mt-3 rounded-lg bg-azul px-4 py-2 text-sm font-semibold text-white hover:bg-turquesa-texto">
          Reintentar
        </button>
      )}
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

export function SeccionTitulo({ titulo, lead }: { titulo: string; lead: string }) {
  return (
    <div className="mb-5">
      <h2 className="text-2xl font-extrabold tracking-tight text-azul sm:text-3xl">{titulo}</h2>
      <p className="mt-1 max-w-3xl text-suave">{lead}</p>
    </div>
  )
}

/** Atajo para cargar datos de una sección con sus tres estados. */
export function Estado<T>({ s, children }: { s: { estado: 'cargando' } | { estado: 'error'; error: Error; reintentar: () => void } | { estado: 'listo'; datos: T }; children: (d: T) => ReactNode }) {
  if (s.estado === 'cargando') return <Cargando />
  if (s.estado === 'error') return <ErrorCarga error={s.error} onReintentar={s.reintentar} />
  return <>{children(s.datos)}</>
}
