import { reactive, shallowReactive } from 'vue'
import { requestError } from './researchApi.js'

// Keep page changes tied to the last submitted filters, even while editing the form.
export function usePagedList(fetchPage, size = 30) {
  const page = shallowReactive({ rows: [], offset: 0, total: null, more: false, size })
  const state = reactive({ loading: false, error: '' })
  let controller
  let filters = {}

  function reset() {
    controller?.abort()
    Object.assign(page, { rows: [], offset: 0, total: null, more: false })
    Object.assign(state, { loading: false, error: '' })
  }

  async function load(offset = 0) {
    controller?.abort()
    controller = new AbortController()
    const { signal } = controller
    state.loading = true
    state.error = ''
    try {
      const data = await fetchPage({ ...filters, limit: size, offset }, signal)
      if (signal.aborted) return
      Object.assign(page, { rows: data.results, total: data.total, offset, more: offset + size < data.total })
    } catch (failure) {
      if (!signal.aborted) state.error = requestError(failure)
    } finally {
      if (!signal.aborted) state.loading = false
    }
  }

  function search(params) {
    reset()
    filters = { ...params }
    return load()
  }

  return { page, state, search, load, reset }
}
