import { Estado, SeccionTitulo, Tarjeta, Vacio } from '../components/ui'
import { cargarEcosistema } from '../lib/archivos'
import { useArchivos } from '../lib/data'

export function Ecosistema() {
  const s = useArchivos([cargarEcosistema])
  return (
    <>
      <SeccionTitulo
        titulo="Ecosistema económico turístico"
        lead="Restaurantes, agencias de viajes, transporte turístico y cultura alrededor del hospedaje. Solo se muestra con datos reales del DENUE ampliado."
      />
      <Estado s={s}>
        {([e]) =>
          e.disponible ? (
            <Tarjeta>
              <p>
                El archivo <code>ecosistema.json</code> indica que hay datos disponibles, pero esta versión de la interfaz todavía no tiene visualizaciones para su estructura. Se mostrará aquí
                cuando se defina en el contrato de datos.
              </p>
            </Tarjeta>
          ) : (
            <Vacio titulo="Sin datos todavía">
              <p>{e.motivo ?? 'Aún no hay datos reales del piloto de DENUE ampliado.'}</p>
              <p className="mt-2">
                No se muestran cifras de relleno ni estimaciones: preguntas como «¿qué oferta complementaria hay?» o «¿hay zonas con alojamiento y sin servicios?» se responderán cuando exista la captura
                ampliada con sus reglas de calidad y de privacidad.
              </p>
            </Vacio>
          )
        }
      </Estado>
    </>
  )
}
