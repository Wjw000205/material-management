<template>
  <section class="research-object-workspace" aria-label="当前研发对象工作台">
    <header class="research-object-workspace-head">
      <div>
        <span>对象级研发视图</span>
        <strong>{{ profile?.object?.title || '正在读取材料谱系' }}</strong>
        <em v-if="profile">
          {{ profile.summary.related_count }} 个关联对象 / {{ profile.summary.evidence_count }} 条证据
          <span v-if="!profile.object.project_id"> / 五元关联 {{ profile.summary.relationship_completeness || 0 }}%</span>
        </em>
      </div>
      <nav aria-label="研发对象数据视图">
        <button
          v-for="view in availableViews"
          :key="view.key"
          type="button"
          :class="{ active: activeView === view.key }"
          :aria-pressed="activeView === view.key"
          @click="activeView = view.key"
        >
          <el-icon><component :is="view.icon" /></el-icon>
          <span>{{ view.label }}</span>
        </button>
      </nav>
    </header>

    <div v-if="loading" class="research-object-loading" aria-live="polite">
      <i v-for="index in 5" :key="index"></i>
      <span>正在聚合材料、样品、批次与测试证据</span>
    </div>

    <template v-else-if="profile">
      <div v-if="activeView === 'lineage'" class="research-object-view lineage-view">
        <div class="research-lineage-track" :style="{ '--lineage-count': String(profile.lineage.length) }">
          <button
            v-for="stage in profile.lineage"
            :key="stage.key"
            type="button"
            :class="{
              active: selectedLineageKey === stage.key,
              empty: !stage.items.length,
              risk: stage.status === '需复核',
            }"
            :title="lineageTitle(stage)"
            @mouseenter="selectLineageStage(stage)"
            @focus="selectLineageStage(stage)"
            @click="selectLineageStage(stage)"
          >
            <small>{{ stage.label }}</small>
            <strong>{{ stage.items[0]?.title || '待关联对象' }}</strong>
            <em>{{ stage.status }} · {{ stage.items.length }}</em>
            <i aria-hidden="true"></i>
          </button>
        </div>

        <aside class="research-object-detail">
          <template v-if="selectedLineageItem">
            <span>{{ selectedLineageItem.type_label }} / {{ selectedLineageItem.id }}</span>
            <strong>{{ selectedLineageItem.title }}</strong>
            <p>{{ selectedLineageItem.description }}</p>
            <nav v-if="selectedLineageStage?.items?.length > 1" class="research-related-choices">
              <button
                v-for="item in selectedLineageStage.items.slice(0, lineageLimit)"
                :key="item.id"
                type="button"
                :class="{ active: selectedLineageItem.id === item.id }"
                @click="selectedLineageItemId = item.id"
              >
                {{ item.id }}
              </button>
              <button v-if="selectedLineageStage.items.length > lineageLimit" type="button" @click="lineageLimit += 20">显示更多</button>
            </nav>
            <div class="research-object-detail-actions">
              <button type="button" @click="selectObject(selectedLineageItem)">设为当前对象</button>
              <button class="research-object-route" type="button" @click="navigateTo(selectedLineageItem.module_key)">
                进入{{ selectedLineageItem.type_label }}页面
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
          </template>
          <template v-else>
            <span>{{ selectedLineageStage?.label }}</span>
            <strong>尚未建立关联对象</strong>
            <p>可进入对应业务页面补齐对象编号与谱系关系。</p>
            <button class="research-object-route" type="button" @click="navigateTo(selectedLineageStage?.module_key)">
              前往补齐
              <el-icon><ArrowRight /></el-icon>
            </button>
          </template>
        </aside>
      </div>

      <div v-else-if="activeView === 'properties'" class="research-object-view properties-view">
        <div class="research-property-list">
          <button
            v-for="metric in profile.properties"
            :key="metric.key"
            type="button"
            :class="{ active: selectedPropertyKey === metric.key }"
            :title="`${metric.raw} · ${metric.source_title}`"
            @mouseenter="selectedPropertyKey = metric.key"
            @focus="selectedPropertyKey = metric.key"
            @click="selectedPropertyKey = metric.key"
          >
            <span>{{ metric.label }}</span>
            <strong>{{ metric.raw }}</strong>
            <i><em :style="{ width: `${metric.progress}%` }"></em></i>
          </button>
        </div>

        <aside v-if="selectedProperty" class="research-property-focus">
          <span>性能来源 / {{ selectedProperty.source_id }}</span>
          <strong>{{ selectedProperty.raw }}</strong>
          <p>{{ selectedProperty.source_title }} · {{ selectedProperty.status }}</p>
          <div>
            <i :style="{ '--property-progress': `${selectedProperty.progress}%` }"></i>
            <em>{{ selectedProperty.progress }}% 证据覆盖</em>
          </div>
          <div class="research-object-detail-actions">
            <button type="button" @click="selectObjectById(selectedProperty.source_id)">设为当前对象</button>
            <button class="research-object-route" type="button" @click="navigateTo(selectedProperty.module_key)">
              查看来源记录
              <el-icon><ArrowRight /></el-icon>
            </button>
          </div>
        </aside>
      </div>

      <div v-else-if="activeView === 'relationships'" class="research-object-view relationships-view">
        <div class="material-relationship-chain" aria-label="材料五元关联链">
          <button
            v-for="(relationship, index) in profile.relationships"
            :key="relationship.key"
            type="button"
            :class="{
              active: selectedRelationshipKey === relationship.key,
              risk: relationship.status === '需复核',
              missing: relationship.status === '待补齐',
            }"
            :aria-pressed="selectedRelationshipKey === relationship.key"
            @mouseenter="selectedRelationshipKey = relationship.key"
            @focus="selectedRelationshipKey = relationship.key"
            @click="selectedRelationshipKey = relationship.key"
          >
            <span>{{ String(index + 1).padStart(2, '0') }}</span>
            <small>{{ relationship.label }}</small>
            <strong>{{ relationship.value }}</strong>
            <em>{{ relationship.status }} · {{ relationship.coverage }}%</em>
            <i aria-hidden="true"><b :style="{ width: `${relationship.coverage}%` }"></b></i>
          </button>
        </div>

        <aside v-if="selectedRelationship" class="material-relationship-inspector">
          <span>{{ selectedRelationship.label }} / {{ selectedRelationship.source_id }}</span>
          <strong>{{ selectedRelationship.value }}</strong>
          <p>{{ selectedRelationship.summary }}</p>
          <div class="material-relationship-reasoning">
            <small>上下游关联</small>
            <em>{{ selectedRelationship.relation }}</em>
          </div>
          <div class="material-relationship-coverage">
            <span><i :style="{ width: `${selectedRelationship.coverage}%` }"></i></span>
            <em>关联覆盖 {{ selectedRelationship.coverage }}%</em>
          </div>
          <small class="material-relationship-evidence">
            证据：{{ selectedRelationship.evidence_ids?.join(' · ') || '待补来源记录' }}
          </small>
          <div class="research-object-detail-actions">
            <button type="button" @click="emit('analyze', selectedRelationship)">AI关联研判</button>
            <button class="research-object-route" type="button" @click="navigateTo(selectedRelationship.module_key)">
              打开来源记录
              <el-icon><ArrowRight /></el-icon>
            </button>
          </div>
        </aside>
      </div>

      <div v-else-if="activeView === 'gate'" class="research-object-view gate-readiness-view">
        <div class="material-gate-criteria">
          <header>
            <span>{{ profile.gate_readiness.gate }}</span>
            <strong>{{ profile.gate_readiness.passed_count }}/{{ profile.gate_readiness.criteria_count }} 项达到覆盖门槛</strong>
            <em>{{ profile.gate_readiness.stage }} → {{ profile.gate_readiness.next_stage }}</em>
          </header>
          <button
            v-for="criterion in profile.gate_readiness.criteria"
            :key="criterion.key"
            type="button"
            :class="{
              active: selectedGateCriterionKey === criterion.key,
              passed: criterion.passed,
              review: criterion.status === '需复核',
            }"
            :aria-pressed="selectedGateCriterionKey === criterion.key"
            @mouseenter="selectedGateCriterionKey = criterion.key"
            @focus="selectedGateCriterionKey = criterion.key"
            @click="selectedGateCriterionKey = criterion.key"
          >
            <span>{{ criterion.label }}</span>
            <strong>{{ criterion.coverage }}%</strong>
            <em>门槛 {{ criterion.threshold }}%</em>
            <small>{{ criterion.status }}</small>
            <i aria-hidden="true">
              <b :style="{ width: `${criterion.coverage}%` }"></b>
              <u :style="{ left: `${criterion.threshold}%` }"></u>
            </i>
          </button>
        </div>

        <aside class="material-gate-inspector">
          <span>阶段门就绪度 / {{ profile.gate_readiness.project_id || profile.object.id }}</span>
          <div class="material-gate-score">
            <strong>{{ profile.gate_readiness.score }}</strong>
            <em>/100</em>
            <b :class="`verdict-${profile.gate_readiness.verdict}`">{{ profile.gate_readiness.verdict }}</b>
          </div>
          <p>{{ profile.gate_readiness.next_action }}</p>
          <dl v-if="selectedGateCriterion">
            <div>
              <dt>当前维度</dt>
              <dd>{{ selectedGateCriterion.label }} · {{ selectedGateCriterion.coverage }}%</dd>
            </div>
            <div>
              <dt>准入门槛</dt>
              <dd>{{ selectedGateCriterion.threshold }}% · {{ selectedGateCriterion.passed ? '覆盖达标' : '覆盖不足' }}</dd>
            </div>
            <div>
              <dt>来源记录</dt>
              <dd>{{ selectedGateCriterion.source_title }}</dd>
            </div>
          </dl>
          <div class="material-gate-blockers">
            <small>未决项</small>
            <em v-for="item in profile.gate_readiness.blocking_items" :key="item">{{ item }}</em>
            <em v-if="!profile.gate_readiness.blocking_items.length">无阻断项，可进入签审。</em>
          </div>
          <div class="research-object-detail-actions">
            <button type="button" @click="emit('analyze-gate', profile.gate_readiness)">AI门禁研判</button>
            <button
              v-if="stageGateAction"
              class="research-object-route"
              type="button"
              @click="emit('action', stageGateAction)"
            >
              提交评审包
              <el-icon><ArrowRight /></el-icon>
            </button>
          </div>
        </aside>
      </div>

      <div v-else-if="activeView === 'evidence'" class="research-object-view evidence-view">
        <div class="research-evidence-list">
          <button
            v-for="evidence in profile.evidence"
            :key="evidence.id"
            type="button"
            :class="{ active: selectedEvidenceId === evidence.id, risk: evidence.quality === '风险关注' }"
            @mouseenter="selectedEvidenceId = evidence.id"
            @focus="selectedEvidenceId = evidence.id"
            @click="selectedEvidenceId = evidence.id"
          >
            <span>{{ evidence.evidence_level }}</span>
            <strong>{{ evidence.title }}</strong>
            <em>{{ evidence.status }}</em>
            <small>{{ evidence.id }}</small>
          </button>
        </div>

        <aside v-if="selectedEvidence" class="research-evidence-detail">
          <span>{{ selectedEvidence.type_label }} / 证据等级 {{ selectedEvidence.evidence_level }}</span>
          <strong>{{ selectedEvidence.title }}</strong>
          <p>{{ selectedEvidence.description }}</p>
          <div>
            <em v-for="metric in selectedEvidence.metrics" :key="metric">{{ metric }}</em>
          </div>
          <div class="research-object-detail-actions">
            <button type="button" @click="selectObject(selectedEvidence)">设为当前对象</button>
            <button class="research-object-route" type="button" @click="navigateTo(selectedEvidence.module_key)">
              打开证据记录
              <el-icon><ArrowRight /></el-icon>
            </button>
          </div>
        </aside>
      </div>

      <footer class="research-object-decision">
        <span>对象决策</span>
        <strong>{{ profile.decision.headline }}</strong>
        <p>{{ profile.decision.next_action }}</p>
        <em>
          完整度 {{ profile.summary.completeness }}%
          <span v-if="!profile.object.project_id"> / 五元关联 {{ profile.summary.relationship_completeness || 0 }}%</span>
          / 评审 {{ profile.summary.gate_score || 0 }}分
        </em>
        <nav class="research-object-actions" aria-label="对象快捷办理">
          <button
            v-for="action in profile.actions"
            :key="action.key"
            type="button"
            :class="`tone-${action.tone}`"
            @click="emit('action', action)"
          >
            {{ action.label }}
          </button>
        </nav>
      </footer>
    </template>
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { ArrowRight, Connection, DocumentChecked, Finished, Share, TrendCharts } from '@element-plus/icons-vue'

