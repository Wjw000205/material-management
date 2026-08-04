import { visualFamilyForModel } from './visualFamilies.js'

const mode = (key, label, renderer, meta) => ({ key, label, renderer, meta })

const kindProfiles = {
  command: [
    mode('domain', '指令编排', 'domain', 'Agent'),
    mode('tool-route', '工具链路', 'evidence', '调用关系'),
    mode('run-log', '执行记录', 'compare', '写回状态'),
  ],
  form: [
    mode('domain', '字段映射', 'domain', '语义抽取'),
    mode('completion', '完整度', 'matrix', '必填校验'),
    mode('review', '复核队列', 'compare', '冲突字段'),
    mode('writeback', '写入记录', 'evidence', '人工确认'),
  ],
  compare: [
    mode('domain', '性能矩阵', 'domain', '候选对照'),
    mode('constraints', '成本碳排', 'matrix', '约束权重'),
    mode('ranking', '候选排序', 'ranking', '综合评分'),
    mode('recommendation', '推荐依据', 'evidence', '证据回链'),
  ],
  radar: [
    mode('domain', '目标雷达', 'domain', '多目标'),
    mode('doe', 'DOE候选', 'matrix', '参数组合'),
    mode('convergence', '收敛轨迹', 'trend', '迭代轮次'),
    mode('proposal', '配方建议', 'evidence', '约束解释'),
  ],
  portfolio: [
    mode('domain', '技术路线', 'domain', '项目组合'),
    mode('trl', 'TRL分布', 'matrix', '成熟度'),
    mode('resource', '资源投入', 'ranking', '优先级'),
    mode('portfolio-risk', '组合风险', 'evidence', '处置链'),
  ],
  gate: [
    mode('domain', '门禁评审', 'domain', '阶段放行'),
    mode('score', '评审评分', 'matrix', '指标达成'),
    mode('opinions', '专家意见', 'compare', '结论对照'),
    mode('release', '放行记录', 'evidence', '审签证据'),
  ],
  kanban: [
    mode('domain', '阶段看板', 'domain', '任务流转'),
    mode('owner', '责任负荷', 'ranking', '负责人'),
    mode('blocked', '阻塞任务', 'compare', '异常队列'),
    mode('throughput', '完成趋势', 'trend', '周期变化'),
  ],
  risk: [
    mode('domain', '风险热区', 'domain', '概率 × 影响'),
    mode('propagation', '传播链', 'network', '材料传导'),
    mode('closure', '处置闭环', 'ranking', '责任动作'),
    mode('risk-trend', '监测趋势', 'trend', '阈值变化'),
    mode('evidence', '关闭证据', 'evidence', '放行条件'),
  ],
  budget: [
    mode('domain', '项目资金池', 'domain', '材料方向'),
    mode('budget-burn', '燃尽预测', 'trend', '计划 vs 实际'),
    mode('budget-gate', '阶段拨款', 'evidence', '证据门禁'),
    mode('budget-variance', '偏差归因', 'ranking', '费用驱动'),
    mode('budget-saving', '降本推演', 'matrix', '方案试算'),
  ],
  formula: [
    mode('domain', '配方版本', 'domain', '组分谱系'),
    mode('composition', '组分差异', 'matrix', '比例变化'),
    mode('property-link', '性能关联', 'trend', '版本趋势'),
    mode('version-proof', '版本证据', 'compare', '批次引用'),
  ],
  timeline: [
    mode('domain', '流转轨迹', 'domain', '样品全程'),
    mode('current-state', '当前状态', 'ranking', '节点负荷'),
    mode('exceptions', '异常节点', 'compare', '偏差样品'),
    mode('retention', '留样记录', 'evidence', '去向追踪'),
  ],
  ledger: [
    mode('domain', '批次台账', 'domain', '过程记录'),
    mode('environment', '环境差异', 'matrix', '条件对比'),
    mode('reproduce', '复现对比', 'compare', '结果偏差'),
    mode('signature', '操作签名', 'evidence', '责任链'),
  ],
  'test-ledger': [
    mode('domain', '测试清单', 'domain', '样品项目'),
    mode('judgement', '判定结果', 'matrix', '目标阈值'),
    mode('retest', '复测队列', 'compare', '异常样品'),
    mode('report-proof', '报告证据', 'evidence', '签发状态'),
  ],
  spectrum: [
    mode('domain', '图谱判读', 'domain', '峰位识别'),
    mode('peak-map', '特征分布', 'matrix', '峰位强度'),
    mode('spectrum-compare', '样品叠加', 'compare', '谱图差异'),
    mode('spectrum-ai', '解析依据', 'evidence', 'AI标注'),
  ],
  parameter: [
    mode('domain', '参数窗口', 'domain', '工艺边界'),
    mode('batch-spread', '批次分布', 'matrix', '参数离散'),
    mode('drift', '偏移预警', 'trend', '窗口漂移'),
    mode('reference', '引用记录', 'compare', '配方批次'),
  ],
  notebook: [
    mode('domain', '实验步骤', 'domain', '过程记录'),
    mode('attachments', '数据附件', 'compare', '图像图谱'),
    mode('sign-state', '签名状态', 'evidence', '责任确认'),
  ],
  quality: [
    mode('domain', '规则扫描', 'domain', '质量校验'),
    mode('bad-fields', '异常字段', 'ranking', '问题等级'),
    mode('unit-fix', '单位修复', 'compare', '修复记录'),
    mode('quality-trend', '质量趋势', 'trend', '六期得分'),
  ],
  import: [
    mode('domain', '字段映射', 'domain', '设备文件'),
    mode('file-preview', '文件预览', 'compare', '样品行'),
    mode('error-map', '错误分布', 'matrix', '解析问题'),
    mode('import-log', '导入记录', 'evidence', '审计留痕'),
  ],
  export: [
    mode('domain', '导出范围', 'domain', '研发资料'),
    mode('package-list', '资料清单', 'compare', '文件内容'),
    mode('encryption', '加密校验', 'matrix', '完整性'),
    mode('export-audit', '审计记录', 'evidence', '下载留痕'),
  ],
  matrix: [
    mode('domain', '因子矩阵', 'domain', 'DOE设计'),
    mode('main-effect', '主效应', 'ranking', '因子贡献'),
    mode('interaction', '交互效应', 'matrix', '耦合关系'),
    mode('doe-recommend', '推荐组合', 'evidence', '实验锁定'),
  ],
  plate: [
    mode('domain', '孔板视图', 'domain', '样品矩阵'),
    mode('hit-map', '命中分布', 'matrix', '阈值筛选'),
    mode('candidate-rank', '候选排序', 'ranking', '综合得分'),
    mode('next-round', '下一轮方案', 'evidence', '变量收敛'),
  ],
  queue: [
    mode('domain', '计算队列', 'domain', '模型任务'),
    mode('resource-load', '资源占用', 'ranking', '算力负载'),
    mode('failure-log', '失败诊断', 'compare', '异常任务'),
    mode('result-map', '实验映射', 'evidence', '结果回链'),
  ],
  scale: [
    mode('domain', '放大路径', 'domain', '小试到中试'),
    mode('equipment-fit', '设备适配', 'matrix', '能力边界'),
    mode('yield-drift', '良率偏差', 'trend', '批次变化'),
    mode('frozen-window', '冻结参数', 'evidence', '工艺版本'),
  ],
  pilot: [
    mode('domain', '批次计划', 'domain', '中试执行'),
    mode('release-quality', '质量放行', 'matrix', '关键指标'),
    mode('delivery', '客户送样', 'compare', '交付批次'),
    mode('pilot-exception', '异常关闭', 'evidence', '闭环记录'),
  ],
  'thermal-window': [
    mode('domain', '温程曲线', 'domain', '阶段温度'),
    mode('phase-window', '相区窗口', 'matrix', '温时矩阵'),
    mode('batch-thermal', '批次对照', 'compare', '实测结果'),
    mode('window-advice', '工艺建议', 'evidence', '变量处置'),
  ],
  coating: [
    mode('domain', '涂层剖面', 'domain', '界面结构'),
    mode('uniformity-map', '均匀性取样', 'matrix', '空间分布'),
    mode('defect-diagnosis', '缺陷诊断', 'evidence', '风险归因'),
    mode('coating-batches', '批次对照', 'compare', '实测结果'),
  ],
  printing: [
    mode('domain', '成形参数域', 'domain', '窗口选择'),
    mode('pool-section', '熔池/固化层', 'matrix', '截面预测'),
    mode('printing-defects', '缺陷诊断', 'evidence', '机理归因'),
    mode('printing-builds', '构建批次', 'compare', '实测结果'),
  ],
  distribution: [
    mode('domain', '粒径曲线', 'domain', 'D10/D50/D90'),
    mode('quantile', '分位指标', 'matrix', '粒径区间'),
    mode('particle-batch', '批间对比', 'compare', '样品分布'),
    mode('agglomeration', '团聚判定', 'evidence', '风险依据'),
  ],
  cycle: [
    mode('domain', '循环曲线', 'domain', '容量保持'),
    mode('rate', '倍率性能', 'matrix', '倍率区间'),
    mode('eis', 'EIS阻抗', 'compare', '界面变化'),
    mode('fade', '衰减预测', 'trend', '寿命外推'),
  ],
  curve: [
    mode('domain', '应力应变', 'domain', '力学曲线'),
    mode('mechanics', '模量韧性', 'matrix', '关键参数'),
    mode('mechanical-batch', '批次对比', 'compare', '样品差异'),
    mode('fracture', '断口证据', 'evidence', '失效关联'),
  ],
  thermal: [
    mode('domain', 'DSC曲线', 'domain', '热转变'),
    mode('tga', 'TGA失重', 'trend', '热稳定'),
    mode('thermal-property', '热物性', 'compare', '导热膨胀'),
    mode('thermal-zone', '热窗口', 'matrix', '温度区间'),
  ],
  reliability: [
    mode('domain', '应力矩阵', 'domain', '环境组合'),
    mode('life-stage', '寿命阶段', 'trend', '失效累积'),
    mode('failed-sample', '失效样品', 'compare', '模式对照'),
    mode('pass-proof', '通过判定', 'evidence', '报告证据'),
  ],
  fishbone: [
    mode('domain', '失效现象', 'domain', '问题定义'),
    mode('root-hypothesis', '根因假设', 'matrix', '可能性'),
    mode('verify-experiment', '验证实验', 'compare', '假设对照'),
    mode('corrective', '纠正措施', 'evidence', '闭环状态'),
  ],
  topic: [
    mode('domain', '电池体系', 'domain', '正负极电解质'),
    mode('cell-property', '电芯性能', 'matrix', '容量循环'),
    mode('cell-sample', '扣电软包', 'compare', '样品验证'),
  ],
  wafer: [
    mode('domain', '纯度控制', 'domain', '半导体材料'),
    mode('impurity-map', '杂质分布', 'matrix', 'ppb等级'),
    mode('wafer-batch', '洁净批次', 'compare', '前驱体验证'),
  ],
  polymer: [
    mode('domain', '链结构', 'domain', '聚合体系'),
    mode('molecular', '分子量分布', 'matrix', 'Mw/PDI'),
    mode('rheology', '流变窗口', 'trend', '温剪变化'),
    mode('polymer-formula', '改性配方', 'compare', '方案对照'),
  ],
  phase: [
    mode('domain', '相变路径', 'domain', '合金组织'),
    mode('phase-area', '相区分布', 'matrix', '成分温度'),
    mode('heat-route', '热处理路线', 'trend', '温时变化'),
    mode('alloy-property', '力学对照', 'compare', '牌号批次'),
  ],
  sinter: [
    mode('domain', '烧结过程', 'domain', '陶瓷致密化'),
    mode('pore-map', '孔隙分布', 'matrix', '致密程度'),
    mode('sinter-curve', '烧结曲线', 'trend', '温时窗口'),
    mode('dielectric', '介电对照', 'compare', '批次性能'),
  ],
  nano: [
    mode('domain', '颗粒形貌', 'domain', '纳米尺度'),
    mode('dispersion-map', '分散分布', 'matrix', '团聚程度'),
    mode('surface', '表面修饰', 'compare', '方案对照'),
    mode('nano-safety', '安全证据', 'evidence', '暴露风险'),
  ],
  layer: [
    mode('domain', '铺层结构', 'domain', '复合界面'),
    mode('interface-map', '界面强度', 'matrix', '层间分布'),
    mode('layup-compare', '铺层对照', 'compare', '结构方案'),
    mode('damage-proof', '损伤证据', 'evidence', '缺陷关联'),
  ],
  bio: [
    mode('domain', '相容路径', 'domain', '生物材料'),
    mode('cell-response', '细胞响应', 'matrix', '相容指标'),
    mode('degradation', '降解趋势', 'trend', '周期变化'),
    mode('compliance', '合规证据', 'evidence', '法规约束'),
  ],
  catalyst: [
    mode('domain', '反应路径', 'domain', '活性位点'),
    mode('activity-map', '活性分布', 'matrix', '转化选择'),
    mode('catalyst-cycle', '循环稳定', 'trend', '活性保持'),
    mode('carrier-compare', '载体对照', 'compare', '方案差异'),
  ],
  knowledge: [
    mode('domain', '文献图谱', 'domain', '证据提取'),
    mode('hotspot', '研究热点', 'ranking', '主题聚类'),
    mode('property-evidence', '性能证据', 'compare', '文献对照'),
  ],
  'ip-risk': [
    mode('domain', '专利壁垒', 'domain', '权利边界'),
    mode('claim-map', '权利要求', 'matrix', '重叠程度'),
    mode('risk-patent', '高风险专利', 'ranking', '风险等级'),
    mode('avoidance', '规避路径', 'evidence', '方案依据'),
  ],
  standard: [
    mode('domain', '标准映射', 'domain', '试验方法'),
    mode('expiry', '有效状态', 'ranking', '过期预警'),
    mode('customer-spec', '客户规格', 'compare', '条款差异'),
  ],
  network: [
    mode('domain', '关系网络', 'domain', '材料知识'),
    mode('relation-weight', '关系强度', 'matrix', '结构工艺性能'),
    mode('reasoning', '推理路径', 'evidence', '证据回链'),
  ],
  archive: [
    mode('domain', '成果目录', 'domain', '资料归档'),
    mode('completeness', '资料完整度', 'matrix', '成果证据'),
    mode('conversion-rank', '转化排序', 'ranking', '应用价值'),
  ],
  customer: [
    mode('domain', '送样流程', 'domain', '客户验证'),
    mode('spec-match', '规格匹配', 'matrix', '指标达成'),
    mode('feedback', '客户反馈', 'compare', '问题闭环'),
    mode('delivery-trend', '交付趋势', 'trend', '批次节奏'),
  ],
  benchmark: [
    mode('domain', '竞品画像', 'domain', '材料对标'),
    mode('benchmark-matrix', '性能对标', 'matrix', '指标差异'),
    mode('competitor-rank', '竞品排序', 'ranking', '综合能力'),
    mode('route-gap', '路线差距', 'evidence', '改进依据'),
  ],
  supply: [
    mode('domain', 'BOM结构', 'domain', '成本供应'),
    mode('price-trend', '价格趋势', 'trend', '原料波动'),
    mode('supplier-risk', '供应风险', 'ranking', '关键原料'),
    mode('cost-down', '降本组合', 'matrix', '成本空间'),
  ],
  carbon: [
    mode('domain', '碳流边界', 'domain', '生命周期'),
    mode('stage-carbon', '阶段碳排', 'matrix', '排放贡献'),
    mode('carbon-plan', '降碳方案', 'compare', '路径对照'),
    mode('carbon-trend', '碳强度趋势', 'trend', '批次变化'),
  ],
  resource: [
    mode('domain', '设备日历', 'domain', '资源预约'),
    mode('equipment-load', '设备负荷', 'ranking', '占用状态'),
    mode('schedule-conflict', '排程冲突', 'compare', '样品队列'),
  ],
  safety: [
    mode('domain', '试剂台账', 'domain', '安全库存'),
    mode('hazard-map', '危化分布', 'matrix', '危险等级'),
    mode('inventory-alert', '库存预警', 'ranking', '效期余量'),
    mode('training-proof', '培训证据', 'evidence', '人员资质'),
  ],
  approval: [
    mode('domain', '审批路径', 'domain', '研发流程'),
    mode('node-load', '节点负荷', 'ranking', '待办数量'),
    mode('return-items', '退回事项', 'compare', '问题原因'),
    mode('approval-proof', '审签记录', 'evidence', '流程证据'),
  ],
  roles: [
    mode('domain', '角色矩阵', 'domain', '研发权限'),
    mode('field-access', '字段权限', 'matrix', '敏感控制'),
    mode('user-role', '用户角色', 'compare', '授权差异'),
  ],
  audit: [
    mode('domain', '行为审计', 'domain', '操作日志'),
    mode('anomaly-rank', '异常行为', 'ranking', '风险等级'),
    mode('call-trend', 'AI调用趋势', 'trend', '六期变化'),
    mode('audit-proof', '审计证据', 'evidence', '操作回链'),
  ],
  report: [
    mode('domain', '报表编排', 'domain', '指标订阅'),
    mode('report-list', '报表清单', 'compare', '生成状态'),
    mode('subscription', '订阅分布', 'matrix', '接收范围'),
    mode('delivery-log', '分发记录', 'evidence', '送达状态'),
  ],
}

