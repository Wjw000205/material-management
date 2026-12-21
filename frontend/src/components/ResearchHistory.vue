<template>
  <form class="rd-row" @submit.prevent="search">
    <label>项目范围
      <select v-model="filters.project_id">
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
  <details v-for="entry in historyList.page.rows" :key="entry.id" class="rd-panel">
    <summary>{{ entry.created_at }} · {{ entry.actor === '__legacy__' ? '历史未登记' : entry.actor }} · {{ entry.kind }} · {{ entry.object_id || entry.module_key || entry.id }}</summary>
    <pre>{{ JSON.stringify(entry.data, null, 2) }}</pre>
  </details>

  <ResearchPager :list="historyList" empty="当前范围暂无办理历史。" />
</template>

<script setup>
import { onMounted, onUnmounted, reactive } from 'vue'
import ResearchPager from './ResearchPager.vue'
import { usePagedList, withLookahead } from '../services/pagedList.js'
import { researchApi } from '../services/researchApi.js'

const props = defineProps({ projects: Array, initialProject: String })
const filters = reactive({ project_id: props.initialProject, actor: '', object_id: '', kind: '', since: '', until: '' })
const historyList = usePagedList(withLookahead(researchApi.history))

function search() {
  historyList.search(Object.fromEntries(Object.entries(filters).filter(([, value]) => value)))
}

onMounted(search)
onUnmounted(historyList.reset)
</script>
