import {
    createContext,
    useCallback,
    useContext,
    useEffect,
    useState
} from 'react'
import api from '../api/axios'


const AuthContext = createContext(null)
export function AuthProvider({ children }) {
    const [user, setUser] = useState(null)
    const [loading, setLoading] = useState(true)
    const [isAuthenticated, setIsAuthenticated] = useState(false)
    const saveTokens = (access, refresh) => {
        localStorage.setItem('access_token', access)
        localStorage.setItem('refresh_token', refresh)
        api.defaults.headers.common.Authorization = `Bearer ${access}`
    }
    const clearAuthentication = () => {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        delete api.defaults.headers.common.Authorization

        setUser(null)
        setIsAuthenticated(false)
    }
    const fetchProfile = useCallback(async () => {
        const response = await api.get('/api/auth/profile/')
        setUser(response.data)
        setIsAuthenticated(true)

        return response.data
    }, [])

    const login = async (credentials) => {
        const response = await api.post('/api/auth/login/', credentials)
        saveTokens(response.data.access, response.data.refresh)
        try {
            const profile = await fetchProfile()
            return profile
        } catch (error) {
            clearAuthentication()
            throw error
        }
    }
    const register = async (registrationData) => {
        await api.post('/api/auth/register/', registrationData)
        return login({
            email: registrationData.email,
            password: registrationData.password
        })
    }
    const logout = async () => {
        const refresh = localStorage.getItem('refresh_token')
        try {
            if (refresh) {
                await api.post('/api/auth/logout/', { refresh })
            }
        } finally {
            clearAuthentication()
        }
    }

    useEffect(() => {
        const initializeAuthentication = async () => {
            const access = localStorage.getItem('access_token')
            if (!access) {
                setLoading(false)
                return
            }

            api.defaults.headers.common.Authorization = `Bearer ${access}`
            try {
                await fetchProfile()
            } catch (error) {
                clearAuthentication()
            } finally {
                setLoading(false)
            }
        }

        initializeAuthentication()
    }, [fetchProfile])

    const value = {
        user,
        loading,
        isAuthenticated,
        register,
        login,
        logout
    }
    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    const context = useContext(AuthContext)
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider.')
    }
    return context
}
