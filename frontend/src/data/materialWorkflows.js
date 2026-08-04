import { visualFamilyForModel } from './visualFamilies.js'

const workflowDefinitions = {
  workbench: {
    label: '智能研发总链',
    stages: [
      ['全局研判', 'overview-workbench', '研发总览'],
      ['项目决策', 'project-portfolio', '项目组合'],
      ['材料设计', 'material-library', '配方数据'],
      ['验证判读', 'property-tests', '测试证据'],
      ['风险闭环', 'risk-alert', '风险处置'],
    ],
  },
  ai: {
    label: '材料智能设计链',
    stages: [
      ['需求解析', 'ai-form-fill', '需求抽取'],
      ['候选评价', 'material-comparison', '材料对比'],
      ['配方设计', 'formula-optimization', '智能优化'],
      ['实验编排', 'experiment-plan', '方案生成'],
      ['智能协同', 'ai-assistant', 'AI执行'],
    ],
  },
  project: {
    label: '研发项目推进链',
    stages: [
      ['需求立项', 'project-initiation', '立项评审'],
      ['路线组合', 'project-portfolio', '项目组合'],
      ['计划执行', 'milestone-gantt', '里程碑'],
      ['阶段决策', 'stage-review', '阶段门'],
      ['风险闭环', 'risk-alert', '风险处置'],
    ],
  },
  data: {
    label: '材料数据证据链',
    stages: [
      ['配方定义', 'material-library', '配方版本'],
      ['样品批次', 'sample-tracking', '样品谱系'],
      ['结构工艺', 'characterization', '表征证据'],
      ['质量治理', 'data-quality', '可信数据'],
      ['证据交付', 'data-export', '研发数据包'],
    ],
  },
  process: {
    label: '实验与工艺验证链',
    stages: [
      ['实验设计', 'doe-design', 'DOE设计'],
      ['候选筛选', 'high-throughput', '高通量筛选'],
      ['窗口固化', 'process-parameters', '工艺窗口'],
      ['放大验证', 'scale-up', '工艺放大'],
      ['中试交付', 'pilot-batches', '中试批次'],
    ],
  },
  analysis: {
    label: '材料测试判读链',
    stages: [
      ['样品接收', 'sample-tracking', '样品追踪'],
      ['结构表征', 'characterization', '表征解析'],
      ['性能判读', 'property-tests', '性能测试'],
      ['寿命验证', 'reliability', '可靠性'],
      ['失效闭环', 'failure-analysis', '根因验证'],
    ],
  },
  materials: {
    label: '材料体系研发链',
    stages: [
      ['体系定义', 'battery-materials', '材料体系'],
      ['配方制备', 'material-library', '配方版本'],
      ['结构解析', 'characterization', '结构表征'],
      ['性能验证', 'property-tests', '性能测试'],
      ['中试转化', 'pilot-batches', '中试放大'],
    ],
  },
  knowledge: {
    label: '研发知识成果链',
    stages: [
      ['技术情报', 'literature', '文献证据'],
      ['专利边界', 'patent-risk', '专利风险'],
      ['规范约束', 'standards', '标准映射'],
      ['知识关联', 'knowledge-graph', '知识图谱'],
      ['成果转化', 'achievement', '成果归档'],
    ],
  },
  commerce: {
    label: '材料产业转化链',
    stages: [
      ['中试样包', 'pilot-batches', '中试交付'],
      ['客户验证', 'customer-samples', '客户送样'],
      ['市场对标', 'competitor', '竞品对标'],
      ['成本低碳', 'cost-supply', '供应评估'],
      ['转化归档', 'achievement', '成果转化'],
    ],
  },
  lab: {
    label: '智能实验保障链',
    stages: [
      ['方案准备', 'experiment-plan', '实验方案'],
      ['安全准入', 'reagent-safety', '试剂安全'],
      ['资源排程', 'equipment-booking', '设备预约'],
      ['样品流转', 'sample-tracking', '样品追踪'],
      ['数据归档', 'lab-notebook', '实验记录'],
    ],
  },
  governance: {
    label: '研发治理审计链',
    stages: [
      ['流程审批', 'approval-flow', '研发审批'],
      ['角色授权', 'roles', '权限角色'],
      ['行为审计', 'system-log', '审计日志'],
      ['指标交付', 'report-center', '研发报表'],
      ['成果归档', 'achievement', '成果证据'],
    ],
  },
}

const activeSlotGroups = [
  new Set([
    'overview-workbench', 'ai-form-fill', 'project-initiation', 'material-library', 'literature',
    'battery-materials', 'semiconductor', 'polymer', 'alloy', 'ceramic', 'nanomaterial',
    'composite', 'biomaterial', 'catalyst', 'reagent-safety', 'approval-flow',
  ]),
  new Set([
    'material-comparison', 'project-portfolio', 'budget', 'sample-tracking', 'batch-records',
    'lab-notebook', 'high-throughput', 'simulation-tasks', 'customer-samples', 'patent-risk',
    'equipment-booking', 'roles',
  ]),
  new Set([
    'formula-optimization', 'milestone-gantt', 'task-kanban', 'property-tests', 'characterization',
    'process-parameters', 'data-import', 'doe-design', 'thermal-window', 'coating-process',
    'printing-parameters', 'particle-size', 'electrochemical', 'mechanical', 'thermal', 'optical',
    'competitor', 'standards', 'knowledge-graph', 'system-log',
  ]),
  new Set([
    'experiment-plan', 'stage-review', 'data-quality', 'scale-up', 'reliability',
    'cost-supply', 'carbon-footprint', 'report-center',
  ]),
  new Set([
    'ai-assistant', 'risk-alert', 'data-export', 'pilot-batches', 'failure-analysis', 'achievement',
  ]),
]

function compactModuleLabel(title = '') {
  return String(title)
    .replace(/^新材料/u, '')
    .replace(/^材料研发/u, '')
    .replace(/^材料/u, '')
    .replace(/项目智能/u, '智能')
    .replace(/管理$/u, '')
    .replace(/专题$/u, '')
    .replace(/中心$/u, '') || '当前业务'
}

function activeSlotFor(key, stages) {
  const representativeIndex = stages.findIndex((stage) => stage[1] === key)
  if (representativeIndex >= 0) return representativeIndex

  const groupedIndex = activeSlotGroups.findIndex((group) => group.has(key))
  return groupedIndex >= 0 ? groupedIndex : 2
}

export function materialWorkflowFor(module = {}, model = {}) {
  const detectedFamily = visualFamilyForModel(model)
  const family = detectedFamily === 'cockpit' ? 'workbench' : detectedFamily
  const definition = workflowDefinitions[family] || workflowDefinitions.workbench
  const stages = definition.stages.map(([phase, key, label]) => ({ phase, key, label }))
  const activeIndex = activeSlotFor(module.key, definition.stages)

  if (module.key && !stages.some((stage) => stage.key === module.key)) {
    stages[activeIndex] = {
      ...stages[activeIndex],
      key: module.key,
      label: compactModuleLabel(module.title),
    }
  }

  return {
    family,
    label: definition.label,
    activeIndex,
    activeStage: stages[activeIndex],
    stages: stages.map((stage, index) => ({
      ...stage,
      active: index === activeIndex,
      order: index + 1,
    })),
  }
}

export { workflowDefinitions }
