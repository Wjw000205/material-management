import { computed, ref } from 'vue'

export function useComparisonSelection() {
  const items = ref([])
  const ids = computed(() => items.value.map((item) => item.id))

  function remove(id) {
    items.value = items.value.filter((item) => item.id !== id)
  }

  function toggle({ id, title }) {
    if (ids.value.includes(id)) remove(id)
    else if (items.value.length < 4) items.value = [...items.value, { id, title }]
  }

  function clear() {
    items.value = []
  }

  return { items, ids, remove, toggle, clear }
}
