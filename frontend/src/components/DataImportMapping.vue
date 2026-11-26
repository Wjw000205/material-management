<template>
  <form class="rd-import-form" @submit.prevent="inspectMapping">
    <strong v-if="upload.import_id">正式导入已完成 · {{ upload.import_id }}</strong>
    <template v-else>
      <h3>正式导入测试数据</h3>
      <p v-if="upload.import_limit_error" role="alert">{{ upload.import_limit_error }}</p>
      <template v-else>
        <div class="rd-import-fields">
          <label>样品编号 <input v-model.trim="mapping.sample_id" required :readonly="Boolean(upload.sample_id)" /></label>
          <label>测试名称 <input v-model.trim="mapping.name" required /></label>
          <label>横轴列
            <select v-model="mapping.x_column">
              <option :value="null">原文件行号</option>
              <option v-for="column in upload.columns" :key="column.key" :value="column.key">{{ column.label }}（{{ column.position }}）</option>
            </select>
          </label>
        </div>
        <div v-for="(metric, index) in mapping.metrics" :key="index" class="rd-import-fields">
          <label>数据列
            <select v-model="metric.column" required>
              <option value="" disabled>选择字段</option>
              <option v-for="column in upload.columns" :key="column.key" :value="column.key">{{ column.label }}（{{ column.position }}）</option>
            </select>
          </label>
          <label>指标名称 <input v-model.trim="metric.name" required /></label>
          <label>原单位 <input v-model.trim="metric.source_unit" required /></label>
          <label>目标单位 <input v-model.trim="metric.unit" required /></label>
          <label>转换系数 <input v-model.number="metric.factor" type="number" step="any" min="0" required /></label>
          <label>转换偏移 <input v-model.number="metric.offset" type="number" step="any" required /></label>
          <label>测试条件 <input v-model.trim="metric.condition" /></label>
          <label class="rd-check"><input v-model="metric.required" type="checkbox" /> 每行必填</label>
          <el-button v-if="mapping.metrics.length > 1" @click="mapping.metrics.splice(index, 1)">移除指标</el-button>
        </div>
        <div>
          <el-button v-if="mapping.metrics.length < upload.columns.length" @click="mapping.metrics.push(newMetric())">增加指标</el-button>
          <el-button native-type="submit" :loading="busy">校验映射</el-button>
          <el-button v-if="preview?.valid_rows && !preview.error_rows && validatedMapping === fingerprint" type="primary"
            :disabled="busy" @click="confirmMapping">确认导入</el-button>
        </div>
        <p v-if="error" role="alert">{{ error }}</p>
        <div v-if="preview && validatedMapping === fingerprint">
          有效行 {{ preview.valid_rows }}，错误行 {{ preview.error_rows }}
          <ul v-if="preview.errors.length">
            <li v-for="item in preview.errors" :key="item.line">第 {{ item.line }} 行 · {{ item.issues.join('；') }}</li>
          </ul>
        </div>
      </template>
    </template>
  </form>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { requestError, researchApi } from '../services/researchApi.js'

const props = defineProps({ upload: { type: Object, required: true }, sampleId: { type: String, default: '' } })
const emit = defineEmits(['imported'])
const newMetric = () => ({ column: '', name: '', source_unit: '', unit: '', factor: 1, offset: 0, condition: '', required: true })
const mapping = reactive({
  sample_id: props.upload.sample_id || props.sampleId, name: props.upload.original_name,
  x_column: props.upload.chart?.x_key || null, metrics: [newMetric()],
})
const fingerprint = computed(() => JSON.stringify(mapping))
const validatedMapping = ref('')
const preview = ref(null)
const busy = ref(false)
const error = ref('')

async function inspectMapping() {
  busy.value = true
  error.value = ''
  const value = fingerprint.value
  try {
    preview.value = await researchApi.import(props.upload.upload_id, 'import-preview', JSON.parse(value))
    validatedMapping.value = value
  } catch (failure) {
    preview.value = null
    error.value = requestError(failure)
  } finally {
    busy.value = false
  }
}

async function confirmMapping() {
  if (validatedMapping.value !== fingerprint.value || busy.value) return
  busy.value = true
  error.value = ''
  try {
    const receipt = await researchApi.import(props.upload.upload_id, 'imports', JSON.parse(fingerprint.value))
    emit('imported', receipt)
  } catch (failure) {
    error.value = requestError(failure)
  } finally {
    busy.value = false
  }
}
</script>

<style scoped>
.rd-import-form { display: grid; gap: 12px; padding: 16px; border-top: 1px solid #b9cdd0; }
.rd-import-form h3, .rd-import-form p { margin: 0; }
.rd-import-fields { display: flex; flex-wrap: wrap; gap: 10px; align-items: end; }
.rd-import-fields label { display: grid; gap: 4px; flex: 1 1 115px; }
.rd-import-fields input, .rd-import-fields select { min-width: 0; min-height: 30px; }
.rd-import-fields .rd-check { display: flex; align-items: center; }
</style>
