import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import { createVisualModel, moduleCatalog } from '../src/data/modules.js'
import { enrichMaterialVisualModel, materialSemanticsFor } from '../src/data/materialSemantics.js'
import { interactionModesForModel } from '../src/data/interactionProfiles.js'
import {
  familyKinds,
  pageHeaderFamilyForModule,
  visualFamilyForModel,
  visualFamilyLabel,
} from '../src/data/visualFamilies.js'

const root = resolve(import.meta.dirname, '..')
const visualPanel = readFileSync(resolve(root, 'src/components/VisualPanel.vue'), 'utf8')

describe('visual page diversity', () => {
  it('uses many specialized layouts instead of a few repeated templates', () => {
    const visuals = moduleCatalog
      .filter((module) => module.pageType === 'module')
      .map((module) => createVisualModel(module))
    const signatures = new Set(visuals.map((visual) => visual.signature || `${visual.type}:${visual.layout || 'base'}`))

    expect(signatures.size).toBeGreaterThanOrEqual(28)
  })

  it('assigns every specialized visual kind to a distinct business-domain family', () => {
    const visuals = moduleCatalog
      .filter((module) => module.pageType === 'module' && module.key !== 'milestone-gantt')
      .map((module) => createVisualModel(module))
    const coveredKinds = new Set(Object.values(familyKinds).flat())

    expect(visuals.every((visual) => coveredKinds.has(visual.mainKind))).toBe(true)
    expect(new Set(visuals.map(visualFamilyForModel)).size).toBeGreaterThanOrEqual(10)
    expect(visuals.every((visual) => visualFamilyLabel(visual) !== '研发业务')).toBe(true)
  })

  it('replaces generic dashboard vocabulary with material-domain semantics', () => {
    const visuals = moduleCatalog
      .filter((module) => module.pageType === 'module' && module.key !== 'milestone-gantt')
      .map((module) => createVisualModel(module))
    const genericLabels = new Set(['对象', '复核', 'AI/风险'])

    expect(visuals.every((visual) => !visual.title.includes('专用工作视图'))).toBe(true)
    expect(visuals.every((visual) => visual.metrics.every((metric) => !genericLabels.has(metric.label)))).toBe(true)
    expect(visuals.every((visual) => visual.materialContext?.length === 3)).toBe(true)
    expect(visuals.every((visual) => visual.matrix.every((item) => Boolean(item.label)))).toBe(true)
  })

  it('turns the project portfolio into a TRL, MRL, evidence, gate, and risk decision surface', () => {
    const module = moduleCatalog.find((item) => item.key === 'project-portfolio')
    const visual = createVisualModel(module)

    expect(visual.projectExplorer.items).toHaveLength(6)
    expect(visual.projectExplorer.items.every((item) => item.objectId)).toBe(true)
    expect(visual.projectExplorer.items.every((item) => Number.isFinite(item.mrl))).toBe(true)
    expect(visual.projectExplorer.items.every((item) => Number.isFinite(item.evidenceReadiness))).toBe(true)
    expect(visual.projectExplorer.items.every((item) => Number.isFinite(item.gateScore))).toBe(true)
    expect(visualPanel).toContain('project-portfolio-mode-switch')
    expect(visualPanel).toContain("activePortfolioModeKey = ref('technology')")
    expect(visualPanel).toContain('工程成熟度 × 证据完备度')
    expect(visualPanel).toContain('风险敞口 × 资源投入')
    expect(visualPanel).toContain('project-readiness-strip')
    expect(visualPanel).toContain('打开项目档案')
    expect(visualPanel).toContain('AI组合研判')
    expect(visualPanel).toContain("emit('select-object'")
    expect(visualPanel).toContain("emit('analyze-project'")
  })

  it('maps every cockpit region to a valid material-management module', () => {
    const overview = moduleCatalog.find((item) => item.key === 'overview')
    const visual = createVisualModel(overview)
    const validKeys = new Set(moduleCatalog.map((item) => item.key))
    const targets = [
      visual.hero,
      ...visual.orbitCards,
      ...visual.trendPanels,
      ...visual.kpis,
      ...visual.commandCenter.focus,
      ...visual.commandCenter.alerts,
      ...visual.charts,
      ...visual.charts.flatMap((chart) => chart.series.map((item) => ({
        moduleKey: item.moduleKey || chart.moduleKey,
        moduleLabel: item.moduleLabel || chart.moduleLabel,
      }))),
    ]

    expect(targets.every((item) => validKeys.has(item.moduleKey))).toBe(true)
    expect(targets.every((item) => Boolean(item.moduleLabel))).toBe(true)
    expect(visual.commandCenter.alerts.every((item) => item.text && item.actionLabel)).toBe(true)
  })

  it('keeps backend values while applying page-specific material labels', () => {
    const module = moduleCatalog.find((item) => item.key === 'formula-optimization')
    const backendModel = {
      type: 'specialized',
      mainKind: 'radar',
      title: '配方智能优化专用工作视图',
      metrics: [
        { label: '对象', value: 'DOE组合 64' },
        { label: '复核', value: '收敛轮次 4' },
        { label: 'AI/风险', value: '预测提升 12%' },
      ],
      matrix: Array.from({ length: 9 }, (_, index) => ({ label: `维度${index + 1}`, value: 50 + index })),
    }
    const enriched = enrichMaterialVisualModel(backendModel, module)

    expect(enriched.title).toBe('配方智能优化 · 配方多目标优化台')
    expect(enriched.metrics.map((item) => item.label)).toEqual(['DOE组合', '收敛轮次', '预测提升'])
    expect(enriched.metrics.map((item) => item.value)).toEqual(['64', '4', '12%'])
    expect(enriched.matrix.slice(0, 6).map((item) => item.label)).toEqual([
      '比容量',
      '循环寿命',
      '倍率性能',
      '原料成本',
      '工艺宽容度',
      '安全裕度',
    ])
  })

  it('differentiates experiment design and high-throughput screening by material workflow', () => {
    const experiment = moduleCatalog.find((item) => item.key === 'experiment-plan')
    const screening = moduleCatalog.find((item) => item.key === 'high-throughput')
    const experimentSemantics = materialSemanticsFor(experiment, createVisualModel(experiment))
    const screeningSemantics = materialSemanticsFor(screening, createVisualModel(screening))

    expect(experimentSemantics.view).toBe('新材料实验方案决策台')
    expect(screeningSemantics.view).toBe('高通量配方筛选台')
    expect(experimentSemantics.metrics).not.toEqual(screeningSemantics.metrics)
  })

  it('turns AI experiment planning into a material-specific DOE, schedule, and traceability workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'experiment-plan')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料体系',
      '实验目标',
      'DOE模型',
      '关键因子',
      '因子水平',
      '响应指标',
      '设备排程',
      '样品编码',
      '方案状态',
    ])
    expect(visualPanel).toContain("module.key === 'experiment-plan'")
    expect(visualPanel).toContain('material-experiment-layout')
    expect(visualPanel).toContain('Ta掺杂LLZO离子电导实验方案')
    expect(visualPanel).toContain('NCM811高电压界面稳定实验方案')
    expect(visualPanel).toContain('AlN/环氧导热绝缘界面实验方案')
    expect(visualPanel).toContain('@change="setExperimentDesign($event.target.value)"')
    expect(visualPanel).toContain('@input="updateExperimentFactor(factor.key, $event.target.value)"')
    expect(visualPanel).toContain('@click="selectedExperimentRunCode = run.code"')
    expect(visualPanel).toContain('@click="selectedExperimentScheduleKey = step.key"')
    expect(visualPanel).toContain('applyRecommendedExperimentDesign')
    expect(visualPanel).toContain('lockExperimentPlan')
    expect(visualPanel).toContain('generateExperimentBatch')
    expect(visualPanel).toContain('experimentMaterial: activeExperimentMaterialKey.value')
    expect(visualPanel).toContain('experimentGenerated: experimentBatchGenerated.value')
  })

  it('turns DOE design into a material-specific factor, effect, interaction, and recommendation workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'doe-design')
    const visual = createVisualModel(module)

    expect(visual.mainKind).toBe('matrix')
    expect(interactionModesForModel(visual, module).map((item) => item.key)).toEqual([
      'domain',
      'main-effect',
      'interaction',
      'doe-recommend',
    ])
    expect(visualPanel).toContain('material-doe-layout')
    expect(visualPanel).toContain('doe-main-effect-view')
    expect(visualPanel).toContain('doe-interaction-grid')
    expect(visualPanel).toContain('doe-recommend-view')
    expect(visualPanel).toContain('doeMainEffects')
    expect(visualPanel).toContain('doeInteractionCells')
    expect(visualPanel).toContain('@mouseenter="hoveredDoeInteractionKey = cell.key"')
    expect(visualPanel).toContain('@click="selectedDoeInteractionKey = cell.key"')
    expect(visualPanel).toContain('applyRecommendedDoeRun')
    expect(visualPanel).toContain('generateDoeBatch')
    expect(visualPanel).toContain("['ai-assistant', 'printing-parameters', 'experiment-plan', 'doe-design'].includes(props.module.key)")
  })

  it('turns high-throughput screening into a material-specific threshold and well-selection workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'high-throughput')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '配方空间',
      '掺杂梯度',
      '工艺窗口',
      '目标性能',
      '相纯度',
      '致密度',
      '稳定窗口',
      '命中置信度',
      '放大优先级',
    ])
    expect(visualPanel).toContain('material-screening-layout')
    expect(visualPanel).toContain('Ta掺杂 LLZO 固态电解质')
    expect(visualPanel).toContain('NCM811 高镍正极包覆体系')
    expect(visualPanel).toContain('AlN / 环氧导热复合材料')
    expect(visualPanel).toContain('type="range"')
    expect(visualPanel).toContain('@mouseenter="hoveredScreeningWellCode = well.code"')
    expect(visualPanel).toContain('@click="selectedScreeningWellCode = well.code"')
    expect(visualPanel).toContain('screeningWellRecommendation(activeScreeningWell)')
    expect(visualPanel).toContain('screeningPlatform: activeScreeningPlatformKey.value')
    expect(visualPanel).toContain('screeningThreshold: activeScreeningThreshold.value')
  })

  it('turns material simulation into a multi-scale calculation and experiment-mapping workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'simulation-tasks')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '计算方法',
      '材料体系',
      '结构模型',
      '边界条件',
      '势函数/泛函',
      '收敛标准',
      '计算进度',
      '结果置信度',
      '实验映射',
    ])
    expect(visualPanel).toContain('material-simulation-layout')
    expect(visualPanel).toContain('第一性原理 DFT 电子结构计算')
    expect(visualPanel).toContain('分子动力学 MD 界面与输运计算')
    expect(visualPanel).toContain('相场法组织与烧结演化模拟')
    expect(visualPanel).toContain('@mouseenter="hoveredSimulationJobCode = job.code"')
    expect(visualPanel).toContain('@click="selectSimulationJob(job.code)"')
    expect(visualPanel).toContain('runSimulationAction(activeSimulationJob)')
    expect(visualPanel).toContain('openSimulationExperimentMap')
    expect(visualPanel).toContain('simulationMethod: activeSimulationMethodKey.value')
    expect(visualPanel).toContain('simulationView: activeSimulationResultView.value')
  })

  it('turns process scale-up into a material route, mass-balance, and equipment-capacity workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'scale-up')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料路线',
      '放大倍数',
      '物料衡算',
      '关键设定值',
      '设备能力',
      '工艺窗口',
      '预测收率',
      '批间一致性',
      '中试就绪度',
    ])
    expect(visualPanel).toContain('material-scale-layout')
    expect(visualPanel).toContain('NCM811 高镍正极粉体放大线')
    expect(visualPanel).toContain('Ta掺杂 LLZO 固态电解质放大线')
    expect(visualPanel).toContain('AlN / 环氧导热复合材料放大线')
    expect(visualPanel).toContain('@mouseenter="hoveredScaleStepId = step.id"')
    expect(visualPanel).toContain('@click="selectScaleStep(step.id)"')
    expect(visualPanel).toContain('lockScaleParameters')
    expect(visualPanel).toContain('generateScalePilotBatch')
    expect(visualPanel).toContain('scalePlatform: activeScalePlatformKey.value')
    expect(visualPanel).toContain('scaleView: activeScaleView.value')
  })

  it('turns pilot batches into a material genealogy, release, deviation, and customer-sample workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'pilot-batches')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料体系',
      '中试批次',
      '批次谱系',
      '原料批号',
      '工艺版本',
      '关键质量属性',
      '偏差闭环',
      'QA放行',
      '客户样包',
    ])
    expect(visualPanel).toContain('material-pilot-layout')
    expect(visualPanel).toContain('NCM811 高镍正极中试批次线')
    expect(visualPanel).toContain('Ta掺杂 LLZO 固态电解质中试批次线')
    expect(visualPanel).toContain('AlN / 环氧导热复合材料中试批次线')
    expect(visualPanel).toContain('@mouseenter="hoveredPilotBatchCode = batch.code"')
    expect(visualPanel).toContain('@click="selectPilotBatch(batch.code)"')
    expect(visualPanel).toContain('closeActivePilotDeviation')
    expect(visualPanel).toContain('signPilotRelease')
    expect(visualPanel).toContain('generatePilotCustomerSample')
    expect(visualPanel).toContain('pilotPlatform: activePilotPlatformKey.value')
    expect(visualPanel).toContain('pilotGeneratedSamples: pilotGeneratedSampleCodes.value')
  })

  it('turns thermal-window analysis into a material phase-window and verification workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'thermal-window')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料体系',
      '热处理路线',
      '峰值温度',
      '保温时间',
      '处理气氛',
      '设备装载率',
      '目标晶相/组织',
      '预测性能',
      '窗口置信度',
    ])
    expect(visualPanel).toContain('material-thermal-window-layout')
    expect(visualPanel).toContain('NCM811 高镍正极氧气烧结窗口')
    expect(visualPanel).toContain('Ta掺杂 LLZO 保护粉烧结窗口')
    expect(visualPanel).toContain('Ti-6Al-4V 激光增材件固溶时效窗口')
    expect(visualPanel).toContain('aria-label="峰值温度"')
    expect(visualPanel).toContain('@click="selectThermalPhaseCell(cell)"')
    expect(visualPanel).toContain('applyRecommendedThermalWindow')
    expect(visualPanel).toContain('lockThermalRecipe')
    expect(visualPanel).toContain('generateThermalVerificationBatch')
    expect(visualPanel).toContain('thermalProcess: activeThermalProcessKey.value')
    expect(visualPanel).toContain('thermalGenerated: thermalVerificationGenerated.value')
  })

  it('turns coating management into a material interface, uniformity, defect, and batch workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'coating-process')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料体系',
      '涂层路线',
      '关键工艺参数',
      '界面结构',
      '涂层厚度',
      '覆盖率/面密度',
      '空间均匀性',
      '缺陷风险',
      '性能预测',
    ])
    expect(visualPanel).toContain('material-coating-layout')
    expect(visualPanel).toContain('NCM811 / Al₂O₃ 纳米界面包覆')
    expect(visualPanel).toContain('LLZO / PVDF-HFP 复合电解质膜狭缝涂布')
    expect(visualPanel).toContain('Si/C 水系负极活性层精密涂布')
    expect(visualPanel).toContain('@mouseenter="hoveredCoatingPointCode = point.code"')
    expect(visualPanel).toContain('@click="selectedCoatingPointCode = point.code"')
    expect(visualPanel).toContain('applyRecommendedCoatingParameters')
    expect(visualPanel).toContain('lockCoatingRecipe')
    expect(visualPanel).toContain('generateCoatingVerificationBatch')
    expect(visualPanel).toContain('coatingProcess: activeCoatingProcessKey.value')
    expect(visualPanel).toContain('coatingGenerated: coatingVerificationGenerated.value')
  })

  it('turns additive manufacturing into a material process-map, section, defect, and build workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'printing-parameters')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料体系',
      '成形路线',
      '关键工艺参数',
      '能量输入',
      '熔池/固化层',
      '预测致密度',
      '缺陷风险',
      '性能预测',
      '构建任务',
    ])
    expect(visualPanel).toContain('material-printing-layout')
    expect(visualPanel).toContain('Ti-6Al-4V 激光选区熔化参数窗口')
    expect(visualPanel).toContain('AlSi10Mg 激光选区熔化成形窗口')
    expect(visualPanel).toContain('SiC 陶瓷浆料DLP光固化成形窗口')
    expect(visualPanel).toContain('@click="selectPrintingMapCell(cell)"')
    expect(visualPanel).toContain('applyRecommendedPrintingParameters')
    expect(visualPanel).toContain('lockPrintingRecipe')
    expect(visualPanel).toContain('generatePrintingBuildTask')
    expect(visualPanel).toContain("['ai-assistant', 'printing-parameters', 'experiment-plan', 'doe-design'].includes(props.module.key)")
    expect(visualPanel).toContain("activePrintingView.value = printingSpecialViewMap[view]")
    expect(visualPanel).toContain('printingProcess: activePrintingProcessKey.value')
    expect(visualPanel).toContain('printingParameters: printingParameterValues.value')
    expect(visualPanel).toContain('printingGenerated: printingBuildGenerated.value')
  })

  it('renders the business family and view code in each specialized page header', () => {
    expect(visualPanel).toContain('visual-family-${visualFamilyForModel(model)}')
    expect(visualPanel).toContain('special-view-identity')
    expect(visualPanel).toContain('visualFamilyLabel(model)')
    expect(visualPanel).toContain('visualViewCode(model, module.index)')
  })

  it('removes duplicated specialized titles and merges identity into the interaction toolbar', () => {
    expect(visualPanel).toContain("v-else-if=\"model.type !== 'specialized'\"")
    expect(visualPanel).toContain('special-view-identity')
    expect(visualPanel).not.toContain('<section class="special-hero">')
  })

  it('switches different data types inside the same specialized display station', () => {
    expect(visualPanel).toContain('special-view-tabs')
    expect(visualPanel).toContain('special-view-stage')
    expect(visualPanel).toContain("activeSpecialRenderer === 'domain'")
    expect(visualPanel).toContain("activeSpecialRenderer === 'trend'")
    expect(visualPanel).toContain("activeSpecialRenderer === 'compare'")
    expect(visualPanel).toContain("activeSpecialRenderer === 'matrix'")
    expect(visualPanel).toContain('station-evidence-view')
    expect(visualPanel).toContain('station-ranking-view')
    expect(visualPanel).toContain('@click="setSpecialView(view.key)"')
  })

  it('assigns page-specific interaction modes instead of the same four tabs everywhere', () => {
    const modesFor = (key) => {
      const module = moduleCatalog.find((item) => item.key === key)
      return interactionModesForModel(createVisualModel(module), module).map((item) => item.label)
    }

    expect(modesFor('formula-optimization')).toEqual(['目标雷达', 'DOE候选', '收敛轨迹', '配方建议'])
    expect(modesFor('mechanical')).toEqual(['应力应变', '模量韧性', '批次对比', '断口证据'])
    expect(modesFor('thermal')).toEqual(['DSC曲线', 'TGA失重', '热物性', '热窗口'])
    expect(modesFor('experiment-plan')).toEqual(['因子设计', '运行矩阵', '测试排程', '样品编码'])
    expect(modesFor('doe-design')).toEqual(['因子矩阵', '主效应', '交互效应', '推荐组合'])
    expect(modesFor('simulation-tasks')).toEqual(['计算队列', '收敛判读', '结构结果', '实验映射'])
    expect(modesFor('scale-up')).toEqual(['放大路线', '物料衡算', '设备能力', '工艺冻结'])
    expect(modesFor('pilot-batches')).toEqual(['批次放行', '质量属性', '偏差闭环', '客户送样'])
    expect(modesFor('thermal-window')).toEqual(['温程曲线', '相区窗口', '批次对照', '工艺建议'])
    expect(modesFor('coating-process')).toEqual(['涂层剖面', '均匀性取样', '缺陷诊断', '批次对照'])
    expect(modesFor('printing-parameters')).toEqual(['成形参数域', '熔池/固化层', '缺陷诊断', '构建批次'])
    expect(modesFor('project-initiation')).toEqual(['需求场景', '指标门槛', '路线沙盘', '立项边界'])
    expect(modesFor('task-kanban')).toEqual(['材料任务流', '依赖链', '资源排程', '阻塞闭环', '验收交接'])
    expect(modesFor('budget')).toEqual(['项目资金池', '燃尽预测', '阶段拨款', '偏差归因', '降本推演'])
    expect(modesFor('milestone-gantt')).toEqual(['时间计划', '关键路径', '资源负荷', '风险节点', '验收证据'])
    expect(modesFor('stage-review')).toEqual(['阶段材料', '准入门槛', '未决问题', '放行签审'])
    expect(new Set([modesFor('formula-optimization').join('|'), modesFor('mechanical').join('|'), modesFor('thermal').join('|')]).size).toBe(3)
    expect(modesFor('project-initiation')).not.toEqual(modesFor('stage-review'))
    for (const key of ['project-initiation', 'stage-review']) {
      const module = moduleCatalog.find((item) => item.key === key)
      expect(interactionModesForModel(createVisualModel(module), module)[0].key).toBe('domain')
    }
  })

  it('uses different material decision semantics for initiation, scheduling, and stage release', () => {
    const semanticsFor = (key) => {
      const module = moduleCatalog.find((item) => item.key === key)
      return materialSemanticsFor(module, createVisualModel(module))
    }
    const initiation = semanticsFor('project-initiation')
    const milestone = semanticsFor('milestone-gantt')
    const stageReview = semanticsFor('stage-review')

    expect(initiation.view).toBe('新材料立项决策台')
    expect(milestone.view).toBe('样品—测试—中试里程碑')
    expect(stageReview.view).toBe('材料阶段门放行台')
    expect(new Set([initiation.metrics.join('|'), milestone.metrics.join('|'), stageReview.metrics.join('|')]).size).toBe(3)
    expect(initiation.dimensions).toContain('应用需求')
    expect(stageReview.dimensions).toContain('下阶段就绪度')
  })

  it('turns the milestone gantt into a project-specific evidence planning station', () => {
    expect(visualPanel).toContain('gantt-project-header')
    expect(visualPanel).toContain('gantt-project-switcher')
    expect(visualPanel).toContain('gantt-view-tabs')
    expect(visualPanel).toContain("activeGanttView === 'critical'")
    expect(visualPanel).toContain("activeGanttView === 'resource'")
    expect(visualPanel).toContain("activeGanttView === 'evidence'")
    expect(visualPanel).toContain('gantt-resource-row')
    expect(visualPanel).toContain('gantt-risk-row')
    expect(visualPanel).toContain('gantt-evidence-row')
    expect(visualPanel).toContain('@mouseenter="hoveredGanttPhase = task.phase"')
    expect(visualPanel).toContain('@click="selectedGanttPhase = task.phase"')
    expect(visualPanel).toContain('ganttTaskRecommendation(activeGanttTask)')
    expect(visualPanel).toContain('openGanttEvidence(activeGanttTask)')
    expect(visualPanel).toContain('analyzeGanttMilestone(activeGanttTask)')
    expect(visualPanel).toContain("emit('analyze-milestone'")
    expect(visualPanel).toContain('contextualGanttProject')
    expect(visualPanel).toContain('ganttProject: activeGanttProjectKey.value')
    expect(visualPanel).toContain('ganttView: activeGanttView.value')
  })

  it('turns material risk alerts into five distinct closure workspaces', () => {
    const module = moduleCatalog.find((item) => item.key === 'risk-alert')
    const modes = interactionModesForModel(createVisualModel(module), module)

    expect(modes.map((mode) => mode.label)).toEqual(['风险热区', '传播链', '处置闭环', '监测趋势', '关闭证据'])
    expect(visualPanel).toContain('material-risk-workbench')
    expect(visualPanel).toContain("activeSpecialView === 'domain'")
    expect(visualPanel).toContain("activeSpecialView === 'propagation'")
    expect(visualPanel).toContain("activeSpecialView === 'closure'")
    expect(visualPanel).toContain("activeSpecialView === 'risk-trend'")
    expect(visualPanel).toContain('material-risk-evidence')
    expect(visualPanel).toContain('@click="toggleRiskControl(activeProjectNode, control)"')
    expect(visualPanel).toContain('@mouseenter="hoveredRiskTrendIndex = point.index"')
    expect(visualPanel).toContain('openRiskEvidence(activeProjectNode)')
    expect(visualPanel).toContain('analyzeMaterialRisk(activeProjectNode)')
    expect(visualPanel).toContain("emit('analyze-risk'")
    expect(visualPanel).toContain('syncRiskFromContext()')
  })

  it('provides hover and click interactions for trend points, sample rows, and evidence nodes', () => {
    expect(visualPanel).toContain('@mouseenter="hoveredTrendIndex = index"')
    expect(visualPanel).toContain('@click="selectedTrendIndex = index"')
    expect(visualPanel).toContain('@mouseenter="hoveredRecordCode = record.code"')
    expect(visualPanel).toContain('@click="selectedRecordCode = record.code"')
    expect(visualPanel).toContain('@click="activeEvidenceIndex = index"')
    expect(visualPanel).toContain('@click="selectedMatrixIndex = index"')
    expect(visualPanel).toContain('@click="selectedRankCode = record.code"')
    expect(visualPanel).toContain('aria-live="polite"')
  })

  it('switches the cockpit between project, milestone, risk, and AI management perspectives', () => {
    expect(visualPanel).toContain('class="cockpit-perspective-switch"')
    expect(visualPanel).toContain('@click="setCockpitPerspective(perspective.key)"')
    expect(visualPanel).toContain('v-for="(item, index) in cockpitOrbitCards"')
    expect(visualPanel).toContain('v-for="(item, index) in cockpitKpis"')
    expect(visualPanel).toContain('const cockpitHero = computed')
    expect(visualPanel).toContain('clearCockpitPins()')
  })

  it('keeps shared display-station text readable across specialized pages', () => {
    expect(visualPanel).toMatch(/\.special-view-tabs button\s*{[^}]*font-size:\s*15px/s)
    expect(visualPanel).toMatch(/\.special-view-tabs button em\s*{[^}]*font-size:\s*13px/s)
    expect(visualPanel).toMatch(/\.station-record-table > button > strong\s*{[^}]*font-size:\s*16px/s)
    expect(visualPanel).toMatch(/\.station-evidence-route button strong\s*{[^}]*font-size:\s*16px/s)
    expect(visualPanel).toMatch(/\.station-matrix-cells button > strong\s*{[^}]*font-size:\s*16px/s)
    expect(visualPanel).toMatch(/\.station-matrix-inspector > div span\s*{[^}]*font-size:\s*14px/s)
    expect(visualPanel).toMatch(/\.station-ranking-list button > strong\s*{[^}]*font-size:\s*16px/s)
  })

  it('remembers each page interaction view and selected data inside the current session', () => {
    expect(visualPanel).toContain('new-material-interaction-state')
    expect(visualPanel).toContain('restoreInteractionState')
    expect(visualPanel).toContain('persistInteractionState')
    expect(visualPanel).toContain('window.sessionStorage')
  })

  it('uses material-specific working views for the AI module pages', () => {
    expect(visualPanel).toContain("model.mainKind === 'command'")
    expect(visualPanel).toContain("model.mainKind === 'form'")
    expect(visualPanel).toContain("model.mainKind === 'compare'")
    expect(visualPanel).toContain("model.mainKind === 'radar'")
    expect(visualPanel).toContain('material-ai-workbench')
    expect(visualPanel).toContain('material-ai-intents')
    expect(visualPanel).toContain('material-ai-tool-route')
    expect(visualPanel).toContain('material-ai-run-log')
    expect(visualPanel).toContain('material-ai-form-workbench')
    expect(visualPanel).toContain('ai-compare-layout')
    expect(visualPanel).toContain('ai-radar-layout')
    expect(visualPanel).not.toContain('v-if="isSpecializedGroup(model, \'ai\')"')
  })

  it('renders the material knowledge graph as an interactive structure-process-property network', () => {
    const module = moduleCatalog.find((item) => item.key === 'knowledge-graph')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '材料体系',
      '化学组成',
      '晶相结构',
      '界面缺陷',
      '制备工艺',
      '工艺窗口',
      '关键性能',
      '失效模式',
      '应用场景',
    ])
    expect(visualPanel).toContain("model.mainKind === 'network'")
    expect(visualPanel).toContain('material-graph-layout')
    expect(visualPanel).toContain('materialGraphPathOptions')
    expect(visualPanel).toContain('@mouseenter="hoveredMaterialGraphNode = node.id"')
    expect(visualPanel).toContain('@click="selectedMaterialGraphNode = node.id"')
    expect(visualPanel).toContain('activeMaterialGraphRelations')
    expect(visualPanel).toContain('materialGraphPath: activeMaterialGraphPath.value')
  })

  it('turns carbon footprint into a material lifecycle and reduction-scenario workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'carbon-footprint')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '锂镍钴原料',
      '前驱体合成',
      '高温烧结',
      '表面包覆',
      '实验能耗',
      '厂内公辅',
      '包装运输',
      '单位碳强度',
      '减排潜力',
    ])
    expect(visualPanel).toContain('material-carbon-layout')
    expect(visualPanel).toContain('materialCarbonBoundaryOptions')
    expect(visualPanel).toContain('materialCarbonScenarioOptions')
    expect(visualPanel).toContain('@mouseenter="hoveredMaterialCarbonStage = stage.id"')
    expect(visualPanel).toContain('@click="selectedMaterialCarbonStage = stage.id"')
    expect(visualPanel).toContain('materialCarbonScenarioDelta(scenario)')
    expect(visualPanel).toContain('materialCarbonBoundary: activeMaterialCarbonBoundaryKey.value')
  })

  it('turns material supply into an interactive BOM and supplier-risk workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'cost-supply')
    const visual = createVisualModel(module)

    expect(visual.matrix.map((item) => item.label)).toEqual([
      '锂盐成本',
      '镍钴前驱体',
      'LLZO粉体',
      '导电与包覆',
      '能源与气氛',
      '采购交期',
      '单一来源风险',
      '替代料成熟度',
      '单位材料成本',
    ])
    expect(visualPanel).toContain('material-supply-layout')
    expect(visualPanel).toContain('materialSupplyPlatformOptions')
    expect(visualPanel).toContain('materialSupplyScenarioOptions')
    expect(visualPanel).toContain('@mouseenter="hoveredMaterialSupplyItem = item.id"')
    expect(visualPanel).toContain('@click="selectedMaterialSupplyItem = item.id"')
    expect(visualPanel).toContain('materialSupplyScenarioDelta(scenario)')
    expect(visualPanel).toContain('materialSupplyPlatform: activeMaterialSupplyPlatformKey.value')
  })

  it('keeps the five intelligent-management page headers visually consistent', () => {
    const keys = ['ai-assistant', 'ai-form-fill', 'material-comparison', 'formula-optimization', 'experiment-plan']
    const headerFamilies = keys.map((key) => {
      const module = moduleCatalog.find((item) => item.key === key)
      return pageHeaderFamilyForModule(module, createVisualModel(module))
    })

    expect(new Set(headerFamilies)).toEqual(new Set(['ai']))
  })

  it('does not reuse the same layout for every page inside major dashboard groups', () => {
    const grouped = moduleCatalog
      .filter((module) => module.pageType === 'module')
      .reduce((map, module) => {
        const visual = createVisualModel(module)
        const signature = visual.signature || `${visual.type}:${visual.layout || 'base'}`
        map.set(module.category, new Set([...(map.get(module.category) || []), signature]))
        return map
      }, new Map())

    for (const category of ['项目管理', '材料数据', '测试分析']) {
      const encodedCategory = [...grouped.keys()].find((key) => key.includes(category))
      if (encodedCategory) {
        expect(grouped.get(encodedCategory).size).toBeGreaterThanOrEqual(5)
      }
    }
  })

  it('labels high-throughput material wells instead of showing anonymous progress rings', () => {
    expect(visualPanel).toContain("model.mainKind === 'plate'")
    expect(visualPanel).toContain('screening-well-grid')
    expect(visualPanel).toContain('孔位')
    expect(visualPanel).toContain('命中阈值')
    expect(visualPanel).toContain('screeningStatusLabel')
    expect(visualPanel).not.toContain('plate-progress-board')
  })

  it('makes material-topic visuals selectable and evidence-backed', () => {
    expect(visualPanel).toContain('nano-legend')
    expect(visualPanel).toContain('material-topic-inspector')
    expect(visualPanel).toContain('@mouseenter="previewTopicNode(item)"')
    expect(visualPanel).toContain('@click="selectTopicNode(item)"')
    expect(visualPanel).toContain('试验依据')
    expect(visualPanel).toContain('material-topic-icon-large')
    expect(visualPanel).toContain('spectrum-axis')
    expect(visualPanel).toContain('spectrumAxisTicks')
  })

  it('gives material-topic diagrams enough visual weight', () => {
    expect(visualPanel).toMatch(/\.material-topic-icon-large\s*{[^}]*min-height:\s*420px/s)
    expect(visualPanel).toContain('grid-template-columns: repeat(3, 112px)')
    expect(visualPanel).toMatch(/\.polymer-chain > \.material-topic-node\s*{[^}]*width:\s*64px;[^}]*height:\s*64px/s)
    expect(visualPanel).toMatch(/\.phase-triangle\s*{[^}]*width:\s*380px;[^}]*height:\s*310px/s)
    expect(visualPanel).toMatch(/\.reaction-path \.material-topic-node\s*{[^}]*width:\s*116px;[^}]*height:\s*116px/s)
    expect(visualPanel).toContain('`${48 + item.score * 0.62}px`')
  })

  it('provides dedicated explorer datasets for all nine material topics', () => {
    const expectedCounts = {
      'battery-materials': 5,
      semiconductor: 9,
      polymer: 8,
      alloy: 3,
      ceramic: 4,
      nanomaterial: 9,
      composite: 4,
      biomaterial: 4,
      catalyst: 4,
    }

    for (const [key, expectedCount] of Object.entries(expectedCounts)) {
      const module = moduleCatalog.find((item) => item.key === key)
      const explorer = createVisualModel(module).topicExplorer
      expect(explorer.items).toHaveLength(expectedCount)
      expect(explorer.items.every((item) => item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
    }
  })

  it('uses material-system-specific records instead of a repeated generic trio', () => {
    const visuals = moduleCatalog
      .filter((module) => module.pageType === 'module' && module.key !== 'milestone-gantt')
      .map((module) => createVisualModel(module))
    const firstMaterials = new Set(visuals.map((visual) => visual.records?.[0]?.material).filter(Boolean))
    const recordText = visuals.flatMap((visual) => visual.records || []).map((record) => record.material).join(' / ')

    expect(firstMaterials.size).toBeGreaterThanOrEqual(18)
    expect(recordText).not.toContain('高镍三元 / 石墨烯 / LLZO')
    expect(recordText).not.toContain('复合材料 / 陶瓷 / 高分子')
    expect(recordText).toContain('Ta掺杂LLZO固态电解质')
    expect(recordText).toContain('AlSi10Mg增材制造合金')
  })

  it('provides selectable material evidence for every material-data page', () => {
    const expectedCounts = {
      'material-library': 6,
      'sample-tracking': 6,
      'batch-records': 5,
      'property-tests': 6,
      characterization: 9,
      'process-parameters': 6,
      'lab-notebook': 5,
      'data-quality': 9,
      'data-import': 5,
      'data-export': 5,
    }

    for (const [key, expectedCount] of Object.entries(expectedCounts)) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.dataExplorer.items).toHaveLength(expectedCount)
      expect(visual.dataExplorer.items.every((item) => item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
      expect(visual.records.every((record) => !record.material.includes('高镍三元 / 石墨烯 / LLZO'))).toBe(true)
    }

    expect(visualPanel).toContain('data-evidence-inspector')
    expect(visualPanel).toContain('@mouseenter="previewDataNode(item)"')
    expect(visualPanel).toContain('@click="selectDataNode(item)"')
    expect(visualPanel).toContain('data-svg-point')
    expect(visualPanel).toContain('function dataNodeStyle(item = {}')
    expect(visualPanel).toContain('if (!item) return')
  })

  it('provides page-specific evidence workbenches for literature, patents, standards, and achievements', () => {
    const expectedCounts = {
      literature: 7,
      'patent-risk': 9,
      standards: 6,
      achievement: 6,
    }

    for (const [key, expectedCount] of Object.entries(expectedCounts)) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.knowledgeExplorer.items).toHaveLength(expectedCount)
      expect(visual.knowledgeExplorer.items.every((item) => item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
    }

    expect(visualPanel).toContain('literature-cluster-map')
    expect(visualPanel).toContain('patent-claim-landscape')
    expect(visualPanel).toContain('standard-evidence-table')
    expect(visualPanel).toContain('achievement-vault-grid')
    expect(visualPanel).toContain('knowledge-evidence-inspector')
    expect(visualPanel).toContain('@mouseenter="previewKnowledgeNode(item)"')
    expect(visualPanel).toContain('@click="selectKnowledgeNode(item)"')
    expect(visualPanel).toContain('function knowledgeNodeStyle(item = {}')
  })

  it('turns laboratory management into material-specific scheduling and reagent safety workbenches', () => {
    for (const key of ['equipment-booking', 'reagent-safety']) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.labExplorer.items).toHaveLength(7)
      expect(visual.labExplorer.items.every((item) => item.code && item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
      expect(visual.records.every((record) => !record.material.includes('PEEK复合试样'))).toBe(true)
    }

    expect(visualPanel).toContain('equipment-schedule-board')
    expect(visualPanel).toContain('equipment-conflict-board')
    expect(visualPanel).toContain('reagent-inventory-ledger')
    expect(visualPanel).toContain('reagent-hazard-map')
    expect(visualPanel).toContain('reagent-training-proof')
    expect(visualPanel).toContain('lab-evidence-inspector')
    expect(visualPanel).toContain('@mouseenter="previewLabNode(item)"')
    expect(visualPanel).toContain('@click="selectLabNode(item)"')
    expect(visualPanel).toContain('function labNodeStyle(item = {}')
  })

  it('turns system governance into material approval, field permission, audit, and report workbenches', () => {
    const expectedCounts = {
      'approval-flow': 6,
      roles: 6,
      'system-log': 7,
      'report-center': 6,
    }

    for (const [key, expectedCount] of Object.entries(expectedCounts)) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.governanceExplorer.items).toHaveLength(expectedCount)
      expect(visual.governanceExplorer.items.every((item) => item.code && item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
      expect(visual.records.every((record) => !record.material.includes('LLZO中试项目记录'))).toBe(true)
    }

    expect(visualPanel).toContain('governance-approval-flow')
    expect(visualPanel).toContain('governance-role-matrix')
    expect(visualPanel).toContain('governance-audit-stream')
    expect(visualPanel).toContain('governance-report-assembly')
    expect(visualPanel).toContain('governance-evidence-inspector')
    expect(visualPanel).toContain('@mouseenter="previewGovernanceNode(item)"')
    expect(visualPanel).toContain('@click="selectGovernanceNode(item)"')
    expect(visualPanel).toContain('function governanceNodeStyle(item = {}')
  })

  it('turns customer samples and competitor benchmarking into material commercialization workbenches', () => {
    for (const key of ['customer-samples', 'competitor']) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.commercialExplorer.items).toHaveLength(6)
      expect(visual.commercialExplorer.items.every((item) => item.code && item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
      expect(visual.records.every((record) => !record.material.includes('PPS/CF复合粒料'))).toBe(true)
    }

    expect(visualPanel).toContain('customer-sample-flow')
    expect(visualPanel).toContain('customer-spec-table')
    expect(visualPanel).toContain('customer-feedback-board')
    expect(visualPanel).toContain('competitor-landscape-grid')
    expect(visualPanel).toContain('competitor-benchmark-matrix')
    expect(visualPanel).toContain('competitor-route-gap')
    expect(visualPanel).toContain('commercial-evidence-inspector')
    expect(visualPanel).toContain('@mouseenter="previewCommercialNode(item)"')
    expect(visualPanel).toContain('@click="selectCommercialNode(item)"')
    expect(visualPanel).toContain('function commercialNodeStyle(item = {}')
  })

  it('provides dedicated interactive evidence for every test-analysis page', () => {
    const expectedCounts = {
      'particle-size': 9,
      electrochemical: 6,
      mechanical: 5,
      thermal: 5,
      optical: 9,
      reliability: 9,
      'failure-analysis': 4,
    }

    for (const [key, expectedCount] of Object.entries(expectedCounts)) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.analysisExplorer.items).toHaveLength(expectedCount)
      expect(visual.analysisExplorer.items.every((item) => item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
      expect(visual.records.every((record) => !record.material.includes('高镍三元 / 石墨烯 / LLZO'))).toBe(true)
    }

    expect(visualPanel).toContain('analysis-evidence-inspector')
    expect(visualPanel).toContain('@mouseenter="previewAnalysisNode(item)"')
    expect(visualPanel).toContain('@click="selectAnalysisNode(item)"')
    expect(visualPanel).toContain('analysis-svg-point')
    expect(visualPanel).toContain('distribution-bin')
  })

  it('uses different analysis instruments for mechanical, thermal, reliability, and failure pages', () => {
    expect(visualPanel).toContain("model.mainKind === 'curve'")
    expect(visualPanel).toContain("model.mainKind === 'thermal'")
    expect(visualPanel).toContain("model.mainKind === 'reliability'")
    expect(visualPanel).toContain("model.mainKind === 'fishbone'")
    expect(visualPanel).toContain('analysis-mechanical-layout')
    expect(visualPanel).toContain('analysis-thermal-layout')
    expect(visualPanel).toContain('analysis-reliability-layout')
    expect(visualPanel).toContain('analysis-fishbone-layout')
    expect(visualPanel).toContain('stressStrainPoints()')
    expect(visualPanel).toContain("thermalAnalysisPoints('dsc')")
    expect(visualPanel).toContain('reliabilityLevel(item.score)')
    expect(visualPanel).toContain('fishbone-root-map')
  })

  it('provides dedicated material decision datasets for every project-management page', () => {
    const expectedCounts = {
      'project-portfolio': 6,
      'project-initiation': 4,
      'stage-review': 4,
      'task-kanban': 8,
      'risk-alert': 6,
      budget: 6,
    }

    for (const [key, expectedCount] of Object.entries(expectedCounts)) {
      const module = moduleCatalog.find((item) => item.key === key)
      const visual = createVisualModel(module)
      expect(visual.projectExplorer.items).toHaveLength(expectedCount)
      expect(visual.projectExplorer.items.every((item) => item.label && item.value && item.status && item.detail && item.evidence)).toBe(true)
      expect(visual.records.every((record) => !record.material.includes('高镍三元 / 石墨烯 / LLZO'))).toBe(true)
    }

    expect(createVisualModel(moduleCatalog.find((item) => item.key === 'task-kanban')).projectExplorer.columns).toHaveLength(4)
    expect(visualPanel).toContain('material-project-portfolio-layout')
    expect(visualPanel).toContain('material-budget-workbench')
    expect(visualPanel).toContain('project-decision-inspector')
    expect(visualPanel).toContain('@mouseenter="previewProjectNode(item)"')
    expect(visualPanel).toContain('@click="selectProjectNode(item)"')
    expect(visualPanel).toContain('portfolio-bubble')
    expect(visualPanel).toContain('budget-project-allocation')
  })

  it('provides a dedicated multi-candidate material initiation decision workbench', () => {
    const module = moduleCatalog.find((item) => item.key === 'project-initiation')
    const candidates = createVisualModel(module).projectExplorer.items

    expect(candidates.map((item) => item.value)).toEqual(['条件立项', '暂缓补证', '建议立项', '条件立项'])
    expect(candidates.every((item) => item.proposalId && item.materialId && item.application && item.targetGate)).toBe(true)
    expect(candidates.every((item) => item.requirements.length === 4)).toBe(true)
    expect(candidates.every((item) => item.routes.length === 3)).toBe(true)
    expect(candidates.every((item) => item.criteria.length === 4)).toBe(true)
    expect(visualPanel).toContain('material-initiation-workbench')
    expect(visualPanel).toContain("activeSpecialView === 'target-threshold'")
    expect(visualPanel).toContain("activeSpecialView === 'route-review'")
    expect(visualPanel).toContain('selectInitiationRoute(route)')
    expect(visualPanel).toContain('openInitiationMaterial(activeProjectNode)')
    expect(visualPanel).toContain('analyzeMaterialInitiation(activeProjectNode)')
    expect(visualPanel).toContain("emit('navigate', candidate.evidenceModule || 'property-tests')")
  })

  it('provides a material task workbench with dependencies, resources, blockers, and evidence handoff', () => {
    const module = moduleCatalog.find((item) => item.key === 'task-kanban')
    const tasks = createVisualModel(module).projectExplorer.items

    expect(tasks).toHaveLength(8)
    expect(tasks.every((task) => task.taskId && task.projectId && task.materialId && task.resource)).toBe(true)
    expect(tasks.every((task) => task.dependencies.length >= 2 && task.downstream.length >= 1)).toBe(true)
    expect(tasks.filter((task) => task.blocker)).toHaveLength(3)
    expect(tasks.filter((task) => task.evidenceStatus === '已验收')).toHaveLength(2)
    expect(visualPanel).toContain('material-task-workbench')
    expect(visualPanel).toContain("activeSpecialView === 'task-dependency'")
    expect(visualPanel).toContain("activeSpecialView === 'task-resource'")
    expect(visualPanel).toContain("activeSpecialView === 'task-blocker'")
    expect(visualPanel).toContain('toggleTaskBlockerAction(activeTaskBlocker, action)')
    expect(visualPanel).toContain('advanceMaterialTask(activeProjectNode)')
    expect(visualPanel).toContain('analyzeMaterialTask(activeProjectNode)')
  })

  it('provides a material project funding workbench with burn, gate, variance, and saving decisions', () => {
    const module = moduleCatalog.find((item) => item.key === 'budget')
    const budgets = createVisualModel(module).projectExplorer.items

    expect(budgets).toHaveLength(6)
    expect(budgets.reduce((sum, item) => sum + item.planned, 0)).toBe(680)
    expect(budgets.filter((item) => item.forecast > item.planned)).toHaveLength(2)
    expect(budgets.every((item) => item.objectId && item.materialId && item.evidenceId)).toBe(true)
    expect(budgets.every((item) => item.monthly.length === 6 && item.categories.length === 4)).toBe(true)
    expect(budgets.every((item) => item.gate.requirements.length === 3 && item.drivers.length === 2 && item.savings.length === 2)).toBe(true)
    expect(visualPanel).toContain('material-budget-workbench')
    expect(visualPanel).toContain("activeSpecialView === 'budget-burn'")
    expect(visualPanel).toContain("activeSpecialView === 'budget-gate'")
    expect(visualPanel).toContain("activeSpecialView === 'budget-variance'")
    expect(visualPanel).toContain('requestBudgetGateRelease(activeProjectNode)')
    expect(visualPanel).toContain('toggleBudgetSavingAdoption(activeProjectNode, activeBudgetSaving)')
    expect(visualPanel).toContain('analyzeMaterialBudget(activeProjectNode)')
  })

  it('provides a material-object driven AI collaboration workbench with direct results', () => {
    const workspace = createVisualModel(moduleCatalog.find((item) => item.key === 'ai-assistant')).aiWorkspace

    expect(workspace.contexts.map((item) => item.key)).toEqual(['llzo', 'ncm811', 'cfpeek'])
    expect(workspace.intents).toHaveLength(4)
    expect(visualPanel).toContain('material-ai-workbench')
    expect(visualPanel).toContain('直接研判结果')
    expect(visualPanel).toContain("activeSpecialMode.key === 'tool-route'")
    expect(visualPanel).toContain('material-ai-run-log')
    expect(visualPanel).toContain('executeAiWorkspace')
    expect(visualPanel).toContain('toggleAiWorkspaceWriteback')
    expect(visualPanel).toContain("emit('analyze-ai-workspace'")
  })

  it('turns AI form filling into a material-source mapping and writeback workbench', () => {
    const workspace = createVisualModel(moduleCatalog.find((item) => item.key === 'ai-form-fill')).formWorkspace

    expect(workspace.sources).toHaveLength(3)
    expect(visualPanel).toContain('material-ai-form-workbench')
    expect(visualPanel).toContain('材料对象字段提取与写回')
    expect(visualPanel).toContain('selectAiFormSource(source)')
    expect(visualPanel).toContain('applyAiFormCandidate(candidate)')
    expect(visualPanel).toContain('verifyAiFormFields')
    expect(visualPanel).toContain('generateAiFormWriteback')
    expect(visualPanel).toContain('aiFormFieldOverrides')
    expect(visualPanel).toContain('openAiFormTarget')
    expect(visualPanel).not.toContain('class="special-layout ai-form-layout"')
  })
})
