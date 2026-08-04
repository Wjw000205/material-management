<template>
  <section class="material-lifecycle-rail" :style="{ '--workflow-accent': module.accent }">
    <div class="workflow-identity">
      <el-icon><Connection /></el-icon>
      <span>
        <em>INTELLIGENT R&amp;D</em>
        <strong>{{ workflow.label }}</strong>
      </span>
    </div>

    <nav class="workflow-stages" :aria-label="workflow.label">
      <button
        v-for="stage in workflow.stages"
        :key="`${stage.order}-${stage.key}`"
        type="button"
        :class="{ active: stage.active }"
        :aria-current="stage.active ? 'step' : undefined"
        :title="stage.active ? `AI研判当前环节：${module.title}` : `进入${stage.label}`"
        @click="openStage(stage)"
      >
        <span>{{ String(stage.order).padStart(2, '0') }}</span>
        <span>
          <em>{{ stage.active ? `${stage.phase} · AI研判` : stage.phase }}</em>
          <strong>{{ stage.label }}</strong>
        </span>
        <el-icon v-if="stage.order < workflow.stages.length"><ArrowRight /></el-icon>
      </button>
    </nav>

    <div class="workflow-current">
      <span>当前研发环节 {{ workflow.activeIndex + 1 }}/{{ workflow.stages.length }}</span>
      <strong>{{ module.title }}</strong>
      <em>{{ context ? `${context.id} · ${context.stage}` : '上下游项目与材料证据已关联' }}</em>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { ArrowRight, Connection } from '@element-plus/icons-vue'
import { materialWorkflowFor } from '../data/materialWorkflows.js'

const props = defineProps({
  module: {
    type: Object,
    required: true,
  },
  model: {
    type: Object,
    default: () => ({}),
  },
  context: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['navigate', 'analyze'])
const workflow = computed(() => materialWorkflowFor(props.module, props.model))

function openStage(stage) {
  if (stage.active) {
    emit('analyze', {
      ...stage,
      workflow: workflow.value.label,
      stages: workflow.value.stages.map((item) => ({
        phase: item.phase,
        label: item.label,
        key: item.key,
      })),
    })
    return
  }
  if (stage.key) emit('navigate', stage.key)
}
</script>

<style scoped>
.material-lifecycle-rail {
  min-height: 58px;
  display: grid;
  grid-template-columns: 188px minmax(560px, 1fr) 242px;
  align-items: stretch;
  color: #173451;
  background: #f7fafb;
  border-top: 1px solid #d8e2e7;
  border-bottom: 1px solid #cbd8de;
}

.workflow-identity {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 14px 8px 22px;
  border-right: 1px solid #d8e2e7;
}

.workflow-identity > .el-icon {
  width: 30px;
  height: 30px;
  color: #087f75;
  font-size: 19px;
  border: 1px solid rgba(8, 127, 117, 0.35);
  background: rgba(8, 127, 117, 0.06);
}

.workflow-identity > span,
.workflow-current,
.workflow-stages button > span:nth-child(2) {
  min-width: 0;
  display: grid;
}

.workflow-identity em {
  color: #5f788a;
  font-size: 9px;
  font-style: normal;
  line-height: 1.2;
}

.workflow-identity strong {
  margin-top: 2px;
  font-size: 13px;
  line-height: 1.25;
  white-space: nowrap;
}

.workflow-stages {
  min-width: 0;
  display: grid;
  grid-template-columns: repeat(5, minmax(112px, 1fr));
}

.workflow-stages button {
  min-width: 0;
  position: relative;
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr) 12px;
  align-items: center;
  gap: 7px;
  padding: 7px 8px;
  border: 0;
  border-right: 1px solid #d8e2e7;
  border-bottom: 3px solid transparent;
  background: transparent;
  color: #426176;
  text-align: left;
  cursor: pointer;
  transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease;
}

.workflow-stages button:hover,
.workflow-stages button:focus-visible {
  color: #075f59;
  background: #edf7f5;
  outline: 0;
}

.workflow-stages button.active {
  color: #0c4f4a;
  border-bottom-color: var(--workflow-accent, #14998d);
  background: linear-gradient(180deg, #f5fbfa, #e8f4f2);
  cursor: default;
}

.workflow-stages button > span:first-child {
  color: #76909f;
  font-size: 10px;
  font-variant-numeric: tabular-nums;
}

.workflow-stages button.active > span:first-child {
  color: var(--workflow-accent, #14998d);
  font-weight: 700;
}

.workflow-stages button em {
  overflow: hidden;
  color: #6c8493;
  font-size: 10px;
  font-style: normal;
  line-height: 1.2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.workflow-stages button strong {
  overflow: hidden;
  margin-top: 2px;
  font-size: 12px;
  line-height: 1.2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.workflow-stages button .el-icon {
  color: #a6b7c1;
  font-size: 11px;
}

.workflow-current {
  align-content: center;
  padding: 7px 16px;
  background: #eef4f6;
}

.workflow-current span,
.workflow-current em {
  overflow: hidden;
  color: #617c8c;
  font-size: 10px;
  font-style: normal;
  line-height: 1.25;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.workflow-current strong {
  overflow: hidden;
  margin: 2px 0;
  color: #173451;
  font-size: 12px;
  line-height: 1.25;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 1320px) {
  .material-lifecycle-rail {
    grid-template-columns: 168px minmax(520px, 1fr);
  }

  .workflow-current {
    display: none;
  }
}

@media (max-width: 900px) {
  .material-lifecycle-rail {
    display: block;
  }

  .workflow-identity {
    min-height: 44px;
    padding-left: 14px;
    border-right: 0;
    border-bottom: 1px solid #d8e2e7;
  }

  .workflow-stages {
    overflow-x: auto;
    grid-template-columns: repeat(5, minmax(132px, 1fr));
  }
}
</style>
