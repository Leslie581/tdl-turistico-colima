import { useEffect, useState } from 'react'

export const ESQUEMA_MAYOR = 1

export class ErrorDatos extends Error {
  constructor(
    mensaje: string,
    public readonly archivo: string,
  ) {
    super(mensaje)
    this.name = 'ErrorDatos'
  }
}

/** Valida lo mínimo de un JSON del contrato: objeto, `archivo` esperado y versión mayor de esquema compatible. */
export function validarEnvoltura(obj: unknown, archivo: string): Record<string, unknown> {
  if (typeof obj !== 'object' || obj === null || Array.isArray(obj)) {
    throw new ErrorDatos(`${archivo}: la raíz no es un objeto JSON`, archivo)
  }
  const o = obj as Record<string, unknown>
  if (o.archivo !== archivo) {
    throw new ErrorDatos(`${archivo}: el campo «archivo» es ${JSON.stringify(o.archivo)}, se esperaba «${archivo}»`, archivo)
  }
  const v = typeof o.esquema_version === 'string' ? o.esquema_version : ''
  const mayor = Number(v.split('.')[0])
  if (!Number.isInteger(mayor) || mayor !== ESQUEMA_MAYOR) {
    throw new ErrorDatos(`${archivo}: versión de esquema ${v || 'ausente'} no compatible (se espera ${ESQUEMA_MAYOR}.x)`, archivo)
  }
  return o
}

/** Comprueba que cada clave exista y sea del tipo indicado ('array' | 'object' | 'string' | 'number'). */
export function exigirCampos(o: Record<string, unknown>, archivo: string, campos: Record<string, 'array' | 'object' | 'string' | 'number'>): void {
  for (const [k, t] of Object.entries(campos)) {
    const v = o[k]
    const ok = t === 'array' ? Array.isArray(v) : t === 'object' ? typeof v === 'object' && v !== null && !Array.isArray(v) : typeof v === t
    if (!ok) throw new ErrorDatos(`${archivo}: falta el campo «${k}» o no es de tipo ${t}`, archivo)
  }
}

export function urlDatos(archivo: string, base: string = import.meta.env.BASE_URL): string {
  return `${base.endsWith('/') ? base : `${base}/`}data/${archivo}`
}

const cache = new Map<string, Promise<unknown>>()

async function pedir(archivo: string): Promise<unknown> {
  let resp: Response
  try {
    resp = await fetch(urlDatos(archivo))
  } catch {
    throw new ErrorDatos(`${archivo}: no se pudo conectar para descargarlo`, archivo)
  }
  if (!resp.ok) throw new ErrorDatos(`${archivo}: respuesta HTTP ${resp.status}`, archivo)
  try {
    return await resp.json()
  } catch {
    throw new ErrorDatos(`${archivo}: el contenido no es JSON válido`, archivo)
  }
}

export interface OpcionesCarga {
  /** El GeoJSON no lleva `archivo` ni `esquema_version`; se valida su tipo. */
  geojson?: boolean
  campos?: Record<string, 'array' | 'object' | 'string' | 'number'>
}

export function cargarArchivo<T>(archivo: string, op: OpcionesCarga = {}): Promise<T> {
  const previo = cache.get(archivo)
  if (previo) return previo as Promise<T>
  const p = pedir(archivo).then((obj) => {
    if (op.geojson) {
      const g = obj as { type?: unknown; features?: unknown }
      if (g?.type !== 'FeatureCollection' || !Array.isArray(g.features)) {
        throw new ErrorDatos(`${archivo}: no es un GeoJSON FeatureCollection`, archivo)
      }
      return obj as T
    }
    const o = validarEnvoltura(obj, archivo)
    if (op.campos) exigirCampos(o, archivo, op.campos)
    return o as T
  })
  p.catch(() => cache.delete(archivo)) // un error no se queda en caché: «Reintentar» vuelve a pedir
  cache.set(archivo, p)
  return p
}

export type Estado<T> = { estado: 'cargando' } | { estado: 'error'; error: Error } | { estado: 'listo'; datos: T }

/** Carga uno o varios archivos; `reintentar` vuelve a pedirlos. */
export type Resultados<L extends (() => Promise<unknown>)[]> = { [K in keyof L]: Awaited<ReturnType<L[K]>> }

export function useArchivos<L extends (() => Promise<unknown>)[]>(cargadores: [...L]): Estado<Resultados<L>> & { reintentar: () => void } {
  type T = Resultados<L>
  const [intento, setIntento] = useState(0)
  const [estado, setEstado] = useState<Estado<T>>({ estado: 'cargando' })
  useEffect(() => {
    let vivo = true
    setEstado({ estado: 'cargando' })
    Promise.all(cargadores.map((c) => c())).then(
      (datos) => vivo && setEstado({ estado: 'listo', datos: datos as unknown as T }),
      (error: unknown) => vivo && setEstado({ estado: 'error', error: error instanceof Error ? error : new Error(String(error)) }),
    )
    return () => {
      vivo = false
    }
    // los cargadores son constantes de módulo: solo `intento` debe relanzar la carga
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [intento])
  return { ...estado, reintentar: () => setIntento((n) => n + 1) }
}
