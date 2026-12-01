import { createContext, useContext } from 'react'

export const ActiveInputContext = createContext(null)

export function useActiveInput() {
  const ctx = useContext(ActiveInputContext)
  if (!ctx) {
    throw new Error('useActiveInput must be used inside ActiveInputProvider')
  }
  return ctx
}
