import { visualFamilyForModel } from './visualFamilies.js'

const familyProfiles = {
  ai: {
    view: '材料智能协同台',
    metrics: ['材料任务', '待复核项', 'AI建议'],
    dimensions: ['目标性能', '材料成本', '工艺兼容', '数据可信', '供应风险', '成熟度', '碳足迹', '安全裕度', '证据完整'],
    context: ['材料体系', '实验与测试证据', '人工确认后回写'],
  },
  project: {
    view: '材料研发推进台',
    metrics: ['在研项目', '阶段节点', '风险批次'],
    dimensions: ['技术成熟度', '性能达成', '资源匹配', '里程碑', '预算健康', '风险关闭', '样品进度', '中试准备', '客户验证'],
    context: ['研发项目组合', '里程碑与样品证据', '阶段门决策'],
  },
  data: {
    view: '材料数据证据台',
    metrics: ['材料批次', '样品记录', '数据质量'],
    dimensions: ['完整性', '一致性', '可追溯', '单位规范', '批次关联', '样品绑定', '设备来源', '复现实验', '签名状态'],
    context: ['材料与样品批次', '配方实验测试链', '可信数据归档'],
  },
  process: {
    view: '实验工艺控制台',
    metrics: ['实验组合', '工艺窗口', '放大风险'],
    dimensions: ['配比', '温度', '时间', '压力', '气氛', '设备', '良率', '偏差', '能耗'],
    context: ['配方与实验变量', '设备参数和批次结果', '工艺窗口固化'],
  },
  analysis: {
    view: '材料性能判读台',
    metrics: ['测试样品', '复测任务', '达标判定'],
    dimensions: ['性能值', '离散度', '复现性', '目标差距', '异常点', '批间偏差', '可靠性', '失效风险', '证据等级'],
    context: ['测试样品与批次', '曲线图谱及原始数据', '性能判定与复测'],
  },
  materials: {
    view: '材料体系专题图',
    metrics: ['材料体系', '结构性能', '研发成熟度'],
    dimensions: ['成分', '结构', '形貌', '界面', '工艺', '性能', '稳定性', '安全性', '应用'],
    context: ['材料成分与结构', '工艺性能关联证据', '应用适配判断'],
  },
  knowledge: {
    view: '研发知识证据台',
    metrics: ['证据条目', '关联材料', '成果风险'],
    dimensions: ['文献证据', '专利边界', '标准映射', '材料实体', '性能关系', '工艺关系', '应用关系', '成果状态', '可转化性'],
    context: ['材料研发知识', '文献专利标准证据', '路线与成果决策'],
  },
  commerce: {
    view: '材料产业协同台',
    metrics: ['客户样品', '交付批次', '成本风险'],
    dimensions: ['客户规格', '性能达成', '送样进度', '反馈关闭', '材料成本', '供应稳定', '认证状态', '碳强度', '量产准备'],
    context: ['客户规格与样品', '交付反馈和供应证据', '产业化放行'],
  },
  lab: {
    view: '实验资源控制台',
    metrics: ['实验资源', '预约队列', '安全状态'],
    dimensions: ['设备状态', '预约负荷', '样品队列', '试剂库存', 'MSDS', '培训状态', '排程冲突', '环境条件', '释放确认'],
    context: ['设备试剂与人员', '预约使用及安全记录', '实验资源放行'],
  },
  governance: {
    view: '研发治理审计台',
    metrics: ['研发用户', '审计记录', '权限风险'],
    dimensions: ['流程节点', '角色权限', '敏感字段', '数据修改', 'AI调用', '导出记录', '异常行为', '报表订阅', '审计状态'],
    context: ['研发组织与角色', '流程权限及操作证据', '合规审计确认'],
  },
  default: {
    view: '新材料研发判读台',
    metrics: ['材料对象', '研发证据', '决策状态'],
    dimensions: ['材料体系', '成分结构', '制备工艺', '样品批次', '表征数据', '性能测试', '风险状态', '成熟度', '应用方向'],
    context: ['新材料研发对象', '结构工艺性能证据', '研发结论固化'],
  },
}

