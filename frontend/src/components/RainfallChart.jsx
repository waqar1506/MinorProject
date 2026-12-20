import React from 'react'

const WIDTH = 560
const HEIGHT = 150
const PADDING = { top: 16, right: 8, bottom: 26, left: 38 }

function intensityColor(value) {
  if (value >= 7.5) return '#e53e3e'
  if (value >= 2.5) return '#ed8936'
  return '#3182ce'
}

function shortTime(value) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return date.toLocaleString(undefined, {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function RainfallChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="modal-loading">No rainfall records to plot.</div>
  }

  const plotWidth = WIDTH - PADDING.left - PADDING.right
  const plotHeight = HEIGHT - PADDING.top - PADDING.bottom
  const max = Math.max(...data.map((d) => d.value), 1)
  const barSlot = plotWidth / data.length
  const barWidth = Math.max(barSlot - 2, 2)
  const yTicks = [0, max / 2, max]

  return (
    <figure className="rainfall-chart-figure">
      <svg
        className="rainfall-chart"
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        role="img"
        aria-label="Hourly rainfall intensity for the most recent records"
      >
        {yTicks.map((tick) => {
          const y = PADDING.top + plotHeight - (tick / max) * plotHeight
          return (
            <g key={tick}>
              <line
                x1={PADDING.left}
                x2={WIDTH - PADDING.right}
                y1={y}
                y2={y}
                className="chart-gridline"
              />
              <text x={PADDING.left - 6} y={y + 3} textAnchor="end" className="chart-axis-label">
                {tick.toFixed(1)}
              </text>
            </g>
          )
        })}

        {data.map((entry, index) => {
          const barHeight = Math.max((entry.value / max) * plotHeight, entry.value > 0 ? 2 : 0)
          const x = PADDING.left + index * barSlot + (barSlot - barWidth) / 2
          const y = PADDING.top + plotHeight - barHeight
          return (
            <rect
              key={`${entry.time}-${index}`}
              x={x}
              y={y}
              width={barWidth}
              height={barHeight}
              rx={1.5}
              fill={intensityColor(entry.value)}
            >
              <title>{`${shortTime(entry.time)}: ${entry.value.toFixed(1)} mm/h`}</title>
            </rect>
          )
        })}

        <line
          x1={PADDING.left}
          x2={WIDTH - PADDING.right}
          y1={PADDING.top + plotHeight}
          y2={PADDING.top + plotHeight}
          className="chart-baseline"
        />
        <text x={PADDING.left} y={HEIGHT - 6} className="chart-axis-label">
          {shortTime(data[0].time)}
        </text>
        <text x={WIDTH - PADDING.right} y={HEIGHT - 6} textAnchor="end" className="chart-axis-label">
          {shortTime(data[data.length - 1].time)}
        </text>
      </svg>
      <figcaption className="chart-caption">
        Last {data.length} hourly records &middot; peak {max.toFixed(1)} mm/h &middot; hover a bar for details
      </figcaption>
    </figure>
  )
}

export default RainfallChart
