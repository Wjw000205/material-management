import { reactive, shallowReactive } from 'vue'
import { requestError } from './researchApi.js'

// Array endpoints accept up to 100 rows. Read one extra row to avoid a count query.
export function withLookahead(fetchRows) {
  return async ({ limit, ...params }, signal) => {
    const rows = await fetchRows({ ...params, limit: limit + 1 }, signal)
    return { results: rows.slice(0, limit), more: rows.length > limit }
  }
}

// Keep page changes tied to the last submitted filters, even while editing the form.
export function usePagedList(fetchPage, size = 30) {
  const page = shallowReactive({ rows: [], offset: 0, total: null, more: false, size })
  const state = reactive({ loading: false, error: '' })
  let controller
  let filters = {}
  let requestedOffset = 0

  function reset() {
    controller?.abort()
    requestedOffset = 0
    Object.assign(page, { rows: [], offset: 0, total: null, more: false })
    Object.assign(state, { loading: false, error: '' })
  }

  async function load(offset = 0) {
    controller?.abort()
    requestedOffset = offset
    controller = new AbortController()
    const { signal } = controller
    state.loading = true
    state.error = ''
    try {
      const data = await fetchPage({ ...filters, limit: size, offset }, signal)
      if (signal.aborted) return
      if (offset && !data.results.length) return load(0)
      Object.assign(page, {
        rows: data.results, total: data.total, offset,
        more: data.more ?? (offset + size < data.total),
      })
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

  return { page, state, search, load, reset, retry: () => load(requestedOffset) }
}
