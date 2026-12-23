import { Routes, Route } from 'react-router-dom'
import './App.css'
import Home from './pages/Home'
import Register from './pages/auth/Register'
import Login from './pages/auth/Login'
import Profile from './pages/user/Profile'
import PublicProfile from './pages/user/PublicProfile'
import ForgotPassword from './pages/auth/ForgotPassword'
import Dashboard from './pages/user/Dashboard'
import GuestRoute from './routes/GuestRoute'
import ProtectedRoute from './routes/ProtectedRoute'
import MoodTracker from './pages/user/MoodTracker'
import Journal from './pages/user/Journal'
import Community from './pages/user/Community'
import CreateGroup from './pages/user/CreateGroup'
import GroupDetails from './pages/user/GroupDetails'
import Resources from './pages/user/Resources'
import ResourceDetails from './pages/user/ResourceDetails'


function App() {
    return (
        <Routes>
            {/* Public homepage */}
            <Route path="/" element={<Home/>}/>

            {/* Guest-only pages */}
            <Route element={<GuestRoute/>}>
                <Route path="/register" element={<Register/>}/>
                <Route path="/login" element={<Login/>}/>
                <Route path="/forgot-password" element={<ForgotPassword/>}/>
            </Route>

            {/* Authenticated user pages */}
            <Route element={<ProtectedRoute allowedRoles={['USER']}/>}>
                <Route path="/profile" element={<Profile/>}/>
                <Route path="/profile/:userId" element={<PublicProfile/>}/>
                <Route path="/dashboard" element={<Dashboard/>}/>
                <Route path="/mood" element={<MoodTracker/>}/>
                <Route path="/journal" element={<Journal/>}/>
                <Route path="/community" element={<Community/>}/>
                <Route path="/community/create" element={<CreateGroup/>}/>
                <Route path="/community/groups/:groupId" element={<GroupDetails/>}/>
                <Route path="/resources" element={<Resources/>}/>
                <Route path="/resources/:resourceId" element={<ResourceDetails/>}/>
            </Route>
        </Routes>
    )
}

export default App
