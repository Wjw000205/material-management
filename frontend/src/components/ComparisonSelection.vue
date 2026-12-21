<template>
  <div v-if="items.length" class="rd-row rd-selection" role="group" aria-label="跨页比较选择">
    <span>已选对象</span>
    <el-tag v-for="item in items" :key="item.id" closable :title="item.id" @close="emit('remove', item.id)">
      {{ item.title }} · {{ item.id }}
    </el-tag>
    <el-button link @click="emit('clear')">清空选择</el-button>
  </div>
</template>

<script setup>
defineProps({ items: Array })
const emit = defineEmits(['remove', 'clear'])
</script>

<style scoped>
.rd-selection { margin: 12px 0; align-items: center; }
.rd-selection .el-tag { max-width: 100%; height: auto; min-height: 26px; white-space: normal; overflow-wrap: anywhere; }
</style>
