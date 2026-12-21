<template>
  <section class="rd-workspace" id="screenshot-root">
    <header class="rd-head">
      <div><h1>新材料研发项目智能管理系统软件 V1.0</h1><p>{{ user.name }} · {{ roleLabel }}</p></div>
      <el-button @click="emit('logout')">退出登录</el-button>
    </header>
    <el-tabs v-model="tab">
      <el-tab-pane label="研发对象" name="objects" />
      <el-tab-pane label="数据导入" name="data-import" />
      <el-tab-pane label="任务与评审" name="workflow" />
      <el-tab-pane label="分析与草稿" name="assistant" />
      <el-tab-pane label="项目管理与导出" name="project-admin" />
      <el-tab-pane label="办理历史" name="history" />
    </el-tabs>
    <p v-if="notice" class="rd-notice" role="status">{{ notice }}</p>
    <p v-if="error" class="rd-error" role="alert">{{ error }}</p>

    <template v-if="tab === 'objects'">
      <div class="rd-toolbar">
        <form class="rd-row" @submit.prevent="search">
          <label>项目范围
            <select v-model="projectId" @change="changeProject">
              <option value="">全部可见项目</option>
              <option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option>
            </select>
          </label>
          <label>检索 <input v-model.trim="query" maxlength="120" placeholder="名称、编号或指标" /></label>
          <label>类型
            <select v-model="kind" @change="search">
              <option value="all">全部</option>
              <option v-for="key in lineageKinds" :key="key" :value="key">{{ typeLabels[key] }}</option>
            </select>
          </label>
          <el-button native-type="submit">搜索</el-button>
        </form>
        <el-button v-if="user.role !== 'viewer'" type="primary" @click="showForm('objects')">登记研发对象</el-button>
        <el-button :disabled="selection.length < 2" @click="compare">比较（{{ selection.length }}/4）</el-button>
      </div>
      <ResearchStatistics :project-id="projectId" :kind="kind" :revision="statisticsRevision" />
      <ResearchCreateForm v-if="createMode === 'objects'" :rows="eligibleRows" :preferred="kind"
        :current="profile?.object" @saved="saved" @cancel="createMode = ''" />
      <MaterialComparisonWorkspace v-if="comparison" :comparison="comparison"
        @close="comparison = null" @select-object="openProfile($event.id)" />
      <div v-else class="rd-table">
        <p v-if="!results.length && !materials.state.loading && !materials.state.error">暂无符合条件的研发对象。可从登记项目开始。</p>
        <table v-if="results.length">
          <thead><tr><th>对比</th><th>名称</th><th>类型</th><th>项目阶段</th><th>编号</th></tr></thead>
          <tbody><tr v-for="item in results" :key="item.id">
            <td><input v-model="selection" :value="item.id" :disabled="selection.length >= 4 && !selection.includes(item.id)"
              type="checkbox" :aria-label="'对比 ' + item.title" /></td>
            <td><button class="rd-link" @click="openProfile(item.id)">{{ item.title }}</button></td>
            <td>{{ item.type_label }}</td><td>{{ item.stage }}</td><td><code>{{ item.id }}</code></td>
          </tr></tbody>
        </table>
        <ResearchPager :page="materials.page" :state="materials.state" :load="materials.load" />
      </div>
      <ResearchObjectWorkspace v-if="profile && !comparison" :key="profile.object.id"
        :profile="profile" :loading="false" @select-object="openProfile($event.id)" @navigate="navigate"
        @analyze-gate="tab = 'assistant'" />
      <section v-if="profile && !comparison" class="rd-panel">
        <h2>{{ profile.object.title }} · 当前版本 {{ profile.object.version }}</h2>
        <p v-if="Object.keys(profile.composition).length">配方组成 {{ profile.composition }}</p>
        <p>有效原文件证据 {{ profile.gate_readiness.valid_evidence_ids.length }} 条 · 风险 {{ profile.gate_readiness.risk_status }}</p>
        <details v-if="profile.evidence.some((item) => item.source_file_id)">
          <summary>下载证据原文件</summary>
          <ul><li v-for="item in profile.evidence.filter((item) => item.source_file_id)" :key="item.id">
            <button class="rd-link" @click="emit('download', { upload_id: item.source_file_id })">{{ item.title }}</button>
          </li></ul>
        </details>
        <ul v-if="profile.gate_readiness.targets.length">
          <li v-for="target in profile.gate_readiness.targets" :key="target.name + target.condition + target.unit">
            {{ target.name }} {{ target.unit }}（{{ target.condition || '未指定条件' }}） {{ target.met ? '已达标' : '待达标' }}
          </li>
        </ul>
        <details v-if="!['test', 'characterization'].includes(profile.object.entity_type)" @toggle="showSuggestions">
          <summary>建议关联</summary>
          <p v-if="suggestions?.length === 0">同项目暂无需要确认的近似证据。</p>
          <ul v-if="suggestions?.length">
            <li v-for="item in suggestions" :key="item.id">{{ item.title }} · {{ item.reason }}
              <el-button v-if="user.role !== 'viewer'" size="small" @click="linkEvidence(item)">确认参考引用</el-button>
            </li>
          </ul>
        </details>
        <ul v-if="profile.evidence_links.length">
          <li v-for="link in profile.evidence_links" :key="link.id">{{ link.name }} · 引用 {{ link.data.target_id }}</li>
        </ul>
        <el-button v-if="profile.object.entity_type === 'sample'" @click="tab = 'data-import'">为此样品导入</el-button>
        <el-button @click="tab = 'assistant'">分析当前对象</el-button>
      </section>
    </template>

    <DataImportWorkspace v-else-if="tab === 'data-import'" formal :uploads="uploads" :loading="loadingUploads"
      :uploading="uploading" :error="uploadError" :selected-upload-id="uploadId"
      :sample-id="profile?.object?.entity_type === 'sample' ? profile.object.id : ''"
      @upload="emit('upload', $event)" @refresh="emit('refresh-uploads')" @select="emit('select-upload', $event)"
      @download="emit('download', $event)" @remove="emit('remove', $event)" @imported="imported" />

    <template v-else-if="tab === 'workflow'">
      <div class="rd-row">
        <label>项目
          <select v-model="projectId" @change="changeProject">
            <option value="">全部可见项目</option>
            <option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label>业务类型
          <select v-model="flowKind" @change="loadWorkflow">
            <option v-for="key in workflows" :key="key" :value="key">{{ typeLabels[key] }}</option>
          </select>
        </label>
        <el-button v-if="user.role !== 'viewer' && flowKind !== 'artifact'" @click="showForm('workflow')">新建{{ typeLabels[flowKind] }}</el-button>
      </div>
      <ResearchCreateForm v-if="createMode === 'workflow'" :key="flowKind" :rows="eligibleRows" :preferred="flowKind"
        :current="profile?.object" @saved="saved" @cancel="createMode = ''" />
      <p v-if="!flowRows.length">当前范围暂无记录。</p>
      <article v-for="item in flowRows" :key="item.id" class="rd-panel">
        <div class="rd-row">
          <strong>{{ item.name }}</strong><code>{{ item.id }}</code>
          <span>{{ item.data.status || item.data.approval || '已登记' }}</span>
          <span v-if="item.data.assignee">{{ item.data.assignee }} · {{ item.data.priority }}</span>
          <el-button v-if="canEdit(item)" @click="openEditor(item)">办理</el-button>
        </div>
        <p v-if="item.data.description">{{ item.data.description }}</p>
        <p v-if="item.data.schedule">{{ item.data.schedule.start }} → {{ item.data.schedule.end }} · {{ item.data.schedule.equipment }}</p>
        <ResearchWorkflowActions :item="item" :user="user" @changed="loadWorkflow(flowOffset)"
          @download="emit('download', $event)" />
        <p v-if="item.data.combinations">{{ item.data.combinations.length }} 个可行组合，已分配批次和样品。</p>
        <details v-if="item.data.combinations">
          <summary>查看试验组合</summary>
          <ul><li v-for="combo in item.data.combinations" :key="combo.batch_id">{{ combo.factors }} · {{ combo.batch_id }} / {{ combo.sample_id }}</li></ul>
        </details>
        <form v-if="editing?.id === item.id" class="rd-row" @submit.prevent="applyEdit">
          <label>{{ item.kind === 'review' ? '结论' : '状态' }}
            <select v-model="editStatus" required>
              <option v-for="(label, key) in transitions" :key="key" :value="key">{{ label }}</option>
            </select>
          </label>
          <template v-if="item.kind === 'task'">
            <label>负责人 <input v-model.trim="editAssignee" required /></label>
            <label>优先级 <select v-model="editPriority"><option v-for="(label, key) in priorities" :key="key" :value="key">{{ label }}</option></select></label>
            <label>截止 <input v-model="editDue" type="date" /></label>
          </template>
          <template v-else>
            <label>说明 <input v-model.trim="editReason" required /></label>
            <label v-if="['risk', 'deviation'].includes(item.kind)">证据 ID <input v-model.trim="editEvidence" :required="editStatus === 'closed'" /></label>
          </template>
          <el-button native-type="submit" :loading="working">提交</el-button>
          <el-button @click="editing = null">取消</el-button>
        </form>
      </article>
      <div class="rd-row" v-if="flowOffset || flowRows.length === 30">
        <el-button :disabled="!flowOffset" @click="loadWorkflow(flowOffset - 30)">上一页</el-button>
        <el-button :disabled="flowRows.length < 30" @click="loadWorkflow(flowOffset + 30)">下一页</el-button>
      </div>
    </template>

    <template v-else-if="tab === 'assistant'">
      <form class="rd-form" @submit.prevent="analyze">
        <label>分析或办理对象
          <select v-model="analysisScope">
            <option value="visible">可见记录汇总</option>
            <option v-if="profile" value="object">{{ profile.object.title }}</option>
            <option v-if="selection.length >= 2" value="compare">当前比较的 {{ selection.length }} 个对象</option>
          </select>
        </label>
        <label>后续办理
          <select v-model="agentAction">
            <option value="analyze">保存分析记录</option>
            <option v-if="analysisScope === 'object'" value="task">派发任务草稿</option>
            <option v-if="analysisScope === 'object'" value="review">提交评审草稿</option>
            <option v-if="analysisScope === 'object' && profile?.object.entity_type === 'formula'" value="batch">创建试验批次草稿</option>
            <option v-if="analysisScope === 'object' && profile?.object.entity_type === 'project'" value="update_project">更新项目草稿</option>
            <option v-if="analysisScope === 'visible'" value="new_project">生成立项草稿</option>
          </select>
        </label>
        <label v-if="agentAction === 'batch'">实际制备日期 <input v-model="batchDate" type="date" required /></label>
        <label v-if="agentAction === 'update_project'">更新后的项目说明 <textarea v-model="updateDescription" required /></label>
        <label v-if="agentAction === 'update_project'">完整指标目标（JSON）
          <textarea v-model="updateTargets" required placeholder='[{"name":"电导率","unit":"mS/cm","operator":"ge","value":0.5}]' />
        </label>
        <label>分析问题或办理说明 <textarea v-model.trim="instruction" minlength="2" required /></label>
        <el-button type="primary" native-type="submit" :loading="working">执行分析</el-button>
      </form>
      <article v-if="analysis" class="rd-panel">
        <strong>{{ analysis.answer }}</strong><p>{{ analysis.notice }}</p>
        <ul v-if="analysis.model_analysis?.suggested_actions.length">
          <li v-for="(action, index) in analysis.model_analysis.suggested_actions" :key="index">{{ action }}</li>
        </ul>
        <p v-if="analysis.model_analysis?.limitations.length">{{ analysis.model_analysis.limitations.join('。') }}</p>
        <p>执行模式 {{ analysis.mode }} <span v-if="analysis.model">· {{ analysis.model }}</span></p>
        <details><summary>输入对象与计算结果</summary><pre>{{ JSON.stringify(analysis.data, null, 2) }}</pre></details>
      </article>
      <h2>草稿</h2>
      <p v-if="!draftRows.length">暂无草稿。</p>
      <article v-for="draft in draftRows" :key="draft.draft_id" class="rd-panel rd-row">
        <strong>{{ draft.title }}</strong> <span>{{ draft.status }}</span>
        <code v-if="draft.application?.object_id">{{ draft.application.object_id }}</code>
        <el-button v-if="draft.status === 'pending' && user.role !== 'viewer'" :disabled="working"
          @click="applyDraft(draft, 'confirm')">确认办理</el-button>
        <el-button v-if="draft.status === 'pending' && user.role !== 'viewer'" :disabled="working"
          @click="applyDraft(draft, 'discard')">放弃</el-button>
      </article>
      <div class="rd-row" v-if="draftOffset || draftRows.length === 30">
        <el-button :disabled="!draftOffset" @click="loadDrafts(draftOffset - 30)">上一页</el-button>
        <el-button :disabled="draftRows.length < 30" @click="loadDrafts(draftOffset + 30)">下一页</el-button>
      </div>
    </template>

    <ResearchProjectActions v-else-if="tab === 'project-admin'" :user="user" :projects="projects"
      :current="profile?.object" @download="emit('download', $event)" @changed="refresh" />

    <template v-else>
      <form class="rd-row" @submit.prevent="loadHistory(0)">
        <label>项目范围
          <select v-model="projectId">
            <option value="">全部可见项目</option>
            <option v-for="item in projects" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label>操作者 <input v-model.trim="filters.actor" /></label>
        <label>对象 ID <input v-model.trim="filters.object_id" /></label>
        <label>事件类型 <input v-model.trim="filters.kind" placeholder="如 import" /></label>
        <label>起日（含） <input v-model="filters.since" type="date" /></label>
        <label>止日（不含） <input v-model="filters.until" type="date" /></label>
        <el-button native-type="submit">查询历史</el-button>
      </form>
      <p v-if="!auditRows.length">当前范围暂无办理历史。</p>
      <details v-for="entry in auditRows" :key="entry.id" class="rd-panel">
        <summary>{{ entry.created_at }} · {{ entry.actor === '__legacy__' ? '历史未登记' : entry.actor }} · {{ entry.kind }} · {{ entry.object_id || entry.module_key || entry.id }}</summary>
        <pre>{{ JSON.stringify(entry.data, null, 2) }}</pre>
      </details>
      <div class="rd-row">
        <el-button :disabled="!offset" @click="loadHistory(offset - 30)">上一页</el-button>
        <el-button :disabled="auditRows.length < 30" @click="loadHistory(offset + 30)">下一页</el-button>
      </div>
    </template>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { ElMessageBox } from 'element-plus'
