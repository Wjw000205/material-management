import { describe, expect, it } from 'vitest'
import {
  buildCategoryGroups,
  createAiHints,
  createAiPreview,
  createTraceSteps,
  createVisualModel,
  createWorkbenchModel,
  getModuleByKey,
  moduleCatalog,
  promptForModule,
} from '../src/data/modules.js'
import { materialWorkflowFor } from '../src/data/materialWorkflows.js'
import { evaluateMaterialMetric, parseMetricNumber } from '../src/data/materialBenchmarks.js'
import {
  researchContextCompatibilityFor,
  researchScopeForModule,
  shouldUseResearchObjectMetrics,
} from '../src/data/researchObjectScopes.js'

describe('moduleCatalog', () => {
  it('contains enough new-material-specific pages for a 60 page software copyright manual', () => {
    expect(moduleCatalog.length).toBeGreaterThanOrEqual(60)
    expect(moduleCatalog.some((item) => item.key === 'ai-form-fill')).toBe(true)
    expect(moduleCatalog.some((item) => item.key === 'material-comparison')).toBe(true)
    expect(moduleCatalog.filter((item) => item.title.includes('材料')).length).toBeGreaterThan(20)
  })

  it('groups pages into dashboard categories for the dark collapsible sidebar', () => {
    const groups = buildCategoryGroups(moduleCatalog)

    expect(groups.length).toBeGreaterThanOrEqual(8)
    expect(groups[0]).toHaveProperty('category')
    expect(groups[0]).toHaveProperty('items')
    expect(groups.flatMap((group) => group.items)).toHaveLength(moduleCatalog.length)
  })

  it('does not expose soft-copyright export as an in-system product feature', () => {
    expect(moduleCatalog.some((item) => item.key === 'copyright-export')).toBe(false)
    expect(moduleCatalog.some((item) => item.title.includes('软著'))).toBe(false)
  })

  it('builds dashboard visual data for overview instead of plain text only', () => {
    const visual = createVisualModel(getModuleByKey('overview'))

    expect(visual.type).toBe('dashboard')
    expect(visual.charts.map((chart) => chart.kind)).toEqual(['bar', 'line', 'donut', 'heatmap', 'gauge', 'rank'])
    expect(visual.charts.every((chart) => chart.series.length >= 3)).toBe(true)
    expect(visual.kpis).toHaveLength(6)
    expect(visual.commandCenter.alerts.length).toBeGreaterThanOrEqual(3)
    expect(visual.hero).toMatchObject({ title: '项目组合健康度', value: '87.6%' })
    expect(visual.orbitCards).toHaveLength(4)
    expect(visual.perspectives.map((item) => item.key)).toEqual(['portfolio', 'milestone', 'risk', 'ai'])
    expect(visual.perspectives.slice(1).every((item) => item.orbitCards.length === 4 && item.kpis.length === 6)).toBe(true)
    expect(visual.perspectives.find((item) => item.key === 'ai').hero.title).toBe('AI协同任务')
    expect(visual.trendPanels).toHaveLength(4)
    expect(visual.trendPanels.every((panel) => panel.compareSeries?.length === panel.series.length)).toBe(true)
    expect(visual.trendPanels.every((panel) => panel.xAxis?.length >= 4 && panel.yAxis?.length >= 3)).toBe(true)
  })

  it('builds gantt task data for milestone page', () => {
    const visual = createVisualModel(getModuleByKey('milestone-gantt'))

    expect(visual.type).toBe('gantt')
    expect(visual.projects).toHaveLength(3)
    expect(visual.tasks).toHaveLength(5)
    expect(visual.tasks[0]).toMatchObject({ phase: '配方冻结', evidenceId: 'FRM-LLZO-3LI-V4' })
    expect(visual.tasks.every((task) => task.start < task.end)).toBe(true)
    expect(visual.projects.every((project) => project.objectId && project.tasks.length === 5)).toBe(true)
    expect(visual.projects.flatMap((project) => project.tasks).every((task) => task.acceptance && task.actual && task.evidenceStatus)).toBe(true)
  })

  it('builds object-linked material risk closure data', () => {
    const visual = createVisualModel(getModuleByKey('risk-alert'))
    const risks = visual.projectExplorer.items

    expect(visual.type).toBe('specialized')
    expect(visual.mainKind).toBe('risk')
    expect(risks).toHaveLength(6)
    expect(risks.every((risk) => risk.riskId && risk.objectId && risk.materialId && risk.evidenceId)).toBe(true)
    expect(risks.every((risk) => risk.signal?.trend.length === 6 && risk.controls?.length === 3)).toBe(true)
    expect(risks.every((risk) => risk.propagation?.length === 5 && risk.closureCriteria)).toBe(true)
  })

  it('uses page-specific AI prompts and local previews', () => {
    const overview = getModuleByKey('overview')
    const gantt = getModuleByKey('milestone-gantt')
    const carbon = getModuleByKey('carbon-footprint')

    expect(promptForModule(overview)).toContain('风险热力')
    expect(promptForModule(gantt)).toContain('甘特')
    expect(promptForModule(carbon)).toContain('碳足迹')

    expect(createAiHints(gantt).join(' ')).toContain('延期')
    expect(createAiHints(carbon).join(' ')).toContain('降碳')
    expect(createAiHints(gantt)).not.toEqual(createAiHints(carbon))

    const sampleHints = createAiHints(getModuleByKey('sample-tracking'))
    expect(sampleHints).toEqual([
      '核对样品制备：样品 1260',
      '研判封样流转与测试留样的材料上下游影响',
      '生成报废归档证据补齐清单',
    ])
    const moduleHintSets = moduleCatalog
      .filter((module) => module.pageType === 'module')
      .map((module) => createAiHints(module).join('|'))
    expect(new Set(moduleHintSets).size).toBeGreaterThan(50)
    expect(moduleCatalog.flatMap((module) => createAiHints(module))).not.toContain('生成下一步研发建议')

    const previews = [overview, gantt, carbon].map((module) => createAiPreview(module))
    expect(new Set(previews.map((preview) => preview.tool)).size).toBe(3)
    expect(new Set(previews.map((preview) => preview.answer)).size).toBe(3)
  })

  it('places overview and overview workbench as separate cockpit menu pages', () => {
    const groups = buildCategoryGroups(moduleCatalog)
    const overview = getModuleByKey('overview')
    const overviewWorkbench = getModuleByKey('overview-workbench')
    const workbench = createWorkbenchModel(overviewWorkbench)

    expect(groups[0].category).toBe('研发驾驶舱')
    expect(groups[0].items.slice(0, 2).map((item) => item.key)).toEqual(['overview', 'overview-workbench'])
    expect(overview.pageType).toBe('cockpit')
    expect(overviewWorkbench.pageType).toBe('workbench')
    expect(createVisualModel(overview).type).toBe('dashboard')
    expect(workbench.title).toBe('项目总览工作台')
    expect(workbench.fields.map((field) => field.label)).toEqual(['材料体系', '目标指标', '工艺/测试约束', 'AI工具'])
    expect(workbench.records).toHaveLength(3)
    expect(workbench.ai.hints.join(' ')).toContain('风险')
    expect(workbench.ai.preview.tool).toBe('local-overview-workbench')
  })

  it('uses varied page templates and operation steps outside the cockpit', () => {
    const pages = [
      getModuleByKey('ai-form-fill'),
      getModuleByKey('task-kanban'),
      getModuleByKey('sample-tracking'),
      getModuleByKey('particle-size'),
      getModuleByKey('literature'),
      getModuleByKey('carbon-footprint'),
      getModuleByKey('equipment-booking'),
    ]
    const visuals = pages.map((page) => createVisualModel(page))

    expect(new Set(visuals.map((visual) => `${visual.signature}:${visual.mainKind}`)).size).toBeGreaterThanOrEqual(6)
    expect(createVisualModel(getModuleByKey('ai-form-fill'))).toMatchObject({
      type: 'specialized',
      signature: 'ai-form-fill',
      mainKind: 'form',
    })
    expect(createVisualModel(getModuleByKey('sample-tracking'))).toMatchObject({
      type: 'specialized',
      signature: 'sample-tracking',
      mainKind: 'timeline',
    })
    expect(createVisualModel(getModuleByKey('task-kanban'))).toMatchObject({
      type: 'specialized',
      signature: 'task-kanban',
      mainKind: 'kanban',
    })
    expect(createVisualModel(getModuleByKey('particle-size'))).toMatchObject({
      type: 'specialized',
      signature: 'particle-size',
      mainKind: 'distribution',
    })

    const aiSteps = createTraceSteps(getModuleByKey('ai-form-fill')).map((step) => step.title)
    const sampleSteps = createTraceSteps(getModuleByKey('sample-tracking')).map((step) => step.title)
    const literatureSteps = createTraceSteps(getModuleByKey('literature')).map((step) => step.title)
    const customerSteps = createTraceSteps(getModuleByKey('customer-samples')).map((step) => step.title)
    const competitorSteps = createTraceSteps(getModuleByKey('competitor')).map((step) => step.title)
    const supplySteps = createTraceSteps(getModuleByKey('cost-supply')).map((step) => step.title)
    const carbonSteps = createTraceSteps(getModuleByKey('carbon-footprint')).map((step) => step.title)

    expect(aiSteps).not.toEqual(sampleSteps)
    expect(sampleSteps.join(' ')).toContain('流转')
    expect(sampleSteps).toEqual(['样品制备', '封样流转', '测试留样', '报废归档'])
    expect(literatureSteps).toEqual(['文献采集', '性能抽取', '热点聚类', '课题关联'])
    expect(new Set([customerSteps, competitorSteps, supplySteps, carbonSteps].map((steps) => steps.join('|'))).size).toBe(4)
    expect(carbonSteps).toEqual(['核算边界设定', '活动数据归集', '材料碳足迹核算', '减排方案验证'])

    const moduleTraceSets = moduleCatalog
      .filter((module) => module.pageType === 'module')
      .map((module) => createTraceSteps(module).map((step) => step.title).join('|'))
    expect(new Set(moduleTraceSets).size).toBeGreaterThan(50)
  })

  it('connects every business page to a five-stage intelligent material R&D workflow', () => {
    const moduleKeys = new Set(moduleCatalog.map((item) => item.key))

    for (const module of moduleCatalog.filter((item) => item.pageType !== 'cockpit')) {
      const workflow = materialWorkflowFor(module, createVisualModel(module))

      expect(workflow.label).toMatch(/研发|材料|实验|治理/u)
      expect(workflow.stages).toHaveLength(5)
      expect(workflow.stages.filter((stage) => stage.active)).toHaveLength(1)
      expect(workflow.activeStage.key).toBe(module.key)
      expect(workflow.stages.every((stage) => moduleKeys.has(stage.key))).toBe(true)
    }
  })

  it('uses page-specific research object scopes instead of the same global search everywhere', () => {
    const scopeFor = (key) => {
      const module = getModuleByKey(key)
      return researchScopeForModule(module, createVisualModel(module)).key
    }

    expect(scopeFor('project-portfolio')).toBe('project')
    expect(scopeFor('ceramic')).toBe('material')
    expect(scopeFor('material-library')).toBe('formula')
    expect(scopeFor('sample-tracking')).toBe('sample')
    expect(scopeFor('scale-up')).toBe('batch')
    expect(scopeFor('characterization')).toBe('characterization')
    expect(scopeFor('electrochemical')).toBe('test')
    expect(scopeFor('report-center')).toBe('all')
    expect(new Set(moduleCatalog.map((module) => scopeFor(module.key)).values()).size).toBeGreaterThanOrEqual(7)
  })

  it('flags a bound project when its material family conflicts with a material topic', () => {
    const ceramic = getModuleByKey('ceramic')
    const battery = getModuleByKey('battery-materials')
    const highNickelProject = {
      entity_type: 'project',
      type_label: '研发项目',
      title: '高镍低钴三元正极材料循环寿命提升',
      family: '电池材料',
      description: '高镍正极循环与界面稳定性项目',
    }

    expect(researchContextCompatibilityFor(ceramic, createVisualModel(ceramic), highNickelProject)).toMatchObject({
      status: 'review',
      label: '体系需复核',
      resolveScope: 'material',
      suggestedQuery: '陶瓷',
    })
    expect(researchContextCompatibilityFor(battery, createVisualModel(battery), highNickelProject)).toMatchObject({
      status: 'matched',
      label: '体系匹配',
    })
  })

  it('uses object metrics only on the object native page and preserves cross-page material indicators', () => {
    const projectContext = {
      id: 'MAT-P-2026-001',
      entity_type: 'project',
      module_key: 'project-portfolio',
    }

    expect(shouldUseResearchObjectMetrics(projectContext, getModuleByKey('project-portfolio'))).toBe(true)
    expect(shouldUseResearchObjectMetrics(projectContext, getModuleByKey('electrochemical'))).toBe(false)
    expect(shouldUseResearchObjectMetrics(projectContext, getModuleByKey('ceramic'))).toBe(false)
  })

  it('evaluates new-material performance values against page-specific target windows', () => {
    const electrochemical = getModuleByKey('electrochemical')
    const mechanical = getModuleByKey('mechanical')
    const propertyTests = getModuleByKey('property-tests')

    expect(evaluateMaterialMetric(electrochemical, electrochemical.metrics[0], 0)).toMatchObject({
      actual: 184,
      target: '比容量 ≥ 180mAh/g',
      displayTarget: '≥ 180mAh/g',
      verdict: '达标',
      tone: 'pass',
    })
    expect(evaluateMaterialMetric(electrochemical, electrochemical.metrics[1], 1)).toMatchObject({
      verdict: '临界达标',
      tone: 'watch',
    })
    expect(parseMetricNumber(mechanical.metrics[2])).toBe(1_000_000)
    expect(evaluateMaterialMetric(propertyTests, propertyTests.metrics[1], 1)).toMatchObject({
      verdict: '关注',
      tone: 'watch',
    })
    expect(evaluateMaterialMetric(getModuleByKey('project-portfolio'), '重点项目 12', 0)).toBeNull()
  })

  it('models initiation candidates with material targets, routes, evidence, and decision boundaries', () => {
    const module = getModuleByKey('project-initiation')
    const candidates = createVisualModel(module).projectExplorer.items

    expect(module.metrics).toEqual(['候选课题 4', '条件立项 2', '暂缓补证 1'])
    expect(candidates).toHaveLength(4)
    expect(new Set(candidates.map((item) => item.family)).size).toBe(4)
    expect(candidates.every((item) => item.requirements.every((requirement) => (
      requirement.label && Number.isFinite(requirement.current) && Number.isFinite(requirement.target) && requirement.evidence
    )))).toBe(true)
    expect(candidates.every((item) => item.routes.some((route) => route.key === item.recommendedRoute))).toBe(true)
    expect(candidates.every((item) => item.evidenceId && item.evidenceModule && item.materialModule)).toBe(true)
  })

  it('models material tasks as project, batch, resource, and evidence-linked work', () => {
    const module = getModuleByKey('task-kanban')
    const tasks = createVisualModel(module).projectExplorer.items

    expect(module.metrics).toEqual(['活跃任务 6', '阻塞任务 3', '已验收 2'])
    expect(tasks.map((task) => task.lane)).toEqual(['ready', 'ready', 'running', 'running', 'testing', 'testing', 'done', 'done'])
    expect(tasks.every((task) => task.deliverable && task.acceptance && task.actual)).toBe(true)
    expect(tasks.every((task) => task.resource.code && Number.isFinite(task.resource.load))).toBe(true)
    expect(tasks.every((task) => task.handoff.from && task.handoff.to && task.evidenceModule)).toBe(true)
    expect(tasks.filter((task) => task.blocker).every((task) => task.blocker.actions.length === 3)).toBe(true)
  })

  it('models material project budgets around stage gates, technical evidence, and saving options', () => {
    const module = getModuleByKey('budget')
    const budgets = createVisualModel(module).projectExplorer.items

    expect(module.metrics).toEqual(['预算执行 63%', '超支预警 2', '门禁冻结 5'])
    expect(budgets.reduce((sum, item) => sum + item.planned, 0)).toBe(680)
    expect(budgets.reduce((sum, item) => sum + item.spent + item.committed, 0)).toBe(426)
    expect(budgets.reduce((sum, item) => sum + item.savingRealized, 0)).toBe(18)
    expect(budgets.every((item) => item.gate.code && Number.isFinite(item.gate.tranche))).toBe(true)
    expect(budgets.every((item) => item.evidenceModule && item.materialModule && item.projectTitle)).toBe(true)
  })

  it('models the AI assistant around material objects, evidence, and direct decisions', () => {
    const workspace = createVisualModel(getModuleByKey('ai-assistant')).aiWorkspace

    expect(workspace.contexts).toHaveLength(3)
    expect(workspace.intents.map((item) => item.key)).toEqual(['gate', 'formula', 'experiment', 'risk'])
    expect(workspace.contexts.every((item) => item.code && item.project && item.evidence && item.signals.length === 3)).toBe(true)
    expect(workspace.contexts.every((item) => workspace.intents.every((intent) => (
      item.decisions[intent.key]?.verdict && item.decisions[intent.key]?.action
    )))).toBe(true)
    expect(workspace.runs.every((item) => item.contextKey && item.intentKey && item.verdict && item.status)).toBe(true)
  })

  it('models AI form filling around material sources, evidence, and reviewable field mappings', () => {
    const workspace = createVisualModel(getModuleByKey('ai-form-fill')).formWorkspace

    expect(workspace.sources.map((item) => item.key)).toEqual(['llzo-eln', 'ncm-customer', 'cfpeek-report'])
    expect(workspace.sources.every((item) => (
      item.materialCode && item.project && item.batch && item.evidence && item.targetModule
    ))).toBe(true)
    expect(workspace.sources.every((item) => item.fields.length === 6)).toBe(true)
    expect(workspace.sources.flatMap((item) => item.fields).some((field) => field.status === 'review')).toBe(true)
    expect(workspace.sources.flatMap((item) => item.fields).some((field) => field.status === 'missing')).toBe(true)
  })
})
