<template>
  <section class="research-context-bar" aria-label="当前研发对象">
    <div class="research-context-identity">
      <span class="research-context-icon"><el-icon><Connection /></el-icon></span>
      <div>
        <span
          :class="compatibility ? `compatibility-${compatibility.status}` : ''"
          :title="compatibility?.detail"
        >
          {{ context.type_label }}<template v-if="compatibility"> · {{ compatibility.label }}</template>
        </span>
        <strong>{{ context.title }}</strong>
        <em>{{ context.id }}</em>
      </div>
    </div>

    <div class="research-context-meta">
      <span><em>材料体系</em><strong>{{ context.family }}</strong></span>
      <span><em>研发阶段</em><strong>{{ context.stage }}</strong></span>
      <span><em>当前状态</em><strong>{{ context.status }}</strong></span>
    </div>

    <nav class="research-context-routes" aria-label="材料谱系页面">
      <button
        class="research-context-toggle"
        type="button"
        :class="{ active: expanded }"
        :aria-pressed="expanded"
        :title="expanded ? '收起研发对象详情' : '展开研发对象详情'"
        @click="$emit('toggle')"
      >
        <el-icon><View /></el-icon>
      </button>
      <button
        v-if="compatibility?.status === 'review'"
        class="research-context-resolve"
        type="button"
        :title="compatibility.detail"
        @click="$emit('resolve', compatibility)"
      >
        {{ compatibility.actionLabel }}
      </button>
      <button
        v-for="route in routes"
        :key="route.key"
        type="button"
        :class="{ active: route.key === activeKey }"
        :aria-pressed="route.key === activeKey"
        @click="$emit('navigate', route.key)"
      >
        {{ route.label }}
      </button>
    </nav>

    <button class="research-context-clear" type="button" title="清除当前研发对象" @click="$emit('clear')">
      <el-icon><Close /></el-icon>
    </button>
  </section>
</template>

<script setup>
import { Close, Connection, View } from '@element-plus/icons-vue'

defineProps({
  context: {
    type: Object,
    required: true,
  },
  routes: {
    type: Array,
    default: () => [],
  },
  activeKey: {
    type: String,
    required: true,
  },
  compatibility: {
    type: Object,
    default: null,
  },
  expanded: {
    type: Boolean,
    default: false,
  },
})

defineEmits(['navigate', 'clear', 'resolve', 'toggle'])
</script>
