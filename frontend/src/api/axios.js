import axios from 'axios'

const api = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
    timeout: 15000,
})

api.interceptors.request.use((config) => {
    if (config.data instanceof FormData) {
        delete config.headers['Content-Type']
    } else if (config.data && typeof config.data === 'object') {
        config.headers['Content-Type'] = 'application/json'
    }

    return config
})

export default api