import DataImportWorkspace from './DataImportWorkspace.vue'
import MaterialComparisonWorkspace from './MaterialComparisonWorkspace.vue'
import ResearchCreateForm from './ResearchCreateForm.vue'
import ResearchPager from './ResearchPager.vue'
import { usePagedList } from '../services/pagedList.js'
import ResearchStatistics from './ResearchStatistics.vue'
import ResearchProjectActions from './ResearchProjectActions.vue'
import ResearchWorkflowActions from './ResearchWorkflowActions.vue'
import ResearchObjectWorkspace from './ResearchObjectWorkspace.vue'
import { lineageKinds, priorities, typeLabels } from '../data/researchForms.js'
import { requestError, researchApi } from '../services/researchApi.js'

const props = defineProps({
  user: { type: Object, required: true }, uploads: Array, loadingUploads: Boolean, uploading: Boolean,
  uploadError: String, uploadId: String,
})
const emit = defineEmits(['logout', 'upload', 'refresh-uploads', 'select-upload', 'download', 'remove'])
const workflows = ['task', 'risk', 'deviation', 'risk_assessment', 'review', 'experiment_plan', 'budget_request', 'process_freeze',
  'quality_release', 'sample_package', 'lab_note', 'simulation', 'report_subscription', 'artifact']
