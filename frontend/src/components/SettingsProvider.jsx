import { useState } from 'react'
import { SettingsContext } from '../hooks/useSettings'

export default function SettingsProvider({ children }) {
  const [currency, setCurrency] = useState('INR')
  const [refresh, setRefresh] = useState(300) // seconds, 0 = off

  return (
    <SettingsContext.Provider value={{ currency, setCurrency, refresh, setRefresh }}>
      {children}
    </SettingsContext.Provider>
  )
}