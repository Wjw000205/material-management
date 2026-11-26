<template>
  <section class="rd-panel">
    <form class="rd-row" @submit.prevent>
      <label>项目
        <select v-model="selectedId">
          <option value="">请选择项目</option>
          <option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>
      <label v-if="selectedId">业务操作
        <select v-model="action">
          <option value="report">生成报表</option><option value="export">生成导出包</option>
          <option value="attach">登记附件</option><option value="schedule">生成任务排程</option>
          <option v-if="user.role === 'admin'" value="member">项目成员授权</option>
          <option v-if="user.role === 'admin'" value="advance">推进项目阶段</option>
          <option value="formula">查询配方版本与差异</option>
        </select>
      </label>
    </form>
    <form v-if="selectedId" class="rd-form" @submit.prevent="submit">
      <template v-if="action === 'report' || action === 'export'">
        <label>指定对象 ID（逗号分隔，空白为整个项目） <input v-model="ids" /></label>
        <label>水印 <input v-model.trim="watermark" maxlength="160" /></label>
        <label>加密口令（可选，至少12字符） <input v-model="password" type="password" minlength="12" autocomplete="new-password" /></label>
        <label><input v-model="redact" type="checkbox" /> 脱敏，仅保留结构字段</label>
      </template>
      <template v-else-if="action === 'attach'">
        <label>绑定对象 ID <input v-model.trim="objectId" required /></label>
        <label>附件 <input type="file" required @change="file = $event.target.files?.[0]" /></label>
      </template>
      <template v-else-if="action === 'schedule'">
        <label>任务、可用时间及占用（JSON）
          <textarea v-model="schedule" required rows="6" :placeholder="scheduleExample" />
        </label>
      </template>
      <template v-else-if="action === 'member'">
        <label>账户 <input v-model.trim="username" required /></label>
        <label>项目权限 <select v-model="memberRole"><option value="editor">编辑</option><option value="viewer">查看</option><option value="">撤销</option></select></label>
      </template>
      <label v-else-if="action === 'advance'">当前项目通过的评审 ID <input v-model.trim="objectId" required /></label>
      <label v-else>配方版本 ID <input v-model.trim="objectId" required /></label>
      <el-button native-type="submit" type="primary" :loading="busy">{{ action === 'formula' ? '查询' : '提交办理' }}</el-button>
    </form>
    <p v-if="error" class="rd-error" role="alert">{{ error }}</p>
    <p v-if="receipt">处理结果 · {{ receipt.name || receipt.original_name || receipt.id || '已取得记录' }}</p>
    <el-button v-if="receipt?.kind === 'artifact'" @click="emit('download', {
      upload_id: receipt.data.source_file_id, original_name: receipt.name,
    })">下载生成文件</el-button>
    <details v-if="receipt" class="rd-panel"><summary>查看处理记录</summary><pre>{{ JSON.stringify(receipt, null, 2) }}</pre></details>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue'
import { requestError, researchApi } from '../services/researchApi.js'

const props = defineProps({ user: Object, projects: Array, current: Object })
const emit = defineEmits(['download', 'changed'])
const selectedId = ref(props.current?.project_id || '')
const action = ref(props.user.role === 'viewer' ? 'formula' : 'report')
const ids = ref('')
const watermark = ref('')
const password = ref('')
const redact = ref(false)
const objectId = ref(props.current?.id || '')
const file = ref()
const schedule = ref('')
const username = ref('')
const memberRole = ref('editor')
const error = ref('')
const receipt = ref(null)
const busy = ref(false)
const scheduleExample = JSON.stringify({
  tasks: [{ task_id: 'task_…', version: 1, duration_minutes: 60, dependencies: [], equipment: 'EIS-01' }],
  availability: ['账户名', 'EIS-01'].map((resource) => ({
    resource, windows: [{ start: '2026-11-26T09:00:00+08:00', end: '2026-11-26T17:00:00+08:00' }],
  })),
  occupied: [],
}, null, 2)

watch(action, () => { error.value = ''; receipt.value = null; password.value = '' })

async function submit() {
  error.value = ''
  receipt.value = null
  busy.value = true
  try {
    if (action.value === 'report' || action.value === 'export') {
      receipt.value = await researchApi.work('reports', {
        project_id: selectedId.value, mode: action.value, watermark: watermark.value, redact: redact.value,
        object_ids: ids.value.split(',').map((value) => value.trim()).filter(Boolean), password: password.value || null,
      })
    } else if (action.value === 'schedule') {
      receipt.value = await researchApi.work('schedules', { ...JSON.parse(schedule.value), project_id: selectedId.value })
    } else if (action.value === 'attach') {
      receipt.value = await researchApi.attachment(objectId.value, file.value)
    } else if (action.value === 'member') {
      receipt.value = await researchApi.member(selectedId.value, { username: username.value, role: memberRole.value || null })
    } else if (action.value === 'advance') {
      const project = props.projects.find((item) => item.id === selectedId.value)
      receipt.value = await researchApi.work('projects/' + project.id + '/advance', { version: project.version, review_id: objectId.value })
    } else {
      receipt.value = await researchApi.formula(objectId.value)
    }
    emit('changed')
  } catch (failure) {
    error.value = requestError(failure)
  } finally {
    busy.value = false
    password.value = ''
  }
}
</script>
