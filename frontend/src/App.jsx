import React, { useState, useEffect } from 'react'
import axios from 'axios'
import FloodMap from './components/FloodMap'
import Sidebar from './components/Sidebar'

function App() {
  const [zones, setZones] = useState([])
  const [predictions, setPredictions] = useState([])
  const [selectedZone, setSelectedZone] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const [zonesRes, predRes] = await Promise.all([
        axios.get('/api/zones/'),
        axios.get('/api/predictions/')
      ])
      setZones(zonesRes.data)
      setPredictions(predRes.data)
    } catch (err) {
      console.error('Error fetching data:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleZoneSelect = (zone) => {
    setSelectedZone(zone)
  }

  if (loading) {
    return <div className="loading">Loading...</div>
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Urban Flood Nowcasting System</h1>
        <span>Delhi/NCR</span>
      </header>
      <div className="main-content">
        <div className="map-container">
          <FloodMap 
            zones={zones} 
            predictions={predictions}
            onZoneSelect={handleZoneSelect}
          />
        </div>
        <Sidebar 
          zones={zones}
          predictions={predictions}
          selectedZone={selectedZone}
        />
      </div>
    </div>
  )
}

export default App
