import React, { useState, useEffect } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import api from '../services/api'

function FloodMap({ zones, predictions, onZoneSelect }) {
  const [drainage, setDrainage] = useState([])
  const [showDrainage, setShowDrainage] = useState(true)

  useEffect(() => {
    api.get('/api/drainage/')
      .then(res => setDrainage(res.data))
      .catch(err => console.error('Failed to load drainage:', err))
  }, [])

  const getPredictionForZone = (zoneId) => {
    return predictions.find(p => p.zone_id === zoneId)
  }

  const getMarkerColor = (prediction) => {
    if (!prediction) return '#999'
    switch (prediction.severity) {
      case 'critical': return '#f56565'
      case 'high': return '#ed8936'
      case 'medium': return '#ecc94b'
      default: return '#48bb78'
    }
  }

  const getPipeColor = (pipe) => {
    if (pipe.maintenance_status === 'maintenance_needed') return '#e53e3e'
    if (pipe.condition_rating <= 2) return '#ed8936'
    return '#3182ce'
  }

  return (
    <MapContainer
      center={[28.6139, 77.2090]}
      zoom={12}
      style={{ height: '100%', width: '100%' }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; OpenStreetMap contributors'
      />

      {/* Drainage Pipes */}
      {showDrainage && drainage.map((pipe) => (
        <CircleMarker
          key={pipe.drainage_id}
          center={[pipe.latitude, pipe.longitude]}
          radius={4}
          fillColor={getPipeColor(pipe)}
          color="#fff"
          weight={1}
          opacity={1}
          fillOpacity={0.9}
        >
          <Popup>
            <strong>Pipe: {pipe.pipe_id}</strong><br />
            Diameter: {pipe.diameter_mm}mm<br />
            Capacity: {pipe.capacity_lps} L/s<br />
            Flow: {Math.round(pipe.current_flow_lps)} L/s<br />
            Stress: {Math.round((pipe.current_flow_lps / pipe.capacity_lps) * 100)}%<br />
            Condition: {pipe.condition_rating}/5<br />
            Status: {pipe.maintenance_status}
          </Popup>
        </CircleMarker>
      ))}

      {/* Zone Markers */}
      {zones.map((zone) => {
        const prediction = getPredictionForZone(zone.zone_id)
        return (
          <CircleMarker
            key={zone.zone_id}
            center={[zone.latitude, zone.longitude]}
            radius={8}
            fillColor={getMarkerColor(prediction)}
            color="#fff"
            weight={2}
            opacity={1}
            fillOpacity={0.8}
            eventHandlers={{
              click: () => onZoneSelect(zone)
            }}
          >
            <Popup>
              <strong>{zone.zone_name}</strong><br />
              Area: {zone.area_sqkm} km²<br />
              Elevation: {zone.elevation_avg}m
            </Popup>
          </CircleMarker>
        )
      })}
    </MapContainer>
  )
}

export default FloodMap
