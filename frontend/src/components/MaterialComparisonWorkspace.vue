<template>
  <section class="material-comparison-workspace" aria-label="材料对象对比工作台">
    <header class="material-comparison-head">
      <div>
        <span>Material Decision Compare</span>
        <strong>新材料研发对象对比</strong>
        <em>{{ comparison.objects.length }} 个对象 / 研发证据成熟度</em>
      </div>
      <nav aria-label="对比数据视图">
        <button
          v-for="view in views"
          :key="view.key"
          type="button"
          :class="{ active: activeView === view.key }"
          :aria-pressed="activeView === view.key"
          @click="activeView = view.key"
        >
          <el-icon><component :is="view.icon" /></el-icon>
          {{ view.label }}
        </button>
      </nav>
      <button class="material-comparison-close" type="button" title="关闭对象对比" @click="emit('close')">
        <el-icon><Close /></el-icon>
      </button>
    </header>

    <div v-if="activeView === 'scores'" class="material-comparison-view comparison-score-view">
      <nav class="comparison-dimensions" aria-label="比较维度">
        <button
          v-for="dimension in comparison.dimensions"
          :key="dimension.key"
          type="button"
          :class="{ active: selectedDimensionKey === dimension.key }"
          @mouseenter="selectedDimensionKey = dimension.key"
          @focus="selectedDimensionKey = dimension.key"
          @click="selectedDimensionKey = dimension.key"
        >
          <span>{{ dimension.label }}</span>
          <em>权重 {{ dimension.weight }}%</em>
        </button>
      </nav>

      <div class="comparison-score-list">
        <article v-for="item in comparison.objects" :key="item.object.id">
          <span>{{ item.rank.toString().padStart(2, '0') }}</span>
          <div>
            <strong>{{ item.object.title }}</strong>
            <em>{{ item.object.id }} · {{ item.object.stage }} · 覆盖 {{ item.coverage }}%</em>
          </div>
          <i><b :style="{ width: `${item.scores[selectedDimensionKey] ?? 0}%` }"></b></i>
          <strong>{{ item.scores[selectedDimensionKey] ?? '待评估' }}</strong>
          <button type="button" @click="emit('select-object', item.object)">设为当前对象</button>
        </article>
      </div>

      <aside class="comparison-recommendation">
        <span>当前推荐</span>
        <strong>{{ comparison.recommendation.headline }}</strong>
        <p>{{ comparison.recommendation.reason }}</p>
        <em>{{ comparison.recommendation.boundary }}</em>
      </aside>
    </div>

    <div v-else-if="activeView === 'matrix'" class="material-comparison-view comparison-matrix-view">
      <div
        class="comparison-matrix-row comparison-matrix-header"
        :style="{ '--compare-count': comparison.objects.length }"
      >
        <strong>属性口径</strong>
        <strong v-for="item in comparison.objects" :key="item.object.id">{{ item.object.title }}</strong>
      </div>
      <div
        v-for="row in comparison.property_matrix"
        :key="row.label"
        class="comparison-matrix-row"
        :style="{ '--compare-count': comparison.objects.length }"
      >
        <span>{{ row.label }}</span>
        <em v-for="item in comparison.objects" :key="item.object.id">{{ row.values[item.object.id] }}</em>
      </div>
    </div>

    <div v-else class="material-comparison-view comparison-conclusion-view">
      <div class="comparison-ranking">
        <article v-for="item in comparison.objects" :key="item.object.id">
          <span>{{ item.rank }}</span>
          <div>
            <strong>{{ item.object.title }}</strong>
            <em>优势：{{ item.strength.label }} / 待补：{{ item.gap.label }}</em>
          </div>
          <b>{{ item.total_score }}</b>
          <button type="button" @click="emit('select-object', item.object)">设为当前对象</button>
        </article>
      </div>
      <aside>
        <span>决策结论</span>
        <strong>{{ comparison.recommendation.headline }}</strong>
        <p>{{ comparison.recommendation.reason }}</p>
        <em>{{ comparison.recommendation.boundary }}</em>
      </aside>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { Close, Finished, Grid, Histogram } from '@element-plus/icons-vue'

defineProps({
  comparison: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['close', 'select-object'])

const views = [
  { key: 'scores', label: '成熟度评分', icon: Histogram },
  { key: 'matrix', label: '原始属性矩阵', icon: Grid },
  { key: 'conclusion', label: '决策结论', icon: Finished },
]

const activeView = ref('scores')
const selectedDimensionKey = ref('property_coverage')
</script>
