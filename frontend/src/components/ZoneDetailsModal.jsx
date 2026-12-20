import React, { useEffect, useState } from 'react'
import api from '../services/api'
import RainfallChart from './RainfallChart'

const SEVERITY_COLORS = {
  low: '#48bb78',
  medium: '#ecc94b',
  high: '#ed8936',
  critical: '#f56565',
}

function formatNumber(value, digits = 2) {
  if (value === null || value === undefined) return 'N/A'
  const num = Number(value)
  if (Number.isNaN(num)) return 'N/A'
  return num.toLocaleString(undefined, { maximumFractionDigits: digits })
}

function formatDate(value) {
  if (!value) return 'N/A'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleString()
}

function DetailItem({ label, value }) {
  return (
    <div className="detail-item">
      <div className="detail-label">{label}</div>
      <div className="detail-value">{value}</div>
    </div>
  )
}

function ZoneDetailsModal({ zone, prediction, onClose }) {
  const [rainfallRecords, setRainfallRecords] = useState([])
  const [drainage, setDrainage] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)
  const [refreshing, setRefreshing] = useState(false)
  const [refreshNotice, setRefreshNotice] = useState('')
  const [refreshFailed, setRefreshFailed] = useState(false)

  // Load the live details (rainfall and drainage) for the selected zone.
  useEffect(() => {
    if (!zone) return undefined
    let cancelled = false
    setLoading(true)
    setError('')
    setRainfallRecords([])
    setDrainage([])

    Promise.all([
      api.get('/api/rainfall/', { params: { zone_id: zone.zone_id } }),
      api.get('/api/drainage/', { params: { zone_id: zone.zone_id } }),
    ])
      .then(([rainfallRes, drainageRes]) => {
        if (cancelled) return
        const records = [...rainfallRes.data].sort(
          (a, b) => new Date(b.timestamp) - new Date(a.timestamp)
        )
        setRainfallRecords(records)
        setDrainage(drainageRes.data)
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.response?.data?.detail || 'Could not load live details for this zone.')
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [zone, refreshKey])

  // Close on Escape and lock background scrolling while the popup is open.
  useEffect(() => {
    if (!zone) return undefined
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', handleKeyDown)
    const previousOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      window.removeEventListener('keydown', handleKeyDown)
      document.body.style.overflow = previousOverflow
    }
  }, [zone, onClose])

  const handleRefreshRainfall = async () => {
    if (!zone) return
    setRefreshing(true)
    setRefreshNotice('')
    setRefreshFailed(false)
    try {
      const res = await api.post(`/api/rainfall/refresh/${zone.zone_id}`)
      const inserted = res.data.inserted
      setRefreshNotice(
        inserted > 0
          ? `Fetched ${inserted} live hourly record${inserted === 1 ? '' : 's'} from Open-Meteo.`
          : 'Live rainfall is already up to date.'
      )
      setRefreshKey((key) => key + 1)
    } catch (err) {
      setRefreshFailed(true)
      setRefreshNotice(err.response?.data?.detail || 'Could not refresh live rainfall.')
    } finally {
      setRefreshing(false)
    }
  }

  if (!zone) return null

  const latestRainfall = rainfallRecords[0] || null
  const chartData = [...rainfallRecords]
    .slice(0, 24)
    .reverse()
    .map((record) => ({ time: record.timestamp, value: record.intensity_mmhr || 0 }))

  const totalCapacity = drainage.reduce((sum, pipe) => sum + (pipe.capacity_lps || 0), 0)
  const totalFlow = drainage.reduce((sum, pipe) => sum + (pipe.current_flow_lps || 0), 0)
  const stress = totalCapacity > 0 ? Math.min(totalFlow / totalCapacity, 1) : 0
  const maintenanceNeeded = drainage.filter((p) => p.maintenance_status === 'maintenance_needed').length
  const averageCondition =
    drainage.length > 0
      ? drainage.reduce((sum, pipe) => sum + (pipe.condition_rating || 0), 0) / drainage.length
      : null

  const probability = prediction ? prediction.probability : null
  const probabilityPercent = probability !== null ? (probability * 100).toFixed(1) : null
  const severity = prediction?.severity
  const severityColor = SEVERITY_COLORS[severity] || '#a0aec0'

  return (
    <div className="modal-overlay" onClick={onClose} role="presentation">
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="zone-modal-title"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="modal-header">
          <div className="modal-title-block">
            <h2 id="zone-modal-title">{zone.zone_name}</h2>
            <div className="modal-subtitle">
              Zone ID: {zone.zone_id} &middot; {formatNumber(zone.latitude, 4)}, {formatNumber(zone.longitude, 4)}
            </div>
          </div>
          <div className="modal-header-right">
            {severity && <span className={`severity-badge severity-${severity}`}>{severity}</span>}
            <button className="modal-close" onClick={onClose} aria-label="Close details">
              &times;
            </button>
          </div>
        </div>

        <div className="modal-body">
          {error && <div className="modal-error">{error}</div>}

          <section className="detail-section">
            <h3>Zone Information</h3>
            <div className="detail-grid">
              <DetailItem label="Area" value={`${formatNumber(zone.area_sqkm)} km²`} />
              <DetailItem label="Elevation" value={`${formatNumber(zone.elevation_avg)} m`} />
              <DetailItem label="Slope" value={`${formatNumber(zone.slope_avg)} %`} />
              <DetailItem label="Land Use" value={zone.land_use_type || 'N/A'} />
              <DetailItem label="Population" value={zone.population ? zone.population.toLocaleString() : 'N/A'} />
              <DetailItem label="Coordinates" value={`${formatNumber(zone.latitude, 4)}, ${formatNumber(zone.longitude, 4)}`} />
            </div>
          </section>

          <section className="detail-section">
            <h3>Flood Risk</h3>
            {prediction ? (
              <>
                <div className="risk-summary">
                  <div className="risk-value" style={{ color: severityColor }}>
                    {probabilityPercent}%
                  </div>
                  <div className="risk-caption">
                    flood probability &middot; <span style={{ color: severityColor }}>{severity}</span>
                  </div>
                </div>
                <div className="risk-meter">
                  <div
                    className="risk-meter-fill"
                    style={{ width: `${Math.min(probability * 100, 100)}%`, background: severityColor }}
                  />
                </div>
                <div className="detail-grid">
                  <DetailItem label="Confidence" value={prediction.confidence !== null && prediction.confidence !== undefined ? `${(prediction.confidence * 100).toFixed(1)}%` : 'N/A'} />
                  <DetailItem label="Model" value={prediction.model_used || 'N/A'} />
                  <DetailItem label="Predicted at" value={formatDate(prediction.timestamp)} />
                </div>
              </>
            ) : (
              <div className="modal-loading">
                No prediction recorded for this zone yet. Use “New Prediction” to generate one.
              </div>
            )}
          </section>

          <section className="detail-section">
            <div className="section-header">
              <h3>Rainfall Trend</h3>
              <button
                className="btn-refresh"
                onClick={handleRefreshRainfall}
                disabled={refreshing}
                title="Fetch the latest hourly rainfall from Open-Meteo"
              >
                {refreshing ? 'Refreshing…' : 'Refresh live'}
              </button>
            </div>
            {refreshNotice && (
              <div className={refreshFailed ? 'refresh-notice refresh-notice-error' : 'refresh-notice'}>
                {refreshNotice}
              </div>
            )}
            {loading ? (
              <div className="modal-loading">Loading rainfall data…</div>
            ) : latestRainfall ? (
              <>
                <RainfallChart data={chartData} />
                <div className="detail-grid">
                  <DetailItem label="Latest intensity" value={`${formatNumber(latestRainfall.intensity_mmhr)} mm/h`} />
                  <DetailItem label="Accumulated" value={`${formatNumber(latestRainfall.accumulated_mm)} mm`} />
                  <DetailItem label="Duration" value={latestRainfall.duration_min ? `${latestRainfall.duration_min} min` : 'N/A'} />
                  <DetailItem label="Station" value={latestRainfall.station_id || 'N/A'} />
                  <DetailItem label="Source" value={latestRainfall.source || 'N/A'} />
                  <DetailItem label="Recorded at" value={formatDate(latestRainfall.timestamp)} />
                </div>
              </>
            ) : (
              <div className="modal-loading">
                No rainfall records for this zone. Use “Refresh live” to fetch them.
              </div>
            )}
          </section>

          <section className="detail-section">
            <h3>Drainage Network</h3>
            {loading ? (
              <div className="modal-loading">Loading drainage data…</div>
            ) : drainage.length > 0 ? (
              <>
                <div className="detail-grid">
                  <DetailItem label="Pipes" value={drainage.length} />
                  <DetailItem label="Total capacity" value={`${formatNumber(totalCapacity, 0)} L/s`} />
                  <DetailItem label="Current flow" value={`${formatNumber(totalFlow, 0)} L/s`} />
                  <DetailItem label="Utilisation" value={`${(stress * 100).toFixed(1)}%`} />
                  <DetailItem label="Needs maintenance" value={`${maintenanceNeeded} pipe${maintenanceNeeded === 1 ? '' : 's'}`} />
                  <DetailItem label="Avg. condition" value={averageCondition !== null ? `${averageCondition.toFixed(2)} / 5` : 'N/A'} />
                </div>
                <div className="risk-meter" title="Drainage utilisation">
                  <div
                    className="risk-meter-fill"
                    style={{
                      width: `${(stress * 100).toFixed(1)}%`,
                      background: stress > 0.7 ? '#f56565' : stress > 0.5 ? '#ed8936' : '#3182ce',
                    }}
                  />
                </div>
                <div className="pipe-table-wrap">
                  <table className="pipe-table">
                    <thead>
                      <tr>
                        <th>Pipe</th>
                        <th>Capacity</th>
                        <th>Flow</th>
                        <th>Cond.</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {drainage.map((pipe) => (
                        <tr key={pipe.drainage_id}>
                          <td>{pipe.pipe_id || 'N/A'}</td>
                          <td>{formatNumber(pipe.capacity_lps, 0)} L/s</td>
                          <td>{formatNumber(pipe.current_flow_lps, 0)} L/s</td>
                          <td>{pipe.condition_rating ?? 'N/A'}/5</td>
                          <td>{pipe.maintenance_status || 'N/A'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            ) : (
              <div className="modal-loading">No drainage pipes recorded for this zone.</div>
            )}
          </section>
        </div>
      </div>
    </div>
  )
}

export default ZoneDetailsModal