const roleLabel = computed(() => ({ admin: '管理员', researcher: '研发工程师', viewer: '只读账户' })[props.user.role])
const initialTab = new URLSearchParams(location.search).get('page')
const tab = ref(['objects', 'data-import', 'workflow', 'assistant', 'project-admin', 'history'].includes(initialTab) ? initialTab : 'objects')
const createMode = ref('')
const kind = ref('all')
const flowKind = ref('task')
const query = ref('')
const projectId = ref('')
const projects = ref([])
const rows = ref([])
const materials = usePagedList(researchApi.search, 50)
const results = computed(() => materials.page.rows)
const statisticsRevision = ref(0)
const profile = ref(null)
const suggestions = ref(null)
const comparison = ref(null)
const selection = ref([])
const flowRows = ref([])
const flowOffset = ref(0)
const auditRows = ref([])
const draftRows = ref([])
const draftOffset = ref(0)
const offset = ref(0)
const filters = reactive({ actor: '', object_id: '', kind: '', since: '', until: '' })
const notice = ref('')
const error = ref('')
const working = ref(false)
const editing = ref(null)
const editStatus = ref('')
const editAssignee = ref('')
const editPriority = ref('')
const editDue = ref('')
const editReason = ref('')
const editEvidence = ref('')
const instruction = ref('')
const analysis = ref(null)
const analysisScope = ref('visible')
const agentAction = ref('analyze')
const batchDate = ref('')
const updateDescription = ref('')
const updateTargets = ref('[]')
const params = computed(() => ({ project_id: projectId.value || undefined }))
const eligibleRows = computed(() => {
  if (!projectId.value) return rows.value
  return rows.value.filter((item) => item.id === projectId.value || item.project_id === projectId.value)
})
const transitions = computed(() => {
  if (editing.value?.kind === 'task') return { open: '待办理', in_progress: '进行中', completed: '已完成', cancelled: '取消' }
  if (editing.value?.kind === 'review') return { approved: '通过', rejected: '退回' }
  return {
    open: { mitigating: '提供处理措施' }, mitigating: { review: '提交复核' },
    review: { mitigating: '退回处理', ...(props.user.role === 'admin' ? { closed: '确认关闭' } : {}) },
  }[editing.value?.data.status] || {}
})

