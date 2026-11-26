<template>
  <details v-if="visible" class="rd-panel">
    <summary>{{ label }}</summary>
    <p v-if="item.data.configuration">{{ item.data.configuration }}</p>
    <p v-if="item.data.signed_by">签署 {{ item.data.signed_by }} · {{ item.data.signed_at }} · 记录版本 {{ item.data.signed_content_version }}</p>
    <p v-if="item.data.baseline_revision">预算基线版本 {{ item.data.baseline_revision }}</p>
    <p v-if="item.data.last_run">最近调度 {{ item.data.last_run }} · 下次 {{ item.data.next_run_at }}</p>
    <p v-if="item.data.email">邮件通知 {{ item.data.email.status }}</p>
    <p v-if="item.data.last_error">失败原因 {{ item.data.last_error }}</p>
    <el-button v-if="item.data.result_file_id || item.data.source_file_id" @click="download">下载关联文件</el-button>
    <form v-if="editable" class="rd-row" @submit.prevent="apply">
      <template v-if="item.kind === 'budget_request'">
        <label>结论 <select v-model="status" required><option value="">请选择</option>
          <option v-if="item.data.status === 'pending'" value="approved">同意</option>
          <option v-if="item.data.status === 'pending'" value="rejected">退回</option>
          <option v-if="item.data.status === 'approved'" value="adopted">采用为预算基线</option>
        </select></label>
        <label>依据 <input v-model.trim="note" required /></label>
      </template>
      <label v-if="item.kind === 'lab_note'">实验步骤（JSON，可留空直接签署）
        <textarea v-model="note" placeholder='["步骤一","步骤二"]' />
      </label>
      <template v-if="item.kind === 'simulation'">
        <label>结果 <select v-model="status" required><option value="">请选择</option>
          <option value="completed">完成（附结果文件）</option><option value="failed">失败</option>
        </select></label>
        <label>结果文件 ID <input v-model.trim="fileId" :required="status === 'completed'" /></label>
        <label>执行日志 <input v-model.trim="note" required /></label>
      </template>
      <el-button native-type="submit" :loading="busy">
        {{ item.kind === 'lab_note' ? (note ? '保存修订' : '签署当前版本') : '提交' }}
      </el-button>
    </form>
    <div v-if="item.kind === 'simulation' && item.data.engine === 'http' && user.role !== 'viewer'">
      <el-button v-if="!item.data.engine_id" :disabled="busy" @click="engine('submit')">提交到配置的引擎</el-button>
      <el-button v-else :disabled="busy || item.data.status === 'completed'" @click="engine('poll')">查询实际执行状态</el-button>
    </div>
    <p v-if="error" class="rd-error" role="alert">{{ error }}</p>
    <details><summary>查看完整记录</summary><pre>{{ JSON.stringify(item.data, null, 2) }}</pre></details>
  </details>
</template>

<script setup>
import { computed, ref } from 'vue'
import { typeLabels } from '../data/researchForms.js'
import { requestError, researchApi } from '../services/researchApi.js'

const props = defineProps({ item: Object, user: Object })
const emit = defineEmits(['changed', 'download'])
const visible = computed(() => ['budget_request', 'process_freeze', 'quality_release', 'sample_package',
  'lab_note', 'simulation', 'artifact', 'report_subscription'].includes(props.item.kind))
const label = computed(() => typeLabels[props.item.kind])
const editable = computed(() => {
  const { kind, data } = props.item
  if (props.user.role === 'viewer') return false
  if (kind === 'budget_request') return props.user.role === 'admin' && ['approved', 'pending'].includes(data.status)
  if (kind === 'lab_note') return data.status !== 'signed'
  if (kind === 'simulation') return ['queued', 'failed', 'awaiting_manual_result'].includes(data.status)
  return false
})
const status = ref('')
const note = ref('')
const fileId = ref('')
const busy = ref(false)
const error = ref('')

function download() {
  emit('download', {
    upload_id: props.item.data.result_file_id || props.item.data.source_file_id,
    original_name: props.item.kind === 'artifact' ? props.item.name : undefined,
  })
}

async function run(callback) {
  busy.value = true
  error.value = ''
  try {
    await callback()
    emit('changed')
    status.value = ''
    note.value = ''
    fileId.value = ''
  } catch (failure) {
    error.value = requestError(failure)
  } finally {
    busy.value = false
  }
}

function apply() {
  const { kind, id, version } = props.item
  return run(async () => {
    if (kind === 'budget_request') return researchApi.update('budgets', id, { version, decision: status.value, rationale: note.value })
    if (kind === 'lab_note') {
      if (!note.value) return researchApi.work('lab-notes/' + id + '/sign', { version })
      return researchApi.update('lab-notes', id, { version, steps: JSON.parse(note.value), description: props.item.data.description })
    }
    return researchApi.update('simulations', id, { version, status: status.value, log: note.value, result_file_id: fileId.value || null })
  })
}

function engine(action) {
  return run(() => researchApi.work('simulations/' + props.item.id + '/engine/' + action))
}
</script>
