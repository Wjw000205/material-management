import { describe, expect, it, vi } from 'vitest'
import { usePagedList } from '../src/services/pagedList.js'

describe('研发对象分页', () => {
  it('使用上次提交的检索词翻页，重新搜索回到第一页', async () => {
    const fetch = vi.fn(async ({ offset }) => ({ results: [offset], total: 100 }))
    const list = usePagedList(fetch, 50)
    const filters = { q: '氧化物' }
    await list.search(filters)
    filters.q = '陶瓷'
    expect(list.page.more).toBe(true)
    await list.load(50)
    expect(fetch.mock.calls[1][0]).toEqual({ q: '氧化物', limit: 50, offset: 50 })
    expect(list.page.more).toBe(false)
    await list.search(filters)
    expect(list.page.offset).toBe(0)
  })

  it('忽略被取消的请求，包括晚到的错误', async () => {
    const pending = []
    const list = usePagedList((params, signal) => new Promise((resolve, reject) => {
      pending.push({ signal, resolve, reject })
    }))
    const requests = [list.search({}), list.search({}), list.search({})]
    expect(pending[0].signal.aborted).toBe(true)
    pending[2].resolve({ results: ['新'], total: 1 })
    pending[0].resolve({ results: ['旧'], total: 1 })
    pending[1].reject(new Error('过期'))
    await Promise.all(requests)
    expect(list.page.rows).toEqual(['新'])
    expect(list.state).toEqual({ loading: false, error: '' })
  })
})
