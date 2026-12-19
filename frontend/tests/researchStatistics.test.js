import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { effectScope, nextTick, reactive } from 'vue'
import { useResearchStatistics } from '../src/composables/useResearchStatistics.js'
import { researchApi } from '../src/services/researchApi.js'

describe('research statistics filters', () => {
  let props, scope, query

  beforeEach(() => {
    props = reactive({ projectId: 'p1', kind: 'all', revision: 0 })
    scope = effectScope()
    query = vi.spyOn(researchApi, 'statistics').mockResolvedValue({ total: 12 })
  })

  afterEach(() => {
    scope.stop()
    vi.restoreAllMocks()
  })

  it('hides previous totals on edit and submits the new filters explicitly', async () => {
    const stats = scope.run(() => useResearchStatistics(props))
    await nextTick()
    expect(stats.data.value.total).toBe(12)
    stats.status.value = 'approved'
    expect(stats.data.value).toBeNull()
    expect(stats.dirty.value).toBe(true)
    expect(query).toHaveBeenCalledTimes(1)
    await stats.load()
    expect(query).toHaveBeenLastCalledWith(expect.objectContaining({ status: 'approved', kind: undefined }))
    expect(stats.dirty.value).toBe(false)
  })

  it('discards an earlier request even if the filter changed before resubmission', async () => {
    let finish
    query.mockReturnValueOnce(new Promise((resolve) => { finish = resolve }))
    const stats = scope.run(() => useResearchStatistics(props))
    stats.since.value = '2026-11-26'
    finish({ total: 99 })
    await nextTick()
    expect(stats.data.value).toBeNull()
    expect(stats.loading.value).toBe(false)
    stats.until.value = '2026-11-26'
    await stats.load()
    expect(stats.error.value).toContain('结束日期')
    expect(query).toHaveBeenCalledTimes(1)
    stats.until.value = '2026-11-27'
    await stats.load()
    expect(stats.error.value).toBe('')
    expect(query).toHaveBeenCalledTimes(2)
  })

  it('ignores a late error after a project change and refreshes the new scope', async () => {
    let fail
    query.mockReturnValueOnce(new Promise((_, reject) => { fail = reject }))
    const stats = scope.run(() => useResearchStatistics(props))
    props.projectId = 'p2'
    props.kind = 'sample'
    await nextTick()
    expect(query).toHaveBeenLastCalledWith(expect.objectContaining({ project_id: 'p2', kind: 'sample' }))
    fail(new Error('previous project'))
    await nextTick()
    expect(stats.error.value).toBe('')
    expect(stats.data.value.total).toBe(12)
    props.revision += 1
    await nextTick()
    expect(query).toHaveBeenCalledTimes(3)
  })
})
