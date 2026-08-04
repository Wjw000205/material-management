<template>
  <section
    ref="rootRef"
    class="ai-direct-result"
    :class="{ compact }"
    aria-live="polite"
    :aria-busy="loading"
  >
    <div v-if="loading" class="ai-result-loading">
      <div class="ai-result-loading-head">
        <el-icon class="is-loading"><Loading /></el-icon>
        <div>
          <strong>AI正在分析当前页面</strong>
          <span>完成后将在这里直接展示结论和可执行内容</span>
        </div>
      </div>
      <div class="ai-result-loading-steps" aria-hidden="true">
        <span>读取页面数据</span>
        <span>生成分析结论</span>
        <span>整理执行建议</span>
      </div>
    </div>

    <template v-else>
      <header class="ai-direct-head">
        <div class="ai-result-heading">
          <span class="ai-status-mark"><el-icon><CircleCheck /></el-icon></span>
          <div>
            <span>AI分析结果</span>
            <strong>{{ status }}</strong>
          </div>
        </div>
        <span class="ai-result-status">{{ outputLabel }}</span>
      </header>

      <div class="ai-direct-answer">
        <span>关键结论</span>
        <h3>{{ answer }}</h3>
      </div>

      <div class="ai-result-facts">
        <div>
          <span>处理方式</span>
          <strong>{{ toolLabel }}</strong>
        </div>
        <div>
          <span>结果类型</span>
          <strong>{{ outputLabel }}</strong>
        </div>
        <div>
          <span>结果去向</span>
          <strong>{{ destination }}</strong>
        </div>
      </div>

      <div v-if="$slots.visual" class="ai-result-visual">
        <slot name="visual" />
      </div>

      <div v-if="$slots.content" class="ai-result-content">
        <slot name="content" />
      </div>

      <nav v-if="links.length" class="ai-result-links" aria-label="相关页面">
        <span>继续处理</span>
        <button v-for="link in links" :key="`${link.module_key}-${link.label}`" type="button" @click="$emit('navigate', link.module_key)">
          {{ link.label }}
          <el-icon><ArrowRight /></el-icon>
        </button>
      </nav>

      <p v-if="notice" class="ai-result-notice">{{ notice }}</p>

      <div v-if="hasTechnicalData" class="ai-result-details">
        <button type="button" :aria-expanded="detailsOpen" @click="$emit('toggle-details')">
          <el-icon><component :is="detailsOpen ? Hide : View" /></el-icon>
          {{ detailsOpen ? '收起技术详情' : '查看技术详情' }}
        </button>
        <pre v-if="detailsOpen">{{ technicalData }}</pre>
      </div>
    </template>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue'
import { ArrowRight, CircleCheck, Hide, Loading, View } from '@element-plus/icons-vue'

const props = defineProps({
  loading: Boolean,
  compact: Boolean,
  status: {
    type: String,
    default: '已完成',
  },
  answer: {
    type: String,
    default: '等待AI分析结果。',
  },
  toolLabel: {
    type: String,
    default: '智能分析',
  },
  outputLabel: {
    type: String,
    default: '分析结论',
  },
  destination: {
    type: String,
    default: '当前页面',
  },
  notice: {
    type: String,
    default: '',
  },
  technicalData: {
    type: String,
    default: '',
  },
  detailsOpen: Boolean,
  links: {
    type: Array,
    default: () => [],
  },
})

defineEmits(['toggle-details', 'navigate'])

const rootRef = ref(null)
const hasTechnicalData = computed(() => {
  const value = props.technicalData.trim()
  return Boolean(value && value !== '{}' && value !== 'null')
})

