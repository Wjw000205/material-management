import { describe, expect, it, vi } from 'vitest'
import { usePagedList, withLookahead } from '../src/services/pagedList.js'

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

describe('办理列表翻页', () => {
  it.each([0, 29, 30, 31, 60])('共 %i 条记录时不漏行，也不多出空页', async (count) => {
    const rows = Array.from({ length: count }, (_, i) => i)
    const list = usePagedList(withLookahead(async ({ offset, limit }) => rows.slice(offset, offset + limit)))
    await list.search({ kind: 'task' })
    expect(list.page.more).toBe(count > 30)
    const first = list.page.rows
    if (list.page.more) await list.load(30)
    expect(list.page.more).toBe(false)
    expect(count > 30 ? first.concat(list.page.rows) : first).toEqual(rows)
  })

  it('当前页记录消失后重新定位到有效页', async () => {
    const list = usePagedList(withLookahead(async ({ offset }) => offset ? [] : ['保留']))
    await list.load(30)
    expect(list.page.offset).toBe(0)
    expect(list.page.rows).toEqual(['保留'])
  })
})

it('翻页失败保留原列表，重试请求目标页', async () => {
  const fetch = vi.fn()
    .mockResolvedValueOnce({ results: ['第一页'], total: 51 })
    .mockRejectedValueOnce(new Error('网络中断'))
    .mockResolvedValueOnce({ results: ['第二页'], total: 51 })
  const list = usePagedList(fetch, 50)
  await list.search({ q: '陶瓷' })
  await list.load(50)
  expect(list.page.rows).toEqual(['第一页'])
  expect(list.state.error).toBe('网络中断')
  await list.retry()
  expect(fetch.mock.calls[2][0]).toEqual({ q: '陶瓷', limit: 50, offset: 50 })
  expect(list.page.rows).toEqual(['第二页'])
  expect(list.state.error).toBe('')
})