const kindProfiles = {
  command: { view: '材料智能协同台', metrics: ['可调用工具', '材料任务', '自动填报率'] },
  form: { view: '研发字段映射台', metrics: ['识别字段', '必填完成', '风险提示'] },
  compare: {
    view: '候选材料评价矩阵',
    metrics: ['候选材料', '评价维度', '推荐方案'],
    dimensions: ['目标性能', '材料成本', '碳足迹', '工艺兼容', '供应风险', '成熟度'],
  },
  radar: {
    view: '配方多目标优化台',
    metrics: ['DOE组合', '收敛轮次', '预测提升'],
    dimensions: ['比容量', '循环寿命', '倍率性能', '原料成本', '工艺宽容度', '安全裕度'],
  },
  portfolio: { view: '技术路线组合图', metrics: ['重点项目', 'TRL提升', '进度偏差'] },
  gate: { view: '材料阶段门评审台', metrics: ['待评审项', '资料完整度', '放行结论'] },
  kanban: { view: '研发任务流转看板', metrics: ['进行任务', '逾期任务', '当日完成'] },
  risk: { view: '材料风险处置象限', metrics: ['高风险项', '关注项', 'AI预警'] },
  budget: {
    view: '材料项目资金决策台',
    metrics: ['预算执行', '预测超支', '门禁冻结'],
    dimensions: ['材料项目', '配方与原料', '实验批次', '设备工时', '测试证据', '中试放大', '阶段拨款', '偏差驱动', '降本方案'],
    context: ['项目资金台账', '阶段门证据', 'AI资金研判'],
  },
  formula: { view: '配方版本谱系', metrics: ['配方版本', '材料体系', '有效版本'] },
  timeline: { view: '样品全流程追踪链', metrics: ['流转样品', '待测试样', '异常样品'] },
  ledger: { view: '批次复现实验台账', metrics: ['实验批次', '复现批次', '过程偏差'] },
  'test-ledger': { view: '性能测试证据台账', metrics: ['测试任务', '合格率', '待复核项'] },
  spectrum: { view: '结构与光谱判读台', metrics: ['图谱数据', '异常特征', 'AI解析'] },
  parameter: { view: '工艺窗口控制台', metrics: ['参数组合', '稳定窗口', '参数偏移'] },
  notebook: { view: '电子实验记录轴', metrics: ['实验记录', '签名记录', '待补录项'] },
  quality: { view: '材料数据质量规则台', metrics: ['数据质量', '异常数据', '单位修复'] },
  import: { view: '设备数据映射台', metrics: ['导入文件', '解析成功率', '待映射项'] },
  export: { view: '研发证据交付包', metrics: ['导出任务', '交付模板', '加密资料包'] },
  matrix: { view: 'DOE因子实验矩阵', metrics: ['实验因子', '变量水平', '实验组合'] },
  plate: { view: '高通量实验孔板', metrics: ['样品孔位', '筛选命中', '候选入库'] },
  queue: { view: '材料计算任务队列', metrics: ['计算队列', '任务完成率', '失败任务'] },
  scale: { view: '工艺放大路径', metrics: ['放大批次', '预测良率', '设备瓶颈'] },
  pilot: { view: '中试批次放行台', metrics: ['中试批次', '客户交付', '异常退样'] },
  'thermal-window': {
    view: '新材料热处理相区决策台',
    metrics: ['已验证窗口', '目标相达标率', '窗口外批次'],
    dimensions: ['材料体系', '热处理路线', '峰值温度', '保温时间', '处理气氛', '设备装载率', '目标晶相/组织', '预测性能', '窗口置信度'],
    context: ['NCM811、Ta-LLZO与Ti-6Al-4V热处理路线', '温时气氛、装载热场与晶相/组织性能证据', '锁定热处理配方后生成材料验证批次'],
  },
  coating: {
    view: '新材料涂层界面控制台',
    metrics: ['在管涂层批', '空间均匀性', '高风险缺陷'],
    dimensions: ['材料体系', '涂层路线', '关键工艺参数', '界面结构', '涂层厚度', '覆盖率/面密度', '空间均匀性', '缺陷风险', '性能预测'],
    context: ['NCM811纳米包覆、LLZO复合膜与Si/C负极极片', '参数、剖面、空间取样、缺陷和批次实测证据', '锁定涂层工艺后生成带缺陷门禁的验证批次'],
  },
  printing: {
    view: '新材料增材制造成形决策台',
    metrics: ['在管参数包', '预测致密度', '高风险缺陷'],
    dimensions: ['材料体系', '成形路线', '关键工艺参数', '能量输入', '熔池/固化层', '预测致密度', '缺陷风险', '性能预测', '构建任务'],
    context: ['Ti-6Al-4V、AlSi10Mg与SiC陶瓷增材路线', '参数域、熔池/固化层、缺陷机理与构建实测证据', '锁定参数包后生成带缺陷门禁的验证构建任务'],
  },
  distribution: {
    view: '粒度分布判读台',
    metrics: ['粒径中位', '批间偏差', '团聚风险'],
    dimensions: ['D10', 'D50', 'D90', '比表面积', 'Span', '团聚指数'],
  },
  cycle: {
    view: '电化学循环诊断台',
    metrics: ['比容量', '循环寿命', '库仑效率'],
    dimensions: ['首圈效率', '比容量', '倍率性能', '界面阻抗', '循环保持', '衰减速率'],
  },
  curve: {
    view: '应力应变判读台',
    metrics: ['力学强度', '断裂延伸', '疲劳寿命'],
    dimensions: ['抗拉强度', '屈服强度', '弹性模量', '延伸率', '冲击韧性', '疲劳寿命'],
  },
  thermal: {
    view: '热分析联合判读台',
    metrics: ['导热性能', '玻璃化温度', '热稳定残重'],
    dimensions: ['Tg', 'Tm', '导热系数', '热膨胀', '分解温度', '残重'],
  },
  reliability: { view: '环境应力寿命台', metrics: ['验证任务', '通过批次', '失效样品'] },
  fishbone: { view: '失效根因验证图', metrics: ['失效案例', '闭环案例', '复发风险'] },
  topic: { view: '电池材料体系图', metrics: ['电池体系', '扣电验证', '软包验证'] },
  wafer: { view: '半导体纯度控制图', metrics: ['洁净等级', '杂质水平', '验证批次'] },
  polymer: { view: '高分子链结构图', metrics: ['分子量', '分散系数', '改性配方'] },
  phase: { view: '合金相变路径图', metrics: ['合金牌号', '相图证据', '热处理批次'] },
  sinter: { view: '陶瓷烧结致密化图', metrics: ['烧结批次', '孔隙率', '介电性能'] },
  nano: { view: '纳米界面分散图', metrics: ['粒径尺度', '分散指数', '团聚风险'] },
  layer: { view: '复合材料界面铺层图', metrics: ['铺层结构', '界面强度', '结构缺陷'] },
  bio: { view: '生物材料相容性路径', metrics: ['细胞实验', '降解周期', '合规项目'] },
  catalyst: { view: '催化反应活性路径', metrics: ['转化率', '选择性', '循环稳定'] },
  knowledge: { view: '文献证据提取台', metrics: ['材料文献', 'AI摘要', '研究热点'] },
  'ip-risk': { view: '专利壁垒地图', metrics: ['相关专利', '高风险权利项', '规避建议'] },
  standard: { view: '测试标准映射台', metrics: ['标准条目', '过期标准', '试验映射'] },
  network: {
    view: '材料知识关联网络',
    metrics: ['材料实体', '结构关系', '推理路径'],
    dimensions: ['材料体系', '化学组成', '晶相结构', '界面缺陷', '制备工艺', '工艺窗口', '关键性能', '失效模式', '应用场景'],
    context: ['材料牌号与配方版本', '结构工艺性能关系', '实验与应用证据回链'],
  },
  archive: { view: '研发成果证据库', metrics: ['研发成果', '待归档项', '可转化成果'] },
  customer: { view: '客户送样闭环', metrics: ['客户项目', '送样批次', '反馈事项'] },
  benchmark: { view: '竞品性能对标台', metrics: ['竞品材料', '领先指标', '性能短板'] },
  supply: {
    view: 'BOM与供应风险台',
    metrics: ['材料BOM', '降本机会', '供应风险'],
    dimensions: ['锂盐成本', '镍钴前驱体', 'LLZO粉体', '导电与包覆', '能源与气氛', '采购交期', '单一来源风险', '替代料成熟度', '单位材料成本'],
    context: ['配方BOM与批次需求', '原料价格供应商与替代料', '成本性能风险联合决策'],
  },
  carbon: {
    view: '材料碳流边界图',
    metrics: ['材料碳强度', '降碳方案', '核算边界'],
    dimensions: ['锂镍钴原料', '前驱体合成', '高温烧结', '表面包覆', '实验能耗', '厂内公辅', '包装运输', '单位碳强度', '减排潜力'],
    context: ['材料体系与功能单位', '原料制备测试运输排放', '排放因子与减排方案回链'],
  },
  resource: { view: '实验资源排程台', metrics: ['实验设备', '设备占用率', '排程冲突'] },
  safety: { view: '试剂安全控制台', metrics: ['试剂台账', '库存预警', '培训完成率'] },
  approval: { view: '研发审批路径', metrics: ['审批流程', '待办事项', '平均周期'] },
  roles: { view: '材料数据权限矩阵', metrics: ['研发角色', '授权用户', '敏感字段'] },
  audit: { view: '研发行为审计轴', metrics: ['审计日志', 'AI调用', '异常行为'] },
  report: { view: '研发指标报表编排台', metrics: ['研发报表', '订阅任务', '本周生成'] },
}