function canEdit(item) {
  if (props.user.role === 'viewer') return false
  if (item.kind === 'review') return item.data.approval === 'pending' && props.user.role === 'admin'
  return !['completed', 'cancelled', 'closed'].includes(item.data.status) && ['task', 'risk', 'deviation'].includes(item.kind)
}

async function safely(callback) {
  error.value = ''
  try { return await callback() }
  catch (failure) { error.value = requestError(failure) }
}

async function allObjects(params) {
  const items = []
  for (let offset = 0; ; offset += 100) {
    const page = await researchApi.objects({ ...params, limit: 100, offset })
    items.push(...page)
    if (page.length < 100) return items
  }
}

function search() {
  comparison.value = null
  return materials.search({ ...params.value, q: query.value, scope: kind.value })
}

async function refresh() {
  await safely(async () => {
    projects.value = await allObjects({ kind: 'project' })
    statisticsRevision.value += 1
    await search()
  })
}

async function showForm(mode) {
  await safely(async () => {
    rows.value = await allObjects(params.value)
    createMode.value = mode
  })
}

async function changeProject() {
  selection.value = []
  comparison.value = null
  profile.value = null
  createMode.value = ''
  if (tab.value === 'workflow') await loadWorkflow()
  else await refresh()
}

async function openProfile(id) {
  await safely(async () => {
    profile.value = await researchApi.profile(id)
    suggestions.value = null
    comparison.value = null
    analysisScope.value = 'object'
    agentAction.value = 'analyze'
    tab.value = 'objects'
  })
}

