import { useEffect, useState } from 'react'
import { cargarMeta } from './archivos'
import { fmtFecha } from './format'

/** Fecha de corte de los datos (meta.json > generado_utc) ya formateada; «—» mientras carga o si no existe. */
export function useCorte(): string {
  const [corte, setCorte] = useState('—')
  useEffect(() => {
    let vivo = true
    cargarMeta().then(
      (m) => vivo && setCorte(fmtFecha(m.generado_utc)),
      () => undefined,
    )
    return () => {
      vivo = false
    }
  }, [])
  return corte
}

export const FUENTE_DATATUR = 'DataTur Base70, SECTUR (CC BY 4.0); hoteles de 2 a 5 estrellas'
