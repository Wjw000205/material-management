<template>
  <div class="rd-row" :aria-busy="state.loading">
    <p v-if="state.error" class="rd-error" role="alert">{{ state.error }}</p>
    <span role="status">
      <template v-if="state.loading">正在查询…</template>
      <template v-else-if="page.rows.length">
        第 {{ page.offset + 1 }}–{{ page.offset + page.rows.length }} 条
        <template v-if="page.total != null">，共 {{ page.total }} 条</template>
      </template>
      <template v-else-if="!state.error">{{ empty }}</template>
    </span>
    <template v-if="page.offset || page.more">
      <el-button :disabled="state.loading || !page.offset" @click="load(page.offset - page.size)">上一页</el-button>
      <el-button :disabled="state.loading || !page.more" @click="load(page.offset + page.size)">下一页</el-button>
    </template>
    <el-button v-if="state.error" @click="load(page.offset)">重新加载当前页</el-button>
  </div>
</template>

<script setup>
const props = defineProps({ list: { type: Object, required: true }, empty: String })
const { page, state, load } = props.list
</script>
