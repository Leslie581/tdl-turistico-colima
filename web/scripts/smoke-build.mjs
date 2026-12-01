// Prueba de humo del build: comprueba que dist/ contiene lo necesario para publicarse en GitHub Pages.
// Uso: npm run build && npm run smoke   (VITE_BASE debe ser el mismo que en el build; por omisión /tdl-turistico-colima/)
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const base = process.env.VITE_BASE ?? '/tdl-turistico-colima/'
const dist = fileURLToPath(new URL('../dist/', import.meta.url))
const fallos = []
const ok = (cond, msg) => { if (!cond) fallos.push(msg) }

ok(existsSync(join(dist, 'index.html')), 'falta dist/index.html')
if (existsSync(join(dist, 'index.html'))) {
  const html = readFileSync(join(dist, 'index.html'), 'utf8')
  ok(html.includes(`src="${base}assets/`), `index.html no referencia los scripts bajo la base ${base}`)
  ok(html.includes('<div id="root">'), 'index.html sin el contenedor #root')
}
const assets = existsSync(join(dist, 'assets')) ? readdirSync(join(dist, 'assets')) : []
ok(assets.some((f) => f.endsWith('.js')), 'no hay JavaScript en dist/assets')
ok(assets.some((f) => f.endsWith('.css')), 'no hay CSS en dist/assets')
const datos = existsSync(join(dist, 'data')) ? readdirSync(join(dist, 'data')) : []
for (const f of ['meta.json', 'destinos.json', 'series_destinos.json', 'comparador.json', 'pronostico_manzanillo.json', 'calidad.json', 'oferta_ageb.geojson']) {
  ok(datos.includes(f), `falta dist/data/${f}`)
}
for (const f of datos) {
  const t = readFileSync(join(dist, 'data', f), 'utf8')
  try { JSON.parse(t) } catch { fallos.push(`dist/data/${f} no es JSON válido`) }
  ok(statSync(join(dist, 'data', f)).size < 1_000_000, `dist/data/${f} supera 1 MB`)
}

if (fallos.length) {
  console.error('Prueba de humo del build: FALLÓ\n- ' + fallos.join('\n- '))
  process.exit(1)
}
console.log(`Prueba de humo del build: OK (${assets.length} activos, ${datos.length} archivos de datos, base ${base})`)
