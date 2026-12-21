// A cancelled transport may still settle. Only the current request can publish a result or error.
export function latestRequest() {
  let active
  function cancel() {
    active?.abort()
    active = undefined
  }
  async function run(fetch, publish) {
    cancel()
    active = new AbortController()
    const { signal } = active
    try {
      const result = await fetch(signal)
      if (!signal.aborted) publish(result)
    } catch (error) {
      if (!signal.aborted) throw error
    } finally {
      if (!signal.aborted) active = undefined
    }
  }
  return { run, cancel }
}
