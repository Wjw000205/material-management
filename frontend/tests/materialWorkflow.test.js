import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

const app = readFileSync(new URL('../src/App.vue', import.meta.url), 'utf8')
const rail = readFileSync(new URL('../src/components/MaterialLifecycleRail.vue', import.meta.url), 'utf8')

describe('material project intelligence shell', () => {
  it('uses the complete product name and replaces generic page numbering with R&D phase context', () => {
    expect(app).toContain('新材料研发项目智能管理系统软件 V1.0')
    expect(app).toContain('pageWorkflow.activeStage.phase')
    expect(app).not.toContain('第 {{ activeModule.index }} 页')
  })

  it('renders the workflow as a navigable evidence rail instead of a decorative label', () => {
    expect(app.match(/<MaterialLifecycleRail/g)).toHaveLength(2)
    expect(app).toContain('@navigate="selectModule"')
    expect(app).toContain('@analyze="analyzeWorkflowStage"')
    expect(rail).toContain("defineEmits(['navigate', 'analyze'])")
    expect(rail).toContain("emit('navigate', stage.key)")
    expect(rail).toContain('上下游项目与材料证据已关联')
    expect(rail).toContain("aria-current=\"stage.active ? 'step' : undefined\"")
  })

  it('turns the active R&D stage into an AI review action with workflow context', () => {
    expect(rail).toContain("emit('analyze'")
    expect(rail).toContain('AI研判当前环节')
    expect(app).toContain('async function analyzeWorkflowStage(stage)')
    expect(app).toContain('intelligent_workflow')
    expect(app).toContain('目标达成度、证据完整度、主要风险、建议动作及对上下游环节的影响')
  })
})
