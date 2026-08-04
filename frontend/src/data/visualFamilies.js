const familyKinds = {
  ai: ['command', 'form', 'compare', 'radar'],
  project: ['portfolio', 'gate', 'kanban', 'risk', 'budget'],
  data: ['formula', 'timeline', 'ledger', 'test-ledger', 'parameter', 'notebook', 'quality', 'import', 'export'],
  process: ['plate', 'matrix', 'queue', 'scale', 'pilot', 'thermal-window', 'coating', 'printing'],
  analysis: ['distribution', 'cycle', 'curve', 'thermal', 'spectrum', 'reliability', 'fishbone'],
  materials: ['topic', 'wafer', 'polymer', 'phase', 'sinter', 'nano', 'layer', 'bio', 'catalyst'],
  knowledge: ['knowledge', 'ip-risk', 'standard', 'network', 'archive'],
  commerce: ['customer', 'benchmark', 'supply', 'carbon'],
  lab: ['resource', 'safety'],
  governance: ['approval', 'roles', 'audit', 'report'],
}

const familyLabels = {
  ai: 'AI 智能协同',
  project: '项目推进',
  data: '材料数据',
  process: '实验与工艺',
  analysis: '测试分析',
  materials: '材料专题',
  knowledge: '知识与成果',
  commerce: '产业协同',
  lab: '实验室资源',
  governance: '系统治理',
  cockpit: '研发驾驶舱',
  workbench: '研发工作台',
  default: '研发业务',
}

const headerFamilyKeys = {
  ai: ['ai-assistant', 'ai-form-fill', 'material-comparison', 'formula-optimization', 'experiment-plan'],
}

export function visualFamilyForModel(model = {}) {
  if (model.type === 'dashboard') return 'cockpit'
  if (model.type === 'workbench') return 'workbench'
  if (model.type === 'gantt') return 'project'

  for (const [family, kinds] of Object.entries(familyKinds)) {
    if (kinds.includes(model.mainKind)) return family
  }
  return 'default'
}

export function visualFamilyLabel(model = {}) {
  return familyLabels[visualFamilyForModel(model)] || familyLabels.default
}

export function pageHeaderFamilyForModule(module = {}, model = {}) {
  for (const [family, keys] of Object.entries(headerFamilyKeys)) {
    if (keys.includes(module.key)) return family
  }
  return visualFamilyForModel(model)
}

export function visualViewCode(model = {}, pageIndex = 0) {
  const family = visualFamilyForModel(model).slice(0, 3).toUpperCase()
  return `${family}-${String(pageIndex || 0).padStart(2, '0')}`
}

export { familyKinds }
