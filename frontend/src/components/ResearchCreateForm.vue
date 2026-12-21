<template>
  <form class="rd-form" @submit.prevent="submit">
    <label>办理类型
      <select v-model="kind">
        <option v-for="key in available" :key="key" :value="key">{{ typeLabels[key] }}</option>
      </select>
    </label>
    <label>名称 <input v-model.trim="name" maxlength="200" required /></label>
    <label v-if="definition.parent">上级对象
      <select v-model="parentId" :disabled="loading" required>
        <option value="" disabled>{{ loading ? '正在加载…' : parents.length ? '请选择' : '暂无可选对象' }}</option>
        <option v-for="item in parents" :key="item.id" :value="item.id">{{ item.name }} · {{ item.id }}</option>
      </select>
    </label>
    <label v-for="field in definition.fields" :key="field.key">{{ field.label }}
      <select v-if="field.options" v-model="values[field.key]" :required="field.required">
        <option value="" disabled>请选择</option>
        <option v-for="(label, key) in field.options" :key="key" :value="key">{{ label }}</option>
      </select>
      <textarea v-else-if="field.json" v-model="values[field.key]" :required="field.required"
        :placeholder="field.example" spellcheck="false" rows="2" />
      <input v-else v-model.trim="values[field.key]" :required="field.required" :placeholder="field.example"
        :min="field.type === 'number' ? 1 : undefined" :type="field.type || 'text'" />
    </label>
    <label>说明 <textarea v-model.trim="description" rows="2" :required="['evidence_link', 'risk_assessment'].includes(kind)" /></label>
    <div>
      <el-button native-type="submit" type="primary" :loading="busy" :disabled="loading || (Boolean(definition.parent) && !parentId)">保存{{ typeLabels[kind] }}</el-button>
      <el-button @click="emit('cancel')">取消</el-button>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
  </form>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { requestError, researchApi } from '../services/researchApi.js'
import { definitions, typeLabels } from '../data/researchForms.js'

const props = defineProps({ projectId: String, preferred: String, current: Object })
const emit = defineEmits(['saved', 'cancel'])
const available = Object.keys(definitions)
const kind = ref(available.includes(props.preferred) ? props.preferred : 'project')
const name = ref('')
const description = ref('')
const parentId = ref('')
const values = ref({})
const busy = ref(false)
const error = ref('')
const definition = computed(() => definitions[kind.value])
const parents = ref([])
const loading = ref(false)

watch([kind, () => props.projectId], async (_, previous, onCleanup) => {
  const controller = new AbortController()
  onCleanup(() => controller.abort())
  error.value = ''
  values.value = Object.fromEntries(definition.value.fields.map((field) => [field.key, field.default ?? '']))
  parents.value = []
  parentId.value = ''
  const kinds = definition.value.parent
  loading.value = Boolean(kinds)
  if (!kinds) return
  try {
    const items = await researchApi.options(kinds, props.projectId, controller.signal)
    if (controller.signal.aborted) return
    parents.value = items
    parentId.value = items.some((item) => item.id === props.current?.id) ? props.current.id :
      items.length === 1 ? items[0].id : ''
  } catch (failure) {
    if (!controller.signal.aborted) error.value = requestError(failure)
  } finally {
    if (!controller.signal.aborted) loading.value = false
  }
}, { immediate: true })

async function submit() {
  error.value = ''
  busy.value = true
  try {
    const command = { kind: kind.value, name: name.value, description: description.value }
    if (definition.value.parent) command.parent_id = parentId.value
    for (const field of definition.value.fields) {
      const value = values.value[field.key]
      if (value === '') continue
      if (field.json) {
        try { command[field.key] = JSON.parse(value) }
        catch { throw new Error(field.label + '需要有效的 JSON') }
      } else {
        command[field.key] = field.type === 'number' ? Number(value) : value
      }
    }
    emit('saved', await researchApi.create(command))
  } catch (failure) {
    error.value = requestError(failure)
  } finally {
    busy.value = false
  }
}
</script>
