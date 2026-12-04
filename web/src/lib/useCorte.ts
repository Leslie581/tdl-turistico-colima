import { useEffect, useState } from 'react'
import { cargarMeta } from './archivos'
import { fmtFecha, fmtPeriodo } from './format'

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

/** Último mes con datos de DataTur (meta.json > corte.datatur_hasta), p. ej. «diciembre de 2024»; null mientras carga. */
export function useDataturHasta(): string | null {
  const [hasta, setHasta] = useState<string | null>(null)
  useEffect(() => {
    let vivo = true
    cargarMeta().then(
      (m) => vivo && setHasta(m.corte?.datatur_hasta ? fmtPeriodo(m.corte.datatur_hasta, true) : null),
      () => undefined,
    )
    return () => {
      vivo = false
    }
  }, [])
  return hasta
}

export const FUENTE_DATATUR = 'DataTur Base70, SECTUR (CC BY 4.0); hoteles de 2 a 5 estrellas'
