<template>
  <section class="material-upload-workbench">
    <header class="upload-workbench-head">
      <div>
        <span>DATA INGESTION · MATERIAL TRACEABILITY</span>
        <strong>材料测试数据上传与可视化</strong>
        <p>原文件持久化保存，解析字段与材料对象、样品和设备记录共同入库。</p>
      </div>
      <dl>
        <div><dt>已存文件</dt><dd>{{ uploads.length }}</dd></div>
        <div><dt>解析数据</dt><dd>{{ totalRows }}</dd></div>
        <div><dt>当前状态</dt><dd>{{ uploading ? '上传中' : '在线' }}</dd></div>
      </dl>
    </header>

    <div class="upload-ingestion-band">
      <input
        ref="fileInput"
        class="upload-file-input"
        type="file"
        accept=".csv,.tsv,.txt,text/csv,text/tab-separated-values,text/plain"
        @change="handleFileInput"
      />
      <button
        type="button"
        class="upload-drop-zone"
        :class="{ active: dragActive, ready: selectedFile }"
        @click="openFileDialog"
        @dragenter.prevent="dragActive = true"
        @dragover.prevent="dragActive = true"
        @dragleave.prevent="dragActive = false"
        @drop.prevent="handleDrop"
      >
        <el-icon><UploadFilled /></el-icon>
        <span>{{ selectedFile ? selectedFile.name : '拖入CSV、TSV或TXT测试数据' }}</span>
        <em>{{ selectedFile ? formatBytes(selectedFile.size) : '单文件不超过10MB，首行需为字段名' }}</em>
      </button>

      <label><span>材料对象</span><input v-model.trim="form.materialObjectId" placeholder="如 MAT-LLZO-042" /></label>
      <label><span>样品编号</span><input v-model.trim="form.sampleId" placeholder="如 LLZO-S017" /></label>
      <label><span>测试设备</span><input v-model.trim="form.instrument" placeholder="如 EIS-08" /></label>
      <label>
        <span>数据类型</span>
        <select v-model="form.dataType">
          <option>EIS阻抗</option>
          <option>XRD谱图</option>
          <option>粒径分布</option>
          <option>热分析</option>
          <option>力学测试</option>
          <option>通用测试数据</option>
        </select>
      </label>
      <button class="upload-submit" type="button" :disabled="!selectedFile || uploading" @click="submitUpload">
        <el-icon><Upload /></el-icon>{{ uploading ? '正在解析并保存' : '上传并解析' }}
      </button>
    </div>

    <p v-if="error" class="upload-error" role="alert">{{ error }}</p>

    <div class="upload-workbench-body">
      <aside class="upload-history">
        <header>
          <div><span>上传记录</span><strong>持久化文件仓库</strong></div>
          <button type="button" title="刷新上传记录" aria-label="刷新上传记录" @click="$emit('refresh')">
            <el-icon><Refresh /></el-icon>
          </button>
        </header>
        <div v-if="loading" class="upload-history-empty">正在读取存储记录</div>
        <div v-else-if="!uploads.length" class="upload-history-empty">暂无真实上传数据</div>
        <template v-else>
          <button
            v-for="item in uploads"
            :key="item.upload_id"
            type="button"
            class="upload-history-row"
            :class="{ active: selectedUpload?.upload_id === item.upload_id }"
            @click="$emit('select', item.upload_id)"
          >
            <span><strong>{{ item.original_name }}</strong><em>{{ item.sample_id || '未绑定样品' }}</em></span>
            <b>{{ item.row_count }}行</b>
            <small>{{ item.instrument || item.parser }}</small>
            <i>{{ shortTime(item.created_at) }}</i>
          </button>
        </template>
      </aside>

      <main class="upload-visual-stage">
        <template v-if="selectedUpload">
          <header class="upload-visual-head">
            <div>
              <span>{{ selectedUpload.data_type }} · {{ selectedUpload.upload_id }}</span>
              <strong>{{ selectedUpload.original_name }}</strong>
              <em>{{ selectedUpload.material_object_id || '未绑定材料对象' }} / {{ selectedUpload.sample_id || '未绑定样品' }}</em>
            </div>
            <nav aria-label="数据展示模式">
              <button type="button" :class="{ active: activeView === 'chart' }" @click="activeView = 'chart'">曲线</button>
              <button type="button" :class="{ active: activeView === 'table' }" @click="activeView = 'table'">原始表格</button>
            </nav>
          </header>

          <div class="upload-column-strip">
            <button
              v-for="column in selectedUpload.columns"
              :key="column.key"
              type="button"
              :class="{ active: activeSeries?.key === column.key, numeric: column.type === 'number' }"
              :disabled="column.type !== 'number'"
              @click="selectSeries(column.key)"
            >
              <span>{{ column.label }}</span><em>{{ column.type === 'number' ? '数值列' : '文本列' }}</em>
            </button>
          </div>

          <section v-if="activeView === 'chart'" class="upload-chart-panel">
            <div v-if="activeSeries" class="upload-chart-toolbar">
              <div><span>当前序列</span><strong>{{ activeSeries.label }}</strong></div>
              <dl>
                <div><dt>最小值</dt><dd>{{ seriesStats.min }}</dd></div>
                <div><dt>最大值</dt><dd>{{ seriesStats.max }}</dd></div>
                <div><dt>平均值</dt><dd>{{ seriesStats.average }}</dd></div>
              </dl>
            </div>
            <svg v-if="activeSeries" viewBox="0 0 640 270" role="img" :aria-label="`${activeSeries.label}数据曲线`">
              <g class="upload-chart-grid">
                <line v-for="tick in chartTicks" :key="tick.label" x1="54" :y1="tick.y" x2="616" :y2="tick.y" />
                <text v-for="tick in chartTicks" :key="`label-${tick.label}`" x="46" :y="tick.y + 4" text-anchor="end">{{ tick.label }}</text>
                <line x1="54" y1="24" x2="54" y2="222" />
                <line x1="54" y1="222" x2="616" y2="222" />
              </g>
              <polyline class="upload-chart-area" :points="chartAreaPoints" />
              <polyline class="upload-chart-line" :points="chartLinePoints" />
              <g
                v-for="point in chartDots"
                :key="point.index"
                class="upload-chart-point"
                tabindex="0"
                role="button"
                @mouseenter="hoveredPoint = point"
                @mouseleave="hoveredPoint = null"
                @focus="hoveredPoint = point"
                @blur="hoveredPoint = null"
                @click="pinnedPoint = point"
              >
                <circle :cx="point.x" :cy="point.y" r="9" class="hit" />
                <circle :cx="point.x" :cy="point.y" r="3.5" />
              </g>
              <g v-if="displayPoint" class="upload-chart-tooltip">
                <line :x1="displayPoint.x" y1="24" :x2="displayPoint.x" y2="222" />
                <rect :x="tooltipX" y="32" width="176" height="58" />
                <text :x="tooltipX + 10" y="52">{{ displayPoint.label }}</text>
                <text :x="tooltipX + 10" y="75" class="value">{{ activeSeries.label }} {{ displayPoint.value }}</text>
              </g>
              <g class="upload-chart-xlabels">
                <text v-for="label in chartXLabels" :key="label.index" :x="label.x" y="244" text-anchor="middle">{{ label.label }}</text>
              </g>
            </svg>
            <div v-else class="upload-chart-empty">当前文件没有可视化数值列，可切换到原始表格查看。</div>
          </section>

          <section v-else class="upload-preview-table-wrap">
            <table>
              <thead><tr><th v-for="column in selectedUpload.columns" :key="column.key">{{ column.label }}</th></tr></thead>
              <tbody>
                <tr v-for="(row, index) in selectedUpload.preview" :key="index">
                  <td v-for="column in selectedUpload.columns" :key="column.key">{{ row[column.key] }}</td>
                </tr>
              </tbody>
            </table>
          </section>

          <footer class="upload-visual-footer">
            <span>SHA256 {{ selectedUpload.sha256.slice(0, 16) }}…</span>
            <strong>{{ selectedUpload.row_count }}行 × {{ selectedUpload.column_count }}列 · {{ formatBytes(selectedUpload.size_bytes) }}</strong>
            <nav>
              <button type="button" @click="$emit('download', selectedUpload)"><el-icon><Download /></el-icon>下载原文件</button>
              <button type="button" class="danger" @click="$emit('remove', selectedUpload)"><el-icon><Delete /></el-icon>删除</button>
            </nav>
          </footer>
        </template>
        <div v-else class="upload-visual-empty">上传材料测试数据后，可在此查看解析字段、曲线和原始数据。</div>
      </main>
    </div>
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { Delete, Download, Refresh, Upload, UploadFilled } from '@element-plus/icons-vue'

