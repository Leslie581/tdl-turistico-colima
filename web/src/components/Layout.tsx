import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { cn } from '../lib/cn'
import { usePreferencias, type Panel } from '../lib/preferencias'

// Iconos de trazo simple (24 × 24), dibujados aquí para no añadir dependencias.
const ICONOS: Record<string, ReactNode> = {
  panorama: <path d="M3 11.5 12 4l9 7.5M5.5 9.5V20h13V9.5" />,
  demanda: <path d="M4 20V10m6 10V4m6 16v-7m4 7H3" />,
  comparador: <path d="M12 4v16M5 8h14M7 8l-3 7h6L7 8Zm10 0-3 7h6l-3-7Z" />,
  territorio: <path d="m9 4-6 2.5v13L9 17l6 2.5 6-2.5v-13L15 6.5 9 4Zm0 0v13m6-10.5v13" />,
  ecosistema: <path d="M4 10h16l-1.5-5h-13L4 10Zm1 0v10h14V10M9 20v-5h6v5" />,
  pronosticos: <path d="M3 17l5-5 4 3 8-8m0 0h-5m5 0v5" />,
  laboratorio: <path d="M9 3h6M10 3v6L5 19a1 1 0 0 0 .9 1.5h12.2A1 1 0 0 0 19 19l-5-10V3" />,
  transparencia: <path d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6l-7-3Zm-3 9 2 2 4-4" />,
  sol: <path d="M12 4V2m0 20v-2m8-8h2M2 12h2m13.66-5.66 1.41-1.41M4.93 19.07l1.41-1.41m0-11.32L4.93 4.93m14.14 14.14-1.41-1.41M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z" />,
  luna: <path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" />,
  comercial: <path d="M4 7h16v12H4zM9 7V5h6v2M4 12h16" />,
  analitico: <path d="M4 19h16M7 16V9m5 7V5m5 11v-4" />,
}

/** Secciones y panel en el que aparecen en el menú ('ambos' o solo 'analitico'). Todas las rutas siguen accesibles por enlace. */
export const SECCIONES = [
  { ruta: '/', nombre: 'Panorama', nombreComercial: 'Resumen ejecutivo', icono: 'panorama', panel: 'ambos' },
  { ruta: '/demanda', nombre: 'Demanda histórica', nombreComercial: 'Demanda y temporadas', icono: 'demanda', panel: 'ambos' },
  { ruta: '/comparador', nombre: 'Comparador de destinos', nombreComercial: 'Comparador de destinos', icono: 'comparador', panel: 'ambos' },
  { ruta: '/territorio', nombre: 'Inteligencia territorial', nombreComercial: 'Oferta de alojamiento', icono: 'territorio', panel: 'ambos' },
  { ruta: '/ecosistema', nombre: 'Ecosistema económico', nombreComercial: 'Ecosistema económico', icono: 'ecosistema', panel: 'ambos' },
  { ruta: '/pronosticos', nombre: 'Pronósticos', nombreComercial: 'Pronósticos', icono: 'pronosticos', panel: 'ambos' },
  { ruta: '/laboratorio', nombre: 'Laboratorio analítico', nombreComercial: 'Laboratorio analítico', icono: 'laboratorio', panel: 'analitico' },
  { ruta: '/transparencia', nombre: 'Transparencia y calidad', nombreComercial: 'Fuentes y calidad', icono: 'transparencia', panel: 'ambos' },
] as const

function Icono({ nombre, tam = 20 }: { nombre: string; tam?: number }) {
  return (
    <svg viewBox="0 0 24 24" width={tam} height={tam} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className="shrink-0">
      {ICONOS[nombre]}
    </svg>
  )
}

function Logo({ chico = false }: { chico?: boolean }) {
  return (
    <Link to="/" aria-label="Ir al inicio" title="Ir al inicio" className="flex min-w-0 items-center gap-3 rounded-md focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white">
      <svg width="36" height="36" viewBox="0 0 32 32" aria-hidden="true" className="block shrink-0">
        <rect width="32" height="32" rx="6" fill="#078B95" />
        <path d="M4 21c4-5 7-5 11 0s7 5 13-1" fill="none" stroke="#fff" strokeWidth="3" strokeLinecap="round" />
        <path d="M4 14c4-5 7-5 11 0s7 5 13-1" fill="none" stroke="#E9DCC6" strokeWidth="3" strokeLinecap="round" />
      </svg>
      {!chico && (
        <span className="min-w-0 leading-tight">
          <span className="block text-sm font-extrabold">Observatorio Turístico</span>
          <span className="block text-xs text-arena">Colima · Manzanillo</span>
        </span>
      )}
    </Link>
  )
}

const PANELES: { id: Panel; nombre: string; ayuda: string }[] = [
  { id: 'comercial', nombre: 'Comercial', ayuda: 'Lectura ejecutiva para negocios e inversión' },
  { id: 'analitico', nombre: 'Analítico', ayuda: 'Exploración completa con metodología y supuestos' },
]

