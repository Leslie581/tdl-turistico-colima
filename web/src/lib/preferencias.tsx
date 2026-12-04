import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'

// Preferencias de la persona usuaria: panel (comercial o analítico) y tema (claro u oscuro).
// Se recuerdan en localStorage; si el almacenamiento no está disponible, solo no se recuerdan.

export type Panel = 'comercial' | 'analitico'
export type Tema = 'claro' | 'oscuro'

const CLAVE_PANEL = 'tdl-panel'
const CLAVE_TEMA = 'tdl-tema'

function leer<T extends string>(clave: string, validos: readonly T[], porDefecto: T): T {
  try {
    const v = window.localStorage.getItem(clave)
    return v && (validos as readonly string[]).includes(v) ? (v as T) : porDefecto
  } catch {
    return porDefecto
  }
}

function guardar(clave: string, valor: string) {
  try {
    window.localStorage.setItem(clave, valor)
  } catch {
    /* sin almacenamiento: no se recuerda la preferencia */
  }
}

/** Tema inicial: el guardado o, si no hay, el claro (predeterminado aunque el sistema esté en oscuro). */
export const temaInicial = (): Tema => leer<Tema>(CLAVE_TEMA, ['claro', 'oscuro'], 'claro')
export const panelInicial = (): Panel => leer<Panel>(CLAVE_PANEL, ['comercial', 'analitico'], 'comercial')

interface Preferencias {
  panel: Panel
  setPanel: (p: Panel) => void
  tema: Tema
  setTema: (t: Tema) => void
}

const Ctx = createContext<Preferencias>({ panel: 'comercial', setPanel: () => undefined, tema: 'claro', setTema: () => undefined })

export function PreferenciasProvider({ children }: { children: ReactNode }) {
  const [panel, setPanelEstado] = useState<Panel>(panelInicial)
  const [tema, setTemaEstado] = useState<Tema>(temaInicial)

  useEffect(() => {
    const raiz = document.documentElement
    raiz.dataset.theme = tema === 'oscuro' ? 'dark' : 'light'
    raiz.style.colorScheme = tema === 'oscuro' ? 'dark' : 'light'
  }, [tema])

  const setPanel = useCallback((p: Panel) => {
    setPanelEstado(p)
    guardar(CLAVE_PANEL, p)
  }, [])
  const setTema = useCallback((t: Tema) => {
    setTemaEstado(t)
    guardar(CLAVE_TEMA, t)
  }, [])

  const valor = useMemo(() => ({ panel, setPanel, tema, setTema }), [panel, setPanel, tema, setTema])
  return <Ctx.Provider value={valor}>{children}</Ctx.Provider>
}

export const usePreferencias = () => useContext(Ctx)
export const usePanel = () => useContext(Ctx).panel
export const useTema = () => useContext(Ctx).tema