async function showSuggestions(event) {
  if (event && !event.target.open) return
  const id = profile.value?.object.id
  if (!id) return
  await safely(async () => {
    const items = await researchApi.suggestions(id)
    if (profile.value?.object.id === id) suggestions.value = items
  })
}

async function linkEvidence(item) {
  const parent = profile.value.object.id
  let reason
  try {
    const input = await ElMessageBox.prompt('说明此证据怎样作为参考', '确认关联', {
      inputValidator: (value) => Boolean(value?.trim()) || '请输入引用用途',
    })
    reason = input.value
  } catch {
    return
  }
  await safely(async () => {
    await researchApi.create({ kind: 'evidence_link', name: '参考 ' + item.title.slice(0, 195),
      description: reason, parent_id: parent, target_id: item.id })
    if (profile.value?.object.id === parent) {
      profile.value = await researchApi.profile(parent)
      await showSuggestions()
    }
  })
}

async function compare() {
  await safely(async () => { comparison.value = await researchApi.compare(selection.value) })
}

async function saved(item) {
  createMode.value = ''
  notice.value = '已保存 ' + item.name
  if (item.kind === 'project') projectId.value = item.id
  await refresh()
  if (tab.value === 'workflow') await loadWorkflow()
  else await openProfile(item.id)
}