const moduleProfiles = {
  'project-initiation': [
    mode('domain', '需求场景', 'domain', '应用与痛点'),
    mode('target-threshold', '指标门槛', 'matrix', '当前 × 目标'),
    mode('route-review', '路线沙盘', 'compare', '工艺权衡'),
    mode('initiation-decision', '立项边界', 'evidence', 'Go / Hold'),
  ],
  'task-kanban': [
    mode('domain', '材料任务流', 'domain', '批次流转'),
    mode('task-dependency', '依赖链', 'network', '配方 → 证据'),
    mode('task-resource', '资源排程', 'ranking', '设备与时隙'),
    mode('task-blocker', '阻塞闭环', 'compare', '纠偏动作'),
    mode('task-handoff', '验收交接', 'evidence', '交付与签收'),
  ],
  'milestone-gantt': [
    mode('timeline', '时间计划', 'domain', '阶段排程'),
    mode('critical', '关键路径', 'ranking', '低裕量节点'),
    mode('resource', '资源负荷', 'matrix', '责任团队'),
    mode('risk', '风险节点', 'evidence', '阻塞处置'),
    mode('evidence', '验收证据', 'evidence', '交付门槛'),
  ],
  'stage-review': [
    mode('domain', '阶段材料', 'domain', '评审包'),
    mode('entry-gate', '准入门槛', 'matrix', '门禁指标'),
    mode('open-items', '未决问题', 'ranking', '整改事项'),
    mode('release-sign', '放行签审', 'evidence', '审签记录'),
  ],
  'experiment-plan': [
    mode('domain', '因子设计', 'domain', 'DOE模型'),
    mode('variable-group', '运行矩阵', 'matrix', '因子水平'),
    mode('test-schedule', '测试排程', 'evidence', '设备依赖'),
    mode('sample-code', '样品编码', 'compare', '追溯规则'),
  ],
  'high-throughput': [
    mode('domain', '配方空间', 'domain', '材料孔板'),
    mode('hit-distribution', '目标阈值', 'matrix', '命中分布'),
    mode('shortlist', '候选排序', 'ranking', '综合得分'),
    mode('screen-next', '下一轮DOE', 'evidence', '变量收敛'),
  ],
  'simulation-tasks': [
    mode('domain', '计算队列', 'domain', '任务调度'),
    mode('simulation-convergence', '收敛判读', 'trend', '残差轨迹'),
    mode('simulation-structure', '结构结果', 'matrix', '多尺度模型'),
    mode('simulation-experiment', '实验映射', 'evidence', '验证建议'),
  ],
  'scale-up': [
    mode('domain', '放大路线', 'domain', '材料工艺链'),
    mode('scale-balance', '物料衡算', 'matrix', '投入与损失'),
    mode('scale-equipment', '设备能力', 'ranking', '负荷瓶颈'),
    mode('scale-freeze', '工艺冻结', 'evidence', '中试批次'),
  ],
  'pilot-batches': [
    mode('domain', '批次放行', 'domain', '谱系与门禁'),
    mode('pilot-quality', '质量属性', 'matrix', 'CQA实测'),
    mode('pilot-deviation', '偏差闭环', 'evidence', 'CAPA处置'),
    mode('pilot-delivery', '客户送样', 'compare', '证据交付'),
  ],
  characterization: [
    mode('domain', '图谱叠加', 'domain', 'XRD/SEM'),
    mode('peak-position', '峰位标注', 'matrix', '晶相特征'),
    mode('character-sample', '样品对比', 'compare', '结构差异'),
    mode('character-ai', 'AI解析', 'evidence', '结构证据'),
  ],
  optical: [
    mode('domain', '透过光谱', 'domain', '光学性能'),
    mode('haze-color', '雾度色差', 'matrix', '光学指标'),
    mode('optical-life', '寿命衰减', 'trend', '老化周期'),
    mode('optical-sample', '样品对比', 'compare', '配方差异'),
  ],
}

