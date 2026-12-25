import { useEffect, useState } from 'react'
import { api } from '../services/api'

export function useApi(path, intervalSeconds = 0) {
  const [state, setState] = useState({ data: null, error: null, loading: true })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let active = true
    const load = () =>
      api.get(path)
        .then(({ data }) => active && setState({ data, error: null, loading: false }))
        .catch((e) => active && setState((old) => ({
          ...old, // keep the last good data
          error: e.response?.data?.detail ?? 'Backend not reachable',
          loading: false,
        })))

    load()
    const timer = intervalSeconds ? setInterval(load, intervalSeconds * 1000) : null
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [path, intervalSeconds, attempt])

  return { ...state, retry: () => setAttempt((n) => n + 1) }
}