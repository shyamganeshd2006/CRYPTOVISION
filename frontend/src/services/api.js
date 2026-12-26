import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export function logout() {
  localStorage.removeItem('token')
  localStorage.removeItem('email')
  window.dispatchEvent(new Event('logout'))
}

api.interceptors.response.use(undefined, (error) => {
  if (error.response?.status === 401 && !error.config.url.startsWith('/auth/')) logout()
  return Promise.reject(error)
})