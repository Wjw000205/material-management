import { ref, watch } from 'vue'
import { requestError, researchApi } from '../services/researchApi.js'

export function useResearchStatistics(props) {
  const since = ref('')
  const until = ref('')
  const status = ref('')
  const data = ref(null)
  const error = ref('')
  const loading = ref(false)
  const dirty = ref(false)
  let generation = 0

  // Editing a filter also invalidates a request that has not yet returned.
  function reset() {
    generation += 1
    data.value = null
    error.value = ''
    loading.value = false
  }

  async function load() {
    reset()
    dirty.value = false
    if (since.value && until.value && since.value >= until.value) {
      error.value = '结束日期不包含当天，须晚于创建起始日期'
      return
    }
    const current = generation
    loading.value = true
    try {
      const response = await researchApi.statistics({
        project_id: props.projectId || undefined, kind: props.kind === 'all' ? undefined : props.kind,
        since: since.value || undefined, until: until.value || undefined, status: status.value || undefined,
      })
      if (current === generation) data.value = response
    } catch (failure) {
      if (current === generation) error.value = requestError(failure)
    } finally {
      if (current === generation) loading.value = false
    }
  }

  watch([since, until, status], () => {
    reset()
    dirty.value = true
  }, { flush: 'sync' })
  watch(() => [props.projectId, props.kind, props.revision], load, { immediate: true })
  return { since, until, status, data, error, loading, dirty, load }
}
