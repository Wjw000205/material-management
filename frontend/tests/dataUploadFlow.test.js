import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const appSource = readFileSync(resolve('src/App.vue'), 'utf8')
const panelSource = readFileSync(resolve('src/components/VisualPanel.vue'), 'utf8')
const uploadSource = readFileSync(resolve('src/components/DataImportWorkspace.vue'), 'utf8')

describe('material test data upload workflow', () => {
  it('connects the data-import page to persisted backend records', () => {
    expect(appSource).toContain("axios.get('/testing/data-uploads'")
    expect(appSource).toContain("axios.post('/testing/data-uploads', body)")
    expect(appSource).toContain('new FormData()')
    expect(appSource).toContain("body.append('material_object_id'")
    expect(appSource).toContain("axios.delete(`/testing/data-uploads/${upload.upload_id}`)")
    expect(appSource).toContain("responseType: 'blob'")
  })

  it('refreshes persisted uploads when data-import becomes active', () => {
    expect(appSource).toContain("if (key === 'data-import') await loadDataUploads()")
    expect(appSource).toContain(':data-uploads="dataUploads"')
    expect(appSource).toContain('@upload-data-file="uploadMaterialDataFile"')
  })

  it('replaces the static import illustration with a purpose-built workbench', () => {
    expect(panelSource).toContain("import DataImportWorkspace from './DataImportWorkspace.vue'")
    expect(panelSource).toContain('v-else-if="model.mainKind === \'import\'"')
    expect(panelSource).toContain("emit('select-data-upload', $event)")
  })

  it('supports drag-drop, chart/table switching and point-level inspection', () => {
    expect(uploadSource).toContain('@drop.prevent="handleDrop"')
    expect(uploadSource).toContain("activeView === 'chart'")
    expect(uploadSource).toContain("activeView = 'table'")
    expect(uploadSource).toContain('@mouseenter="hoveredPoint = point"')
    expect(uploadSource).toContain('@click="pinnedPoint = point"')
    expect(uploadSource).toContain('class="upload-chart-tooltip"')
    expect(uploadSource).toContain('@click="selectSeries(column.key)"')
  })

  it('keeps upload controls explicit and file types constrained', () => {
    expect(uploadSource).toContain('accept=".csv,.tsv,.txt')
    expect(uploadSource).toContain("defineEmits(['upload', 'refresh', 'select', 'download', 'remove', 'imported'])")
    expect(uploadSource).toContain("$emit('download', selectedUpload)")
    expect(uploadSource).toContain("$emit('remove', selectedUpload)")
  })
})
