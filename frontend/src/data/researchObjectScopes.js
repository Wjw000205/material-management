import { visualFamilyForModel } from './visualFamilies.js'

const scopeProfiles = {
  all: {
    buttonLabel: '研发对象',
    title: '项目与材料研发对象检索',
    description: '跨项目、材料体系、样品、实验批次与测试证据建立统一研发上下文。',
    placeholder: '输入项目编号、材料牌号、样品号、批次号或测试项目',
  },
  project: {
    buttonLabel: '研发项目',
    title: '新材料研发项目检索',
    description: '按材料体系、项目编号、技术目标和研发阶段定位项目主线。',
    placeholder: '输入项目编号、项目名称、材料方向或技术目标',
  },
  material: {
    buttonLabel: '材料体系',
    title: '新材料体系与配方检索',
    description: '定位材料牌号、配方版本、结构体系及其关联研发证据。',
    placeholder: '输入材料牌号、材料体系、组分或配方关键词',
  },
  formula: {
    buttonLabel: '配方版本',
    title: '新材料配方版本检索',
    description: '定位组分比例、助剂体系、冻结版本及其关联样品与实验批次。',
    placeholder: '输入配方编号、组分比例、助剂、材料体系或版本状态',
  },
  sample: {
    buttonLabel: '研发样品',
    title: '新材料样品谱系检索',
    description: '追踪样品制备、封装、测试、留样以及客户验证状态。',
    placeholder: '输入样品编号、材料体系、制备路线或当前状态',
  },
  batch: {
    buttonLabel: '实验批次',
    title: '新材料实验与中试批次检索',
    description: '按实验批次、工艺路线、设备条件与放大阶段定位过程证据。',
    placeholder: '输入批次号、材料体系、工艺参数或中试阶段',
  },
  characterization: {
    buttonLabel: '结构证据',
    title: '材料结构表征证据检索',
    description: '定位XRD、SEM、TEM等结构表征及其配方、样品和批次来源。',
    placeholder: '输入表征编号、样品号、图谱方法、晶相或形貌指标',
  },
  test: {
    buttonLabel: '测试证据',
    title: '材料表征与性能测试检索',
    description: '定位结构表征、性能测试、复测任务和失效判读证据。',
    placeholder: '输入测试编号、样品号、仪器方法或性能指标',
  },
}

const familyScopes = {
  cockpit: 'all',
  workbench: 'all',
  ai: 'material',
  project: 'project',
  data: 'material',
  process: 'batch',
  analysis: 'test',
  materials: 'material',
  knowledge: 'material',
  commerce: 'sample',
  lab: 'sample',
  governance: 'project',
  default: 'all',
}

const moduleScopes = {
  'ai-assistant': 'all',
  'ai-form-fill': 'project',
  'experiment-plan': 'batch',
  'material-library': 'formula',
  'sample-tracking': 'sample',
  'batch-records': 'batch',
  'property-tests': 'test',
  characterization: 'characterization',
  'process-parameters': 'batch',
  'lab-notebook': 'batch',
  'data-quality': 'all',
  'data-import': 'test',
  'data-export': 'all',
  'high-throughput': 'sample',
  'simulation-tasks': 'material',
  standards: 'test',
  competitor: 'material',
  'cost-supply': 'material',
  'carbon-footprint': 'material',
  'equipment-booking': 'batch',
  'reagent-safety': 'sample',
  roles: 'all',
  'system-log': 'all',
  'report-center': 'all',
}

const topicCompatibilityRules = {
  'battery-materials': ['电池', '正极', '负极', '电解质', '储能'],
  semiconductor: ['半导体', '电子', '封装', '光刻', '靶材'],
  polymer: ['高分子', '聚合物', '树脂', '薄膜', '橡胶'],
  alloy: ['合金', '金属', '铝', '镁', '钛', '钢'],
  ceramic: ['陶瓷', '氧化物', '氮化铝', '碳化硅', 'LLZO'],
  nanomaterial: ['纳米', '量子点', '二维材料'],
  composite: ['复合材料', '复材', '增强体', '层合'],
  biomaterial: ['生物材料', '医用', '细胞', '组织工程'],
  catalyst: ['催化', '催化剂', '活性位点', '载体'],
}

const topicSearchQueries = {
  polymer: '聚合物',
  ceramic: '陶瓷',
  nanomaterial: '纳米',
  composite: '复合材料',
  catalyst: '催化剂',
}

export function researchScopeForModule(module = {}, model = {}) {
  const family = visualFamilyForModel(model)
  const key = moduleScopes[module.key] || familyScopes[family] || 'all'
  return {
    key,
    family,
    ...scopeProfiles[key],
  }
}

export function researchContextCompatibilityFor(module = {}, model = {}, context = null) {
  if (!context) return null

  const pageScope = researchScopeForModule(module, model)
  const topicKeywords = topicCompatibilityRules[module.key]
  if (topicKeywords) {
    const contextText = [context.family, context.title, context.description].filter(Boolean).join(' ').toLowerCase()
    const matched = topicKeywords.some((keyword) => contextText.includes(keyword.toLowerCase()))
    if (!matched) {
      return {
        status: 'review',
        label: '体系需复核',
        detail: `当前${context.type_label || '研发对象'}属于“${context.family || '未标注体系'}”，与${module.title}的材料范围不一致。`,
        resolveScope: 'material',
        suggestedQuery: topicSearchQueries[module.key] || '',
        actionLabel: '切换匹配对象',
      }
    }
    return {
      status: 'matched',
      label: '体系匹配',
      detail: `${context.family || context.title}与${module.title}的材料范围一致。`,
    }
  }

  if (pageScope.key === 'all' || pageScope.key === context.entity_type) {
    return {
      status: 'matched',
      label: '对象匹配',
      detail: `${context.type_label || '研发对象'}已匹配当前${pageScope.buttonLabel}工作区。`,
    }
  }

  return {
    status: 'linked',
    label: '跨对象关联',
    detail: `${context.type_label || '研发对象'}作为上下游证据带入当前${pageScope.buttonLabel}工作区。`,
  }
}

export function shouldUseResearchObjectMetrics(context = null, module = {}) {
  return Boolean(context?.module_key && module?.key && context.module_key === module.key)
}

export { familyScopes, moduleScopes, scopeProfiles, topicCompatibilityRules, topicSearchQueries }