/** Selector visible del panel (comercial / analítico): grupo de dos botones con estado presionado. */
function SelectorPanel({ contraido = false }: { contraido?: boolean }) {
  const { panel, setPanel } = usePreferencias()
  if (contraido) {
    const otro = PANELES.find((p) => p.id !== panel)!
    return (
      <button
        type="button"
        onClick={() => setPanel(otro.id)}
        title={`Panel ${panel === 'comercial' ? 'comercial' : 'analítico'}. Cambiar al ${otro.nombre.toLowerCase()}`}
        aria-label={`Panel actual: ${panel === 'comercial' ? 'comercial' : 'analítico'}. Cambiar al panel ${otro.nombre.toLowerCase()}`}
        className="flex h-10 w-full items-center justify-center rounded-lg border border-white/25 text-white/90 hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena"
      >
        <Icono nombre={panel} />
      </button>
    )
  }
  return (
    <div role="group" aria-label="Tipo de panel" className="grid grid-cols-2 gap-1 rounded-lg bg-black/20 p-1">
      {PANELES.map((p) => {
        const activo = panel === p.id
        return (
          <button
            key={p.id}
            type="button"
            aria-pressed={activo}
            title={p.ayuda}
            onClick={() => setPanel(p.id)}
            className={cn(
              'flex items-center justify-center gap-1.5 rounded-md px-2 py-1.5 text-xs font-bold focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena',
              activo ? 'bg-arena text-marca shadow-sm' : 'text-white/85 hover:bg-white/10 hover:text-white',
            )}
          >
            <Icono nombre={p.id} tam={16} />
            {p.nombre}
          </button>
        )
      })}
    </div>
  )
}

