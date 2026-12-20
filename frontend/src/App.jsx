import React, { useState, useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate, Link, useNavigate } from 'react-router-dom'
import api from './services/api'
import { AuthProvider, useAuth } from './context/AuthContext'
import FloodMap from './components/FloodMap'
import Sidebar from './components/Sidebar'
import ZoneDetailsModal from './components/ZoneDetailsModal'
import Login from './pages/Login'
import Register from './pages/Register'

function Dashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [zones, setZones] = useState([])
  const [predictions, setPredictions] = useState([])
  const [selectedZone, setSelectedZone] = useState(null)
  const [modalZone, setModalZone] = useState(null)
  const [loading, setLoading] = useState(true)
  const [predicting, setPredicting] = useState(false)
  const [notice, setNotice] = useState('')

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const [zonesRes, predRes] = await Promise.all([
        api.get('/api/zones/'),
        api.get('/api/predictions/')
      ])
      setZones(zonesRes.data)
      setPredictions(predRes.data)
    } catch (err) {
      console.error('Error fetching data:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleNewPrediction = async () => {
    setPredicting(true)
    setNotice('')
    try {
      const res = await api.post('/api/predictions/run')
      setNotice(`Predicted ${res.data.zones_predicted} zones`)
      await fetchData()
    } catch (err) {
      setNotice(err.response?.data?.detail || 'Prediction failed')
    } finally {
      setPredicting(false)
      setTimeout(() => setNotice(''), 4000)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const handleZoneListSelect = (zone) => {
    setSelectedZone(zone)
    setModalZone(zone)
  }

  const modalPrediction = modalZone
    ? predictions.find((p) => p.zone_id === modalZone.zone_id)
    : null

  if (loading) {
    return <div className="loading">Loading...</div>
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Urban Flood Nowcasting System</h1>
        <div className="header-right">
          {notice && <span className="header-notice">{notice}</span>}
          <span className="header-user">{user?.username} ({user?.role})</span>
          <button
            className="btn-predict"
            onClick={handleNewPrediction}
            disabled={predicting}
          >
            {predicting ? 'Predicting...' : 'New Prediction'}
          </button>
          <button className="btn-logout" onClick={handleLogout}>Logout</button>
        </div>
      </header>
      <div className="main-content">
        <div className="map-container">
          <FloodMap
            zones={zones}
            predictions={predictions}
            onZoneSelect={setSelectedZone}
          />
        </div>
        <Sidebar
          zones={zones}
          predictions={predictions}
          selectedZone={selectedZone}
          onZoneSelect={handleZoneListSelect}
        />
      </div>
      <ZoneDetailsModal
        zone={modalZone}
        prediction={modalPrediction}
        onClose={() => setModalZone(null)}
      />
    </div>
  )
}

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="loading">Loading...</div>
  if (!user) return <Navigate to="/login" replace />
  return children
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App