function scrollIntoView() {
  rootRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

defineExpose({ scrollIntoView })
</script>

<style scoped>
.ai-direct-result {
  color: #17201f;
  background: #fff;
  border-top: 1px solid #b8c2bd;
  border-bottom: 1px solid #d4dad7;
}

.ai-direct-result.compact {
  margin-top: 14px;
  background: transparent;
}

.ai-direct-head,
.ai-result-heading,
.ai-result-loading-head,
.ai-result-links,
.ai-result-details > button {
  display: flex;
  align-items: center;
}

.ai-direct-head {
  justify-content: space-between;
  gap: 16px;
  padding: 15px 0 12px;
}

.ai-result-heading,
.ai-result-loading-head {
  gap: 10px;
}

.ai-result-heading > div,
.ai-result-loading-head > div {
  display: grid;
  gap: 2px;
}

.ai-result-heading span:not(.ai-status-mark),
.ai-result-loading-head span,
.ai-direct-answer > span,
.ai-result-facts span,
.ai-result-links > span {
  color: #66726f;
  font-size: 12px;
}

.ai-result-heading strong,
.ai-result-loading-head strong {
  font-size: 15px;
}

.ai-status-mark {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  color: #fff;
  background: #147d72;
  border-radius: 3px;
}

.ai-result-status {
  padding: 4px 8px;
  color: #147d72;
  background: #e7f2ef;
  border-radius: 2px;
  font-size: 12px;
  font-weight: 700;
}

.ai-direct-answer {
  padding: 12px 0 16px;
}

.ai-direct-answer h3 {
  margin: 6px 0 0;
  max-width: 920px;
  font-size: 18px;
  line-height: 1.55;
  letter-spacing: 0;
}

.ai-result-facts,
.ai-result-loading-steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid #d4dad7;
  border-bottom: 1px solid #d4dad7;
}

.ai-result-facts > div {
  min-width: 0;
  padding: 11px 14px;
  border-right: 1px solid #d4dad7;
}

.ai-result-facts > div:first-child {
  padding-left: 0;
}

.ai-result-facts > div:last-child {
  border-right: 0;
}

.ai-result-facts strong,
.ai-result-facts span {
  display: block;
}

.ai-result-facts strong {
  margin-top: 4px;
  overflow-wrap: anywhere;
  font-size: 13px;
}

.ai-result-visual,
.ai-result-content {
  padding-top: 16px;
}

.ai-result-links {
  flex-wrap: wrap;
  gap: 8px;
  padding: 14px 0;
  border-top: 1px solid #d4dad7;
}

.ai-result-links > span {
  margin-right: 4px;
}

.ai-result-links button,
.ai-result-details > button {
  gap: 5px;
  border: 0;
  border-bottom: 1px solid #92aaa3;
  border-radius: 0;
  padding: 5px 2px;
  color: #175f58;
  background: transparent;
  cursor: pointer;
}

.ai-result-notice {
  margin: 0;
  padding: 10px 12px;
  border-left: 3px solid #b7791f;
  color: #664a1c;
  background: #fbf6e9;
  font-size: 13px;
  line-height: 1.5;
}

.ai-result-details {
  padding: 12px 0 15px;
}

.ai-result-details pre {
  max-height: 220px;
  margin: 10px 0 0;
  padding: 12px 14px;
  overflow: auto;
  border-left: 3px solid #66726f;
  color: #d8e2df;
  background: #17201f;
  font: 12px/1.6 Consolas, monospace;
  white-space: pre-wrap;
}

.ai-result-loading {
  padding: 18px 0;
}

.ai-result-loading-head .el-icon {
  width: 30px;
  height: 30px;
  color: #147d72;
  font-size: 22px;
}

.ai-result-loading-steps {
  margin-top: 16px;
}

.ai-result-loading-steps span {
  padding: 12px 14px;
  border-right: 1px solid #d4dad7;
  color: #52605c;
  font-size: 13px;
}

.ai-result-loading-steps span::before {
  content: '';
  display: inline-block;
  width: 7px;
  height: 7px;
  margin-right: 7px;
  background: #147d72;
}

@media (max-width: 720px) {
  .ai-direct-head {
    align-items: flex-start;
  }

  .ai-result-facts,
  .ai-result-loading-steps {
    grid-template-columns: 1fr;
  }

  .ai-result-facts > div,
  .ai-result-facts > div:first-child,
  .ai-result-loading-steps span {
    padding-inline: 0;
    border-right: 0;
    border-bottom: 1px solid #d4dad7;
  }
}
</style>
