import { useEffect, useState, type ReactNode } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { cn } from '../lib/cn'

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
}

export const SECCIONES = [
  { ruta: '/', nombre: 'Panorama', icono: 'panorama' },
  { ruta: '/demanda', nombre: 'Demanda histórica', icono: 'demanda' },
  { ruta: '/comparador', nombre: 'Comparador de destinos', icono: 'comparador' },
  { ruta: '/territorio', nombre: 'Inteligencia territorial', icono: 'territorio' },
  { ruta: '/ecosistema', nombre: 'Ecosistema económico', icono: 'ecosistema' },
  { ruta: '/pronosticos', nombre: 'Pronósticos', icono: 'pronosticos' },
  { ruta: '/laboratorio', nombre: 'Laboratorio analítico', icono: 'laboratorio' },
  { ruta: '/transparencia', nombre: 'Transparencia y calidad', icono: 'transparencia' },
] as const

function Icono({ nombre }: { nombre: string }) {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className="shrink-0">
      {ICONOS[nombre]}
    </svg>
  )
}

function Logo({ chico = false }: { chico?: boolean }) {
  return (
    <Link to="/" aria-label="Ir al inicio (Panorama)" title="Ir al inicio" className="flex min-w-0 items-center gap-3 rounded-md focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white">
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

function Enlaces({ contraido, alNavegar }: { contraido: boolean; alNavegar?: () => void }) {
  return (
    <ul className="space-y-1">
      {SECCIONES.map((s) => (
        <li key={s.ruta}>
          <NavLink
            to={s.ruta}
            end={s.ruta === '/'}
            onClick={alNavegar}
            title={contraido ? s.nombre : undefined}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-semibold focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena',
                contraido && 'justify-center px-0',
                isActive ? 'bg-arena text-azul' : 'text-white/90 hover:bg-white/10 hover:text-white',
              )
            }
          >
            <Icono nombre={s.icono} />
            <span className={contraido ? 'sr-only' : ''}>{s.nombre}</span>
          </NavLink>
        </li>
      ))}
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
  useEffect(() => setAbierto(false), [pathname])
  useEffect(() => {
    try {
      window.localStorage.setItem('tdl-menu-contraido', contraido ? '1' : '0')
    } catch {
      /* sin almacenamiento: solo no se recuerda la preferencia */
    }
  }, [contraido])
  return (
    <div className="min-h-screen lg:flex">
      <a href="#contenido" className="sr-only-link">
        Saltar al contenido
      </a>

      {/* Escritorio: menú lateral contraíble */}
      <aside className={cn('sticky top-0 hidden h-screen shrink-0 flex-col bg-azul text-white transition-[width] lg:flex', contraido ? 'w-[4.5rem]' : 'w-64')}>
        <div className={cn('flex items-center gap-2 px-4 py-5', contraido && 'justify-center px-2')}>
          <Logo chico={contraido} />
        </div>
        <nav aria-label="Secciones" className={cn('flex-1 overflow-y-auto px-3', contraido && 'px-2')}>
          <Enlaces contraido={contraido} />
        </nav>
        <button
          type="button"
          onClick={() => setContraido((c) => !c)}
          aria-expanded={!contraido}
          aria-label={contraido ? 'Expandir el menú' : 'Contraer el menú'}
          className="m-3 flex items-center justify-center gap-2 rounded-lg border border-white/25 px-3 py-2 text-sm font-semibold text-white/90 hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-arena"
        >
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <path d={contraido ? 'm9 6 6 6-6 6' : 'm15 6-6 6 6 6'} />
          </svg>
          {!contraido && 'Contraer'}
        </button>
      </aside>

      {/* Móvil y tableta: barra superior con menú desplegable */}
      <header className="sticky top-0 z-20 bg-azul text-white lg:hidden">
        <div className="flex items-center justify-between gap-3 px-4 py-3">
          <Logo />
          <button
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
        {abierto && (
          <nav id="menu-movil" aria-label="Secciones" className="border-t border-white/15 px-3 pb-3 pt-2">
            <Enlaces contraido={false} alNavegar={() => setAbierto(false)} />
          </nav>
        )}
      </header>

      <div className="min-w-0 flex-1">
        <main id="contenido" className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
          <Outlet />
        </main>
        <footer className="border-t border-linea bg-white">
          <div className="mx-auto max-w-6xl space-y-1 px-4 py-5 text-sm text-suave sm:px-6">
            <p>
              <strong className="text-azul">Observatorio Turístico Colima-Manzanillo.</strong> Plataforma de inteligencia turística y territorial con datos abiertos y verificables: ocupación
              hotelera, oferta y servicios turísticos, pronósticos y calidad de los datos. Tablero de respaldo en Streamlit.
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