const moduleProfiles = {
  'project-initiation': {
    view: '新材料立项决策台',
    metrics: ['候选课题', '条件立项', '暂缓补证'],
    dimensions: ['应用需求', '材料体系', '性能增益', '技术成熟度', '实验可行性', '知识产权', '资源投入', '供应链', '产业化路径'],
    context: ['应用需求与材料痛点', '候选技术路线及目标性能', '专家评审后固化立项边界'],
  },
  'task-kanban': {
    view: '材料任务依赖协同台',
    metrics: ['活跃任务', '阻塞任务', '已验收'],
    dimensions: ['材料体系', '配方前置', '实验批次', '设备时隙', '测试排队', '责任动作', '验收口径', '证据交接', '阶段门影响'],
    context: ['按材料项目组织任务流', '以配方、批次和设备依赖驱动调度', '按验收证据完成下游交接'],
  },
  'milestone-gantt': {
    view: '样品—测试—中试里程碑',
    metrics: ['关键节点', '关键路径', '延期风险'],
    dimensions: ['配方冻结', '样品制备', '结构表征', '性能复测', '工艺验证', '中试准备', '客户送样', '资源负荷', '风险裕量'],
    context: ['配方、样品和测试任务排程', '关键路径与实验资源占用', '风险处置后更新研发基线'],
  },
  'stage-review': {
    view: '材料阶段门放行台',
    metrics: ['门禁条目', '证据完备度', '放行结论'],
    dimensions: ['目标性能', '配方冻结', '样品一致性', '测试完备度', '工艺窗口', '数据质量', '风险关闭', '成本边界', '下阶段就绪度'],
    context: ['阶段交付包与样品批次', '门禁指标和未决问题', '签审后进入下一研发阶段'],
  },
  'experiment-plan': {
    view: '新材料实验方案决策台',
    metrics: ['DOE运行', '样品标签', '预计周期'],
    dimensions: ['材料体系', '实验目标', 'DOE模型', '关键因子', '因子水平', '响应指标', '设备排程', '样品编码', '方案状态'],
    context: ['Ta-LLZO、NCM811与AlN复材实验对象', 'DOE因子、响应预测、设备与测试证据链', '锁定方案后生成实验批次和可追溯样品编码'],
  },
  'high-throughput': {
    view: '高通量配方筛选台',
    metrics: ['实验孔位', '命中配方', '下一轮候选'],
    dimensions: ['配方空间', '掺杂梯度', '工艺窗口', '目标性能', '相纯度', '致密度', '稳定窗口', '命中置信度', '放大优先级'],
    context: ['材料体系、组成梯度与工艺变量', '孔位实测值、表征证据与筛选阈值', '命中候选复核后生成下一轮DOE'],
  },
  'simulation-tasks': {
    view: '材料多尺度计算台',
    metrics: ['计算任务', '已收敛', '异常任务'],
    dimensions: ['计算方法', '材料体系', '结构模型', '边界条件', '势函数/泛函', '收敛标准', '计算进度', '结果置信度', '实验映射'],
    context: ['材料结构、界面模型与计算方法', '收敛轨迹、结构结果与原始计算证据', '计算结论映射配方、热处理和验证实验'],
  },
  'scale-up': {
    view: '材料工艺放大决策台',
    metrics: ['放大批次', '预测收率', '设备瓶颈'],
    dimensions: ['材料路线', '放大倍数', '物料衡算', '关键设定值', '设备能力', '工艺窗口', '预测收率', '批间一致性', '中试就绪度'],
    context: ['材料体系、目标产量与放大策略', '物料衡算、设备负荷和关键质量属性', '参数冻结后生成中试批次并绑定工艺证据'],
  },
  'pilot-batches': {
    view: '新材料中试批次放行台',
    metrics: ['在管中试批', 'QA已放行', '放行阻塞'],
    dimensions: ['材料体系', '中试批次', '批次谱系', '原料批号', '工艺版本', '关键质量属性', '偏差闭环', 'QA放行', '客户样包'],
    context: ['NCM811、Ta-LLZO与AlN复材中试批次', '原料、过程、质量属性和偏差CAPA证据链', 'QA签署放行后生成客户验证样包'],
  },
  optical: {
    view: '光谱与寿命判读台',
    metrics: ['透过率', '雾度', '光学寿命'],
    dimensions: ['透过率', '雾度', '折射率', '发光效率', '色差', '寿命'],
  },
  characterization: {
    view: '结构表征联合判读台',
    metrics: ['表征图谱', '异常峰位', 'AI结构解析'],
    dimensions: ['晶相', '峰位', '晶粒', '形貌', '元素分布', '缺陷'],
  },
}