async function imported(receipt) {
  emit('refresh-uploads')
  notice.value = '测试数据已导入 · ' + receipt.test_id
  await refresh()
  await safely(async () => { profile.value = await researchApi.profile(receipt.mapping.sample_id) })
}

function navigate(module) {
  if (['data-import', 'property-tests'].includes(module)) tab.value = 'data-import'
  else if (['stage-review', 'task-kanban', 'risk-alert'].includes(module)) {
    flowKind.value = { 'stage-review': 'review', 'task-kanban': 'task', 'risk-alert': 'risk' }[module]
    tab.value = 'workflow'
  }
}

async function loadWorkflow(position = 0) {
  if (typeof position !== 'number') position = 0
  await safely(async () => {
    flowRows.value = await researchApi.objects({ ...params.value, kind: flowKind.value, limit: 30, offset: position })
    flowOffset.value = position
  })
}

function openEditor(item) {
  editing.value = item
  editStatus.value = item.kind === 'task' ? item.data.status : Object.keys(transitions.value)[0] || ''
  editAssignee.value = item.data.assignee || ''
  editPriority.value = item.data.priority || 'normal'
  editDue.value = item.data.due_date || ''
  editReason.value = ''
  editEvidence.value = ''
}

async function applyEdit() {
  const item = editing.value
  working.value = true
  await safely(async () => {
    const patch = { version: item.version }
    if (item.kind === 'task') Object.assign(patch, { status: editStatus.value, assignee: editAssignee.value,
      priority: editPriority.value, due_date: editDue.value || null })
    if (['risk', 'deviation'].includes(item.kind)) Object.assign(patch, { status: editStatus.value, measure: editReason.value, evidence_id: editEvidence.value || null })
    if (item.kind === 'review') Object.assign(patch, { decision: editStatus.value, rationale: editReason.value })
    await researchApi.update(item.kind === 'review' ? 'reviews' : item.kind === 'deviation' ? 'risks' : item.kind + 's', item.id, patch)
    editing.value = null
    notice.value = '办理结果已保存'
    await loadWorkflow(flowOffset.value)
    statisticsRevision.value += 1
  })
  working.value = false
}

