import { useEffect, useRef, useState } from 'react'
import * as maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
// MapLibre 6 calcula la URL de su worker relativa al módulo; al empaquetarlo con Vite esa ruta se rompe. Vite empaqueta el worker
// (con sus importaciones) como un activo propio y aquí se le indica a MapLibre dónde está.
import urlWorker from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'

maplibregl.setWorkerUrl(urlWorker)
import { cajaDe, descripcionAgeb } from '../lib/mapa'
import type { GeoJsonAgeb, PropiedadesAgeb } from '../lib/types'

// Rangos de establecimientos de hospedaje por AGEB. Cada paso cambia de tono Y de nombre en la leyenda (no solo color).
export const RANGOS = [
  { rango: '0', etiqueta: 'Sin establecimientos', color: '#F1EBDD' },
  { rango: '1-2', etiqueta: '1 a 2 (celda oculta: solo rango)', color: '#C9E4E6' },
  { rango: '3-5', etiqueta: '3 a 5', color: '#74BFC4' },
  { rango: '6-10', etiqueta: '6 a 10', color: '#078B95' },
  { rango: '11 o más', etiqueta: '11 o más', color: '#103B56' },
] as const

export function MapaAgeb({ geo }: { geo: GeoJsonAgeb }) {
  const cont = useRef<HTMLDivElement>(null)
  const [fallo, setFallo] = useState<string | null>(null)
  const [detalle, setDetalle] = useState<string>('Pasa el cursor o toca una AGEB para ver su rango.')

  useEffect(() => {
    const el = cont.current
    if (!el) return
    let mapa: maplibregl.Map
    try {
      mapa = new maplibregl.Map({
        container: el,
        // Sin mapa base de teselas: solo un fondo liso y los polígonos propios.
        style: { version: 8, sources: {}, layers: [{ id: 'fondo', type: 'background', paint: { 'background-color': '#E6EEF4' } }] },
        attributionControl: { compact: true, customAttribution: 'Límites: INEGI, Marco Geoestadístico 2020 · Oferta: DENUE (INEGI)' },
        cooperativeGestures: true,
      })
    } catch (e) {
      setFallo(e instanceof Error ? e.message : String(e))
      return
    }
    const caja = cajaDe(geo)
    mapa.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right')
    mapa.on('load', () => {
      mapa.addSource('ageb', { type: 'geojson', data: geo as never })
      const pasos: unknown[] = ['match', ['get', 'rango']]
      for (const r of RANGOS) pasos.push(r.rango, r.color)
      pasos.push('#FFFFFF')
      mapa.addLayer({ id: 'ageb-relleno', type: 'fill', source: 'ageb', paint: { 'fill-color': pasos as never, 'fill-opacity': 0.92 } })
      mapa.addLayer({ id: 'ageb-borde', type: 'line', source: 'ageb', paint: { 'line-color': '#4A5D6C', 'line-width': 0.6 } })
      // Celdas con conteo oculto: borde discontinuo (segundo canal además del color)
      mapa.addLayer({
        id: 'ageb-ocultas',
        type: 'line',
        source: 'ageb',
        filter: ['==', ['get', 'suprimida'], true],
        paint: { 'line-color': '#B4530F', 'line-width': 1.4, 'line-dasharray': [2, 2] },
      })
      if (caja) mapa.fitBounds([[caja.caja[0], caja.caja[1]], [caja.caja[2], caja.caja[3]]], { padding: 24, duration: 0 })
    })
    const mostrar = (e: maplibregl.MapMouseEvent) => {
      const f = mapa.queryRenderedFeatures(e.point, { layers: ['ageb-relleno'] })[0]
      if (f) setDetalle(descripcionAgeb(f.properties as unknown as PropiedadesAgeb))
    }
    mapa.on('mousemove', mostrar)
    mapa.on('click', mostrar)
    mapa.on('error', (e: { error?: { message?: string } }) => setFallo(e.error?.message ?? 'Error del mapa'))
    return () => mapa.remove()
  }, [geo])

  if (fallo) {
    return (
      <div role="alert" className="rounded-xl border border-calido bg-alerta-fondo p-4 text-sm">
        No se pudo dibujar el mapa en este navegador ({fallo}). Se necesita WebGL. Las cifras por rango siguen disponibles en la tabla y la gráfica de esta sección.
      </div>
    )
  }
  const fuera = cajaDe(geo)?.fuera ?? 0
  return (
    <div>
      {fuera > 0 && (
        <p className="mb-2 text-sm text-suave">
          El encuadre muestra el territorio continental. {fuera} AGEB insular(es) del municipio queda(n) fuera de la vista; sus cifras sí están en los totales.
        </p>
      )}
      <div ref={cont} role="region" aria-label="Mapa de AGEB de Manzanillo coloreadas por rango de establecimientos de hospedaje" className="h-[360px] w-full overflow-hidden rounded-xl border border-linea sm:h-[480px]" />
      <p className="mt-2 min-h-6 text-sm text-azul" aria-live="polite">{detalle}</p>
    </div>
  )
}
