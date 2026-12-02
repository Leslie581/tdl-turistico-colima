import { Link, NavLink, Outlet } from 'react-router-dom'
import { cn } from '../lib/cn'

export const SECCIONES = [
  { ruta: '/', nombre: 'Panorama' },
  { ruta: '/demanda', nombre: 'Demanda histórica' },
  { ruta: '/comparador', nombre: 'Comparador de destinos' },
  { ruta: '/territorio', nombre: 'Inteligencia territorial' },
  { ruta: '/pronosticos', nombre: 'Pronósticos' },
  { ruta: '/laboratorio', nombre: 'Laboratorio analítico' },
  { ruta: '/transparencia', nombre: 'Transparencia y calidad' },
  { ruta: '/ecosistema', nombre: 'Ecosistema económico' },
] as const

export function Layout() {
  return (
    <div className="min-h-screen">
      <a href="#contenido" className="sr-only-link">
        Saltar al contenido
      </a>
      <header className="bg-azul text-white">
        <div className="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            <Link to="/" aria-label="Ir al inicio (Panorama)" title="Ir al inicio" className="shrink-0 rounded-md focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white">
            <svg width="40" height="40" viewBox="0 0 32 32" aria-hidden="true" className="block">
              <rect width="32" height="32" rx="6" fill="#078B95" />
              <path d="M4 21c4-5 7-5 11 0s7 5 13-1" fill="none" stroke="#fff" strokeWidth="3" strokeLinecap="round" />
              <path d="M4 14c4-5 7-5 11 0s7 5 13-1" fill="none" stroke="#E9DCC6" strokeWidth="3" strokeLinecap="round" />
            </svg>
            </Link>
            <div>
              <p className="text-lg font-extrabold leading-tight sm:text-xl">Observatorio Turístico Colima-Manzanillo</p>
              <p className="text-sm text-arena">Inteligencia turística y territorial con datos abiertos</p>
            </div>
          </div>
          <nav aria-label="Secciones" className="-mx-4 overflow-x-auto px-4 sm:mx-0 sm:px-0">
            <ul className="flex gap-1 whitespace-nowrap pb-1">
              {SECCIONES.map((s) => (
                <li key={s.ruta}>
                  <NavLink
                    to={s.ruta}
                    end={s.ruta === '/'}
                    className={({ isActive }) =>
                      cn('block rounded-lg px-3 py-2 text-sm font-semibold', isActive ? 'bg-arena text-azul' : 'text-white hover:bg-white/15')
                    }
                  >
                    {s.nombre}
                  </NavLink>
                </li>
              ))}
            </ul>
          </nav>
        </div>
      </header>
      <main id="contenido" className="mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
        <Outlet />
      </main>
      <footer className="border-t border-linea bg-white">
        <div className="mx-auto max-w-6xl px-4 py-5 text-sm text-suave sm:px-6">
          <p>
            MVP independiente del tablero oficial de la demo (Streamlit). Datos: DataTur Base70 (SECTUR, CC BY 4.0) y DENUE (INEGI). Este sitio no declara el
            Sello TDL: no está obtenido.
          </p>
        </div>
      </footer>
    </div>
  )
}