const props = defineProps({
  uploads: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  uploading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  selectedUploadId: { type: String, default: '' },
})

const emit = defineEmits(['upload', 'refresh', 'select', 'download', 'remove'])
const fileInput = ref(null)
const selectedFile = ref(null)
const dragActive = ref(false)
const activeView = ref('chart')
const selectedSeriesKey = ref('')
const hoveredPoint = ref(null)
const pinnedPoint = ref(null)
const form = ref({ materialObjectId: '', sampleId: '', instrument: '', dataType: 'EIS阻抗' })

const selectedUpload = computed(() => (
  props.uploads.find((item) => item.upload_id === props.selectedUploadId) || props.uploads[0] || null
))
const totalRows = computed(() => props.uploads.reduce((sum, item) => sum + Number(item.row_count || 0), 0))
const activeSeries = computed(() => {
  const series = selectedUpload.value?.chart?.series || []
  return series.find((item) => item.key === selectedSeriesKey.value) || series[0] || null
})
const numericValues = computed(() => (activeSeries.value?.values || []).filter((value) => Number.isFinite(Number(value))).map(Number))
const seriesStats = computed(() => {
  if (!numericValues.value.length) return { min: '-', max: '-', average: '-' }
  const min = Math.min(...numericValues.value)
  const max = Math.max(...numericValues.value)
  const average = numericValues.value.reduce((sum, value) => sum + value, 0) / numericValues.value.length
  return { min: formatNumber(min), max: formatNumber(max), average: formatNumber(average) }
})
const chartBounds = computed(() => {
  const min = numericValues.value.length ? Math.min(...numericValues.value) : 0
  const max = numericValues.value.length ? Math.max(...numericValues.value) : 1
  const span = Math.max(max - min, Math.abs(max) * 0.08, 1)
  return { min: min - span * 0.08, max: max + span * 0.08 }
})
const chartDots = computed(() => {
  const values = activeSeries.value?.values || []
  const labels = selectedUpload.value?.chart?.labels || []
  const valid = values.map((value, index) => ({ value: Number(value), index, label: labels[index] || String(index + 1) })).filter((item) => Number.isFinite(item.value))
  const width = 562
  const height = 198
  const span = Math.max(chartBounds.value.max - chartBounds.value.min, 1)
  return valid.map((item, position) => ({
    ...item,
    x: 54 + (valid.length === 1 ? width / 2 : (position / (valid.length - 1)) * width),
    y: 24 + ((chartBounds.value.max - item.value) / span) * height,
  }))
})
const chartLinePoints = computed(() => chartDots.value.map((point) => `${point.x},${point.y}`).join(' '))
const chartAreaPoints = computed(() => chartDots.value.length ? `54,222 ${chartLinePoints.value} ${chartDots.value.at(-1).x},222` : '')
const chartTicks = computed(() => Array.from({ length: 5 }, (_, index) => {
  const ratio = index / 4
  const value = chartBounds.value.max - (chartBounds.value.max - chartBounds.value.min) * ratio
  return { label: formatNumber(value), y: 24 + ratio * 198 }
}))
const chartXLabels = computed(() => {
  if (!chartDots.value.length) return []
  const indexes = [...new Set([0, Math.floor((chartDots.value.length - 1) / 2), chartDots.value.length - 1])]
  return indexes.map((index) => chartDots.value[index])
})
const displayPoint = computed(() => hoveredPoint.value || pinnedPoint.value)
const tooltipX = computed(() => Math.max(58, Math.min(434, Number(displayPoint.value?.x || 58) - 88)))

