import React from 'react'

function Sidebar({ zones, predictions, selectedZone, onZoneSelect }) {
  const getPredictionForZone = (zoneId) => {
    return predictions.find(p => p.zone_id === zoneId)
  }

  const handleZoneKeyDown = (event, zone) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      onZoneSelect(zone)
    }
  }

  const totalZones = zones.length
  const highRisk = predictions.filter(p => p.severity === 'critical' || p.severity === 'high').length
  const avgProbability = predictions.length > 0 
    ? (predictions.reduce((sum, p) => sum + p.probability, 0) / predictions.length * 100).toFixed(1)
    : 0

  return (
    <div className="sidebar">
      <div className="panel">
        <h3>System Overview</h3>
        <div className="stat-grid">
          <div className="stat-item">
            <div className="stat-value">{totalZones}</div>
            <div className="stat-label">Zones</div>
          </div>
          <div className="stat-item">
            <div className="stat-value">{highRisk}</div>
            <div className="stat-label">High Risk</div>
          </div>
          <div className="stat-item">
            <div className="stat-value">{avgProbability}%</div>
            <div className="stat-label">Avg Risk</div>
          </div>
          <div className="stat-item">
            <div className="stat-value">{predictions.length}</div>
            <div className="stat-label">Predictions</div>
          </div>
        </div>
      </div>

      <div className="panel">
        <h3>Zone List</h3>
        <p className="zone-list-hint">Click a zone to see its full details.</p>
        {zones.map((zone) => {
          const pred = getPredictionForZone(zone.zone_id)
          const isActive = selectedZone?.zone_id === zone.zone_id
          return (
            <div
              key={zone.zone_id}
              className={`zone-item${isActive ? ' active' : ''}`}
              role="button"
              tabIndex={0}
              onClick={() => onZoneSelect(zone)}
              onKeyDown={(event) => handleZoneKeyDown(event, zone)}
            >
              <div className="zone-name">{zone.zone_name}</div>
              <div className="zone-coords">
                {zone.latitude.toFixed(4)}, {zone.longitude.toFixed(4)}
                {pred && (
                  <span className={`severity-badge severity-${pred.severity}`} style={{marginLeft: '8px'}}>
                    {pred.severity}
                  </span>
                )}
              </div>
            </div>
          )
        })}
      </div>

      {selectedZone && (
        <div className="panel">
          <h3>Selected: {selectedZone.zone_name}</h3>
          <p>Area: {selectedZone.area_sqkm} km²</p>
          <p>Elevation: {selectedZone.elevation_avg}m</p>
          <p>Slope: {selectedZone.slope_avg?.toFixed(2)}%</p>
          <p>Land Use: {selectedZone.land_use_type}</p>
          <p>Population: {selectedZone.population?.toLocaleString()}</p>
        </div>
      )}
    </div>
  )
}

export default Sidebar
