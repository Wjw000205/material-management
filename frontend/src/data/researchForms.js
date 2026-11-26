export const typeLabels = {
  project: '项目', material: '材料', formula: '配方版本', batch: '批次', sample: '样品',
  characterization: '表征记录', test: '测试结果', risk: '风险', deviation: '偏差', risk_assessment: '风险评估', review: '阶段评审',
  task: '任务', experiment_plan: '实验计划', evidence_link: '证据引用', analysis: '分析记录',
  budget_request: '预算申请', process_freeze: '工艺冻结', quality_release: 'QA 放行',
  sample_package: '客户样品包', lab_note: '电子实验记录', simulation: '仿真任务',
  report_subscription: '报表订阅', artifact: '报表与导出',
}

export const stages = { concept: '概念验证', formula: '配方验证', pilot: '小试验证', scaleup: '工艺放大' }
export const priorities = { low: '低', normal: '普通', high: '高', urgent: '紧急' }
export const lineageKinds = ['project', 'material', 'formula', 'batch', 'sample', 'characterization', 'test']

const field = (key, label, extra = {}) => ({ key, label, ...extra })
const family = field('family', '材料体系', { required: true })
const record = (parent, ...fields) => ({ parent, fields })

export const definitions = {
  project: record(null, family, field('stage', '登记阶段', { options: stages, default: 'concept' }),
    field('targets', '指标目标（JSON）', {
      json: true, example: '[{"name":"电导率","unit":"mS/cm","condition":"25℃","operator":"ge","value":0.5}]',
    })),
  material: record(['project'], family),
  formula: record(['material'],
    field('recipe', '配方名称', { required: true }), field('revision', '版本号', { type: 'number', default: '1' }),
    field('composition', '组成配比（JSON）', { json: true, required: true, example: '{"Li":7,"La":3,"Zr":2}' })),
  batch: record(['formula'], field('produced_on', '制备日期', { type: 'date', required: true })),
  sample: record(['batch']),
  characterization: record(['sample'], field('method', '表征方法', { required: true }),
    field('source_file_id', '原文件 ID'),
    field('metrics', '实测指标（JSON）', {
      json: true, example: '[{"name":"密度","value":5.1,"unit":"g/cm³","condition":"25℃"}]',
    })),
  evidence_link: record(lineageKinds, field('target_id', '测试或表征证据 ID', { required: true })),
  task: record(['project'], field('assignee', '负责人账户', { required: true }),
    field('priority', '优先级', { options: priorities, default: 'normal' }),
    field('due_date', '截止日期', { type: 'date' })),
  risk: record(lineageKinds, field('severity', '严重程度', {
    options: { low: '低', medium: '中', high: '高', critical: '严重' }, required: true,
  })),
  risk_assessment: record(lineageKinds),
  review: record(lineageKinds, field('stage', '所属阶段', { options: stages, required: true })),
  experiment_plan: record(['formula'], field('date', '计划制备日期', { type: 'date', required: true }),
    field('factors', '因子及水平（JSON）', { required: true, json: true,
      example: '[{"name":"温度","unit":"℃","levels":[500,600,700]},{"name":"添加剂","unit":"%","levels":[0.1,0.2,0.3]}]' }),
    field('constraints', '因子约束（JSON）', { json: true,
      example: '[{"factor":"温度","operator":"le","value":600,"unit":"℃"},{"factor":"添加剂","operator":"le","value":0.2,"unit":"%"}]' }),
    field('constraints_text', '文字约束', { example: '温度 ≤ 600℃、添加剂 ≤ 0.2%' })),
}

Object.assign(definitions, {
  deviation: definitions.risk,
  budget_request: record(['project'], field('amount_minor', '金额（最小货币单位）', { type: 'number', required: true }),
    field('currency', '币种', { options: { CNY: '人民币', USD: '美元', EUR: '欧元' }, default: 'CNY' })),
  process_freeze: record(['formula', 'batch'], field('parameters', '工艺参数（JSON）', { required: true, json: true,
    example: '[{"name":"温度","value":600,"unit":"℃"}]' })),
  quality_release: record(['sample', 'batch'], field('review_id', '已通过的当前版本评审 ID', { required: true })),
  sample_package: record(['project'], field('sample_ids', '样品 ID 列表（JSON）', { required: true, json: true, example: '["sample_…"]' }),
    field('file_ids', '附件 ID 列表（JSON）', { json: true, example: '["att_…"]' })),
  lab_note: record(['sample', 'batch'], field('steps', '实验步骤（JSON）', { required: true, json: true, example: '["称量","混合"]' }),
    field('file_ids', '附件 ID 列表（JSON）', { json: true, example: '["att_…"]' })),
  simulation: record(['formula', 'batch', 'sample'], field('parameters', '计算参数（JSON）', { required: true, json: true,
    example: '[{"name":"温度","value":600,"unit":"℃"}]' })),
  report_subscription: record(['project'], field('interval_days', '周期（天）', { type: 'number', required: true }),
    field('recipients', '有权访问项目的接收账户（JSON）', { json: true, required: true, example: '["researcher"]' })),
})
