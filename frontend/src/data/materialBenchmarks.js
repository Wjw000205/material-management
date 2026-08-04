const benchmarkProfiles = {
  'property-tests': [
    null,
    { mode: 'min', value: 75, target: '合格率 ≥ 75%', unit: '%' },
    { mode: 'max', value: 15, target: '待复核 ≤ 15项', unit: '项' },
  ],
  'particle-size': [
    { mode: 'range', min: 7.5, max: 9, target: 'D50 7.5–9.0μm', unit: 'μm' },
    { mode: 'max', value: 8, target: '批间差 ≤ 8%', unit: '%' },
    { mode: 'max', value: 2, target: '团聚风险 ≤ 2项', unit: '项' },
  ],
  electrochemical: [
    { mode: 'min', value: 180, target: '比容量 ≥ 180mAh/g', unit: 'mAh/g' },
    { mode: 'min', value: 1500, target: '循环寿命 ≥ 1500圈', unit: '圈' },
    { mode: 'min', value: 99, target: '库仑效率 ≥ 99.0%', unit: '%' },
  ],
  mechanical: [
    { mode: 'min', value: 950, target: '强度 ≥ 950MPa', unit: 'MPa' },
    { mode: 'min', value: 15, target: '延伸率 ≥ 15%', unit: '%' },
    { mode: 'min', value: 1_000_000, target: '疲劳寿命 ≥ 10⁶次', unit: '次' },
  ],
  thermal: [
    { mode: 'min', value: 8, target: '导热 ≥ 8.0W/mK', unit: 'W/mK' },
    { mode: 'min', value: 140, target: 'Tg ≥ 140°C', unit: '°C' },
    { mode: 'min', value: 60, target: '高温残重 ≥ 60%', unit: '%' },
  ],
  optical: [
    { mode: 'min', value: 90, target: '透过率 ≥ 90%', unit: '%' },
    { mode: 'max', value: 2, target: '雾度 ≤ 2.0%', unit: '%' },
    { mode: 'min', value: 3000, target: '光学寿命 ≥ 3000h', unit: 'h' },
  ],
  reliability: [
    { mode: 'min', value: 72, target: '验证任务 ≥ 72项', unit: '项' },
    { mode: 'min', value: 58, target: '通过批次 ≥ 58项', unit: '项' },
    { mode: 'max', value: 8, target: '失效样品 ≤ 8项', unit: '项' },
  ],
}

function parseMetricNumber(value) {
  const text = String(value ?? '').replaceAll(',', '').trim()
  const exponent = text.match(/(-?\d+(?:\.\d+)?)\s*\^\s*(-?\d+)/u)
  if (exponent) return Number(exponent[1]) ** Number(exponent[2])
  const match = text.match(/-?\d+(?:\.\d+)?/u)
  return match ? Number(match[0]) : Number.NaN
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value))
}

function formatDelta(value) {
  const absolute = Math.abs(value)
  if (absolute >= 1000) return Math.round(absolute).toLocaleString('en-US')
  if (Number.isInteger(absolute)) return String(absolute)
  return absolute.toFixed(absolute < 1 ? 2 : 1).replace(/\.0$/u, '')
}

function compactTargetLabel(target) {
  return String(target)
    .replace(/^.*?(?=[≥≤])/u, '')
    .replace(/^D50\s*/u, '')
}

function evaluateThreshold(actual, specification) {
  if (specification.mode === 'range') {
    const below = actual < specification.min
    const above = actual > specification.max
    const passed = !below && !above
    const boundaryDistance = passed
      ? Math.min(actual - specification.min, specification.max - actual)
      : below
        ? specification.min - actual
        : actual - specification.max
    const width = Math.max(specification.max - specification.min, 1)
    const exactBoundary = passed && boundaryDistance <= width * 0.005
    const nearMiss = !passed && boundaryDistance / width <= 0.08
    const center = (specification.min + specification.max) / 2
    const progress = passed
      ? 70 + (1 - Math.abs(actual - center) / (width / 2)) * 30
      : 70 - (boundaryDistance / width) * 220
    return {
      passed,
      verdict: exactBoundary ? '临界达标' : passed ? '达标' : nearMiss ? '关注' : '偏离',
      tone: exactBoundary ? 'watch' : passed ? 'pass' : nearMiss ? 'watch' : 'fail',
      delta: passed
        ? `窗口余量 ${formatDelta(boundaryDistance)}${specification.unit}`
        : `${below ? '低于' : '高于'}窗口 ${formatDelta(boundaryDistance)}${specification.unit}`,
      progress: clamp(Math.round(progress), 8, 100),
    }
  }

  const target = specification.value
  const isMinimum = specification.mode === 'min'
  const margin = isMinimum ? actual - target : target - actual
  const passed = margin >= 0
  const reference = Math.max(Math.abs(target), 1)
  const exactBoundary = passed && Math.abs(margin) <= reference * 0.001
  const nearMiss = !passed && Math.abs(margin) / reference <= 0.05
  const progress = passed
    ? 70 + (margin / reference) * 300
    : 70 - (Math.abs(margin) / reference) * 200
  const direction = isMinimum
    ? passed ? '高于目标' : '低于目标'
    : passed ? '低于上限' : '高于上限'

  return {
    passed,
    verdict: exactBoundary ? '临界达标' : passed ? '达标' : nearMiss ? '关注' : '偏离',
    tone: exactBoundary ? 'watch' : passed ? 'pass' : nearMiss ? 'watch' : 'fail',
    delta: exactBoundary ? '位于判定门槛' : `${direction} ${formatDelta(margin)}${specification.unit}`,
    progress: clamp(Math.round(progress), 8, 100),
  }
}

export function evaluateMaterialMetric(module = {}, rawValue = '', index = 0) {
  const specification = benchmarkProfiles[module.key]?.[index]
  if (!specification) return null
  const actual = parseMetricNumber(rawValue)
  if (!Number.isFinite(actual)) return null

  return {
    actual,
    target: specification.target,
    displayTarget: compactTargetLabel(specification.target),
    ...evaluateThreshold(actual, specification),
  }
}

export { benchmarkProfiles, compactTargetLabel, parseMetricNumber }
