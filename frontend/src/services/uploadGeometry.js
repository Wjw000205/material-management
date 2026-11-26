export function uploadGeometry(chart, series) {
  if (!series) return { dots: [], segments: [], ticks: [], labels: [] }
  const numeric = (value) => typeof value === 'number' && Number.isFinite(value)
  const yValues = series.values.filter(numeric)
  if (!yValues.length) return { dots: [], segments: [], ticks: [], labels: [] }
  const xValues = chart.x_type === 'number' ? chart.x_values : series.values.map((_, index) => index)
  const xs = xValues.filter(numeric)
  if (!xs.length) return { dots: [], segments: [], ticks: [], labels: [] }
  const xMin = Math.min(...xs)
  const xMax = Math.max(...xs)
  const yMin = Math.min(...yValues)
  const yMax = Math.max(...yValues)
  const fraction = (value, min, max) => {
    if (max === min) return 0.5
    const scale = Math.max(Math.abs(min), Math.abs(max))
    return (value / scale - min / scale) / (max / scale - min / scale)
  }
  const dots = []
  const segments = []
  let segment = []
  series.values.forEach((value, index) => {
    if (!numeric(value) || !numeric(xValues[index])) {
      if (segment.length) segments.push(segment)
      segment = []
      return
    }
    if (series.break_before?.[index] && segment.length) {
      segments.push(segment)
      segment = []
    }
    const point = {
      index, value, label: chart.labels[index] || String(index + 1),
      x: 54 + fraction(xValues[index], xMin, xMax) * 562,
      y: 222 - fraction(value, yMin, yMax) * 198,
    }
    dots.push(point)
    segment.push(point)
  })
  if (segment.length) segments.push(segment)
  const ticks = yMin === yMax ? [{ value: yMin, y: 123 }] : Array.from({ length: 5 }, (_, index) => {
    const ratio = index / 4
    return { value: yMax * (1 - ratio) + yMin * ratio, y: 24 + ratio * 198 }
  })
  const byX = [...dots].sort((a, b) => a.x - b.x)
  const labels = [...new Set([byX[0], byX[Math.floor((byX.length - 1) / 2)], byX.at(-1)])].filter(Boolean)
  return { dots, segments, ticks, labels }
}