function compactMetricValue(value) {
  const text = String(value ?? '').trim()
  const match = text.match(/^(.+?)\s+(.+)$/u)
  return match ? match[2] : text
}

export function materialSemanticsFor(module = {}, model = {}) {
  const family = visualFamilyForModel(model)
  const familyProfile = familyProfiles[family] || familyProfiles.default
  const kindProfile = kindProfiles[model.mainKind] || {}
  const moduleProfile = moduleProfiles[module.key] || {}
  const specificDimensions = moduleProfile.dimensions || kindProfile.dimensions || []

  return {
    family,
    view: moduleProfile.view || kindProfile.view || familyProfile.view,
    metrics: moduleProfile.metrics || kindProfile.metrics || familyProfile.metrics,
    dimensions: familyProfile.dimensions.map((label, index) => specificDimensions[index] || label),
    context: moduleProfile.context || kindProfile.context || familyProfile.context,
  }
}

export function enrichMaterialVisualModel(model = {}, module = {}) {
  if (!model || model.type !== 'specialized') return model

  const semantics = materialSemanticsFor(module, model)
  const sourceMetrics = Array.isArray(module.metrics) ? module.metrics : []
  const metrics = (model.metrics || []).map((metric, index) => ({
    ...metric,
    label: semantics.metrics[index] || metric.label,
    value: compactMetricValue(sourceMetrics[index] ?? metric.value),
  }))
  const matrix = (model.matrix || []).map((item, index) => ({
    ...item,
    label: semantics.dimensions[index] || item.label,
  }))
  const baseTitle = module.title || String(model.title || '').replace(/专用工作视图$/u, '') || '新材料研发'

  return {
    ...model,
    title: `${baseTitle} · ${semantics.view}`,
    metrics,
    matrix,
    materialContext: [
      { label: '研发对象', value: semantics.context[0] },
      { label: '证据链', value: semantics.context[1] },
      { label: '决策出口', value: semantics.context[2] },
    ],
  }
}

export { familyProfiles, kindProfiles, moduleProfiles }
