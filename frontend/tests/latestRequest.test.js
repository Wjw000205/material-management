import { expect, it, vi } from 'vitest'
import { latestRequest } from '../src/services/latestRequest.js'

it('切换对象后，过期的结果和异常都不能影响新画像', async () => {
  const request = latestRequest()
  const publish = vi.fn()
  const old = request.run(async () => '旧画像', publish)
  const failed = request.run(async () => { throw new Error('已过期') }, publish)
  const current = request.run(async () => '当前画像', publish)
  await Promise.all([old, failed, current])
  expect(publish.mock.calls).toEqual([['当前画像']])
})

it('离开项目取消请求，同时允许后续真实错误显示', async () => {
  const request = latestRequest()
  const publish = vi.fn()
  const pending = request.run(async () => '前项目', publish)
  request.cancel()
  await pending
  expect(publish).not.toHaveBeenCalled()
  await expect(request.run(async () => { throw new Error('不可用') }, publish)).rejects.toThrow('不可用')
})
