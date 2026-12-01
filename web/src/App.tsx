import { lazy, Suspense } from 'react'
import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Cargando } from './components/ui'
import { Panorama } from './pages/Panorama'

// Las secciones con ECharts/MapLibre pesados se cargan bajo demanda.
const Demanda = lazy(() => import('./pages/Demanda').then((m) => ({ default: m.Demanda })))
const Comparador = lazy(() => import('./pages/Comparador').then((m) => ({ default: m.Comparador })))
const Territorio = lazy(() => import('./pages/Territorio').then((m) => ({ default: m.Territorio })))
const Pronosticos = lazy(() => import('./pages/Pronosticos').then((m) => ({ default: m.Pronosticos })))
const Laboratorio = lazy(() => import('./pages/Laboratorio').then((m) => ({ default: m.Laboratorio })))
const Transparencia = lazy(() => import('./pages/Transparencia').then((m) => ({ default: m.Transparencia })))
const Ecosistema = lazy(() => import('./pages/Ecosistema').then((m) => ({ default: m.Ecosistema })))

export function App() {
  return (
    <Suspense fallback={<div className="mx-auto max-w-6xl p-6"><Cargando /></div>}>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Panorama />} />
          <Route path="demanda" element={<Demanda />} />
          <Route path="comparador" element={<Comparador />} />
          <Route path="territorio" element={<Territorio />} />
          <Route path="pronosticos" element={<Pronosticos />} />
          <Route path="laboratorio" element={<Laboratorio />} />
          <Route path="transparencia" element={<Transparencia />} />
          <Route path="ecosistema" element={<Ecosistema />} />
          <Route path="*" element={<Panorama />} />
        </Route>
      </Routes>
    </Suspense>
  )
}