const familyFallbacks = {
  ai: [mode('domain', '智能工作流', 'domain', 'AI协同'), mode('result', '结果复核', 'compare', '人工确认'), mode('proof', '调用证据', 'evidence', '工具链')],
  project: [mode('domain', '项目工作面', 'domain', '研发推进'), mode('progress', '进度变化', 'trend', '里程碑'), mode('risk', '风险事项', 'ranking', '优先级')],
  data: [mode('domain', '数据工作面', 'domain', '材料证据'), mode('quality', '数据分布', 'matrix', '质量维度'), mode('records', '关联记录', 'compare', '样品批次')],
  process: [mode('domain', '工艺工作面', 'domain', '实验执行'), mode('window', '参数窗口', 'matrix', '变量区间'), mode('batch', '批次变化', 'trend', '工艺稳定')],
  analysis: [mode('domain', '测试工作面', 'domain', '性能判读'), mode('sample', '样品对比', 'compare', '批次差异'), mode('proof', '判定证据', 'evidence', '报告回链')],
  materials: [mode('domain', '材料专题', 'domain', '体系结构'), mode('property', '性能分布', 'matrix', '结构性能'), mode('sample', '样品验证', 'compare', '研发批次')],
  default: [mode('domain', '专业视图', 'domain', '研发对象'), mode('data', '数据分布', 'matrix', '指标维度'), mode('records', '关联记录', 'compare', '证据对象')],
}

export function interactionModesForModel(model = {}, module = {}) {
  const family = visualFamilyForModel(model)
  const source = moduleProfiles[module.key] || kindProfiles[model.mainKind] || familyFallbacks[family] || familyFallbacks.default
  return source.map((item) => ({ ...item }))
}

export { kindProfiles, moduleProfiles }