async function loadDrafts(position = 0) {
  await safely(async () => {
    draftRows.value = await researchApi.drafts({ limit: 30, offset: position })
    draftOffset.value = position
  })
}

async function analyze() {
  working.value = true
  await safely(async () => {
    const context = { module_key: 'overview', instruction: instruction.value, action: agentAction.value }
    if (analysisScope.value === 'object') {
      context.object_id = profile.value.object.id
      context.version = profile.value.object.version
    }
    if (analysisScope.value === 'compare') context.object_ids = selection.value
    if (agentAction.value === 'batch') context.batch_date = batchDate.value
    if (agentAction.value === 'update_project') context.project_update = {
      version: profile.value.object.version, description: updateDescription.value, targets: JSON.parse(updateTargets.value),
    }
    analysis.value = await researchApi.agent(context)
    await loadDrafts()
  })
  working.value = false
}

async function applyDraft(draft, action) {
  working.value = true
  await safely(async () => {
    const receipt = await researchApi.transition(draft.draft_id, action)
    notice.value = receipt.message
    await loadDrafts(draftOffset.value)
    await refresh()
  })
  working.value = false
}

async function loadHistory(position) {
  await safely(async () => {
    const supplied = Object.fromEntries(Object.entries(filters).filter(([, value]) => value))
    auditRows.value = await researchApi.history({ ...params.value, ...supplied, limit: 30, offset: position })
    offset.value = position
  })
}

watch(tab, (key) => {
  error.value = ''
  createMode.value = ''
  if (key === 'data-import') emit('refresh-uploads')
  if (key === 'workflow') loadWorkflow()
  if (key === 'assistant') loadDrafts()
  if (key === 'history') loadHistory(0)
  history.replaceState({}, '', '?page=' + encodeURIComponent(key))
})
watch(analysisScope, () => { agentAction.value = 'analyze' })
onUnmounted(materials.reset)
onMounted(() => {
  refresh()
  if (tab.value === 'data-import') emit('refresh-uploads')
  if (tab.value === 'workflow') loadWorkflow()
  if (tab.value === 'assistant') loadDrafts()
  if (tab.value === 'history') loadHistory(0)
})
</script>

<style>
.rd-workspace { max-width: 1500px; margin: auto; padding: 24px; color: #173a3c; }
.rd-head, .rd-toolbar { display: flex; align-items: center; flex-wrap: wrap; gap: 12px; justify-content: space-between; }
.rd-head h1 { margin: 0; font-size: clamp(20px, 3vw, 32px); color: #183535; }
.rd-head p { margin: 6px 0 16px; }
.rd-row, .rd-form { display: flex; flex-wrap: wrap; align-items: end; gap: 10px; }
.rd-form { padding: 14px; background: #f0f7f6; border: 1px solid #c7d7d7; margin: 12px 0; }
.rd-form label, .rd-row label { display: grid; gap: 4px; }
.rd-form input, .rd-form select, .rd-form textarea, .rd-row input, .rd-row select { border: 1px solid #92a8a8; border-radius: 3px; min-height: 32px; padding: 4px 8px; background: white; max-width: min(100%, 510px); }
.rd-form textarea { min-width: min(290px, 100%); }
.rd-table { overflow-x: auto; }
.rd-table table { width: 100%; border-collapse: collapse; margin: 12px 0; }
.rd-table td, .rd-table th { text-align: left; padding: 8px; border-bottom: 1px solid #c7d7d7; }
.rd-link { padding: 0; border: none; background: none; color: #086e66; cursor: pointer; text-decoration: underline; }
.rd-panel { background: #f7fbfa; border: 1px solid #c7d7d7; margin: 12px 0; padding: 12px; overflow-wrap: anywhere; }
.rd-panel pre { white-space: pre-wrap; overflow-wrap: anywhere; }
.rd-panel summary { cursor: pointer; }
.rd-error { padding: 9px; background: #fff2ef; color: #942b21; }
.rd-notice { padding: 9px; background: #e7f6ed; }
</style>