const props = defineProps({
  profile: {
    type: Object,
    default: null,
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['navigate', 'select-object', 'action', 'analyze', 'analyze-gate'])

const views = [
  { key: 'lineage', label: '材料谱系', icon: Connection },
  { key: 'properties', label: '性能窗口', icon: TrendCharts },
  { key: 'relationships', label: '五元关联', icon: Share },
  { key: 'gate', label: '阶段门', icon: Finished },
  { key: 'evidence', label: '证据链', icon: DocumentChecked },
]

const availableViews = computed(() => props.profile?.object?.project_id
  ? views.filter((view) => view.key !== 'relationships') : views)
const lineageLimit = ref(20)
const activeView = ref('lineage')
const selectedLineageKey = ref('material')
const selectedLineageItemId = ref('')
watch(selectedLineageKey, () => { lineageLimit.value = 20 })
const selectedPropertyKey = ref('')
const selectedRelationshipKey = ref('composition')
const selectedGateCriterionKey = ref('composition')
const selectedEvidenceId = ref('')

const selectedLineageStage = computed(() => {
  return props.profile?.lineage?.find((stage) => stage.key === selectedLineageKey.value) || props.profile?.lineage?.[0]
})

const selectedLineageItem = computed(() => {
  const items = selectedLineageStage.value?.items || []
  return items.find((item) => item.id === selectedLineageItemId.value) || items[0] || null
})

const selectedProperty = computed(() => {
  return props.profile?.properties?.find((metric) => metric.key === selectedPropertyKey.value) || props.profile?.properties?.[0] || null
})

const selectedRelationship = computed(() => {
  return (
    props.profile?.relationships?.find((item) => item.key === selectedRelationshipKey.value) ||
    props.profile?.relationships?.[0] ||
    null
  )
})

const selectedGateCriterion = computed(() => {
  return (
    props.profile?.gate_readiness?.criteria?.find((item) => item.key === selectedGateCriterionKey.value) ||
    props.profile?.gate_readiness?.criteria?.[0] ||
    null
  )
})

const stageGateAction = computed(() => {
  return props.profile?.actions?.find((action) => action.key === 'stage_gate') || null
})

const selectedEvidence = computed(() => {
  return props.profile?.evidence?.find((item) => item.id === selectedEvidenceId.value) || props.profile?.evidence?.[0] || null
})

watch(
  () => props.profile?.object?.id,
  () => {
    activeView.value = 'lineage'
    selectedLineageKey.value = props.profile?.object?.entity_type || 'material'
    selectedLineageItemId.value = props.profile?.object?.id || ''
    selectedPropertyKey.value = props.profile?.properties?.[0]?.key || ''
    selectedRelationshipKey.value = props.profile?.relationships?.[0]?.key || 'composition'
    selectedGateCriterionKey.value = props.profile?.gate_readiness?.criteria?.[0]?.key || 'composition'
    selectedEvidenceId.value = props.profile?.evidence?.[0]?.id || ''
  },
  { immediate: true },
)

function selectLineageStage(stage) {
  selectedLineageKey.value = stage.key
  selectedLineageItemId.value = stage.items?.[0]?.id || ''
}

function lineageTitle(stage) {
  if (!stage.items?.length) return `${stage.label}：待关联`
  return `${stage.label}：${stage.items.map((item) => item.title).join(' / ')}`
}

function navigateTo(moduleKey) {
  if (moduleKey) emit('navigate', moduleKey)
}

function selectObject(entity) {
  if (entity?.id) emit('select-object', entity)
}

function selectObjectById(objectId) {
  const entity = props.profile?.lineage?.flatMap((stage) => stage.items || []).find((item) => item.id === objectId)
  selectObject(entity)
}
</script>
