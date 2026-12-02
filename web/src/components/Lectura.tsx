import type { ReactNode } from 'react'

/** Guía de lectura visible de una gráfica: qué significa, cómo interpretarla y para qué sirve. */
export function Lectura({ significa, interpretar, sirve }: { significa: ReactNode; interpretar: ReactNode; sirve: ReactNode }) {
  return (
    <div className="mt-3 space-y-1 rounded-lg bg-arena-suave p-3 text-sm">
      <p>
        <strong className="text-azul">Qué significa: </strong>
        {significa}
      </p>
      <p>
        <strong className="text-azul">Cómo leerla: </strong>
        {interpretar}
      </p>
      <p>
        <strong className="text-azul">Para qué sirve: </strong>
        {sirve}
      </p>
    </div>
  )
}

/** Tabla de datos de una gráfica, con desplazamiento horizontal propio para pantallas angostas. */
export function TablaDatos({ titulo, columnas, filas }: { titulo: string; columnas: string[]; filas: ReactNode[][] }) {
  return (
    <details className="mt-3 text-sm">
      <summary className="cursor-pointer font-semibold text-turquesa-texto">Ver los datos en una tabla</summary>
      <div className="mt-2 overflow-x-auto">
        <table className="w-full min-w-[420px] text-left">
          <caption className="sr-only">{titulo}</caption>
          <thead className="bg-arena-suave">
            <tr>
              {columnas.map((c) => (
                <th key={c} scope="col" className="px-2 py-1.5 font-semibold text-azul">
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filas.map((f, i) => (
              <tr key={i} className="border-t border-linea">
                {f.map((celda, j) => (
                  <td key={j} className="px-2 py-1">
                    {celda}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  )
}
