import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { HashRouter } from 'react-router-dom'
import { App } from './App'
import { PreferenciasProvider } from './lib/preferencias'
import './index.css'

// Enrutado por hash (#/ruta): funciona en GitHub Pages sin 404 en rutas profundas.
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <PreferenciasProvider>
      <HashRouter>
        <App />
      </HashRouter>
    </PreferenciasProvider>
  </StrictMode>,
)