function formatNumber(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '-'
  if (Math.abs(number) >= 1000) return number.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
  return Number(number.toFixed(3)).toString()
}

function formatBytes(value) {
  const bytes = Number(value || 0)
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

function shortTime(value) {
  return String(value || '').replace('T', ' ').slice(5, 16)
}

function acceptFile(file) {
  if (!file) return
  selectedFile.value = file
  const name = file.name.toLowerCase()
  if (name.includes('xrd')) form.value.dataType = 'XRD谱图'
  else if (name.includes('psd') || name.includes('particle')) form.value.dataType = '粒径分布'
  else if (name.includes('dsc') || name.includes('tga')) form.value.dataType = '热分析'
  else if (name.includes('eis') || name.includes('impedance')) form.value.dataType = 'EIS阻抗'
}

function openFileDialog() {
  fileInput.value?.click()
}

function handleFileInput(event) {
  acceptFile(event.target.files?.[0])
}

function handleDrop(event) {
  dragActive.value = false
  acceptFile(event.dataTransfer?.files?.[0])
}

function submitUpload() {
  if (!selectedFile.value) return
  emit('upload', { file: selectedFile.value, ...form.value })
}

function selectSeries(key) {
  const exists = selectedUpload.value?.chart?.series?.some((item) => item.key === key)
  if (!exists) return
  selectedSeriesKey.value = key
  hoveredPoint.value = null
  pinnedPoint.value = null
}

watch(() => selectedUpload.value?.upload_id, () => {
  selectedSeriesKey.value = selectedUpload.value?.chart?.series?.[0]?.key || ''
  hoveredPoint.value = null
  pinnedPoint.value = null
})

watch(() => props.uploading, (uploading, previous) => {
  if (previous && !uploading && !props.error) {
    selectedFile.value = null
    if (fileInput.value) fileInput.value.value = ''
  }
})
</script>

<style scoped>
.material-upload-workbench { border: 1px solid #b9cdd0; border-top: 3px solid #168f86; background: #f7faf9; color: #173a3c; }
.upload-workbench-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; padding: 15px 17px; border-bottom: 1px solid #c8d7d8; background: #eaf2f1; }
.upload-workbench-head span { color: #168f86; font-size: 11px; font-weight: 800; }
.upload-workbench-head strong { display: block; margin-top: 3px; font-size: 20px; }
.upload-workbench-head p { margin: 4px 0 0; color: #587174; font-size: 13px; }
.upload-workbench-head dl { display: grid; grid-template-columns: repeat(3, minmax(90px, 1fr)); min-width: 330px; margin: 0; }
.upload-workbench-head dl div { padding-left: 12px; border-left: 2px solid #4779b8; }
.upload-workbench-head dt { color: #718589; font-size: 11px; }
.upload-workbench-head dd { margin: 2px 0 0; font-size: 18px; font-weight: 800; }
.upload-ingestion-band { display: grid; grid-template-columns: minmax(250px, 1.4fr) repeat(4, minmax(130px, .7fr)) auto; align-items: end; gap: 1px; padding: 12px; border-bottom: 1px solid #c8d7d8; background: #dce8e7; }
.upload-file-input { display: none; }
.upload-drop-zone { min-height: 62px; display: grid; grid-template-columns: 32px minmax(0, 1fr); grid-template-rows: auto auto; align-content: center; column-gap: 8px; padding: 8px 12px; border: 1px dashed #719d9a; border-radius: 2px; background: #f7fbfa; color: #31595b; text-align: left; cursor: pointer; }
.upload-drop-zone.active, .upload-drop-zone.ready { border-style: solid; border-color: #168f86; background: #e6f5f2; }
.upload-drop-zone .el-icon { grid-row: 1 / 3; align-self: center; color: #168f86; font-size: 25px; }
.upload-drop-zone span { overflow: hidden; font-size: 12px; font-weight: 800; text-overflow: ellipsis; white-space: nowrap; }
.upload-drop-zone em { color: #718589; font-size: 10px; font-style: normal; }
.upload-ingestion-band label { display: grid; gap: 4px; padding: 7px 8px; background: #f8fbfa; }
.upload-ingestion-band label span { color: #637a7d; font-size: 10px; font-weight: 700; }
.upload-ingestion-band input, .upload-ingestion-band select { width: 100%; height: 29px; border: 0; border-bottom: 1px solid #9eb7b8; outline: 0; background: transparent; color: #24494c; font: inherit; font-size: 12px; }
.upload-submit { min-height: 62px; padding: 0 15px; border: 1px solid #168f86; border-radius: 2px; background: #168f86; color: #fff; font-weight: 800; cursor: pointer; }
.upload-submit .el-icon { margin-right: 6px; vertical-align: -2px; }
.upload-submit:disabled { cursor: not-allowed; opacity: .55; }
.upload-error { margin: 0; padding: 8px 14px; border-bottom: 1px solid #d5a8b5; background: #faedf1; color: #9d3154; font-size: 12px; }
.upload-workbench-body { display: grid; grid-template-columns: 270px minmax(0, 1fr); min-height: 410px; }
.upload-history { border-right: 1px solid #c8d7d8; background: #edf4f3; }
.upload-history > header { display: flex; align-items: center; justify-content: space-between; min-height: 50px; padding: 8px 12px; border-bottom: 1px solid #c8d7d8; }
.upload-history > header span, .upload-visual-head span { display: block; color: #168f86; font-size: 10px; font-weight: 800; }
.upload-history > header strong { display: block; font-size: 13px; }
.upload-history > header button { width: 31px; height: 31px; border: 1px solid #a9c1c2; background: #f8fbfa; color: #31595b; cursor: pointer; }
.upload-history-empty { padding: 36px 14px; color: #718589; font-size: 12px; text-align: center; }
.upload-history-row { width: 100%; min-height: 66px; display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 3px 8px; padding: 8px 11px; border: 0; border-bottom: 1px solid #d1dddd; border-left: 3px solid transparent; background: transparent; color: #294d50; text-align: left; cursor: pointer; }
.upload-history-row:hover, .upload-history-row.active { border-left-color: #168f86; background: #fff; }
.upload-history-row span strong, .upload-history-row span em { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.upload-history-row span strong { font-size: 12px; }
.upload-history-row span em, .upload-history-row small, .upload-history-row i { color: #708487; font-size: 10px; font-style: normal; }
.upload-history-row b { color: #168f86; font-size: 12px; }
.upload-history-row i { text-align: right; }
.upload-visual-stage { min-width: 0; background: #fff; }
.upload-visual-head { display: flex; align-items: center; justify-content: space-between; gap: 15px; min-height: 58px; padding: 9px 14px; border-bottom: 1px solid #c8d7d8; background: #f3f7f7; }
.upload-visual-head strong { display: block; margin-top: 2px; font-size: 15px; }
.upload-visual-head em { display: block; margin-top: 2px; color: #6f8386; font-size: 10px; font-style: normal; }
.upload-visual-head nav, .upload-visual-footer nav { display: flex; }
.upload-visual-head nav button { min-width: 78px; height: 32px; border: 1px solid #b2c6c7; background: #fff; color: #4e696c; cursor: pointer; }
.upload-visual-head nav button + button { border-left: 0; }
.upload-visual-head nav button.active { border-color: #168f86; background: #dff1ee; color: #126d68; font-weight: 800; }
.upload-column-strip { display: flex; min-height: 48px; overflow-x: auto; border-bottom: 1px solid #c8d7d8; background: #eaf0f0; }
.upload-column-strip button { min-width: 126px; display: grid; align-content: center; gap: 2px; padding: 6px 10px; border: 0; border-right: 1px solid #c8d7d8; border-bottom: 3px solid transparent; background: transparent; color: #5d7376; text-align: left; cursor: not-allowed; }
.upload-column-strip button.numeric { cursor: pointer; }
.upload-column-strip button.active { border-bottom-color: #168f86; background: #f7fbfa; color: #173f42; }
.upload-column-strip span { font-size: 11px; font-weight: 800; }
.upload-column-strip em { font-size: 9px; font-style: normal; }
.upload-chart-panel { min-height: 292px; display: grid; grid-template-columns: 180px minmax(0, 1fr); }
.upload-chart-toolbar { padding: 18px 14px; border-right: 1px solid #d3dfdf; background: #f3f7f7; }
.upload-chart-toolbar span { color: #708487; font-size: 10px; }
.upload-chart-toolbar strong { display: block; margin-top: 4px; font-size: 17px; }
.upload-chart-toolbar dl { margin: 18px 0 0; }
.upload-chart-toolbar dl div { padding: 8px 0; border-top: 1px solid #d3dfdf; }
.upload-chart-toolbar dt { color: #708487; font-size: 10px; }
.upload-chart-toolbar dd { margin: 2px 0 0; font-size: 14px; font-weight: 800; }
.upload-chart-panel svg { width: 100%; height: 292px; }
.upload-chart-grid line { stroke: #d6e2e2; stroke-width: 1; }
.upload-chart-grid text, .upload-chart-xlabels text { fill: #728689; font-size: 9px; }
.upload-chart-area { fill: rgba(22, 143, 134, .11); stroke: none; }
.upload-chart-line { fill: none; stroke: #168f86; stroke-width: 3; stroke-linejoin: round; stroke-linecap: round; }
.upload-chart-point circle { fill: #168f86; stroke: #fff; stroke-width: 1.5; cursor: pointer; }
.upload-chart-point circle.hit { fill: transparent; stroke: transparent; }
.upload-chart-point:hover circle:not(.hit), .upload-chart-point:focus circle:not(.hit) { fill: #b7791f; }
.upload-chart-tooltip line { stroke: #b7791f; stroke-dasharray: 3 3; }
.upload-chart-tooltip rect { fill: #183d40; stroke: #168f86; }
.upload-chart-tooltip text { fill: #cfe7e5; font-size: 10px; }
.upload-chart-tooltip text.value { fill: #fff; font-size: 13px; font-weight: 800; }
.upload-chart-empty, .upload-visual-empty { min-height: 292px; display: grid; place-items: center; color: #718589; font-size: 12px; }
.upload-preview-table-wrap { max-height: 292px; overflow: auto; }
.upload-preview-table-wrap table { width: 100%; min-width: 640px; border-collapse: collapse; }
.upload-preview-table-wrap th, .upload-preview-table-wrap td { padding: 8px 10px; border-right: 1px solid #dbe4e4; border-bottom: 1px solid #dbe4e4; font-size: 11px; text-align: left; white-space: nowrap; }
.upload-preview-table-wrap th { position: sticky; top: 0; background: #e9f0ef; color: #526c6f; }
.upload-visual-footer { min-height: 48px; display: grid; grid-template-columns: minmax(170px, 1fr) auto auto; align-items: center; gap: 12px; padding: 7px 12px; border-top: 1px solid #c8d7d8; background: #eaf1f0; }
.upload-visual-footer span { color: #718589; font-size: 9px; }
.upload-visual-footer strong { font-size: 11px; }
.upload-visual-footer button { min-height: 30px; padding: 5px 9px; border: 1px solid #8fb0ae; background: #fff; color: #176d68; cursor: pointer; }
.upload-visual-footer button + button { border-left: 0; }
.upload-visual-footer button.danger { color: #9d3154; }
.upload-visual-footer .el-icon { margin-right: 4px; vertical-align: -2px; }
@media (max-width: 1180px) { .upload-ingestion-band { grid-template-columns: minmax(260px, 1fr) repeat(2, minmax(150px, .7fr)); } .upload-submit { min-height: 47px; } }
@media (max-width: 760px) { .upload-workbench-head { align-items: stretch; flex-direction: column; } .upload-workbench-head dl { min-width: 0; } .upload-ingestion-band, .upload-workbench-body { grid-template-columns: 1fr; } .upload-history { border-right: 0; border-bottom: 1px solid #c8d7d8; } .upload-chart-panel { grid-template-columns: 1fr; } .upload-chart-toolbar { border-right: 0; border-bottom: 1px solid #d3dfdf; } .upload-visual-footer { grid-template-columns: 1fr; } }
</style>