function BotonTema() {
  const { tema, setTema } = usePreferencias()
  const oscuro = tema === 'oscuro'
  return (
    <button
      type="button"
      onClick={() => setTema(oscuro ? 'claro' : 'oscuro')}
      aria-pressed={oscuro}
      aria-label="Modo oscuro"
      title={oscuro ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
      className="flex items-center justify-center gap-2 rounded-lg border border-white/25 px-3 py-2 text-sm font-semibold text-white/90 hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena"
    >
      <Icono nombre={oscuro ? 'sol' : 'luna'} tam={18} />
    </button>
  )
}

function Enlaces({ contraido, alNavegar }: { contraido: boolean; alNavegar?: () => void }) {
  const { panel } = usePreferencias()
  const visibles = SECCIONES.filter((s) => s.panel === 'ambos' || s.panel === panel)
  return (
    <ul className="space-y-1">
      {visibles.map((s) => {
        const nombre = panel === 'comercial' ? s.nombreComercial : s.nombre
        return (
          <li key={s.ruta}>
            <NavLink
              to={s.ruta}
              end={s.ruta === '/'}
              onClick={alNavegar}
              title={contraido ? nombre : undefined}
              className={({ isActive }) =>
                cn(
                  'group relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena',
                  contraido && 'justify-center px-0',
                  isActive ? 'bg-arena text-marca' : 'text-white/90 hover:bg-white/10 hover:text-white',
                )
              }
            >
              <Icono nombre={s.icono} />
              <span className={contraido ? 'sr-only' : ''}>{nombre}</span>
              {contraido && (
                // Burbuja con el nombre al pasar el cursor o al recibir el foco con el teclado.
                <span aria-hidden="true" className="pointer-events-none absolute left-full z-30 ml-3 hidden whitespace-nowrap rounded-md bg-marca px-2.5 py-1 text-xs font-semibold text-white shadow-lg ring-1 ring-white/20 group-hover:block group-focus-visible:block">
                  {nombre}
                </span>
              )}
            </NavLink>
          </li>
        )
      })}
    </ul>
  )
}

function leerContraido(): boolean {
  try {
    return window.localStorage.getItem('tdl-menu-contraido') === '1'
  } catch {
    return false
  }
}

export function Layout() {
  const [contraido, setContraido] = useState(leerContraido)
  const [abierto, setAbierto] = useState(false)
  const { pathname } = useLocation()
  const botonMenu = useRef<HTMLButtonElement>(null)
  const cabecera = useRef<HTMLElement>(null)

  // Cerrar el menú del celular al navegar.
  const [rutaPrevia, setRutaPrevia] = useState(pathname)
  if (rutaPrevia !== pathname) {
    setRutaPrevia(pathname)
    setAbierto(false)
  }

  useEffect(() => {
    try {
      window.localStorage.setItem('tdl-menu-contraido', contraido ? '1' : '0')
    } catch {
      /* sin almacenamiento: solo no se recuerda la preferencia */
    }
  }, [contraido])

  // Menú del celular: se cierra con Escape (devolviendo el foco al botón) o al tocar fuera; al abrirse, el foco pasa al primer enlace.
  useEffect(() => {
    if (!abierto) return
    cabecera.current?.querySelector<HTMLAnchorElement>('#menu-movil a')?.focus()
    const tecla = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setAbierto(false)
        botonMenu.current?.focus()
      }
    }
    const fuera = (e: PointerEvent) => {
      if (cabecera.current && !cabecera.current.contains(e.target as Node)) setAbierto(false)
    }
    document.addEventListener('keydown', tecla)
    document.addEventListener('pointerdown', fuera)
    return () => {
      document.removeEventListener('keydown', tecla)
      document.removeEventListener('pointerdown', fuera)
    }
  }, [abierto])

  return (
    <div className="min-h-screen lg:flex">
      <a href="#contenido" className="sr-only-link">
        Saltar al contenido
      </a>

      {/* Escritorio: menú lateral contraíble */}
      <aside className={cn('sticky top-0 hidden h-screen shrink-0 flex-col bg-marca text-white transition-[width] lg:flex', contraido ? 'w-[4.5rem]' : 'w-64')}>
        <div className={cn('flex items-center gap-2 px-4 pb-4 pt-5', contraido && 'justify-center px-2')}>
          <Logo chico={contraido} />
        </div>
        <div className={cn('px-3 pb-4', contraido && 'px-2')}>
          {!contraido && <p className="mb-1.5 px-1 text-[11px] font-semibold uppercase tracking-wider text-white/70">Panel</p>}
          <SelectorPanel contraido={contraido} />
        </div>
        <nav aria-label="Secciones" className={cn('flex-1 border-t border-white/10 px-3 pt-3', contraido ? 'px-2' : 'overflow-y-auto')}>
          <Enlaces contraido={contraido} />
        </nav>
        <div className={cn('m-3 grid gap-2', !contraido && 'grid-cols-2')}>
          <BotonTema />
          <button
            type="button"
            onClick={() => setContraido((c) => !c)}
            aria-expanded={!contraido}
            aria-label={contraido ? 'Expandir el menú' : 'Contraer el menú'}
            title={contraido ? 'Expandir el menú' : 'Contraer el menú'}
            className="flex items-center justify-center gap-2 rounded-lg border border-white/25 px-3 py-2 text-sm font-semibold text-white/90 hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena"
          >
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <path d={contraido ? 'm9 6 6 6-6 6' : 'm15 6-6 6 6 6'} />
            </svg>
          </button>
        </div>
      </aside>

      {/* Móvil y tableta: barra superior con selector de panel y menú desplegable */}
      <header ref={cabecera} className="sticky top-0 z-20 bg-marca text-white shadow-md lg:hidden">
        <div className="flex items-center justify-between gap-2 px-4 py-3">
          <Logo />
          <div className="flex shrink-0 items-center gap-2">
            <BotonTema />
            <button
              ref={botonMenu}
              type="button"
              onClick={() => setAbierto((a) => !a)}
              aria-expanded={abierto}
              aria-controls="menu-movil"
              className="flex items-center gap-2 rounded-lg border border-white/30 px-3 py-2 text-sm font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena"
            >
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                <path d={abierto ? 'M6 6l12 12M18 6 6 18' : 'M4 7h16M4 12h16M4 17h16'} />
              </svg>
              Menú
            </button>
          </div>
        </div>
        <div className="px-4 pb-3">
          <SelectorPanel />
        </div>
        {abierto && (
          <nav id="menu-movil" aria-label="Secciones" className="max-h-[70vh] overflow-y-auto border-t border-white/15 px-3 pb-3 pt-2">
            <Enlaces contraido={false} alNavegar={() => setAbierto(false)} />
          </nav>
        )}
      </header>

      <div className="min-w-0 flex-1">
        <main id="contenido" className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
          <Outlet />
        </main>
        <footer className="border-t border-linea bg-superficie">
          <div className="mx-auto max-w-6xl space-y-1 px-4 py-5 text-sm text-suave sm:px-6">
            <p>
              <strong className="text-azul">Observatorio Turístico Colima-Manzanillo.</strong> Plataforma de inteligencia turística y territorial con datos abiertos y verificables: ocupación
              hotelera, oferta y servicios turísticos, pronósticos y calidad de los datos. Tablero de respaldo en Streamlit.{' '}
              <Link to="/transparencia" className="font-semibold text-turquesa-texto underline">
                Fuentes, calidad y límites de los datos
              </Link>
              .
            </p>
            <p>
              Datos: DataTur Base70 (SECTUR, CC BY 4.0); DENUE y Marco Geoestadístico (INEGI, términos de libre uso); Anuario Estadístico y Geográfico de Colima 2022 (INEGI y Gobierno del Estado).
              Fotografía de la portada: Ale Ramos M, Wikimedia Commons, CC BY-SA 4.0. El Sello TDL no está obtenido.
            </p>
          </div>
        </footer>
      </div>
    </div>
  )
}
