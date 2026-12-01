/// <reference types="vitest/config" />
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// Base para GitHub Pages: https://<usuario>.github.io/tdl-turistico-colima/
// El enrutado es por hash (#/ruta), así que no hay 404 por rutas profundas.
// Con VITE_BASE se puede cambiar (p. ej. "/" para un dominio propio).
const base = process.env.VITE_BASE ?? '/tdl-turistico-colima/'

export default defineConfig({
  base,
  plugins: [react(), tailwindcss()],
  build: {
    chunkSizeWarningLimit: 1500,
    rollupOptions: {
      output: {
        manualChunks(id: string) {
          if (id.includes('node_modules/echarts') || id.includes('node_modules/zrender')) return 'echarts'
          if (id.includes('node_modules/maplibre-gl')) return 'maplibre'
          return undefined
        },
      },
    },
  },
  test: {
    environment: 'node',
    include: ['src/**/*.test.ts', 'tests/**/*.test.ts'],
  },
})
