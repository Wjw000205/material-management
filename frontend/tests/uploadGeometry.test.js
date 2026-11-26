import { describe, expect, it } from 'vitest'
import { uploadGeometry } from '../src/services/uploadGeometry.js'

describe('test file preview geometry', () => {
  it('preserves missing observations and numerical axis spacing', () => {
    const preview = { x_type: 'number', x_values: [1, 2, 10], labels: ['1', '2', '10'] }
    const missing = uploadGeometry(preview, { values: [10, null, 30] })
    expect(missing.dots.map((dot) => dot.value)).toEqual([10, 30])
    expect(missing.segments.map((segment) => segment.length)).toEqual([1, 1])
    const { dots } = uploadGeometry(preview, { values: [10, 20, 30] })
    expect((dots[1].x - dots[0].x) / (dots[2].x - dots[0].x)).toBeCloseTo(1 / 9)
  })

  it('keeps category positions after a missing observation', () => {
    const { dots } = uploadGeometry({ x_type: 'category', labels: ['a', 'b', 'c', 'd'] }, { values: [null, 1, null, 3] })
    expect(dots[0].x).toBeCloseTo(54 + 562 / 3)
    expect(dots[1].x).toBe(616)
  })
})
