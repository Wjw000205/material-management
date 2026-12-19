<template>
  <details class="rd-panel">
    <summary>研发记录统计</summary>
    <form class="rd-row" @submit.prevent="load">
      <label>创建日期（含） <input v-model="since" type="date" /></label>
      <label>结束日期（不含） <input v-model="until" type="date" /></label>
      <label>状态或审批代码 <input v-model.trim="status" placeholder="如 approved" /></label>
      <el-button native-type="submit" :loading="loading">按条件统计</el-button>
    </form>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-else-if="dirty" role="status">筛选条件已修改，请重新统计。</p>
    <p v-else-if="loading" role="status">正在统计研发记录。</p>
    <template v-if="data">
      <p>{{ data.basis }} · {{ data.total }} 条</p>
      <p v-if="!frequencies.length">当前范围暂无统计记录。</p>
      <ol v-else class="rd-stats-dates">
        <li v-for="[day, count] in frequencies" :key="day">
          <time :datetime="day">{{ day }}</time>
          <meter :value="count" :max="maximum" :aria-label="day + ' ' + count + ' 条记录'">{{ count }}</meter>
          <span>{{ count }}</span>
        </li>
      </ol>
    </template>
  </details>
</template>

<script setup>
import { computed } from 'vue'
import { useResearchStatistics } from '../composables/useResearchStatistics.js'

const props = defineProps({ projectId: String, kind: String, revision: Number })
const { since, until, status, data, error, loading, dirty, load } = useResearchStatistics(props)
const frequencies = computed(() => Object.entries(data.value?.by_date || {}))
const maximum = computed(() => Math.max(1, ...frequencies.value.map(([, count]) => count)))
</script>

<style scoped>
.rd-stats-dates { list-style: none; padding: 0; max-height: 18rem; overflow-y: auto; }
.rd-stats-dates li { display: grid; grid-template-columns: 7rem minmax(5rem, 20rem) 2rem; gap: 8px; margin-block: 4px; }
.rd-stats-dates meter { width: 100%; }
</style>
