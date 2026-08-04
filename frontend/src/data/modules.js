import { enrichMaterialVisualModel, materialSemanticsFor } from './materialSemantics.js'

const moduleRows = [
  ['overview', '新材料项目智能驾驶舱', '研发驾驶舱', '项目组合、里程碑门禁、实验资源、风险闭环与AI协同', '在研项目 36', '里程碑按期 84%', 'AI决策 128'],
  ['overview-workbench', '项目总览工作台', '研发驾驶舱', '面向项目组合的筛选、里程碑、材料证据、AI指令和风险处置', '待处理项目 18', 'AI建议 12', '待复核 6'],
  ['ai-assistant', 'AI材料研发助手', '智能管理', '自然语言驱动项目查询、表单填写、材料对比和实验建议', '可调用工具 6', '会话任务 42', '自动填报率 78%'],
  ['ai-form-fill', 'AI项目表单填报', '智能管理', '通过对话抽取材料体系、目标性能、实验路线和风险约束', '字段识别 24', '必填项完成 92%', '风险提示 7'],
  ['material-comparison', '材料性能对比', '智能管理', '多材料候选方案按性能、成本、碳足迹和成熟度综合评分', '候选材料 18', '对比维度 11', '推荐方案 3'],
  ['formula-optimization', '配方智能优化', '智能管理', '根据目标性能和约束推荐配方调整方向', 'DOE组合 64', '收敛轮次 4', '预测提升 12%'],
  ['experiment-plan', 'AI实验方案生成', '智能管理', '自动生成新材料实验步骤、测试项目和样品编码', '实验步骤 9', '样品编码 16', '预计周期 14天'],
  ['project-portfolio', '新材料项目组合', '项目管理', '按材料方向、技术成熟度和商业价值管理研发项目', '重点项目 12', 'TRL提升 4项', '延误 2项'],
  ['project-initiation', '新材料立项评审', '项目管理', '记录材料痛点、目标指标、应用场景和评审结论', '候选课题 4', '条件立项 2', '暂缓补证 1'],
  ['milestone-gantt', '新材料里程碑甘特', '项目管理', '跟踪配方筛选、样品制备、测试验证、中试放大节点', '里程碑 48', '准时率 86%', '阻塞 3'],
  ['stage-review', '材料阶段门评审', '项目管理', '按概念验证、小试、中试、客户验证组织门禁评审', '本月评审 9', '资料完整 81%', '退回 1'],
  ['task-kanban', '材料研发任务看板', '项目管理', '材料研发任务、实验负责人、测试等待和异常处理', '活跃任务 6', '阻塞任务 3', '已验收 2'],
  ['risk-alert', '材料研发风险预警', '项目管理', '识别性能不达标、供应风险、设备占用和安全隐患', '重大风险 2', '待补证 3', 'AI研判 6'],
  ['budget', '材料研发预算管理', '项目管理', '管理材料项目、批次、测试、阶段门与中试资金消耗', '预算执行 63%', '超支预警 2', '门禁冻结 5'],
  ['material-library', '材料配方库', '材料数据', '维护新材料配方、组分比例、制备工艺和知识标签', '配方 428', '体系 18', '有效版本 96'],
  ['sample-tracking', '样品流转追踪', '材料数据', '追踪样品制备、封装、测试、留样和报废全过程', '样品 1260', '待测试 86', '异常 12'],
  ['batch-records', '实验批次记录', '材料数据', '记录批次配方、环境条件、设备参数和操作员', '批次 316', '复现实验 44', '偏差 9'],
  ['property-tests', '性能测试管理', '材料数据', '统一管理电化学、热学、力学、光学和可靠性测试', '测试单 538', '合格率 72%', '待复核 17'],
  ['characterization', '结构表征数据', '材料数据', '管理XRD、SEM、TEM、FTIR、Raman等表征数据', '图谱 904', '缺峰预警 6', 'AI解析 33'],
  ['process-parameters', '工艺参数窗口', '材料数据', '沉积、烧结、混炼、涂布、热处理参数窗口管理', '参数组 220', '最优窗口 38', '偏移 7'],
  ['lab-notebook', '电子实验记录', '材料数据', '沉淀、凝胶、固相、溶剂热等实验过程结构化记录', '记录 812', '签名 734', '待补录 21'],
  ['data-quality', '材料数据质量', '材料数据', '检测缺失字段、异常单位、重复样品和不可信结果', '质量分 89', '异常值 27', '单位修复 14'],
  ['data-import', '测试数据导入', '材料数据', '导入设备CSV、Excel和图谱文件并绑定样品编号', '今日导入 56', '解析成功 98%', '待映射 3'],
  ['data-export', '研发数据导出', '材料数据', '导出项目包、测试报告、批次记录和审计资料', '导出任务 13', '模板 8', '加密包 4'],
  ['doe-design', 'DOE实验设计', '实验与工艺', '围绕配比、温度、时间、压力设计正交实验', '因子 7', '水平 4', '实验数 32'],
  ['high-throughput', '高通量筛选', '实验与工艺', '批量生成样品矩阵、筛选阈值和命中候选', '筛选样品 384', '命中率 9%', '候选 34'],
  ['simulation-tasks', '材料模拟计算', '实验与工艺', '管理DFT、分子动力学和相场模拟任务', '队列 18', '完成 73%', '失败 2'],
  ['scale-up', '工艺放大管理', '实验与工艺', '从小试到中试跟踪批量、良率、偏差和设备适配', '放大批次 24', '良率 82%', '瓶颈 4'],
  ['pilot-batches', '中试批次管理', '实验与工艺', '管理公斤级或百公斤级中试批次和客户送样', '中试批 12', '已交付 7', '退样 1'],
  ['thermal-window', '热处理窗口分析', '实验与工艺', '分析升温速率、保温时间、气氛和晶相结果', '窗口 28', '晶相达标 75%', '异常 5'],
  ['coating-process', '涂层工艺管理', '实验与工艺', '管理浆料粘度、涂布间隙、干燥温度和膜厚', '涂布批 66', '膜厚CV 3.2%', '针孔 4'],
  ['printing-parameters', '3D打印参数', '实验与工艺', '管理粉末粒径、激光功率、扫描速度和成形缺陷', '参数包 45', '致密度 98.4%', '裂纹 3'],
  ['particle-size', '粒径分布分析', '测试分析', '分析D10、D50、D90、比表面积和团聚风险', 'D50 8.4um', '批间差 6%', '团聚 2'],
  ['electrochemical', '电化学性能', '测试分析', '管理容量、倍率、循环、EIS、库仑效率测试', '容量 184mAh/g', '循环 1500', '效率 99.3%'],
  ['mechanical', '力学性能', '测试分析', '管理拉伸、压缩、弯曲、冲击和疲劳性能', '强度 980MPa', '延伸率 18%', '疲劳 10^6'],
  ['thermal', '热学性能', '测试分析', '管理导热、热膨胀、热稳定和DSC/TGA结果', '导热 8.6W/mK', 'Tg 142C', '残重 62%'],
  ['optical', '光学性能', '测试分析', '管理透过率、雾度、折射率、发光效率和寿命', '透过率 91%', '雾度 1.8%', '寿命 3000h'],
  ['reliability', '环境可靠性', '测试分析', '跟踪湿热、盐雾、冷热冲击、紫外老化和失效模式', '测试 74', '通过 59', '失效 8'],
  ['failure-analysis', '失效分析', '测试分析', '记录材料失效现象、根因、验证实验和纠正措施', '案例 39', '闭环 29', '复发 2'],
  ['battery-materials', '电池材料专题', '材料专题', '管理正极、负极、电解液、隔膜和固态电解质研发', '体系 9', '扣电 312', '软包 28'],
  ['semiconductor', '半导体材料专题', '材料专题', '管理光刻胶、靶材、封装胶和高纯前驱体研发', '洁净等级 1000', '杂质 12ppb', '批次 40'],
  ['polymer', '高分子材料专题', '材料专题', '管理单体、聚合工艺、分子量、流变和改性配方', 'Mw 18万', 'PDI 1.8', '配方 72'],
  ['alloy', '合金材料专题', '材料专题', '管理成分设计、热处理、组织演变和力学性能', '合金牌号 25', '相图 14', '热处理 88'],
  ['ceramic', '陶瓷材料专题', '材料专题', '管理粉体制备、成型、烧结、孔隙率和介电性能', '烧结批 54', '孔隙率 2.1%', '介电 38'],
  ['nanomaterial', '纳米材料专题', '材料专题', '管理粒径、形貌、分散性、表面修饰和安全风险', '粒径 60nm', '分散指数 0.22', '团聚 5'],
  ['composite', '复合材料专题', '材料专题', '管理基体、增强体、界面改性和层合结构性能', '铺层 16', '界面强度 42MPa', '缺陷 3'],
  ['biomaterial', '生物材料专题', '材料专题', '管理生物相容性、降解速率、灭菌验证和法规约束', '细胞实验 44', '降解 12周', '合规项 18'],
  ['catalyst', '催化材料专题', '材料专题', '管理活性组分、载体、比表面积、转化率和选择性', '转化率 92%', '选择性 88%', '循环 20'],
  ['literature', '文献情报管理', '知识产权', '收集材料文献、提取性能数据和关联项目课题', '文献 1260', 'AI摘要 688', '热点 11'],
  ['patent-risk', '专利风险分析', '知识产权', '识别材料配方、制备路线和应用场景专利壁垒', '专利 412', '高风险 6', '规避建议 15'],
  ['standards', '标准规范库', '知识产权', '维护材料测试标准、行业规范、客户规格和内控标准', '标准 186', '过期 4', '映射 76'],
  ['knowledge-graph', '材料知识图谱', '知识产权', '构建材料-结构-工艺-性能-应用关联网络', '实体 9200', '关系 2.6万', '推理 184'],
  ['achievement', '研发成果归档', '知识产权', '归档配方、测试报告、专利交底、论文和技术成果材料', '成果 96', '待归档 13', '可转化 21'],
  ['customer-samples', '客户样品管理', '产业化协同', '管理客户规格、送样批次、反馈问题和改进闭环', '客户 22', '送样 58', '反馈 17'],
  ['competitor', '竞品材料对标', '产业化协同', '对比竞品材料性能、成本、认证和供应稳定性', '竞品 34', '领先项 11', '短板 5'],
  ['cost-supply', '成本与供应链', '产业化协同', '计算材料BOM成本、关键原料价格和供应风险', 'BOM 74', '降本机会 12', '高风险供应 3'],
  ['carbon-footprint', '碳足迹评估', '产业化协同', '估算材料从原料、制备、测试到运输的碳排放', '碳强度 2.8kg', '降碳方案 6', '边界 4'],
  ['equipment-booking', '设备预约管理', '实验室管理', '预约球磨机、管式炉、SEM、XRD、电化学工作站', '设备 64', '占用率 78%', '冲突 2'],
  ['reagent-safety', '试剂与安全', '实验室管理', '管理危险化学品、MSDS、库存、领用和安全培训', '试剂 836', '预警 18', '培训完成 96%'],
  ['approval-flow', '研发审批流', '系统治理', '支持立项、采购、外协测试、送样和成果发布审批', '流程 12', '待办 23', '平均 1.8天'],
  ['roles', '权限角色管理', '系统治理', '按项目经理、材料工程师、测试员、专家和管理员授权', '角色 8', '用户 126', '敏感字段 31'],
  ['system-log', '系统审计日志', '系统治理', '记录数据修改、AI调用、导出下载和权限变更行为', '日志 4.8万', 'AI调用 128', '异常 5'],
  ['report-center', '研发报表中心', '系统治理', '生成项目进展、材料性能、预算、风险和成果报表', '报表 18', '订阅 42', '本周生成 71'],
]

export const moduleCatalog = moduleRows.map(([key, title, category, focus, primary, secondary, tertiary], index) => ({
  key,
  title,
  category,
  focus,
  metrics: [primary, secondary, tertiary],
  index: index + 1,
  owner: ['材料研发部', '测试分析中心', '中试平台', '知识产权组'][index % 4],
  status: ['运行中', '待复核', 'AI处理中', '已归档'][index % 4],
  accent: ['#1f9d8a', '#b7791f', '#3b82f6', '#c24170', '#64748b'][index % 5],
  pageType: key === 'overview' ? 'cockpit' : key === 'overview-workbench' ? 'workbench' : 'module',
}))

export function buildCategoryGroups(items) {
  const groups = []
  for (const item of items) {
    let group = groups.find((entry) => entry.category === item.category)
    if (!group) {
      group = { category: item.category, items: [] }
      groups.push(group)
    }
    group.items.push(item)
  }
  return groups
}

export function getModuleByKey(key) {
  return moduleCatalog.find((item) => item.key === key) || moduleCatalog[0]
}

const categoryRecordProfiles = {
  智能管理: [
    { material: 'Ta掺杂LLZO固态电解质', stage: '候选配方优化' },
    { material: 'NCM811高镍正极', stage: '性能约束复核' },
    { material: 'AlN/环氧导热复合材料', stage: 'AI建议验证' },
  ],
  项目管理: [
    { material: '硫化物固态电解质项目', stage: '小试路线评审' },
    { material: '低银烧结铜浆项目', stage: '中试门禁复核' },
    { material: '高导热氮化硼膜项目', stage: '客户验证准备' },
  ],
  材料数据: [
    { material: 'NCM811-240711-A电极批', stage: '样品数据绑定' },
    { material: 'LLZO-SPS-034陶瓷片', stage: '结构表征复核' },
    { material: 'AlN/EP-HTC-016配方', stage: '工艺参数归档' },
  ],
  实验与工艺: [
    { material: 'LLZO喷雾造粒粉体', stage: '实验窗口验证' },
    { material: 'NCM811共沉淀前驱体', stage: '工艺放大复核' },
    { material: 'AlSi10Mg增材制造粉末', stage: '设备参数匹配' },
  ],
  测试分析: [
    { material: 'LLZO致密陶瓷片', stage: '多物性测试' },
    { material: 'NCM811扣式电池', stage: '循环结果复核' },
    { material: 'CF/PEEK层合板', stage: '失效证据关联' },
  ],
  知识产权: [
    { material: '富锂锰基正极路线', stage: '证据抽取' },
    { material: '固态电解质复合界面', stage: '专利壁垒复核' },
    { material: '低温烧结银浆工艺', stage: '成果转化评估' },
  ],
  产业化协同: [
    { material: 'NCM811吨级验证批', stage: '客户规格对齐' },
    { material: 'AlN高导热填料', stage: '供应与成本复核' },
    { material: 'PPS/CF复合粒料', stage: '量产风险评估' },
  ],
  实验室管理: [
    { material: 'LLZO烧结验证样', stage: '设备资源排程' },
    { material: 'NCM811电极片', stage: '试剂安全核验' },
    { material: 'PEEK复合试样', stage: '实验放行复核' },
  ],
  系统治理: [
    { material: 'LLZO中试项目记录', stage: '流程与权限维护' },
    { material: 'NCM811客户验证记录', stage: '审计证据复核' },
    { material: 'AlN导热配方记录', stage: '报表发布准备' },
  ],
}

const moduleRecordProfiles = {
  'material-library': [
    { material: 'Ta-LLZO-0.6配方V3.2', stage: '配方版本与组分复核' },
    { material: 'NCM811-Al₂O₃包覆配方V2.4', stage: '界面改性配方验证' },
    { material: 'AlN/EP高导热配方V5.1', stage: '流变与导热平衡复核' },
  ],
  'sample-tracking': [
    { material: 'LLZO-TA-S017薄片样品', stage: 'XRD与EIS流转' },
    { material: 'NCM811-PC-024扣电样', stage: '循环测试等待' },
    { material: 'CF/PEEK-LAM-008层合样', stage: '留样与归档复核' },
  ],
  'batch-records': [
    { material: 'NCM811-PC-024包覆批', stage: '工艺复现实验' },
    { material: 'LLZO-SIN-071烧结批', stage: '气氛与温程复核' },
    { material: 'NiFe-LDH-HT-018水热批', stage: '偏差与收率复盘' },
  ],
  'property-tests': [
    { material: 'AlN/EP-HTC-016导热试片', stage: '多物性放行' },
    { material: 'Ta-LLZO-S017陶瓷片', stage: '电导率复测' },
    { material: 'CF/PEEK-0°拉伸试样', stage: '力学证据归档' },
  ],
  characterization: [
    { material: 'LLZO-SPS-034陶瓷片', stage: 'XRD/SEM/Raman联合解析' },
    { material: 'NCM811-PC-024包覆粉', stage: 'TEM界面复核' },
    { material: 'NiFe-LDH催化片', stage: 'XPS价态解析' },
  ],
  'process-parameters': [
    { material: 'CF/PEEK热压固结窗口', stage: '参数窗口固化' },
    { material: 'Ta-LLZO保护粉烧结窗口', stage: '设备偏移复核' },
    { material: 'NCM811氧气二烧窗口', stage: '批次引用确认' },
  ],
  'lab-notebook': [
    { material: 'NiFe-LDH-HT-018水热实验', stage: '过程记录签名' },
    { material: 'LLZO-SOL-026溶胶凝胶实验', stage: '原始照片绑定' },
    { material: 'AlN-KH560-014表面改性实验', stage: '实验复盘归档' },
  ],
  'data-quality': [
    { material: '材料主数据质量规则集', stage: '样品与单位规则扫描' },
    { material: '表征图谱可信度规则集', stage: '重复与异常谱图复核' },
    { material: '批次追溯完整性规则集', stage: '证据链缺口修复' },
  ],
  'data-import': [
    { material: 'EIS/XRD/DSC设备数据包', stage: '字段映射与样品绑定' },
    { material: 'SEM/TEM图像数据包', stage: '元数据解析复核' },
    { material: '激光粒度批量CSV', stage: '单位归一与导入审计' },
  ],
  'data-export': [
    { material: 'Ta-LLZO项目证据包', stage: '配方批次测试联合导出' },
    { material: 'NCM811客户验证资料包', stage: '脱敏与加密校验' },
    { material: 'AlN/EP中试归档包', stage: '审计清单签名' },
  ],
  literature: [
    { material: 'Ta-LLZO掺杂与烧结文献簇', stage: '性能证据抽取' },
    { material: '高镍正极界面包覆文献簇', stage: '研究热点复核' },
    { material: 'AlN/环氧导热复材文献簇', stage: '配方证据回链' },
  ],
  'patent-risk': [
    { material: 'LLZO薄片与界面专利族', stage: '权利要求重叠分析' },
    { material: '硫化物干法成膜专利族', stage: '高风险壁垒复核' },
    { material: 'NCM811纳米包覆专利族', stage: '规避路线评估' },
  ],
  standards: [
    { material: 'LLZO离子电导内控方法', stage: '试验标准映射' },
    { material: 'AlN/EP导热与击穿规范', stage: '客户条款对照' },
    { material: '材料样品追溯规范', stage: '有效状态复核' },
  ],
  'knowledge-graph': [
    { material: 'Ta-LLZO材料知识网络', stage: '结构工艺性能推理' },
    { material: 'NCM811界面知识网络', stage: '批次证据回链' },
    { material: 'AlN/EP配方知识网络', stage: '应用关系验证' },
  ],
  achievement: [
    { material: 'Ta-LLZO配方冻结成果包', stage: '成果完整度复核' },
    { material: 'NCM811客户验证成果包', stage: '转化价值评估' },
    { material: 'AlN/EP中试工艺成果包', stage: '归档签审' },
  ],
  'project-portfolio': [
    { material: 'Ta-LLZO固态电解质项目组合', stage: 'TRL与资源组合复盘' },
    { material: '低钴NCM811正极项目组合', stage: '客户价值与风险复核' },
    { material: 'AlN/环氧导热材料项目组合', stage: '产业化优先级评估' },
  ],
  'project-initiation': [
    { material: '50 μm Ta-LLZO薄片项目', stage: '立项候选评审' },
    { material: '硫化物电解质干法成膜项目', stage: '技术路线复核' },
    { material: '低银烧结铜浆项目', stage: '商业价值评估' },
  ],
  'stage-review': [
    { material: 'NCM811低残碱路线', stage: '小试阶段门评审' },
    { material: 'AlN高导热填料配方', stage: '中试放大门禁' },
    { material: 'CF/PEEK热塑层合板', stage: '客户验证放行' },
  ],
  'task-kanban': [
    { material: 'LLZO-TA-07烧结验证批', stage: '实验任务协同' },
    { material: 'NCM811-PC-024包覆批', stage: '测试等待处理' },
    { material: 'AlN/EP-HTC-016配方', stage: '异常任务闭环' },
  ],
  'risk-alert': [
    { material: '硫化物电解质水氧暴露风险', stage: '红色风险关闭' },
    { material: 'NCM811前驱体供应波动', stage: '供应风险复核' },
    { material: 'LLZO烧结炉资源冲突', stage: '设备风险处置' },
  ],
  budget: [
    { material: '固态电解质项目预算包', stage: '原料与中试费用归集' },
    { material: '高镍正极项目预算包', stage: '测试与委外费用复核' },
    { material: '导热复材项目预算包', stage: '降本机会评估' },
  ],
  'equipment-booking': [
    { material: 'Ta-LLZO-S017表征与烧结队列', stage: 'XRD/EIS/SPS资源联排' },
    { material: 'NCM811-PC-024包覆粉', stage: 'SEM/EDS冲突协调' },
    { material: 'AlN/EP-HTC-016导热试片', stage: 'Hot Disk测试窗口确认' },
  ],
  'reagent-safety': [
    { material: 'Ta₂O₅ / Li₂CO₃固态电解质原料', stage: '称量与库存安全核验' },
    { material: 'Li₆PS₅Cl硫化物电解质', stage: '水氧暴露与H₂S风险控制' },
    { material: 'NMP / 镍盐高镍正极试剂', stage: '危害分区与领用审批' },
  ],
  'approval-flow': [
    { material: 'Ta-LLZO V3.2配方变更单', stage: '敏感配方变更审批' },
    { material: 'NCM811-PC-024客户送样包', stage: '客户放行与脱敏审签' },
    { material: 'Li₆PS₅Cl外协测试申请', stage: '危化样品外协审批' },
  ],
  roles: [
    { material: '固态电解质配方与原始数据域', stage: '材料对象字段权限' },
    { material: '高镍正极客户验证域', stage: '客户与供应商隔离授权' },
    { material: '中试工艺与成本域', stage: '角色最小权限复核' },
  ],
  'system-log': [
    { material: 'Ta-LLZO配方V3.2审计链', stage: '敏感字段修改追踪' },
    { material: 'NCM811原始测试数据审计链', stage: '导出与AI调用复核' },
    { material: 'AlN/EP客户资料包审计链', stage: '下载与授权证据核验' },
  ],
  'report-center': [
    { material: '固态电解质项目周报', stage: '配方批次性能联合编排' },
    { material: 'NCM811客户验证月报', stage: '规格与放行证据订阅' },
    { material: 'AlN/EP中试质量报告', stage: '良率成本与异常分发' },
  ],
  'customer-samples': [
    { material: 'NCM811-PC-024客户B样', stage: '规格匹配与送样放行' },
    { material: 'Ta-LLZO 50 μm薄片客户样', stage: '界面性能与封装验证' },
    { material: 'AlN/EP-HTC-016导热灌封样', stage: '客户反馈与配方改进' },
  ],
  competitor: [
    { material: '固态电解质薄片竞品组', stage: '同条件电导与成本对标' },
    { material: '高镍正极包覆路线竞品组', stage: '循环与残碱差距分析' },
    { material: '导热复材填料竞品组', stage: '导热流变供应综合对标' },
  ],
  'particle-size': [
    { material: 'LLZO-SP-071喷雾造粒粉', stage: '湿法粒度复测' },
    { material: 'NCM811-PC-024共沉淀前驱体', stage: '批间分布对比' },
    { material: 'AlN-F08导热填料', stage: '团聚风险判读' },
  ],
  electrochemical: [
    { material: 'NCM811-5Ah高镍正极电芯', stage: '长循环节点复核' },
    { material: 'SiC-450硅碳负极扣电', stage: '倍率与膨胀关联' },
    { material: 'Ta-LLZO锂对称电池', stage: '界面阻抗验证' },
  ],
  mechanical: [
    { material: 'CF/PEEK-0°拉伸试样', stage: '应力应变判读' },
    { material: 'AlSi10Mg-LPBF拉伸棒', stage: '缺陷与强度复核' },
    { material: '植入级PEEK弯曲试样', stage: '疲劳寿命评估' },
  ],
  thermal: [
    { material: 'CF/PEEK高温复合料', stage: 'DSC/TGA联合判读' },
    { material: 'AlN/环氧导热灌封胶', stage: '玻璃化与残重复核' },
    { material: 'PLLA可降解支架料', stage: '热降解窗口评估' },
  ],
  optical: [
    { material: 'ITO/PET透明导电膜', stage: '可见光波段复核' },
    { material: '量子点色转换膜', stage: '发光效率与色差评估' },
    { material: 'SiO₂/TiO₂减反射涂层', stage: '宽光谱寿命验证' },
  ],
  reliability: [
    { material: 'CF/PEEK胶接结构件', stage: '湿热与冲击耦合' },
    { material: '耐盐雾无铬防护涂层', stage: '腐蚀蔓延复核' },
    { material: '低k半导体封装胶', stage: '多应力寿命评估' },
  ],
  'failure-analysis': [
    { material: 'AlSi10Mg-LPBF裂纹构建件', stage: '根因证据闭环' },
    { material: 'LLZO陶瓷片边缘开裂样', stage: '断口与热程复核' },
    { material: 'NCM811极片剥离失效样', stage: '界面失效验证' },
  ],
  'battery-materials': [
    { material: 'NCM811单晶正极 / LiFSI电解液', stage: '扣电倍率验证' },
    { material: 'Ta-LLZO固态电解质 / 锂负极', stage: '界面阻抗复核' },
    { material: '硅碳负极 / 预锂化层', stage: '软包膨胀评估' },
  ],
  semiconductor: [
    { material: 'KrF光刻胶 / PAG体系', stage: '线宽与残膜验证' },
    { material: '5N铜靶材 / 晶粒组织', stage: '痕量杂质复核' },
    { material: '低k封装胶 / SiO2填料', stage: '翘曲与可靠性评估' },
  ],
  polymer: [
    { material: '无卤阻燃PA66 / 玻纤', stage: '流变与阻燃验证' },
    { material: 'PEEK/CF高性能复合料', stage: '分子量与结晶复核' },
    { material: '耐介质氟硅弹性体', stage: '交联窗口评估' },
  ],
  alloy: [
    { material: 'AlSi10Mg增材制造合金', stage: '成分与孔隙复核' },
    { material: 'GH4169镍基高温合金', stage: '析出相评估' },
    { material: 'Ti-6Al-4V钛合金', stage: '热处理路线验证' },
  ],
  ceramic: [
    { material: '低温共烧LTCC陶瓷', stage: '烧结收缩验证' },
    { material: '高导热AlN陶瓷', stage: '氧含量与致密度复核' },
    { material: '8YSZ氧化锆电解质', stage: '晶相与电导评估' },
  ],
  nanomaterial: [
    { material: '少层石墨烯水性分散液', stage: '粒径与Zeta复核' },
    { material: '表面改性纳米SiO2', stage: '团聚风险评估' },
    { material: '纳米银导电浆料', stage: '烧结与迁移验证' },
  ],
  composite: [
    { material: 'CF/PEEK热塑性层合板', stage: '铺层与孔隙验证' },
    { material: 'BN/环氧导热复合材料', stage: '界面热阻复核' },
    { material: 'SiC颗粒增强铝基复材', stage: '界面反应评估' },
  ],
  biomaterial: [
    { material: 'PLLA可降解支架材料', stage: '降解与力学验证' },
    { material: '羟基磷灰石骨修复陶瓷', stage: '细胞相容性复核' },
    { material: '植入级PEEK复合材料', stage: '灭菌与合规评估' },
  ],
  catalyst: [
    { material: 'Pt/C燃料电池催化剂', stage: 'ECSA与耐久验证' },
    { material: 'NiFe-LDH析氧催化剂', stage: '过电位复核' },
    { material: 'Cu/ZnO/Al2O3甲醇催化剂', stage: '选择性与积碳评估' },
  ],
}

export function createRows(module) {
  const profiles = moduleRecordProfiles[module.key] || categoryRecordProfiles[module.category] || categoryRecordProfiles.材料数据
  const suffixes = ['主记录', '复核记录', 'AI建议']
  return profiles.map((profile, index) => ({
    name: `${module.title}${suffixes[index]}`,
    material: profile.material,
    stage: profile.stage,
    result: module.metrics[index],
  }))
}

const materialTopicExplorerProfiles = {
  'battery-materials': {
    label: '电芯材料耦合关系',
    instruction: '指向材料层快速预览，点击后锁定该层的性能与界面证据。',
    items: [
      { key: 'cathode', label: 'NCM811正极', value: '184 mAh/g', status: '首效 91.2%', score: 91, detail: '单晶NCM811采用低残碱包覆路线，4.3 V截止电压下倍率保持率为87%。', evidence: 'XRD I(003)/I(104)=1.32，表面残碱0.18 wt%。', accent: '#1f9d8a' },
      { key: 'separator', label: 'PE陶瓷隔膜', value: '12 μm', status: '热收缩 1.8%', score: 84, detail: '勃姆石涂层降低高温收缩，同时保持电解液浸润和穿刺强度。', evidence: '130°C/1h热收缩1.8%，Gurley值168 s/100cc。', accent: '#3b82f6' },
      { key: 'electrolyte', label: 'LiFSI高浓电解液', value: '4.2 mS/cm', status: '窗口 4.5 V', score: 88, detail: '局部高浓度电解液兼顾高镍正极稳定性与低温离子传输。', evidence: '25°C电导率4.2 mS/cm，铝箔腐蚀电流低于2 μA/cm²。', accent: '#8b5cf6' },
      { key: 'anode', label: '硅碳负极', value: '1,420 mAh/g', status: '膨胀 22%', score: 76, detail: '预锂化硅碳负极提升能量密度，但需继续压低循环体积膨胀。', evidence: '首效89.6%，100周极片厚度增幅22%。', accent: '#c24170' },
      { key: 'interface', label: 'Ta-LLZO固态界面', value: '7.6×10⁻⁴ S/cm', status: '阻抗 38 Ω·cm²', score: 82, detail: 'Ta掺杂LLZO通过Li₃PO₄过渡层改善锂金属润湿和界面循环稳定性。', evidence: '25°C离子电导率7.6×10⁻⁴ S/cm，界面阻抗38 Ω·cm²。', accent: '#f59e0b' },
    ],
  },
  semiconductor: {
    label: '晶圆洁净与膜层均匀性',
    instruction: '选择晶圆分区，查看颗粒、膜厚和痕量金属的局部判读。',
    items: [
      { key: 'center', label: '中心区', value: '42.1 nm', status: '膜厚偏差 +0.3%', score: 96, detail: '中心区旋涂膜厚稳定，曝光后残膜轮廓完整。', evidence: '49点椭偏测量中心值42.1 nm，颗粒数3 ea。', accent: '#0ea5e9' },
      { key: 'north', label: '北缘区', value: '41.4 nm', status: '边缘回缩 0.8%', score: 86, detail: '北缘存在轻微溶剂挥发梯度，需校正EBR流量。', evidence: '边缘3 mm膜厚下降0.7 nm，Na为7 ppb。', accent: '#22c1b8' },
      { key: 'north-east', label: '东北区', value: '42.8 nm', status: '颗粒 5 ea', score: 82, detail: '局部颗粒集中于气流下游，建议复核FFU压差。', evidence: '≥0.12 μm颗粒5 ea，Cu低于2 ppb。', accent: '#f59e0b' },
      { key: 'east', label: '东缘区', value: '42.5 nm', status: '均匀性 1.6%', score: 88, detail: '东缘膜厚可接受，但显影后CD略向上漂移。', evidence: 'CD均值86.4 nm，3σ为2.1 nm。', accent: '#3b82f6' },
      { key: 'south-east', label: '东南区', value: '43.0 nm', status: '残胶 2点', score: 78, detail: '东南区出现两处显影残胶，需复核PAB热板温差。', evidence: '缺陷复扫确认残胶2点，热板局部低0.6°C。', accent: '#c24170' },
      { key: 'south', label: '南缘区', value: '41.9 nm', status: '金属 9 ppb', score: 84, detail: '南缘Fe痕量略高，仍低于内控限值但需要追踪湿法槽液。', evidence: 'VPD-ICP-MS检测Fe 9 ppb，限值12 ppb。', accent: '#f59e0b' },
      { key: 'south-west', label: '西南区', value: '42.2 nm', status: '缺陷 1点', score: 91, detail: '西南区仅发现单个可清洗颗粒，膜厚和CD均稳定。', evidence: '颗粒1 ea，CD偏差+0.4 nm。', accent: '#1f9d8a' },
      { key: 'west', label: '西缘区', value: '41.7 nm', status: 'EBR 2.6 mm', score: 89, detail: '西缘去边宽度满足工艺窗口，未观察到边珠回流。', evidence: 'EBR宽度2.6 mm，目标2.5±0.3 mm。', accent: '#14b8a6' },
      { key: 'north-west', label: '西北区', value: '42.4 nm', status: '洁净通过', score: 94, detail: '西北区颗粒与金属污染均处于低位，可作为当前批次基准区。', evidence: '颗粒2 ea，Na/Fe/Cu均低于5 ppb。', accent: '#06b6d4' },
    ],
  },
  polymer: {
    label: '分子链段与配方作用',
    instruction: '选择链段或改性单元，查看其对流变、耐热和界面性能的贡献。',
    items: [
      { key: 'backbone', label: 'PEEK主链', value: 'Mw 18.2万', status: 'PDI 1.78', score: 90, detail: '芳香族刚性主链提供高温强度和耐介质性能。', evidence: 'GPC Mw=18.2万，PDI=1.78，Tg=147°C。', accent: '#3b82f6' },
      { key: 'ether', label: '醚键柔性段', value: '熔指 16.4', status: '加工稳定', score: 86, detail: '醚键提高链段运动性，使复合料在窄窗口内保持可加工性。', evidence: '400°C/5 kg熔指16.4 g/10min。', accent: '#22c1b8' },
      { key: 'carbonyl', label: '羰基极性段', value: '界面功 46 mJ/m²', status: '浸润良好', score: 88, detail: '极性羰基增强与上浆碳纤维的界面作用。', evidence: '单丝拔出界面剪切强度72 MPa。', accent: '#0ea5e9' },
      { key: 'cf', label: '短切碳纤维', value: '30 wt%', status: '保留长度 210 μm', score: 82, detail: '30 wt%碳纤维提升模量，但需控制挤出剪切造成的纤维破碎。', evidence: '灰分30.4 wt%，平均保留长度210 μm。', accent: '#64748b' },
      { key: 'compatibilizer', label: '界面相容剂', value: '1.2 phr', status: '强度 +8.6%', score: 79, detail: '低剂量相容剂改善纤维浸润，过量会降低熔体稳定性。', evidence: '拉伸强度由186 MPa提升至202 MPa。', accent: '#8b5cf6' },
      { key: 'lubricant', label: '高温润滑剂', value: '0.35 phr', status: '扭矩 -11%', score: 76, detail: '高温润滑剂降低挤出扭矩，并避免口模积料。', evidence: '稳态扭矩下降11%，挥发分低于0.08%。', accent: '#f59e0b' },
      { key: 'nucleator', label: '成核剂', value: '0.18 phr', status: '结晶度 34%', score: 84, detail: '成核剂缩短冷却周期并细化球晶尺寸。', evidence: 'DSC结晶度34%，半结晶时间缩短22%。', accent: '#14b8a6' },
      { key: 'terminal', label: '端基控制', value: '22 μeq/g', status: '水解稳定', score: 87, detail: '较低活性端基含量有利于长期湿热稳定性。', evidence: '端基22 μeq/g，85°C/85%RH后强度保持率91%。', accent: '#c24170' },
    ],
  },
  alloy: {
    label: '合金相组成与强化贡献',
    instruction: '选择三元相区，查看相含量、析出状态及对应力学证据。',
    items: [
      { key: 'alpha', label: 'α-Al基体', value: '78 vol%', status: '晶粒 12.6 μm', score: 92, detail: '连续α-Al基体承担塑性变形，固溶Mg和Si提供基础强化。', evidence: 'EBSD等效晶粒12.6 μm，低角度晶界占比31%。', accent: '#22c1b8' },
      { key: 'beta', label: 'β-Mg₂Si相', value: '14 vol%', status: '尺寸 0.42 μm', score: 84, detail: '细小Mg₂Si析出相提高屈服强度，需避免晶界连续粗化。', evidence: 'SEM统计平均尺寸0.42 μm，晶界覆盖率低于18%。', accent: '#3b82f6' },
      { key: 'theta', label: 'θ-Al₂Cu相', value: '8 vol%', status: '过时效风险', score: 72, detail: 'θ相贡献时效强化，但当前保温时间接近粗化上限。', evidence: 'DSC析出峰268°C，硬度峰值后下降4.8%。', accent: '#f59e0b' },
    ],
  },
  ceramic: {
    label: '陶瓷热程与相变窗口',
    instruction: '选择热处理阶段，查看温度、气氛、收缩和晶相判据。',
    items: [
      { key: 'debinding', label: '分段脱胶', value: '420°C / 3h', status: '失重 8.4%', score: 82, detail: '分段脱胶避免快速排胶形成闭孔和层间裂纹。', evidence: 'TGA主失重区310–405°C，升温速率1.5°C/min。', accent: '#f59e0b' },
      { key: 'ramp', label: '快速升温', value: '8°C/min', status: '晶粒受控', score: 86, detail: '中温区快速升温缩短表面扩散时间，抑制异常晶粒长大。', evidence: '900–1450°C采用8°C/min，坯体温差低于9°C。', accent: '#fb7185' },
      { key: 'soak', label: '高温保温', value: '1780°C / 4h', status: '致密度 98.7%', score: 94, detail: '氮气保护下高温保温完成AlN晶粒颈合和液相排出。', evidence: '相对密度98.7%，XRD未检出Al₂O₃杂相。', accent: '#c24170' },
      { key: 'cool', label: '控速冷却', value: '3°C/min', status: '翘曲 0.18 mm', score: 88, detail: '控速冷却降低热应力和大尺寸基板翘曲。', evidence: '1200–600°C采用3°C/min，翘曲0.18 mm/100 mm。', accent: '#3b82f6' },
    ],
  },
  nanomaterial: {
    label: '纳米颗粒群体分布',
    instruction: '指向颗粒群快速预览，点击锁定粒径、团聚和表面修饰证据。',
    items: [
      { key: 'p01', label: 'P01单分散群', value: '38 nm', status: 'PDI 0.16', score: 38, detail: '小粒径单分散群体，表面硅烷覆盖均匀。', evidence: 'DLS 38 nm，Zeta电位-36 mV。', accent: '#22c1b8' },
      { key: 'p02', label: 'P02主峰群', value: '56 nm', status: '占比 31%', score: 56, detail: '主峰颗粒贡献主体比表面积和界面活性。', evidence: 'TEM等效直径56±8 nm，占比31%。', accent: '#0ea5e9' },
      { key: 'p03', label: 'P03修饰群', value: '64 nm', status: '接枝率 4.8%', score: 64, detail: '有机修饰层提高在环氧中的分散稳定性。', evidence: 'TGA接枝率4.8%，FTIR出现Si–O–C特征峰。', accent: '#3b82f6' },
      { key: 'p04', label: 'P04软团聚', value: '92 nm', status: '可逆团聚', score: 92, detail: '软团聚可通过低能超声重新分散，尚未形成硬团聚。', evidence: '超声5 min后D90由118 nm回落至91 nm。', accent: '#8b5cf6' },
      { key: 'p05', label: 'P05长尾群', value: '126 nm', status: '占比 8%', score: 100, detail: '粒径长尾会影响涂层表面粗糙度，需要增加精密过滤。', evidence: 'D90 126 nm，1 μm滤膜截留物0.06 wt%。', accent: '#f59e0b' },
      { key: 'p06', label: 'P06高电位群', value: '48 nm', status: 'Zeta -42 mV', score: 48, detail: '高绝对Zeta电位群体具有良好静电稳定性。', evidence: 'Zeta -42 mV，24 h粒径漂移低于3%。', accent: '#14b8a6' },
      { key: 'p07', label: 'P07桥连群', value: '108 nm', status: '桥连风险', score: 96, detail: '少量桥连结构可能来自偶联剂水解缩合过快。', evidence: 'TEM观察到双颗粒桥连，频率约6%。', accent: '#c24170' },
      { key: 'p08', label: 'P08球形群', value: '72 nm', status: '球形度 0.93', score: 72, detail: '高球形度群体有利于填充流动和低粘度配方。', evidence: '图像统计球形度0.93，BET 42 m²/g。', accent: '#06b6d4' },
      { key: 'p09', label: 'P09沉降群', value: '84 nm', status: '沉降 1.2%', score: 84, detail: '底部富集群体提示密度匹配仍需优化。', evidence: '7天沉降体积分数1.2%，再分散通过。', accent: '#64748b' },
    ],
  },
  composite: {
    label: '层合结构与界面载荷传递',
    instruction: '选择铺层，查看纤维方向、孔隙和层间界面状态。',
    items: [
      { key: 'l0', label: '0°承载层', value: '58 vol% CF', status: '孔隙 0.8%', score: 92, detail: '0°连续碳纤维承担主方向拉伸载荷。', evidence: '纵向拉伸强度1,420 MPa，孔隙率0.8%。', accent: '#0f766e' },
      { key: 'l45', label: '+45°剪切层', value: '界面 72 MPa', status: '无分层', score: 86, detail: '+45°铺层提高面内剪切和冲击损伤容限。', evidence: '短梁剪切强度72 MPa，C扫描无连续分层。', accent: '#3b82f6' },
      { key: 'l90', label: '90°稳定层', value: '厚度 0.18 mm', status: '纤维偏角 1.6°', score: 82, detail: '90°铺层约束横向收缩并稳定尺寸。', evidence: '自动铺带偏角1.6°，厚度CV 2.4%。', accent: '#8b5cf6' },
      { key: 'lm45', label: '-45°闭合层', value: 'Tg 148°C', status: '界面完整', score: 88, detail: '-45°闭合层与相邻铺层形成平衡对称结构。', evidence: 'DMA Tg 148°C，热循环后层间强度保持率94%。', accent: '#c24170' },
    ],
  },
  biomaterial: {
    label: '生物材料验证证据链',
    instruction: '选择验证环节，查看相容性、降解、灭菌和法规证据。',
    items: [
      { key: 'cytotoxicity', label: '细胞相容性', value: '活率 96.8%', status: 'ISO 10993通过', score: 97, detail: '材料浸提液未引起明显细胞毒性，形态保持正常。', evidence: 'L929细胞24 h活率96.8%，毒性等级0级。', accent: '#22c1b8' },
      { key: 'degradation', label: '体外降解', value: '12周 / 18%', status: '速率稳定', score: 84, detail: 'PLLA支架在12周内保持连续质量损失和力学衰减。', evidence: 'PBS 37°C 12周质量损失18%，pH最低6.92。', accent: '#3b82f6' },
      { key: 'sterilization', label: '灭菌验证', value: 'SAL 10⁻⁶', status: 'EO残留合格', score: 92, detail: '环氧乙烷灭菌达到无菌保证水平且材料性能无显著变化。', evidence: 'SAL 10⁻⁶，EO残留1.8 μg/g。', accent: '#8b5cf6' },
      { key: 'compliance', label: '法规证据', value: '18项', status: '资料完整 89%', score: 89, detail: '关键生物学评价和材料表征资料已建立可追溯关联。', evidence: '18项合规证据中16项完成，2项待补充长期植入数据。', accent: '#f59e0b' },
    ],
  },
  catalyst: {
    label: '催化反应路径与能垒',
    instruction: '选择反应步骤，查看能垒、活性位和失活证据。',
    items: [
      { key: 'adsorption', label: '反应物吸附', value: 'ΔG -0.42 eV', status: '吸附适中', score: 88, detail: 'Pt–Ni界面对含氧中间体具有适中的吸附强度。', evidence: 'DFT计算ΔG=-0.42 eV，原位IR检测到线性吸附峰。', accent: '#f59e0b' },
      { key: 'activation', label: '键活化', value: 'Ea 0.68 eV', status: '速控步骤', score: 72, detail: '首个C–H键活化仍是当前反应的主要速率控制步骤。', evidence: '表观活化能0.68 eV，KIE=2.7。', accent: '#c24170' },
      { key: 'surface', label: '表面反应', value: '转化率 92%', status: '选择性 88%', score: 92, detail: '双功能界面促进中间体迁移并抑制深度副反应。', evidence: '280°C下转化率92%，目标产物选择性88%。', accent: '#22c1b8' },
      { key: 'desorption', label: '产物脱附', value: 'ΔG 0.21 eV', status: '积碳受控', score: 84, detail: '产物脱附能较低，循环20次后活性衰减保持在可控范围。', evidence: '20次循环活性保持率93%，TPO积碳0.7 wt%。', accent: '#3b82f6' },
    ],
  },
}

function materialTopicExplorerFor(module) {
  const profile = materialTopicExplorerProfiles[module.key]
  if (!profile) return null
  return {
    ...profile,
    items: profile.items.map((item) => ({ ...item })),
  }
}

const analysisExplorerProfiles = {
  'particle-size': {
    label: 'LLZO喷雾造粒粒径区间',
    items: [
      { key: 'lt2', label: '<2 μm', value: '3.2%', status: '超细粉', score: 18, confidence: 91, detail: '超细粉比例偏低，可减少压片扬尘和烧结异常收缩。', evidence: '激光粒度湿法复测3次，区间占比3.2%，RSD 2.1%。' },
      { key: '2-4', label: '2–4 μm', value: '7.8%', status: '细粉段', score: 34, confidence: 92, detail: '细粉用于填充大颗粒间隙，但过量会降低粉体流动性。', evidence: '区间占比7.8%，Carr指数18.6%。' },
      { key: '4-6', label: '4–6 μm', value: '14.6%', status: '过渡段', score: 58, confidence: 94, detail: '过渡粒级维持堆积连续性，是当前分布的重要连接区。', evidence: '区间占比14.6%，累计分布通过D10=3.1 μm。' },
      { key: '6-8', label: '6–8 μm', value: '22.4%', status: '主峰左侧', score: 82, confidence: 96, detail: '主峰左侧颗粒有利于提升生坯密度并保持可压缩性。', evidence: '区间占比22.4%，压坯密度2.91 g/cm³。' },
      { key: '8-10', label: '8–10 μm', value: '27.8%', status: 'D50主峰', score: 100, confidence: 97, detail: '当前主峰位于8–10 μm，符合LLZO干压成型目标窗口。', evidence: 'D50=8.4 μm，峰宽1.7 μm，批间偏差6%。' },
      { key: '10-15', label: '10–15 μm', value: '15.2%', status: '主峰右侧', score: 67, confidence: 94, detail: '主峰右侧维持粉体流动和模腔填充，比例处于可接受区间。', evidence: '区间占比15.2%，霍尔流速31.4 s/50g。' },
      { key: '15-20', label: '15–20 μm', value: '5.4%', status: '粗颗粒', score: 29, confidence: 90, detail: '粗颗粒占比受控，暂未形成明显烧结残余孔洞。', evidence: '区间占比5.4%，截面孔隙率1.6%。' },
      { key: '20-30', label: '20–30 μm', value: '2.5%', status: '软团聚', score: 15, confidence: 87, detail: '该区间主要为可解聚软团聚，需要持续监控喷雾出口水分。', evidence: '超声后占比由4.1%降至2.5%，判定为软团聚。' },
      { key: 'gt30', label: '>30 μm', value: '1.1%', status: '硬团聚风险', score: 9, confidence: 89, detail: '硬团聚比例接近内控上限，应增加100目筛分复核。', evidence: '筛余1.1%，内控限值1.5%，SEM见局部致密团聚体。' },
    ],
  },
  electrochemical: {
    label: 'NCM811扣电循环节点',
    items: [
      { key: 'c1', label: '首周', value: '184 mAh/g', status: '首效 91.2%', score: 100, confidence: 98, x: 44, y: 26, detail: '首周容量和库仑效率达到高镍正极基线，化成极化受控。', evidence: '0.1C首充201.8 mAh/g，首放184.0 mAh/g。' },
      { key: 'c100', label: '100周', value: '179 mAh/g', status: '保持率 97.3%', score: 96, confidence: 97, x: 94, y: 32, detail: '百周内容量衰减缓慢，CEI膜形成后趋于稳定。', evidence: '100周容量179 mAh/g，平均库仑效率99.72%。' },
      { key: 'c300', label: '300周', value: '171 mAh/g', status: '保持率 92.9%', score: 91, confidence: 96, x: 146, y: 43, detail: '中期循环出现轻微阻抗增长，但未观察到突降。', evidence: 'Rct由38 Ω升至52 Ω，dQ/dV主峰偏移12 mV。' },
      { key: 'c600', label: '600周', value: '162 mAh/g', status: '保持率 88.0%', score: 84, confidence: 95, x: 198, y: 58, detail: '600周后高镍表面重构开始影响倍率恢复。', evidence: '1C容量162 mAh/g，静置恢复后回升3.4 mAh/g。' },
      { key: 'c1000', label: '1000周', value: '151 mAh/g', status: '保持率 82.1%', score: 76, confidence: 94, x: 250, y: 78, detail: '容量衰减进入稳定线性区，界面阻抗成为主要限制。', evidence: 'EIS拟合Rct=86 Ω，容量衰减率0.017%/周。' },
      { key: 'c1500', label: '1500周', value: '139 mAh/g', status: '保持率 75.5%', score: 68, confidence: 93, x: 300, y: 101, detail: '达到1500周寿命节点，容量仍高于项目下限135 mAh/g。', evidence: '1500周容量139 mAh/g，无短路和异常升温。' },
    ],
  },
  mechanical: {
    label: 'CF/PEEK应力应变判读节点',
    items: [
      { key: 'elastic', label: '弹性段', value: 'E=62 GPa', status: '线性良好', score: 35, confidence: 97, x: 126, y: 202, detail: '低应变区保持线性，纤维取向和界面载荷传递稳定。', evidence: '0.05–0.25%应变区线性拟合R²=0.998。' },
      { key: 'yield', label: '屈服点', value: '812 MPa', status: 'ε=1.42%', score: 72, confidence: 96, x: 330, y: 84, detail: '基体进入塑性变形，界面尚未出现大面积脱粘。', evidence: '0.2%偏移法屈服强度812 MPa，DIC应变场连续。' },
      { key: 'ultimate', label: '峰值强度', value: '980 MPa', status: 'ε=1.86%', score: 100, confidence: 98, x: 430, y: 58, detail: '峰值由0°纤维承载主导，达到项目强度指标。', evidence: '5支试样平均980 MPa，CV 2.8%。' },
      { key: 'damage', label: '损伤扩展', value: '905 MPa', status: '分层起始', score: 88, confidence: 92, x: 548, y: 92, detail: '峰后出现层间损伤扩展和局部纤维拔出。', evidence: '声发射事件密度提升3.2倍，C扫描出现8 mm分层。' },
      { key: 'fracture', label: '断裂点', value: 'ε=2.34%', status: '纤维断裂', score: 64, confidence: 95, x: 642, y: 212, detail: '最终断裂以纤维脆断和局部界面拔出混合模式为主。', evidence: 'SEM断口纤维拔出长度均值42 μm。' },
    ],
  },
  thermal: {
    label: '高分子复合材料热事件',
    items: [
      { key: 'tg', label: '玻璃化转变', value: 'Tg 142°C', status: '基线偏移', score: 82, confidence: 97, x: 154, y: 156, detail: '玻璃化温度满足使用上限，并较未改性体系提高11°C。', evidence: 'DSC二次升温中点142°C，DMA tanδ峰146°C。' },
      { key: 'crystal', label: '冷结晶峰', value: 'Tc 218°C', status: 'ΔH 18 J/g', score: 68, confidence: 94, x: 214, y: 104, detail: '冷结晶峰较宽，说明填料界面对链段重排存在双重作用。', evidence: '峰温218°C，半峰宽24°C，结晶焓18 J/g。' },
      { key: 'melt', label: '熔融峰', value: 'Tm 324°C', status: '结晶度 34%', score: 91, confidence: 98, x: 299, y: 72, detail: '熔融峰单一且对称，未发现明显低分子量肩峰。', evidence: 'Tm=324°C，校正结晶度34%。' },
      { key: 'decompose', label: '主分解区', value: 'Td5 468°C', status: '稳定通过', score: 88, confidence: 96, x: 414, y: 94, detail: '5%失重温度高于加工窗口120°C以上，热稳定余量充足。', evidence: '氮气下Td5=468°C，最大失重速率峰512°C。' },
      { key: 'residue', label: '高温残重', value: '800°C残重62%', status: '填料一致', score: 76, confidence: 95, x: 668, y: 176, detail: '高温残重与无机填料设计值一致，批次配比可信。', evidence: '800°C残重62.0%，理论值61.4%。' },
    ],
  },
  optical: {
    label: '透明导电膜波段响应',
    items: [
      { key: '380', label: '380 nm', value: '68%', status: '近紫外吸收', score: 68, confidence: 94, detail: '近紫外区受基材和UV吸收剂共同影响，透过率符合阻紫外目标。', evidence: '积分球复测68%，雾度2.3%。' },
      { key: '420', label: '420 nm', value: '78%', status: '蓝光起始', score: 78, confidence: 95, detail: '蓝光起始区透过率快速恢复，未见明显干涉振荡。', evidence: '420 nm透过率78%，膜厚均匀性1.6%。' },
      { key: '460', label: '460 nm', value: '86%', status: '蓝光稳定', score: 86, confidence: 96, detail: '蓝光工作区保持较高透过率，色偏受控。', evidence: '460 nm透过率86%，b*=1.2。' },
      { key: '500', label: '500 nm', value: '90%', status: '可见光平台', score: 90, confidence: 97, detail: '可见光平台进入目标窗口，ITO网络连续。', evidence: '500 nm透过率90%，方阻18.4 Ω/□。' },
      { key: '540', label: '540 nm', value: '91%', status: '峰值透过', score: 91, confidence: 98, detail: '人眼敏感波段达到峰值透过率，是当前配方的主评价点。', evidence: '540 nm透过率91%，重复性±0.4%。' },
      { key: '580', label: '580 nm', value: '89%', status: '黄光稳定', score: 89, confidence: 97, detail: '黄光区保持平坦，未出现树脂黄变造成的异常下降。', evidence: '580 nm透过率89%，黄度指数1.6。' },
      { key: '620', label: '620 nm', value: '85%', status: '红光衰减', score: 85, confidence: 95, detail: '红光区出现轻微衰减，主要来自导电网络散射。', evidence: '620 nm透过率85%，表面粗糙度Ra 8.2 nm。' },
      { key: '700', label: '700 nm', value: '82%', status: '近红外边界', score: 82, confidence: 94, detail: '近红外边界仍保持较高透过，可用于宽光谱窗口。', evidence: '700 nm透过率82%，无明显吸收峰。' },
      { key: '850', label: '850 nm', value: '76%', status: '近红外响应', score: 76, confidence: 92, detail: '850 nm响应受自由载流子吸收影响，仍满足传感器窗口下限。', evidence: '850 nm透过率76%，载流子浓度8.4×10²⁰ cm⁻³。' },
    ],
  },
  reliability: {
    label: '新材料环境可靠性工况',
    items: [
      { key: 'damp', label: '85°C/85%RH', value: '1000 h', status: '强度保持91%', score: 86, confidence: 97, detail: '湿热后界面强度略降，但未出现连续分层和电性能失效。', evidence: '1000 h后强度保持91%，绝缘电阻2.8×10¹³ Ω。' },
      { key: 'shock', label: '冷热冲击', value: '500 cycles', status: '无开裂', score: 82, confidence: 96, detail: '冷热冲击后涂层和基材热膨胀失配仍处于安全范围。', evidence: '-40/125°C 500循环，C扫描无新增缺陷。' },
      { key: 'salt', label: '盐雾', value: '720 h', status: '腐蚀等级 9', score: 74, confidence: 94, detail: '切口附近出现轻微腐蚀蔓延，但主体区域屏蔽性能稳定。', evidence: '中性盐雾720 h，切口蔓延0.8 mm。' },
      { key: 'uv', label: 'UV老化', value: '1200 h', status: 'ΔE 1.8', score: 78, confidence: 95, detail: '紫外老化引起轻微色差和表面氧化，尚未影响关键性能。', evidence: 'QUV 1200 h后ΔE=1.8，强度保持94%。' },
      { key: 'thermal', label: '高温存储', value: '150°C/500 h', status: '质量损失0.4%', score: 89, confidence: 97, detail: '高温存储后尺寸和质量变化较小，热稳定性通过。', evidence: '150°C 500 h质量损失0.4%，尺寸变化0.12%。' },
      { key: 'freeze', label: '低温存储', value: '-55°C/500 h', status: '韧性保持88%', score: 76, confidence: 93, detail: '低温后韧性有所下降，但恢复至室温后大部分可逆。', evidence: '低温冲击韧性保持88%，恢复24 h后为94%。' },
      { key: 'vibration', label: '随机振动', value: '24 h', status: '连接稳定', score: 68, confidence: 92, detail: '随机振动未引起材料脱落和接触阻抗漂移。', evidence: '10–2000 Hz随机振动24 h，阻抗变化1.6%。' },
      { key: 'chemical', label: '介质浸泡', value: '30 d', status: '溶胀2.1%', score: 72, confidence: 94, detail: '耐介质表现符合应用要求，边缘切口是主要渗透路径。', evidence: '电解液浸泡30 d质量增幅2.1%。' },
      { key: 'combined', label: '多应力耦合', value: '240 h', status: '风险关注', score: 93, confidence: 90, detail: '温湿与电偏压耦合加速界面迁移，是当前最高风险工况。', evidence: '耦合240 h漏电流增幅18%，未超过内控上限。' },
    ],
  },
  'failure-analysis': {
    label: 'AlSi10Mg裂纹根因证据',
    items: [
      { key: 'material', label: '粉末与成分', value: '可能性 72%', status: '氧含量偏高', score: 72, confidence: 91, detail: '回用粉末氧含量上升会削弱熔池润湿并增加氧化膜夹杂。', evidence: '回用5次粉末O=0.18 wt%，新粉为0.11 wt%。' },
      { key: 'process', label: '扫描与能量', value: '可能性 91%', status: '首要根因', score: 91, confidence: 96, detail: '高扫描速度造成体能量密度不足，未熔合缺陷沿层间扩展。', evidence: '缺陷批次VED=42 J/mm³，稳定窗口为52–64 J/mm³。' },
      { key: 'equipment', label: '设备与气氛', value: '可能性 58%', status: '辅助因素', score: 58, confidence: 88, detail: '成形舱氧含量短时波动可能放大熔池不稳定，但不是单一根因。', evidence: '异常时段O₂峰值620 ppm，正常低于300 ppm。' },
      { key: 'stress', label: '结构与残余应力', value: '可能性 84%', status: '裂纹驱动', score: 84, confidence: 94, detail: '尖角约束和基板温度不足形成高残余拉应力，推动缺陷扩展。', evidence: 'XRD残余拉应力286 MPa，预热提升后降至142 MPa。' },
    ],
  },
}

function analysisExplorerFor(module) {
  const profile = analysisExplorerProfiles[module.key]
  if (!profile) return null
  return {
    ...profile,
    items: profile.items.map((item) => ({ ...item })),
  }
}

const materialTaskItems = [
  {
    key: 'task-01', taskId: 'TSK-LLZO-2607-071', lane: 'ready', phase: '浆料与成形', label: 'LLZO薄片浆料真空脱泡', family: '固态电池 / 氧化物电解质', projectId: 'MAT-P-2026-022', projectTitle: '固态电解质LLZO低温烧结路线', materialId: 'MAT-LLZO-07', materialTitle: 'LLZO固态电解质', materialModule: 'material-library', value: '计划 07-13', status: '设备已预约', owner: '周工', team: '薄片工艺组', due: '07-13 12:00', priority: 'P1', progress: 15, score: 78, confidence: 93,
    detail: '验证50 μm流延浆料气泡缺陷与真空脱泡时间的关系，并为连续流延批次锁定脱泡窗口。', evidence: '真空脱泡机预约10:00–12:00，浆料批次LLZO-SL-071已完成粘度复核。', evidenceId: 'BAT-LLZO-2607-B04', evidenceEntityType: 'batch', evidenceTypeLabel: '实验批次', evidenceTitle: 'LLZO低温烧结批次B04', evidenceModule: 'batch-records', evidenceStatus: '待执行', deliverable: 'LLZO-SL-071脱泡参数记录', acceptance: '气泡面积率≤0.3%，粘度变化≤5%', actual: '设备和浆料已就绪，等待执行', resource: { code: 'VAC-DEGAS-02', label: '真空脱泡机02', slot: '07-13 10:00–12:00', load: 76, wait: '0.2天' }, handoff: { from: '配方组', to: '流延组', status: '待交接' },
    dependencies: [{ code: 'FRM-LLZO-3LI-V4', label: 'LLZO-3Li助烧配方V4', status: '已冻结' }, { code: 'BAT-LLZO-2607-B04', label: '粉体混合批次B04', status: '已放行' }], downstream: [{ code: 'TSK-LLZO-2607-072', label: '50 μm连续流延', status: '等待本任务' }, { code: 'TSK-LLZO-2607-088', label: '界面阻抗EIS', status: '后续验证' }],
  },
  {
    key: 'task-02', taskId: 'TSK-ALN-2607-066', lane: 'ready', phase: '粉体改性', label: 'AlN填料硅烷表面改性', family: '电子封装 / 导热复合材料', projectId: 'MAT-P-2026-035', projectTitle: 'AlN环氧高导热绝缘复合材料', materialId: 'MAT-ALN-170', materialTitle: '氮化铝导热陶瓷', materialModule: 'ceramic', value: '计划 07-13', status: '试剂待领用', owner: '陈工', team: '复材配方组', due: '07-13 16:00', priority: 'P1', progress: 10, score: 66, confidence: 91,
    detail: '比较KH560与A187对高填充环氧浆料粘度、界面润湿和导热率的影响。', evidence: '两种偶联剂安全审批已完成，但A187尚未从危化库出库。', evidenceId: 'PILOT-ALN-2606-P03', evidenceEntityType: 'batch', evidenceTypeLabel: '中试批次', evidenceTitle: '氮化铝基板中试批次P03', evidenceModule: 'pilot-batches', evidenceStatus: '待补证', deliverable: '双路线表面改性对照样', acceptance: '接触角≤35°，24 h粘度增幅≤8%', actual: 'KH560已到位，A187待领用', resource: { code: 'MIX-SURF-01', label: '粉体表面处理线', slot: '07-13 13:00–17:00', load: 68, wait: '0.5天' }, handoff: { from: '试剂库', to: '复材配方组', status: '阻塞' },
    dependencies: [{ code: 'RM-ALN-5N-071', label: '5N AlN粉体放行', status: '已完成' }, { code: 'SAFE-REAG-114', label: '偶联剂安全审批', status: '已完成' }], downstream: [{ code: 'TSK-ALN-2607-067', label: '公斤级混炼', status: '等待本任务' }, { code: 'TSK-ALN-2607-080', label: 'LFA导热率测试', status: '后续验证' }],
    blocker: { type: '试剂供应', reason: 'A187偶联剂尚未完成危化库领用交接。', impact: '公斤级混炼顺延0.5天', actions: [{ key: 'pickup', label: '完成A187领用复核', owner: '陈工', due: '07-13 11:00', status: '执行中' }, { key: 'inventory', label: '核对批号与有效期', owner: '试剂管理员', due: '07-13 11:30', status: '待执行' }, { key: 'handoff', label: '回写试剂交接记录', owner: '复材配方组', due: '07-13 12:00', status: '待执行' }] },
  },
  {
    key: 'task-03', taskId: 'TSK-NCM-2607-084', lane: 'running', phase: '包覆与二烧', label: 'NCM90低残碱梯度包覆', family: '高比能电池 / 高镍正极', projectId: 'MAT-P-2026-001', projectTitle: '高镍低钴三元正极材料循环寿命提升', materialId: 'MAT-NCM-811-A', materialTitle: 'NCM811-A', materialModule: 'battery-materials', value: '进度 64%', status: '氧气窑炉运行中', owner: '李工', team: '正极工艺组', due: '07-14 08:00', priority: 'P0', progress: 64, score: 88, confidence: 96,
    detail: '执行硼锆梯度包覆V3.2路线的第6批重复性验证，关联洗涤终点和二烧氧浓度。', evidence: 'C12批次已升温至720℃，炉内氧浓度97.8%，洗涤终点电导满足V5窗口。', evidenceId: 'BAT-NCM90-2607-C11', evidenceEntityType: 'batch', evidenceTypeLabel: '实验批次', evidenceTitle: 'NCM90复合包覆批次C11', evidenceModule: 'batch-records', evidenceStatus: '执行中', deliverable: 'C12包覆与二烧完整批记录', acceptance: '残碱≤0.18 wt%，氧浓度≥97%', actual: '二烧阶段64%，关键参数在窗口内', resource: { code: 'KILN-O2-03', label: '氧气辊道窑03', slot: '07-13 18:00–07-14 08:00', load: 88, wait: '运行中' }, handoff: { from: '洗涤工序', to: '质量组', status: '执行中' },
    dependencies: [{ code: 'FRM-NCM90-V3', label: '硼锆包覆配方V3', status: '已冻结' }, { code: 'WASH-C12', label: 'C12洗涤终点', status: '已验收' }], downstream: [{ code: 'TST-NCM-ALK-C12', label: '表面残碱复测', status: '待取样' }, { code: 'TSK-NCM-2607-096', label: '扣电化成', status: '等待批次' }],
  },
  {
    key: 'task-04', taskId: 'TSK-SSE-2607-078', lane: 'running', phase: '干法成膜', label: '硫化物电解质A4干法辊压', family: '固态电池 / 硫化物电解质', projectId: 'MAT-P-2026-031', projectTitle: '硫化物固态电解质干法成膜路线', materialId: 'MAT-LPS-52', materialTitle: '硫化物固态电解质', materialModule: 'material-library', value: '进度 42%', status: '针孔参数复核', owner: '赵工', team: '干法成膜组', due: '07-14 17:00', priority: 'P0', progress: 42, score: 74, confidence: 92,
    detail: '验证辊隙、线压力和粘结剂比例对A4膜面针孔率与厚度均匀性的影响。', evidence: '首段膜厚92 μm，针孔率1.6%，当前暂停连续放卷并复核边缘压力。', evidenceId: 'MAT-LPS-52', evidenceEntityType: 'material', evidenceTypeLabel: '材料体系', evidenceTitle: '硫化物固态电解质', evidenceModule: 'material-library', evidenceStatus: '待复核', deliverable: 'A4连续膜缺陷与参数映射', acceptance: '针孔率≤0.5%，厚度≤60 μm', actual: '针孔率1.6%，厚度92 μm，未达标', resource: { code: 'DRY-ROLL-01', label: '干法辊压线01', slot: '07-13 09:00–17:00', load: 82, wait: '暂停复核' }, handoff: { from: '粉体组', to: '膜面检测组', status: '阻塞' },
    dependencies: [{ code: 'FRM-LPS-DRY-V2', label: '无氟粘结剂配方V2', status: '已冻结' }, { code: 'ENV-GB-0713', label: '手套箱环境放行', status: '已验收' }], downstream: [{ code: 'TST-SSE-PIN-A4', label: '机器视觉针孔复测', status: '等待纠偏' }, { code: 'TST-SSE-EIS-A4', label: '膜面EIS', status: '未排期' }],
    blocker: { type: '质量偏差', reason: '边缘压力漂移导致针孔率1.6%，超过0.5%门槛。', impact: '连续放卷暂停，膜面EIS无法送样', actions: [{ key: 'pressure', label: '校准左右辊压力差', owner: '设备组', due: '07-13 15:00', status: '执行中' }, { key: 'binder', label: '复核粘结剂分散批记录', owner: '配方组', due: '07-13 16:00', status: '待执行' }, { key: 'vision', label: '裁取1 m样段复测针孔', owner: '膜面检测组', due: '07-14 10:00', status: '待执行' }] },
  },
  {
    key: 'task-05', taskId: 'TSK-LLZO-2607-088', lane: 'testing', phase: '性能验证', label: 'LLZO界面阻抗EIS复测', family: '固态电池 / 氧化物电解质', projectId: 'MAT-P-2026-022', projectTitle: '固态电解质LLZO低温烧结路线', materialId: 'MAT-LLZO-07', materialTitle: 'LLZO固态电解质', materialModule: 'material-library', value: '等待 1.8天', status: '工作站排队', owner: '测试中心', team: '电化学测试组', due: '07-15 18:00', priority: 'P0', progress: 76, score: 82, confidence: 95,
    detail: '对比Li₃BO₃过渡层前后的锂对称电池界面阻抗，补齐中试准入平行样证据。', evidence: '6片样品已入库，EIS-03工作站负载92%，原排期07-14下午。', evidenceId: 'TST-EIS-2607-118', evidenceEntityType: 'test', evidenceTypeLabel: '性能测试', evidenceTitle: 'LLZO室温EIS平行样复测', evidenceModule: 'property-tests', evidenceStatus: '待补证', deliverable: '6片平行样EIS与拟合报告', acceptance: '25℃离子电导率≥0.6 mS/cm，CV≤5%', actual: '首测0.72 mS/cm，平行样等待设备', resource: { code: 'EIS-03', label: '电化学工作站EIS-03', slot: '原排期07-14 14:00', load: 92, wait: '1.8天' }, handoff: { from: '样品流转库', to: '电化学测试组', status: '排队' },
    dependencies: [{ code: 'SMP-LLZO-S017-06', label: 'LLZO平行样6片', status: '已入库' }, { code: 'SIG-SAMPLE-0713', label: '样品交接签名', status: '已完成' }], downstream: [{ code: 'GATE-LLZO-PILOT', label: '中试准入评审包', status: '等待EIS' }, { code: 'RPT-LLZO-S017', label: '阶段报告', status: '待生成' }],
    blocker: { type: '设备排队', reason: 'EIS-03负载92%，插入的客户异常复测占用原时隙。', impact: '中试准入证据可能延迟1.8天', actions: [{ key: 'alternate', label: '核对EIS-02跨设备偏差', owner: '测试平台主管', due: '07-13 16:00', status: '执行中' }, { key: 'slot', label: '确认夜间加急时隙', owner: '设备管理员', due: '07-13 17:00', status: '待执行' }, { key: 'baseline', label: '更新里程碑关键路径', owner: '项目经理', due: '07-13 18:00', status: '待执行' }] },
  },
  {
    key: 'task-06', taskId: 'TSK-ALN-2607-080', lane: 'testing', phase: '热学验证', label: 'AlN/环氧LFA导热率测试', family: '电子封装 / 导热复合材料', projectId: 'MAT-P-2026-035', projectTitle: 'AlN环氧高导热绝缘复合材料', materialId: 'MAT-ALN-170', materialTitle: '氮化铝导热陶瓷', materialModule: 'ceramic', value: '等待 0.6天', status: '样片已制备', owner: '热学组', team: '热物性测试组', due: '07-14 15:00', priority: 'P1', progress: 82, score: 86, confidence: 94,
    detail: '验证公斤级混炼后导热率与小试基线的一致性，并检查厚度与密度修正。', evidence: 'LFA样片3组，厚度1.0±0.03 mm，密度数据和石墨喷涂已完成。', evidenceId: 'PILOT-ALN-2606-P03', evidenceEntityType: 'batch', evidenceTypeLabel: '中试批次', evidenceTitle: '氮化铝基板中试批次P03', evidenceModule: 'pilot-batches', evidenceStatus: '待复核', deliverable: '三组LFA导热率与离散性报告', acceptance: '导热率≥8.0 W/mK，组内CV≤5%', actual: '样片与方法已就绪，等待LFA时隙', resource: { code: 'LFA-02', label: '激光闪射仪LFA-02', slot: '07-14 09:00–11:00', load: 74, wait: '0.6天' }, handoff: { from: '中试组', to: '热物性测试组', status: '已交接' },
    dependencies: [{ code: 'PILOT-ALN-2606-P03', label: '公斤级混炼批次P03', status: '已完成' }, { code: 'SMP-ALN-LFA-03', label: 'LFA样片3组', status: '已制备' }], downstream: [{ code: 'GATE-ALN-PILOT', label: '公斤级配方门', status: '等待报告' }, { code: 'RPT-ALN-P03', label: '中试稳定性报告', status: '待生成' }],
  },
  {
    key: 'task-07', taskId: 'TSK-NCM-2607-096', lane: 'done', phase: '电芯验证', label: 'NCM90扣电化成与首效判读', family: '高比能电池 / 高镍正极', projectId: 'MAT-P-2026-001', projectTitle: '高镍低钴三元正极材料循环寿命提升', materialId: 'MAT-NCM-811-A', materialTitle: 'NCM811-A', materialModule: 'battery-materials', value: '完成 12只', status: '结果已验收', owner: '赵工', team: '电芯验证组', due: '07-11 18:00', priority: 'P1', progress: 100, score: 96, confidence: 98,
    detail: '完成梯度包覆正极第5批扣电化成、首效判读和离散性复核。', evidence: '12只扣电平均首效91.3%，离散度0.7%，原始通道数据和签审均完整。', evidenceId: 'TST-NCM-COIN-2607-096', evidenceEntityType: 'test', evidenceTypeLabel: '性能测试', evidenceTitle: 'NCM90扣电首效测试096', evidenceModule: 'property-tests', evidenceStatus: '已验收', deliverable: '扣电首效与离散性报告', acceptance: '首效≥90%，离散度≤2%', actual: '首效91.3%，离散度0.7%', resource: { code: 'CYCLER-07', label: '扣电测试通道组07', slot: '07-10–07-11', load: 64, wait: '已完成' }, handoff: { from: '电芯验证组', to: '项目经理', status: '已验收' },
    dependencies: [{ code: 'BAT-NCM90-2607-C10', label: 'C10包覆批次', status: '已放行' }, { code: 'SMP-NCM-COIN-12', label: '扣电样品12只', status: '已完成' }], downstream: [{ code: 'GATE-NCM-CUSTOMER', label: '客户验证放行', status: '证据已接收' }],
  },
  {
    key: 'task-08', taskId: 'TSK-SSE-2607-092', lane: 'done', phase: '安全放行', label: '硫化物手套箱露点复核', family: '固态电池 / 硫化物电解质', projectId: 'MAT-P-2026-031', projectTitle: '硫化物固态电解质干法成膜路线', materialId: 'MAT-LPS-52', materialTitle: '硫化物固态电解质', materialModule: 'material-library', value: '完成 07-10', status: '环境已验收', owner: '安全员', team: 'EHS与实验平台', due: '07-10 12:00', priority: 'P0', progress: 100, score: 94, confidence: 97,
    detail: '确认干法成膜实验前手套箱露点、氧含量和H₂S联锁满足安全门槛。', evidence: '连续48小时露点-72℃，O₂ 0.3 ppm，H₂O 0.5 ppm，联锁动作测试通过。', evidenceId: 'MAT-LPS-52', evidenceEntityType: 'material', evidenceTypeLabel: '材料体系', evidenceTitle: '硫化物固态电解质', evidenceModule: 'material-library', evidenceStatus: '已验收', deliverable: '手套箱环境与联锁放行记录', acceptance: '露点≤-70℃连续48 h，联锁动作率100%', actual: '露点-72℃，联锁动作率100%', resource: { code: 'GB-SSE-01', label: '硫化物专用手套箱', slot: '连续48 h监测', load: 58, wait: '已完成' }, handoff: { from: 'EHS', to: '干法成膜组', status: '已验收' },
    dependencies: [{ code: 'CAL-DEW-0710', label: '露点仪校准', status: '已完成' }, { code: 'SAFE-H2S-0710', label: 'H₂S联锁测试', status: '已完成' }], downstream: [{ code: 'TSK-SSE-2607-078', label: 'A4干法辊压', status: '环境已放行' }],
  },
]

const materialBudgetItems = [
  {
    key: 'llzo-budget', budgetId: 'BGT-LLZO-2026', objectId: 'MAT-P-2026-022', label: 'LLZO低温烧结与薄片中试', projectTitle: '固态电解质LLZO低温烧结路线', family: '固态电池 / 氧化物电解质', materialId: 'MAT-LLZO-07', materialTitle: 'LLZO固态电解质', materialModule: 'material-library', stage: '工艺放大', nextGate: '中试准入', value: '预测超8万', status: '超支预警', owner: '郭博士 / 财务BP', due: '07-16', planned: 142, spent: 82, committed: 18, forecast: 150, score: 70, confidence: 96, evidenceReadiness: 84, savingRealized: 3,
    detail: '资金重点投向5N锂盐、Ta₂O₅、薄片流延工装和EIS平行样，当前高温炉外协与复测排队推高完工预测。', evidence: '预算台账已绑定配方V4、烧结批次B04、EIS测试118和中试准入评审包。', evidenceId: 'TST-EIS-2607-118', evidenceEntityType: 'test', evidenceTypeLabel: '性能测试', evidenceTitle: 'LLZO室温EIS平行样复测', evidenceModule: 'property-tests', evidenceStatus: '待补证',
    monthly: [{ label: '2月', plan: 12, actual: 10 }, { label: '3月', plan: 14, actual: 12 }, { label: '4月', plan: 16, actual: 13 }, { label: '5月', plan: 18, actual: 15 }, { label: '6月', plan: 20, actual: 14 }, { label: '7月', plan: 20, actual: 18 }],
    categories: [{ key: 'raw', label: '5N锂盐与Ta₂O₅', planned: 42, used: 36 }, { key: 'process', label: '薄片成形与烧结', planned: 34, used: 22 }, { key: 'test', label: 'EIS与结构表征', planned: 28, used: 20 }, { key: 'pilot', label: '公斤级中试验证', planned: 38, used: 22 }],
    gate: { code: 'G-LLZO-PILOT', label: '中试准入', tranche: 18, status: '证据冻结', threshold: 88, readiness: 84, requirements: [{ label: '薄片连续三批良率', status: '已复核', met: true }, { label: 'EIS平行样CV≤5%', status: '待补证', met: false }, { label: '烧结设备连续窗口', status: '条件满足', met: true }] },
    drivers: [{ key: 'furnace', label: '高温炉外协追加', impact: 8, status: '主要超支源', detail: '1800℃炉负载92%，关键重复批切换至外协炉次。', action: '完成备用炉温场一致性验证后恢复内部排程。' }, { key: 'eis', label: 'EIS复测排队', impact: 3, status: '进度成本', detail: '平行样等待1.8天，阶段门评审同步顺延。', action: '使用夜间时隙并合并测试夹具校准。' }],
    savings: [{ key: 'alternate-furnace', label: '切换经验证备用炉', amount: 6, confidence: 82, risk: '低', detail: '完成九点温场校准后，将B06/B07转入内部备用炉。' }, { key: 'shared-eis', label: 'EIS夹具与时隙合并', amount: 4, confidence: 88, risk: '低', detail: '平行样共用校准与拟合模板，减少重复准备费用。' }],
  },
  {
    key: 'ncm-budget', budgetId: 'BGT-NCM90-2026', objectId: 'MAT-P-2026-001', label: 'NCM90低残碱与客户验证', projectTitle: '高镍低钴三元正极材料循环寿命提升', family: '高比能电池 / 高镍正极', materialId: 'MAT-NCM-811-A', materialTitle: 'NCM811-A', materialModule: 'battery-materials', stage: '客户验证', nextGate: '客户验证放行', value: '预测持平', status: '执行稳定', owner: '周博士 / 财务BP', due: '07-15', planned: 136, spent: 88, committed: 16, forecast: 136, score: 76, confidence: 97, evidenceReadiness: 92, savingRealized: 5,
    detail: '资金集中在低钴前驱体、梯度包覆二烧、扣电验证和客户样批，连续批次性能稳定使预测保持预算内。', evidence: 'C10/C11批次、扣电首效096和客户样批交付记录均已签审。', evidenceId: 'BAT-NCM90-2607-C11', evidenceEntityType: 'batch', evidenceTypeLabel: '实验批次', evidenceTitle: 'NCM90复合包覆批次C11', evidenceModule: 'batch-records', evidenceStatus: '已复核',
    monthly: [{ label: '2月', plan: 14, actual: 12 }, { label: '3月', plan: 15, actual: 13 }, { label: '4月', plan: 17, actual: 15 }, { label: '5月', plan: 18, actual: 17 }, { label: '6月', plan: 16, actual: 14 }, { label: '7月', plan: 18, actual: 17 }],
    categories: [{ key: 'raw', label: '前驱体与锂源', planned: 40, used: 33 }, { key: 'process', label: '包覆与氧气二烧', planned: 34, used: 29 }, { key: 'cell', label: '扣电与软包验证', planned: 30, used: 24 }, { key: 'customer', label: '客户样批与认证', planned: 32, used: 18 }],
    gate: { code: 'G-NCM-CUSTOMER', label: '客户验证放行', tranche: 16, status: '可申请', threshold: 88, readiness: 92, requirements: [{ label: '连续批残碱≤0.18%', status: '已复核', met: true }, { label: '1000周保持率≥80%', status: '已验收', met: true }, { label: '客户样批资料签审', status: '已完成', met: true }] },
    drivers: [{ key: 'oxygen', label: '高纯氧气消耗', impact: 4, status: '可控', detail: '高镍二烧氧浓度窗口收紧，但炉次合并已抵消增量。', action: '保持C12/C13合并炉次并监控尾气压差。' }, { key: 'customer', label: '客户追加测试', impact: 3, status: '已吸收', detail: '增加45℃产气对照，费用由验证预留金覆盖。', action: '测试结果直接绑定客户样批放行包。' }],
    savings: [{ key: 'furnace-batch', label: '合并连续二烧炉次', amount: 5, confidence: 91, risk: '低', detail: '按包覆配方与氧浓度窗口合并C12/C13炉次。' }, { key: 'cell-template', label: '复用客户电芯测试模板', amount: 3, confidence: 86, risk: '低', detail: '复用已签审测试通道和报告模板，减少重复验证。' }],
  },
  {
    key: 'sse-budget', budgetId: 'BGT-SSE-2026', objectId: 'MAT-P-2026-031', label: '硫化物电解质干法成膜', projectTitle: '硫化物固态电解质干法成膜路线', family: '固态电池 / 硫化物电解质', materialId: 'MAT-LPS-52', materialTitle: '硫化物固态电解质', materialModule: 'material-library', stage: '小试验证', nextGate: '小试放行', value: '预测超12万', status: '超支预警', owner: '赵工 / 财务BP', due: '07-14', planned: 116, spent: 58, committed: 18, forecast: 128, score: 66, confidence: 93, evidenceReadiness: 68, savingRealized: 2,
    detail: '无水原料、手套箱安全改造、干法辊压和FTO验证构成主要投入，膜面针孔偏差带来重复试制费用。', evidence: 'A4膜面批次、手套箱连续监测、针孔复测和FTO检索记录已建立资金关联。', evidenceId: 'MAT-LPS-52', evidenceEntityType: 'material', evidenceTypeLabel: '材料体系', evidenceTitle: '硫化物固态电解质', evidenceModule: 'material-library', evidenceStatus: '待补证',
    monthly: [{ label: '2月', plan: 10, actual: 8 }, { label: '3月', plan: 11, actual: 9 }, { label: '4月', plan: 12, actual: 10 }, { label: '5月', plan: 14, actual: 11 }, { label: '6月', plan: 13, actual: 9 }, { label: '7月', plan: 14, actual: 11 }],
    categories: [{ key: 'raw', label: '无水原料与粘结剂', planned: 34, used: 23 }, { key: 'process', label: '干法辊压与膜面检测', planned: 30, used: 22 }, { key: 'safety', label: '手套箱与H₂S安全', planned: 22, used: 17 }, { key: 'proof', label: 'EIS验证与FTO', planned: 30, used: 14 }],
    gate: { code: 'G-SSE-PILOT', label: '小试放行', tranche: 24, status: '冻结', threshold: 85, readiness: 68, requirements: [{ label: 'A4针孔率≤0.5%', status: '未达标', met: false }, { label: '露点≤-70℃连续48h', status: '已验收', met: true }, { label: 'FTO规避路线完成', status: '待补证', met: false }] },
    drivers: [{ key: 'rework', label: '膜面缺陷重复试制', impact: 9, status: '主要超支源', detail: '针孔率1.6%，连续放卷暂停并需要重新校准辊压窗口。', action: '先完成1 m样段验证，再恢复A4连续试制。' }, { key: 'safety', label: 'H₂S双通道复验', impact: 3, status: '刚性投入', detail: '安全联锁双通道校准不可压缩。', action: '将校准证书直接复用于阶段门安全证据。' }],
    savings: [{ key: 'meter-sample', label: '先执行1 m样段验证', amount: 7, confidence: 90, risk: '低', detail: '用短样锁定辊隙和线压力后再启动A4连续膜。' }, { key: 'joint-fto', label: '联合配方与FTO评审', amount: 5, confidence: 78, risk: '中', detail: '将无氟粘结剂配方评审与专利规避评审合并。' }],
  },
  {
    key: 'aln-budget', budgetId: 'BGT-ALN-2026', objectId: 'MAT-P-2026-035', label: 'AlN环氧导热复材中试', projectTitle: 'AlN环氧高导热绝缘复合材料', family: '电子封装 / 导热复合材料', materialId: 'MAT-ALN-170', materialTitle: '氮化铝导热陶瓷', materialModule: 'ceramic', stage: '中试放大', nextGate: '中试稳定性确认', value: '预测节余6万', status: '条件拨款', owner: '孙工 / 财务BP', due: '07-18', planned: 104, spent: 52, committed: 12, forecast: 98, score: 62, confidence: 95, evidenceReadiness: 86, savingRealized: 3,
    detail: '高纯AlN填料、表面改性、公斤级混炼与LFA测试形成主成本，国产填料验证提供明确降本空间。', evidence: '中试P03、LFA导热率测试和粉体含水率放行规则均已绑定。', evidenceId: 'PILOT-ALN-2606-P03', evidenceEntityType: 'batch', evidenceTypeLabel: '中试批次', evidenceTitle: '氮化铝基板中试批次P03', evidenceModule: 'pilot-batches', evidenceStatus: '待复核',
    monthly: [{ label: '2月', plan: 9, actual: 7 }, { label: '3月', plan: 10, actual: 8 }, { label: '4月', plan: 11, actual: 9 }, { label: '5月', plan: 12, actual: 10 }, { label: '6月', plan: 10, actual: 8 }, { label: '7月', plan: 12, actual: 10 }],
    categories: [{ key: 'raw', label: 'AlN填料与偶联剂', planned: 30, used: 21 }, { key: 'process', label: '混炼与流延工装', planned: 28, used: 18 }, { key: 'test', label: 'LFA与绝缘验证', planned: 20, used: 13 }, { key: 'pilot', label: '公斤级中试批次', planned: 26, used: 12 }],
    gate: { code: 'G-ALN-STABLE', label: '中试稳定性确认', tranche: 14, status: '条件可申请', threshold: 85, readiness: 86, requirements: [{ label: '导热率≥8.0 W/mK', status: '待复核', met: true }, { label: '连续三批粘度CV≤6%', status: '执行中', met: false }, { label: '击穿强度≥25 kV/mm', status: '已验收', met: true }] },
    drivers: [{ key: 'filler', label: '进口AlN填料', impact: 6, status: '降本重点', detail: '进口5N填料占原料费用68%，国产批次已进入对照验证。', action: '完成杂质谱和导热率等效性后切换30%用量。' }, { key: 'viscosity', label: '粘度复测批次', impact: 2, status: '关注', detail: 'P03粘度CV偏高，需要连续三批确认。', action: '冻结混炼剪切能窗口，减少重复小试。' }],
    savings: [{ key: 'domestic-filler', label: '国产填料替代30%', amount: 4, confidence: 84, risk: '中', detail: '先在P04/P05批次验证杂质谱、粘度和导热率。' }, { key: 'shared-lfa', label: 'LFA样片合并排程', amount: 3, confidence: 92, risk: '低', detail: '三批样片共用石墨喷涂和厚度校准。' }],
  },
  {
    key: 'cfpeek-budget', budgetId: 'BGT-CFPEEK-2026', objectId: 'MAT-P-2026-041', label: '可回收CF/PEEK层合板', projectTitle: '可回收CF/PEEK自动铺放路线', family: '高性能复材 / 热塑层合板', materialId: 'MAT-CFPEEK-11', materialTitle: 'CF/PEEK热塑层合板', materialModule: 'composite', stage: '路线验证', nextGate: '工艺冻结', value: '预测节余8万', status: '执行偏慢', owner: '何工 / 财务BP', due: '07-21', planned: 86, spent: 32, committed: 10, forecast: 78, score: 49, confidence: 91, evidenceReadiness: 78, savingRealized: 3,
    detail: '预算用于预浸带、自动铺放工时、孔隙检测和回收性能验证，设备排程使支出慢于计划。', evidence: '0°层合板力学数据、铺放温度窗口和回收后强度保持率已关联。', evidenceId: 'TST-CFPEEK-2607-044', evidenceEntityType: 'test', evidenceTypeLabel: '性能测试', evidenceTitle: 'CF/PEEK回收前后力学对照', evidenceModule: 'mechanical', evidenceStatus: '待复核',
    monthly: [{ label: '2月', plan: 8, actual: 5 }, { label: '3月', plan: 9, actual: 6 }, { label: '4月', plan: 9, actual: 6 }, { label: '5月', plan: 10, actual: 5 }, { label: '6月', plan: 9, actual: 5 }, { label: '7月', plan: 10, actual: 5 }],
    categories: [{ key: 'raw', label: '碳纤维预浸带', planned: 28, used: 14 }, { key: 'process', label: '自动铺放与热压', planned: 24, used: 12 }, { key: 'test', label: '力学与孔隙检测', planned: 18, used: 9 }, { key: 'recycle', label: '回收循环验证', planned: 16, used: 7 }],
    gate: { code: 'G-CFPEEK-FREEZE', label: '工艺冻结', tranche: 12, status: '待补证', threshold: 82, readiness: 78, requirements: [{ label: '孔隙率≤1.0%', status: '已复核', met: true }, { label: '回收强度保持≥85%', status: '待复核', met: true }, { label: '自动铺放节拍达标', status: '未达标', met: false }] },
    drivers: [{ key: 'afp', label: '自动铺放设备等待', impact: 5, status: '进度偏差', detail: '关键设备与航空复材项目冲突，资金支出后移。', action: '锁定夜间连续时隙并压缩换线时间。' }, { key: 'coupon', label: '回收试片重复制备', impact: 2, status: '可优化', detail: '不同回收循环分别制样导致边角料增加。', action: '采用同板分区取样并共用基准样。' }],
    savings: [{ key: 'shared-panel', label: '同板分区取样', amount: 4, confidence: 88, risk: '低', detail: '在同一层合板上规划原始、一次和三次回收取样区。' }, { key: 'night-afp', label: '夜间连续铺放时隙', amount: 2, confidence: 80, risk: '中', detail: '减少设备换线与预热次数，但需增加夜班质量签审。' }],
  },
  {
    key: 'perovskite-budget', budgetId: 'BGT-PSC-2026', objectId: 'MAT-P-2026-052', label: '钙钛矿叠层封装材料', projectTitle: '钙钛矿叠层电池长寿命封装路线', family: '新能源 / 光伏封装', materialId: 'MAT-PSC-ENCAP-03', materialTitle: '钙钛矿阻隔封装材料', materialModule: 'polymer', stage: '概念验证', nextGate: '小试立项门', value: '预测节余14万', status: '储备项目', owner: '林博士 / 财务BP', due: '07-25', planned: 96, spent: 28, committed: 12, forecast: 82, score: 42, confidence: 88, evidenceReadiness: 62, savingRealized: 2,
    detail: '项目仍处于阻隔层配方与湿热寿命概念验证，预算按证据成熟度分批释放，避免过早投入大面积封装设备。', evidence: '阻隔膜WVTR、85℃/85%RH早期寿命和材料相容性证据仍需补齐。', evidenceId: 'TST-PSC-DAMP-2607-021', evidenceEntityType: 'test', evidenceTypeLabel: '环境可靠性', evidenceTitle: '钙钛矿封装湿热寿命021', evidenceModule: 'reliability', evidenceStatus: '待补证',
    monthly: [{ label: '2月', plan: 7, actual: 4 }, { label: '3月', plan: 8, actual: 5 }, { label: '4月', plan: 9, actual: 5 }, { label: '5月', plan: 9, actual: 4 }, { label: '6月', plan: 10, actual: 5 }, { label: '7月', plan: 11, actual: 5 }],
    categories: [{ key: 'raw', label: '阻隔树脂与膜材', planned: 28, used: 14 }, { key: 'process', label: '低温封装工艺', planned: 24, used: 10 }, { key: 'test', label: 'WVTR与湿热寿命', planned: 26, used: 10 }, { key: 'scale', label: '大面积样件储备', planned: 18, used: 6 }],
    gate: { code: 'G-PSC-PILOT', label: '小试立项门', tranche: 20, status: '冻结', threshold: 80, readiness: 62, requirements: [{ label: 'WVTR≤10⁻⁴ g/m²·d', status: '待补证', met: false }, { label: '湿热1000 h保持率≥90%', status: '执行中', met: false }, { label: '低温固化相容性', status: '已复核', met: true }] },
    drivers: [{ key: 'lifetime', label: '湿热寿命周期', impact: 6, status: '长周期投入', detail: '1000 h湿热验证决定后续大面积设备投入时点。', action: '先用加速模型筛选两套封装配方，再进入完整寿命。' }, { key: 'barrier', label: '进口超阻隔膜', impact: 4, status: '供应风险', detail: '进口膜交期长且最低起订量高。', action: '并行验证国产ALD复合阻隔膜。' }],
    savings: [{ key: 'accelerated-screen', label: '加速模型预筛配方', amount: 5, confidence: 76, risk: '中', detail: '先用168 h加速特征淘汰高风险封装配方。' }, { key: 'domestic-barrier', label: '国产阻隔膜并行验证', amount: 3, confidence: 72, risk: '中', detail: '以WVTR和界面剥离强度作为替代准入条件。' }],
  },
]

const projectExplorerProfiles = {
  'project-portfolio': {
    type: 'portfolio',
    label: '先进材料项目组合决策',
    items: [
      { key: 'llzo', objectId: 'MAT-P-2026-022', label: 'Ta-LLZO薄片电解质', family: '固态电池', value: 'TRL 5', status: '中试准备', trl: 5, mrl: 4, commercial: 88, evidenceReadiness: 84, gateScore: 82, nextGate: '中试准入', risk: 42, resource: 28, score: 92, confidence: 94, detail: '50 μm薄片离子电导率达到目标，当前瓶颈是连续烧结和界面涂层一致性。', evidence: '离子电导率7.6×10⁻⁴ S/cm，薄片良率78%，已完成3批重复。' },
      { key: 'ncm', objectId: 'MAT-P-2026-001', label: '低钴NCM811正极', family: '高比能电池', value: 'TRL 7', status: '客户验证', trl: 7, mrl: 6, commercial: 84, evidenceReadiness: 92, gateScore: 88, nextGate: '客户验证放行', risk: 35, resource: 22, score: 89, confidence: 96, detail: '低钴路线已进入5 Ah电芯验证，残碱与循环性能保持稳定。', evidence: '首放184 mAh/g，1000周保持率82.1%，客户样批已交付。' },
      { key: 'sulfide', objectId: 'MAT-P-2026-031', label: '硫化物干法电解质膜', family: '固态电池', value: 'TRL 4', status: '重点攻关', trl: 4, mrl: 3, commercial: 92, evidenceReadiness: 68, gateScore: 64, nextGate: '小试放行', risk: 68, resource: 18, score: 86, confidence: 89, detail: '干法成膜具备高商业潜力，但水氧控制和大面积缺陷仍是高风险项。', evidence: '室温电导率3.8 mS/cm，A4膜面针孔率1.6%。' },
      { key: 'aln', objectId: 'MAT-P-2026-035', label: 'AlN/环氧导热复材', family: '电子封装', value: 'TRL 6', status: '中试优化', trl: 6, mrl: 5, commercial: 78, evidenceReadiness: 86, gateScore: 84, nextGate: '中试稳定性确认', risk: 30, resource: 14, score: 82, confidence: 95, detail: '导热和绝缘性能已达标，下一阶段聚焦混炼粘度和公斤级分散稳定性。', evidence: '导热率8.6 W/mK，击穿强度28 kV/mm，中试CV 4.2%。' },
      { key: 'cfpeek', objectId: 'MAT-P-2026-041', label: '可回收CF/PEEK层合板', family: '高性能复材', value: 'TRL 5', status: '路线验证', trl: 5, mrl: 4, commercial: 74, evidenceReadiness: 78, gateScore: 76, nextGate: '工艺冻结', risk: 45, resource: 10, score: 76, confidence: 91, detail: '热塑层合结构具备循环利用优势，但自动铺放速度和界面孔隙仍需优化。', evidence: '拉伸强度1420 MPa，孔隙率0.8%，回收后强度保持88%。' },
      { key: 'perovskite', objectId: 'MAT-P-2026-044', label: '钙钛矿阻隔封装膜', family: '光电材料', value: 'TRL 3', status: '概念验证', trl: 3, mrl: 2, commercial: 86, evidenceReadiness: 61, gateScore: 58, nextGate: '概念验证门', risk: 72, resource: 8, score: 70, confidence: 84, detail: '超低水汽透过具备潜力，但紫外老化和边缘密封寿命证据不足。', evidence: 'WVTR 6×10⁻⁵ g/m²·d，85°C/85%RH寿命420 h。' },
    ],
  },
  'project-initiation': {
    type: 'initiation',
    label: '新材料候选课题立项证据',
    items: [
      {
        key: 'llzo-film', proposalId: 'INI-LLZO-2607-09', label: '50 μm Ta-LLZO电解质薄片', family: '固态电池 / 氧化物电解质', application: '高比能固态电芯', sponsor: '先进电池材料组', value: '条件立项', status: '补齐薄片良率证据', score: 87, confidence: 94,
        materialId: 'MAT-LLZO-07', materialTitle: 'LLZO固态电解质', materialModule: 'material-library', evidenceId: 'TST-EIS-2607-118', evidenceEntityType: 'test', evidenceTypeLabel: '性能测试', evidenceTitle: 'LLZO室温EIS平行样复测', evidenceModule: 'property-tests', evidenceStatus: '待补证', targetGate: '概念验证门', cycle: '18个月', budget: 128, owner: '郭博士', due: '07-18',
        pain: '现有厚片电解质占用无效体积，客户要求在不牺牲离子电导和机械完整性的前提下降至50 μm级。', opportunity: '电解质减薄预计提升电芯体积能量密度18%，两家动力电池客户已给出联合验证窗口。', detail: '流延-快速烧结路线具备设备基础，但面积良率与平行样EIS仍是立项后的首个证据门槛。', evidence: '客户规格CS-SSB-042与LLZO-S017薄片测试包已绑定，当前证据完备度78%。', recommendedRoute: 'tape-cast',
        requirements: [
          { key: 'thickness', label: '薄片厚度', current: 68, target: 55, unit: 'μm', direction: 'max', score: 76, status: '待收敛', evidence: 'S017批次P50厚度68 μm，边缘波动±6 μm。' },
          { key: 'conductivity', label: '室温离子电导率', current: 6.6, target: 7.0, unit: '×10⁻⁴ S/cm', direction: 'min', score: 94, status: '接近目标', evidence: '三片样品均值6.6×10⁻⁴ S/cm，等待同批平行样复测。' },
          { key: 'yield', label: '有效面积良率', current: 68, target: 80, unit: '%', direction: 'min', score: 85, status: '未达标', evidence: '10 cm级薄片良率68%，主要缺陷为翘曲和边裂。' },
          { key: 'strength', label: '弯曲强度', current: 115, target: 120, unit: 'MPa', direction: 'min', score: 96, status: '接近目标', evidence: '三点弯曲均值115 MPa，离散系数4.8%。' },
        ],
        routes: [
          { key: 'tape-cast', label: '流延 + 快速烧结', score: 86, maturity: 82, cost: 78, equipment: 88, status: '建议路线', risk: '薄片翘曲', evidence: '已完成10 cm级连续流延与3批快速烧结。' },
          { key: 'dry-press', label: '干压减薄 + 热压', score: 69, maturity: 74, cost: 64, equipment: 72, status: '备选路线', risk: '边缘微裂纹', evidence: '厚度可降至62 μm，但有效面积受模具限制。' },
          { key: 'sputter', label: '磁控沉积致密膜', score: 54, maturity: 42, cost: 38, equipment: 55, status: '前瞻储备', risk: '沉积效率', evidence: '仅完成2 cm基片概念样，小时产能不足。' },
        ],
        criteria: [
          { key: 'demand', label: '客户与应用牵引', score: 96, status: '通过', evidence: '2家客户规格和联合验证窗口已确认。' },
          { key: 'proof', label: '技术证据完备', score: 78, status: '待补证', evidence: '平行样EIS与10 cm良率报告待签发。' },
          { key: 'resource', label: '设备与团队就绪', score: 88, status: '通过', evidence: '流延线、快速烧结炉和负责人均已锁定。' },
          { key: 'compliance', label: '知识产权与安全', score: 91, status: '通过', evidence: 'FTO初筛未发现阻断权利要求，粉体EHS已评估。' },
        ],
        conditions: ['首个阶段门前完成3片同批EIS复测', '将10 cm级有效面积良率提升至80%', '冻结流延浆料粘度与烧结收缩窗口'],
      },
      {
        key: 'sulfide-film', proposalId: 'INI-SSE-2607-12', label: '硫化物电解质干法成膜', family: '固态电池 / 硫化物电解质', application: '高功率全固态电池', sponsor: '固态电池联合实验室', value: '暂缓补证', status: '安全边界未闭环', score: 72, confidence: 91,
        materialId: 'MAT-LPS-52', materialTitle: '硫化物固态电解质', materialModule: 'material-library', evidenceId: 'MAT-LPS-52', evidenceEntityType: 'material', evidenceTypeLabel: '材料体系', evidenceTitle: '硫化物固态电解质', evidenceModule: 'material-library', evidenceStatus: '待补证', targetGate: '安全可行性门', cycle: '20个月', budget: 166, owner: '赵工', due: '07-22',
        pain: '湿法涂布引入溶剂残留并增加界面副反应，客户希望获得60 μm以下、低孔隙的无溶剂电解质膜。', opportunity: '干法成膜可减少干燥能耗和溶剂回收工序，预计单位面积制造成本下降23%。', detail: '商业潜力高，但针孔率、连续成膜稳定性和H₂S联锁复验尚未形成可审签证据。', evidence: 'A4膜面与手套箱监测数据已绑定，安全联锁和连续48小时露点记录缺失。', recommendedRoute: 'dry-roll',
        requirements: [
          { key: 'conductivity', label: '室温离子电导率', current: 3.8, target: 5.0, unit: 'mS/cm', direction: 'min', score: 76, status: '未达标', evidence: 'LPS-A4膜面三点均值3.8 mS/cm。' },
          { key: 'thickness', label: '连续膜厚度', current: 92, target: 60, unit: 'μm', direction: 'max', score: 65, status: '未达标', evidence: '当前A4样平均92 μm，横向极差18 μm。' },
          { key: 'pinhole', label: '膜面针孔率', current: 1.6, target: 0.5, unit: '%', direction: 'max', score: 45, status: '阻塞', evidence: '机器视觉检测针孔率1.6%，主要集中在边缘区。' },
          { key: 'dewpoint', label: '环境露点', current: -65, target: -70, unit: '℃', direction: 'max', score: 58, status: '阻塞', evidence: '维护后露点回升至-65℃，未满足连续48小时门槛。' },
        ],
        routes: [
          { key: 'dry-roll', label: '干法辊压成膜', score: 78, maturity: 68, cost: 84, equipment: 76, status: '技术优先', risk: '边缘针孔', evidence: '完成A4概念样，连续幅宽仍需验证。' },
          { key: 'wet-coat', label: '低极性溶剂涂布', score: 70, maturity: 82, cost: 62, equipment: 88, status: '保底路线', risk: '溶剂残留', evidence: '设备成熟但界面阻抗高于干法样12%。' },
          { key: 'hot-press', label: '粉体热压薄片', score: 61, maturity: 76, cost: 58, equipment: 72, status: '小面积备选', risk: '连续化不足', evidence: '小片致密度达标，无法直接连续卷对卷。' },
        ],
        criteria: [
          { key: 'demand', label: '客户与应用牵引', score: 92, status: '通过', evidence: '高功率样包需求和60 μm规格已确认。' },
          { key: 'proof', label: '技术证据完备', score: 61, status: '待补证', evidence: '针孔率、幅宽和循环证据均不足。' },
          { key: 'resource', label: '设备与团队就绪', score: 74, status: '条件通过', evidence: '干法辊压机可用，在线缺陷检测需改造。' },
          { key: 'compliance', label: '知识产权与安全', score: 52, status: '阻塞', evidence: 'H₂S联锁复验和FTO规避路线未完成。' },
        ],
        conditions: ['完成H₂S联锁双通道复验', '针孔率降至0.5%以下并形成连续3卷证据', '完成干法粘结剂体系FTO意见'],
      },
      {
        key: 'ncm90', proposalId: 'INI-NCM-2607-06', label: 'NCM90低残碱梯度包覆正极', family: '高比能电池 / 高镍正极', application: '长续航动力电芯', sponsor: '高镍正极项目组', value: '建议立项', status: '客户需求与证据充分', score: 92, confidence: 97,
        materialId: 'MAT-NCM-811-A', materialTitle: 'NCM811-A', materialModule: 'battery-materials', evidenceId: 'BAT-NCM90-2607-C11', evidenceEntityType: 'batch', evidenceTypeLabel: '实验批次', evidenceTitle: 'NCM90复合包覆批次C11', evidenceModule: 'batch-records', evidenceStatus: '已复核', targetGate: '配方冻结门', cycle: '15个月', budget: 142, owner: '周博士', due: '07-16',
        pain: '高镍正极在高电压和45℃工况下产气增加，客户要求同时控制残碱、循环衰减与压实密度。', opportunity: '梯度包覆可在不显著增加钴用量的前提下提升高温循环，已获得客户5 Ah样包验证意向。', detail: '关键性能与客户价值证据完整，建议进入正式项目并以残碱和高温产气作为首阶段门禁。', evidence: 'C06-C11连续批次、5 Ah样包与客户规格符合性矩阵已绑定。', recommendedRoute: 'gradient',
        requirements: [
          { key: 'capacity', label: '首放容量', current: 186, target: 185, unit: 'mAh/g', direction: 'min', score: 99, status: '达标', evidence: 'C10/C11批次平均186 mAh/g。' },
          { key: 'alkali', label: '表面残碱', current: 0.17, target: 0.18, unit: 'wt%', direction: 'max', score: 96, status: '达标', evidence: '优化洗涤终点后的C12批次残碱0.17 wt%。' },
          { key: 'cycle', label: '1000周保持率', current: 84, target: 82, unit: '%', direction: 'min', score: 98, status: '达标', evidence: '5 Ah样包预测与加速验证折算84%。' },
          { key: 'gas', label: '45℃产气增幅', current: 3.2, target: 5, unit: '%', direction: 'max', score: 95, status: '达标', evidence: '梯度包覆样相对基线产气增幅3.2%。' },
        ],
        routes: [
          { key: 'gradient', label: '硼锆梯度复合包覆', score: 92, maturity: 90, cost: 82, equipment: 94, status: '建议路线', risk: '洗涤终点', evidence: '连续6批重复，关键指标CV低于3%。' },
          { key: 'boron', label: '单一硼酸盐包覆', score: 77, maturity: 92, cost: 90, equipment: 96, status: '成本备选', risk: '高温产气', evidence: '成本较低，但45℃循环保持率低3.6个百分点。' },
          { key: 'zirconium', label: '锆氧化物湿法包覆', score: 73, maturity: 78, cost: 68, equipment: 88, status: '性能备选', risk: '压实损失', evidence: '界面稳定但压实密度下降0.12 g/cm³。' },
        ],
        criteria: [
          { key: 'demand', label: '客户与应用牵引', score: 98, status: '通过', evidence: '客户5 Ah样包窗口与指标矩阵已签收。' },
          { key: 'proof', label: '技术证据完备', score: 94, status: '通过', evidence: '连续批次、结构表征和性能测试链完整。' },
          { key: 'resource', label: '设备与团队就绪', score: 91, status: '通过', evidence: '包覆线与氧气二烧窑炉产能已确认。' },
          { key: 'compliance', label: '知识产权与安全', score: 88, status: '通过', evidence: 'FTO初筛通过，粉尘与高镍暴露控制已评估。' },
        ],
        conditions: [],
      },
      {
        key: 'aln-composite', proposalId: 'INI-ALN-2607-14', label: '高填充AlN/环氧导热绝缘复材', family: '电子封装 / 导热复合材料', application: '功率模块底部填充', sponsor: '先进封装材料组', value: '条件立项', status: '验证公斤级流变窗口', score: 84, confidence: 95,
        materialId: 'MAT-ALN-170', materialTitle: '氮化铝导热陶瓷', materialModule: 'ceramic', evidenceId: 'PILOT-ALN-2606-P03', evidenceEntityType: 'batch', evidenceTypeLabel: '中试批次', evidenceTitle: '氮化铝基板中试批次P03', evidenceModule: 'pilot-batches', evidenceStatus: '待复核', targetGate: '公斤级配方门', cycle: '12个月', budget: 96, owner: '孙工', due: '07-19',
        pain: '功率模块热流密度提升后，现有环氧底填材料导热不足，同时高填充配方在点胶过程中粘度漂移。', opportunity: '国产球形AlN与双峰粒径设计可替代进口填料，目标单位材料成本下降18%。', detail: '导热和绝缘性能已达标，公斤级混炼后的粘度CV仍高于立项目标，需要先锁定粉体含水率与剪切历史。', evidence: 'P03中试批次、LFA导热报告和击穿测试已绑定，连续三批流变证据待补。', recommendedRoute: 'bimodal',
        requirements: [
          { key: 'thermal', label: '导热率', current: 8.6, target: 8.0, unit: 'W/mK', direction: 'min', score: 99, status: '达标', evidence: 'P03批次面内导热率8.6 W/mK。' },
          { key: 'breakdown', label: '击穿强度', current: 28, target: 25, unit: 'kV/mm', direction: 'min', score: 98, status: '达标', evidence: '1 mm试片击穿强度均值28 kV/mm。' },
          { key: 'viscosity', label: '浆料粘度CV', current: 8.6, target: 6, unit: '%', direction: 'max', score: 70, status: '未达标', evidence: 'P03A-P03C粘度CV 8.6%。' },
          { key: 'cost', label: '单位材料降本', current: 12, target: 18, unit: '%', direction: 'min', score: 67, status: '待验证', evidence: '国产填料当前测算降本12%，规模采购仍在议价。' },
        ],
        routes: [
          { key: 'bimodal', label: '双峰粒径 + 表面改性', score: 88, maturity: 86, cost: 84, equipment: 90, status: '建议路线', risk: '粘度漂移', evidence: '导热与绝缘已达标，流变窗口待冻结。' },
          { key: 'spherical', label: '全球形AlN高填充', score: 76, maturity: 82, cost: 62, equipment: 92, status: '性能备选', risk: '原料成本', evidence: '粘度较稳但进口球形粉成本高。' },
          { key: 'hybrid', label: 'AlN/BN复合填料', score: 71, maturity: 68, cost: 78, equipment: 84, status: '降本备选', risk: '界面绝缘', evidence: '导热各向异性明显，击穿离散较大。' },
        ],
        criteria: [
          { key: 'demand', label: '客户与应用牵引', score: 90, status: '通过', evidence: '功率模块客户已提供点胶窗口和热阻目标。' },
          { key: 'proof', label: '技术证据完备', score: 82, status: '条件通过', evidence: '性能达标，连续三批流变证据待补。' },
          { key: 'resource', label: '设备与团队就绪', score: 92, status: '通过', evidence: '公斤级混炼与真空脱泡设备已锁定。' },
          { key: 'compliance', label: '知识产权与安全', score: 89, status: '通过', evidence: '粉尘控制与配方FTO均完成初审。' },
        ],
        conditions: ['连续3批浆料粘度CV≤6%', '国产填料采购降本达到18%', '冻结粉体含水率和混炼剪切能窗口'],
      },
    ],
  },
  'stage-review': {
    type: 'stage-gate',
    label: 'NCM811低残碱路线阶段门',
    items: [
      { key: 'formula', label: '配方冻结', value: 'V3.2', status: '已通过', score: 96, confidence: 98, detail: '单晶NCM811包覆和锂盐补偿比例已冻结，变更受控。', evidence: '连续5批配方偏差低于0.3%，变更记录完整。' },
      { key: 'repeat', label: '重复性验证', value: '5批 / CV 2.6%', status: '已通过', score: 93, confidence: 97, detail: '关键性能批间波动满足中试放大门禁要求。', evidence: '容量、残碱、压实密度三项CV均低于3%。' },
      { key: 'scale', label: '中试适配', value: '120 kg/批', status: '条件通过', score: 82, confidence: 92, detail: '窑炉温区满足要求，但尾气碱雾负荷需要增加在线监控。', evidence: '120 kg批次容量达标，尾气洗涤压差接近预警值。' },
      { key: 'customer', label: '客户规格', value: '18/20项', status: '待补2项', score: 78, confidence: 94, detail: '主体规格已通过，仍需补充45°C循环和针刺安全数据。', evidence: '20项客户规格中18项完成，2项测试排期已锁定。' },
    ],
  },
  'task-kanban': {
    type: 'kanban',
    label: '新材料任务依赖与证据协同',
    columns: [
      { key: 'ready', label: '待执行', accent: '#3b82f6' },
      { key: 'running', label: '进行中', accent: '#1f9d8a' },
      { key: 'testing', label: '待测试', accent: '#f59e0b' },
      { key: 'done', label: '已完成', accent: '#64748b' },
    ],
    items: materialTaskItems,
  },
  'risk-alert': {
    type: 'risk',
    label: '新材料研发风险识别与关闭',
    items: [
      {
        key: 'water', riskId: 'RSK-SSE-2607-04', label: '硫化物水氧暴露', family: '固态电池 / 硫化物电解质', riskType: '安全与环境', value: 'P4 / I5', status: '红色风险', probability: 4, impact: 5, x: 78, y: 12, score: 96, confidence: 97, progress: 38,
        objectId: 'MAT-P-2026-031', projectTitle: '硫化物固态电解质干法成膜路线', materialId: 'MAT-LPS-52', materialTitle: '硫化物固态电解质', materialModule: 'material-library', stage: '小试验证', nextGate: '小试放行', owner: '赵工 / EHS', due: '07-14', evidenceStatus: '待补证',
        evidenceId: 'MAT-LPS-52', evidenceEntityType: 'material', evidenceTypeLabel: '材料体系', evidenceTitle: '硫化物固态电解质', evidenceModule: 'material-library',
        signal: { label: '手套箱露点', actual: -65, threshold: -70, unit: '℃', direction: 'max', trend: [-74, -73, -71, -69, -67, -65], labels: ['W-5', 'W-4', 'W-3', 'W-2', 'W-1', '本周'] },
        cause: '手套箱联锁维护后双通道复验未完成，进出舱频次增加导致露点短时回升。',
        propagation: [
          { key: 'source', label: '环境源', value: '露点 -65℃', status: '越限' },
          { key: 'material', label: '材料', value: 'Li₆PS₅Cl水解', status: '高敏感' },
          { key: 'process', label: '工艺', value: '干法成膜', status: '暂停放行' },
          { key: 'performance', label: '性能', value: '电导与界面稳定', status: '需复测' },
          { key: 'gate', label: '阶段门', value: '小试放行', status: '阻塞' },
        ],
        controls: [
          { key: 'interlock', label: 'H₂S联锁双通道复验', owner: 'EHS', due: '07-13', status: '执行中', evidence: '联锁动作记录与校准证书' },
          { key: 'dewpoint', label: '露点连续48小时监测', owner: '实验平台', due: '07-14', status: '待执行', evidence: '连续监测曲线与报警日志' },
          { key: 'retest', label: '暴露样品电导率复测', owner: '电化学组', due: '07-15', status: '待执行', evidence: '对照样与暴露样EIS原始数据' },
        ],
        closureCriteria: '露点≤-70℃连续48小时，H₂S联锁动作率100%，暴露样与对照样性能差≤5%。',
        detail: '水氧暴露可能引发硫化物水解与H₂S释放，当前同时影响实验安全和小试样品有效性。', evidence: '最近30天出现2次露点短时超限，联锁整改进行中。',
      },
      {
        key: 'residue', riskId: 'RSK-NCM-2607-11', label: 'NCM90残碱超限', family: '高比能电池 / 高镍正极', riskType: '质量与性能', value: 'P3 / I4', status: '橙色风险', probability: 3, impact: 4, x: 60, y: 28, score: 82, confidence: 95, progress: 52,
        objectId: 'MAT-P-2026-001', projectTitle: '高镍低钴三元正极材料循环寿命提升', materialId: 'MAT-NCM-811-A', materialTitle: 'NCM811-A', materialModule: 'battery-materials', stage: '客户验证', nextGate: '客户验证放行', owner: '周博士 / 质量组', due: '07-16', evidenceStatus: '待复核',
        evidenceId: 'BAT-NCM90-2607-C11', evidenceEntityType: 'batch', evidenceTypeLabel: '实验批次', evidenceTitle: 'NCM90复合包覆批次C11', evidenceModule: 'batch-records',
        signal: { label: '表面残碱', actual: 0.21, threshold: 0.20, unit: 'wt%', direction: 'max', trend: [0.17, 0.18, 0.18, 0.19, 0.20, 0.21], labels: ['C06', 'C07', 'C08', 'C09', 'C10', 'C11'] },
        cause: '前驱体洗涤终点波动与二次烧结吸湿叠加，导致C11批次表面残碱越过内控上限。',
        propagation: [
          { key: 'source', label: '原料', value: '前驱体洗涤', status: '终点漂移' },
          { key: 'material', label: '材料', value: 'NCM90表面', status: '残碱0.21%' },
          { key: 'process', label: '工艺', value: '包覆 / 二烧', status: '复核' },
          { key: 'performance', label: '性能', value: '高温产气', status: '风险1项' },
          { key: 'gate', label: '阶段门', value: '客户验证', status: '条件放行' },
        ],
        controls: [
          { key: 'wash', label: '锁定洗涤电导终点', owner: '工艺组', due: '07-13', status: '已完成', evidence: '工艺参数版本NCM-WASH-V5' },
          { key: 'repeat', label: 'C12/C13连续批次复验', owner: '质量组', due: '07-16', status: '执行中', evidence: '残碱、pH与水分原始数据' },
          { key: 'gas', label: '45℃产气对照验证', owner: '电芯组', due: '07-18', status: '待执行', evidence: '软包产气与循环报告' },
        ],
        closureCriteria: '连续2批残碱≤0.18 wt%，45℃产气不高于基线5%，客户样批资料完成签审。',
        detail: '残碱偏高可能放大高温产气和界面副反应，直接影响客户样批放行。', evidence: 'C11批次残碱0.21 wt%，内控上限0.20 wt%，已绑定批次原始记录。',
      },
      {
        key: 'furnace', riskId: 'RSK-LLZO-2607-07', label: 'LLZO烧结炉资源冲突', family: '固态电池 / 氧化物电解质', riskType: '设备与排程', value: 'P4 / I3', status: '资源风险', probability: 4, impact: 3, x: 78, y: 50, score: 74, confidence: 93, progress: 64,
        objectId: 'MAT-P-2026-022', projectTitle: '固态电解质LLZO低温烧结路线', materialId: 'MAT-LLZO-07', materialTitle: 'LLZO固态电解质', materialModule: 'material-library', stage: '工艺放大', nextGate: '中试准入', owner: '陈工 / 设备平台主管', due: '07-15', evidenceStatus: '待复核',
        evidenceId: 'BAT-LLZO-2607-B04', evidenceEntityType: 'batch', evidenceTypeLabel: '实验批次', evidenceTitle: 'LLZO低温烧结批次B04', evidenceModule: 'batch-records',
        signal: { label: '1800℃炉负载率', actual: 92, threshold: 85, unit: '%', direction: 'max', trend: [68, 74, 79, 84, 89, 92], labels: ['W-5', 'W-4', 'W-3', 'W-2', 'W-1', '本周'] },
        cause: 'LLZO、AlN与高熵陶瓷共用高温炉，维护窗口与关键重复批次排程重叠。',
        propagation: [
          { key: 'source', label: '资源', value: '高温炉SEM-HT01', status: '负载92%' },
          { key: 'material', label: '材料', value: 'LLZO薄片', status: '等待烧结' },
          { key: 'process', label: '工艺', value: '重复批B05', status: '延期2天' },
          { key: 'performance', label: '验证', value: 'EIS平行样', status: '顺延' },
          { key: 'gate', label: '阶段门', value: '中试准入', status: '关注' },
        ],
        controls: [
          { key: 'slot', label: '锁定B05关键炉次', owner: '设备平台主管', due: '07-13', status: '已完成', evidence: '预约单EQ-HT-0713-04' },
          { key: 'alternate', label: '验证备用炉温场一致性', owner: '工艺组', due: '07-15', status: '执行中', evidence: '空炉温场九点校准记录' },
          { key: 'baseline', label: '更新关键路径基线', owner: '项目经理', due: '07-15', status: '待执行', evidence: '里程碑基线版本V6' },
        ],
        closureCriteria: '未来两周负载率≤85%，B05按新炉次完成，备用炉温差≤±3℃且里程碑基线已发布。',
        detail: '高温炉排程冲突正在压缩LLZO重复批与EIS验证窗口，可能使中试准入顺延。', evidence: '三项目共享同一台1800℃炉，未来两周负载率92%。',
      },
      {
        key: 'supplier', riskId: 'RSK-LI-2607-03', label: '高纯锂盐单一供应', family: '固态电池 / 高纯原料', riskType: '供应链', value: 'P2 / I5', status: '供应风险', probability: 2, impact: 5, x: 38, y: 12, score: 78, confidence: 90, progress: 46,
        objectId: 'MAT-P-2026-022', projectTitle: '固态电解质LLZO低温烧结路线', materialId: 'MAT-LLZO-07', materialTitle: 'LLZO固态电解质', materialModule: 'material-library', stage: '工艺放大', nextGate: '中试准入', owner: '采购经理 / 材料组', due: '07-19', evidenceStatus: '待补证',
        evidenceId: 'FRM-LLZO-3LI-V4', evidenceEntityType: 'formula', evidenceTypeLabel: '配方版本', evidenceTitle: 'LLZO-3Li助烧配方V4', evidenceModule: 'material-library',
        signal: { label: '高纯锂盐安全库存', actual: 18, threshold: 30, unit: '天', direction: 'min', trend: [34, 31, 28, 25, 21, 18], labels: ['W-5', 'W-4', 'W-3', 'W-2', 'W-1', '本周'] },
        cause: '5N锂盐单一来源且进口交期延长，第二供应商杂质谱与烧结适配尚未完成。',
        propagation: [
          { key: 'source', label: '供应', value: '5N锂盐', status: '单一来源' },
          { key: 'material', label: '配方', value: 'LLZO-3Li V4', status: '原料约束' },
          { key: 'process', label: '批次', value: 'B06/B07', status: '可能缺料' },
          { key: 'performance', label: '一致性', value: '杂质敏感', status: '需验证' },
          { key: 'gate', label: '阶段门', value: '中试准入', status: '储备风险' },
        ],
        controls: [
          { key: 'stock', label: '锁定30天安全库存', owner: '采购经理', due: '07-14', status: '执行中', evidence: '采购订单与交期确认函' },
          { key: 'impurity', label: '第二供方ICP杂质验证', owner: '材料组', due: '07-17', status: '执行中', evidence: 'ICP-OES全元素报告' },
          { key: 'batch', label: '替代原料小批烧结验证', owner: '工艺组', due: '07-19', status: '待执行', evidence: '替代批次与EIS对照数据' },
        ],
        closureCriteria: '安全库存≥30天，第二供方杂质满足内控，替代批次密度与电导偏差均≤5%。',
        detail: '原料短缺会中断LLZO连续批次，未经验证的替代锂盐还可能引入杂质与晶相波动。', evidence: '安全库存18天，第二供应商样品仍在杂质验证。',
      },
      {
        key: 'viscosity', riskId: 'RSK-ALN-2607-18', label: 'AlN浆料粘度漂移', family: '电子封装 / 导热复材', riskType: '工艺一致性', value: 'P3 / I2', status: '黄色风险', probability: 3, impact: 2, x: 58, y: 70, score: 58, confidence: 92, progress: 72,
        objectId: 'MAT-P-2026-035', projectTitle: 'AlN环氧高导热绝缘复合材料', materialId: 'MAT-ALN-170', materialTitle: '氮化铝导热陶瓷', materialModule: 'ceramic', stage: '中试放大', nextGate: '中试稳定性确认', owner: '孙工 / 中试组', due: '07-17', evidenceStatus: '待复核',
        evidenceId: 'PILOT-ALN-2606-P03', evidenceEntityType: 'batch', evidenceTypeLabel: '中试批次', evidenceTitle: '氮化铝基板中试批次P03', evidenceModule: 'pilot-batches',
        signal: { label: '浆料粘度CV', actual: 8.6, threshold: 6.0, unit: '%', direction: 'max', trend: [5.2, 5.6, 6.1, 7.4, 8.1, 8.6], labels: ['P-02A', 'P-02B', 'P-02C', 'P-03A', 'P-03B', 'P-03C'] },
        cause: '公斤级混炼剪切历史和粉体含水率波动，造成流延前浆料粘度窗口逐批漂移。',
        propagation: [
          { key: 'source', label: '粉体', value: 'AlN含水率', status: '波动' },
          { key: 'material', label: '浆料', value: '粘度CV 8.6%', status: '越限' },
          { key: 'process', label: '流延', value: '厚度均匀性', status: '关注' },
          { key: 'performance', label: '性能', value: '导热离散', status: '待复核' },
          { key: 'gate', label: '阶段门', value: '中试稳定性', status: '条件推进' },
        ],
        controls: [
          { key: 'moisture', label: '粉体含水率入线门禁', owner: '质量组', due: '07-13', status: '已完成', evidence: '原料放行规则Q-ALN-09' },
          { key: 'shear', label: '冻结混炼剪切能量窗口', owner: '中试组', due: '07-15', status: '已完成', evidence: '混炼参数版本MIX-F4' },
          { key: 'repeat', label: '连续三批粘度与导热复验', owner: '测试组', due: '07-17', status: '执行中', evidence: 'P04-P06批次验证报告' },
        ],
        closureCriteria: '连续3批粘度CV≤6%，流延厚度CV≤5%，导热性能批间差≤5%。',
        detail: '浆料粘度漂移正在传导到流延厚度与导热离散度，需要用连续批次确认中试窗口。', evidence: '连续3批粘度CV 8.6%，目标低于6%。',
      },
      {
        key: 'patent', riskId: 'RSK-IP-SSE-2607-06', label: '干法电解质膜专利壁垒', family: '固态电池 / 硫化物薄膜', riskType: '知识产权', value: 'P2 / I4', status: '知识产权风险', probability: 2, impact: 4, x: 36, y: 34, score: 68, confidence: 88, progress: 44,
        objectId: 'MAT-P-2026-031', projectTitle: '硫化物固态电解质干法成膜路线', materialId: 'MAT-LPS-52', materialTitle: '硫化物固态电解质', materialModule: 'material-library', stage: '小试验证', nextGate: '小试放行', owner: '知识产权经理 / 项目组', due: '07-22', evidenceStatus: '待补证',
        evidenceId: 'MAT-P-2026-031', evidenceEntityType: 'project', evidenceTypeLabel: '研发项目', evidenceTitle: '硫化物固态电解质干法成膜路线', evidenceModule: 'project-portfolio',
        signal: { label: '权利要求重叠度', actual: 68, threshold: 55, unit: '%', direction: 'max', trend: [42, 46, 51, 57, 63, 68], labels: ['检索1', '检索2', '检索3', '检索4', '检索5', '最新'] },
        cause: '粘结剂体系、干法辊压和膜面致密化参数与海外专利独立权利要求存在交叉。',
        propagation: [
          { key: 'source', label: '专利族', value: '3件高相关', status: '有效' },
          { key: 'material', label: '配方', value: '粘结剂体系', status: '重叠' },
          { key: 'process', label: '工艺', value: '干法辊压', status: '特征交叉' },
          { key: 'performance', label: '应用', value: '大面积薄膜', status: '受限' },
          { key: 'gate', label: '阶段门', value: '小试放行', status: '需FTO结论' },
        ],
        controls: [
          { key: 'claim', label: '拆解独立权利要求特征', owner: '知识产权组', due: '07-15', status: '执行中', evidence: 'FTO特征对照表' },
          { key: 'route', label: '验证无氟粘结剂规避路线', owner: '材料组', due: '07-20', status: '待执行', evidence: '替代配方与膜性能报告' },
          { key: 'review', label: '形成FTO法律意见', owner: '外部代理', due: '07-22', status: '待执行', evidence: 'FTO正式意见书' },
        ],
        closureCriteria: '关键独立权利要求不落入或具备可执行规避路线，FTO意见完成签审并绑定小试评审包。',
        detail: '当前方案具备技术可行性，但未完成FTO闭环前不宜进入对外合作与规模化投入。', evidence: '已识别3件高相关专利，最新特征重叠度68%，规避路线评审待完成。',
      },
    ],
  },
  budget: {
    type: 'budget',
    label: '新材料项目资金与阶段门联动',
    items: materialBudgetItems,
  },
}

function projectExplorerFor(module) {
  const profile = projectExplorerProfiles[module.key]
  if (!profile) return null
  return {
    ...profile,
    columns: profile.columns?.map((item) => ({ ...item })),
    items: profile.items.map((item) => ({ ...item })),
  }
}

const materialDataExplorerProfiles = {
  'material-library': {
    label: 'Ta-LLZO配方版本证据',
    instruction: '选择组分查看配比、功能作用和放行证据。',
    items: [
      { key: 'la', label: 'La₂O₃基体源', value: '34.6 wt%', status: '纯度 99.99%', score: 94, confidence: 98, detail: '镧源控制A位骨架计量与杂质上限，使用灼烧后质量修正。', evidence: '来料ICP-MS · 灼减记录 · 称量批号LA-2607-12', accent: '#258b7e' },
      { key: 'zr', label: 'ZrO₂骨架源', value: '28.8 wt%', status: 'Hf 38 ppm', score: 91, confidence: 97, detail: '锆源影响石榴石骨架稳定性，重点控制Hf和Si杂质。', evidence: '供应批ZR-24018 · ICP痕量杂质 · XRF成分', accent: '#3978b8' },
      { key: 'li', label: 'Li₂CO₃锂源', value: '24.2 wt%', status: '过量 7%', score: 86, confidence: 96, detail: '锂源按高温挥发补偿7%，并与保护母粉批次联动。', evidence: '热重损失 · 烧后Li含量 · 母粉编号MP-071', accent: '#b37b28' },
      { key: 'ta', label: 'Ta₂O₅掺杂源', value: '0.60 mol', status: '取代位稳定', score: 96, confidence: 99, detail: 'Ta取代Zr位稳定立方相并调节锂空位浓度。', evidence: 'ICP计量0.598 mol · XRD立方相96.1%', accent: '#b74868' },
      { key: 'al', label: 'Al₂O₃助烧剂', value: '0.20 wt%', status: '晶界受控', score: 79, confidence: 92, detail: '微量氧化铝改善致密化，但需防止晶界第二相累积。', evidence: 'SEM晶界EDS · 相对密度97.2%', accent: '#6f65a8' },
      { key: 'binder', label: 'PVB成形体系', value: '2.4 phr', status: '残碳 0.08%', score: 83, confidence: 94, detail: 'PVB与增塑剂比例控制薄片柔韧性、脱脂速率和残碳。', evidence: '流变曲线 · TGA脱脂曲线 · 碳硫分析', accent: '#2f8690' },
    ],
  },
  'sample-tracking': {
    label: 'LLZO-TA-S017样品流转',
    instruction: '选择流转节点查看位置、责任人与原始证据。',
    items: [
      { key: 'prepare', label: '薄片制备', value: '50 ± 3 μm', status: '已完成', score: 100, confidence: 98, detail: '流延、冲切和脱脂完成，生成12片平行样。', evidence: 'BAT-LLZO-2607-B05 · 操作员陈工 · 07-08 16:20', accent: '#258b7e' },
      { key: 'seal', label: '惰性封样', value: '12片', status: '露点 -62°C', score: 96, confidence: 97, detail: '样品在氩气手套箱内分装并绑定二维码。', evidence: '封样袋FS-0717 · GB-06环境记录', accent: '#3978b8' },
      { key: 'xrd', label: 'XRD晶相', value: '96.1%', status: '已解析', score: 94, confidence: 99, detail: '主相为立方石榴石结构，未见明显La₂Zr₂O₇峰。', evidence: 'XRD-LLZO-0718-04 · Rietveld Rwp 7.8%', accent: '#6f65a8' },
      { key: 'eis', label: 'EIS阻抗', value: '0.92 mS/cm', status: '待复核', score: 88, confidence: 93, detail: '首轮室温电导率接近目标，需复核Au电极接触。', evidence: 'EIS-08原始谱 · 拟合χ² 2.1×10⁻⁴', accent: '#b37b28' },
      { key: 'retain', label: '留样入库', value: '3片', status: '库位 C-07', score: 90, confidence: 96, detail: '三片留样用于30天稳定性与争议复测。', evidence: '留样单RS-2607-117 · 湿度2.1%RH', accent: '#2f8690' },
      { key: 'archive', label: '证据归档', value: '18份', status: '完整度 94%', score: 94, confidence: 95, detail: '批次、图谱、拟合文件和签名记录已汇总。', evidence: '归档包ARC-LLZO-S017 · SHA256校验', accent: '#b74868' },
    ],
  },
  'batch-records': {
    label: 'NCM811-PC-024批次复现证据',
    instruction: '选择批次条件查看设定值、偏差与复现实验依据。',
    items: [
      { key: 'feed', label: '前驱体来料', value: 'Ni 82.1%', status: '已放行', score: 96, confidence: 99, detail: '前驱体成分和D50均处于包覆批允许窗口。', evidence: 'ICP-240711-16 · PSD D50 9.8 μm', accent: '#258b7e' },
      { key: 'slurry', label: '包覆浆料', value: 'pH 9.4', status: '稳定 42 min', score: 90, confidence: 96, detail: 'Al源加料期间pH波动小于0.18，未出现团聚。', evidence: '反应釜CR-02在线pH曲线 · 扭矩记录', accent: '#3978b8' },
      { key: 'dry', label: '喷雾干燥', value: '出口 92°C', status: '偏差 +2°C', score: 82, confidence: 94, detail: '出口温度轻微偏高但粉体含水率仍满足要求。', evidence: 'SD-05温程 · 水分0.21 wt%', accent: '#b37b28' },
      { key: 'calcine', label: '氧气二烧', value: '760°C / 12h', status: '窗口内', score: 95, confidence: 98, detail: '氧气流量和炉温均匀性满足包覆相成键条件。', evidence: 'RK-03炉温曲线 · O₂ 7.0 L/min', accent: '#b74868' },
      { key: 'yield', label: '批次产出', value: '18.6 kg', status: '收率 93%', score: 89, confidence: 97, detail: '筛上物主要来自喷雾塔壁挂料，已记录回收处置。', evidence: '物料衡算MB-024 · 筛余1.1 kg', accent: '#6f65a8' },
    ],
  },
  'property-tests': {
    label: 'AlN/EP-HTC-016多物性放行',
    instruction: '选择测试项目查看规格、结果和原始设备证据。',
    items: [
      { key: 'thermal', label: '导热系数', value: '5.46 W/mK', status: '规格 ≥ 5.2', score: 94, confidence: 98, detail: '三片试样面内导热结果CV为2.1%，满足放行要求。', evidence: 'Hot Disk HD-03 · ISO 22007-2 · 23°C', accent: '#258b7e' },
      { key: 'viscosity', label: '25°C黏度', value: '16.4 Pa·s', status: '规格 ≤ 18', score: 91, confidence: 97, detail: '剪切速率10 s⁻¹下黏度满足灌封工艺窗口。', evidence: '流变仪RH-02 · 预剪切60 s', accent: '#3978b8' },
      { key: 'breakdown', label: '击穿强度', value: '21.8 kV/mm', status: '规格 ≥ 20', score: 90, confidence: 96, detail: 'Weibull斜率11.2，六片试样未见边缘闪络。', evidence: 'BD-02 · IEC 60243-1 · n=6', accent: '#6f65a8' },
      { key: 'void', label: '界面空隙率', value: '1.8%', status: '规格 ≤ 2.5', score: 88, confidence: 95, detail: '截面图像统计显示空隙主要集中在大颗粒附近。', evidence: 'SEM-03 · 12视场AI分割', accent: '#b37b28' },
      { key: 'tg', label: '玻璃化温度', value: '146°C', status: '规格 ≥ 140', score: 86, confidence: 97, detail: 'DMA损耗峰对应Tg为146°C，批间差2°C。', evidence: 'DMA-01 · 1 Hz · 3°C/min', accent: '#b74868' },
      { key: 'moisture', label: '吸水率', value: '0.18%', status: '规格 ≤ 0.25', score: 92, confidence: 96, detail: '85°C水煮24 h后吸水率处于封装材料要求内。', evidence: '恒温水浴WB-04 · 质量分辨率0.1 mg', accent: '#2f8690' },
    ],
  },
  characterization: {
    label: 'LLZO-SPS-034多模态表征',
    instruction: '选择谱峰或形貌证据查看结构判读与原始文件。',
    items: [
      { key: 'xrd-211', label: 'XRD (211)', value: '16.8°', status: '立方相', score: 97, confidence: 99, detail: '石榴石结构(211)特征峰清晰，未发生峰分裂。', evidence: 'XRD-034.raw · Cu Kα · Rietveld精修', accent: '#258b7e' },
      { key: 'xrd-420', label: 'XRD (420)', value: '30.5°', status: '立方相', score: 93, confidence: 98, detail: '峰位与Ta掺杂立方LLZO参考卡一致。', evidence: 'PDF#45-0109 · 零点校准Si标样', accent: '#3978b8' },
      { key: 'raman', label: 'Raman骨架峰', value: '645 cm⁻¹', status: 'ZrO₆稳定', score: 88, confidence: 96, detail: 'ZrO₆振动峰未见异常展宽，结构有序度良好。', evidence: 'RAM-034.spc · 532 nm · 1 mW', accent: '#6f65a8' },
      { key: 'sem-pore', label: 'SEM孔隙', value: '2.4%', status: '闭孔为主', score: 84, confidence: 95, detail: '孔隙集中在三叉晶界，未形成贯通孔道。', evidence: 'SEM-03 · 5000× · 12视场', accent: '#b37b28' },
      { key: 'grain', label: '晶粒尺寸', value: '4.8 μm', status: '分布均匀', score: 90, confidence: 96, detail: '等效晶粒尺寸D50为4.8 μm，异常粗晶占比3.8%。', evidence: 'EBSD-034 · 0.2 μm步长', accent: '#2f8690' },
      { key: 'ta-map', label: 'Ta元素分布', value: 'CV 3.1%', status: '均匀', score: 92, confidence: 97, detail: 'Ta在晶粒与晶界区域未见明显偏聚。', evidence: 'EDS面扫 · 8区域定量', accent: '#b74868' },
      { key: 'li-loss', label: 'Li损失估算', value: '6.4%', status: '补偿有效', score: 78, confidence: 89, detail: '结合ICP与烧失量估算锂损失，仍处于配方补偿范围。', evidence: 'ICP-OES · TGA · 质量衡算', accent: '#8a7040' },
      { key: 'boundary', label: '晶界第二相', value: '0.7%', status: '低风险', score: 82, confidence: 92, detail: '少量富Al晶界相未形成连续网络。', evidence: 'STEM-EDS · 6条晶界', accent: '#5b7893' },
      { key: 'density', label: '相对密度', value: '97.2%', status: '已达标', score: 96, confidence: 99, detail: '阿基米德法与图像孔隙率结果相互印证。', evidence: 'DEN-034 · 去离子水介质 · n=5', accent: '#268b75' },
    ],
  },
  'process-parameters': {
    label: 'CF/PEEK热压固结窗口',
    instruction: '选择参数查看允许窗口、当前设定和批次偏移。',
    items: [
      { key: 'temperature', label: '固结温度', value: '385°C', status: '窗口 375–395°C', score: 92, confidence: 98, detail: '温度确保PEEK充分熔融，同时抑制树脂热降解。', evidence: '热压机HP-06 · 模具热电偶校准', accent: '#258b7e' },
      { key: 'pressure', label: '固结压力', value: '2.8 MPa', status: '窗口 2.4–3.2', score: 88, confidence: 97, detail: '压力兼顾层间浸润和纤维体积分数稳定。', evidence: '压力传感器P-06 · 厚度回弹记录', accent: '#3978b8' },
      { key: 'hold', label: '保压时间', value: '42 min', status: '窗口 35–50', score: 86, confidence: 96, detail: '保压时间覆盖树脂流动与孔隙闭合阶段。', evidence: 'HP-06程序V4.3 · 介电在线监测', accent: '#6f65a8' },
      { key: 'heating', label: '升温速率', value: '4°C/min', status: '窗口 3–5', score: 90, confidence: 97, detail: '分段升温降低层合板内外温差和残余应力。', evidence: '上下模温差≤6°C · 温程曲线', accent: '#b37b28' },
      { key: 'cooling', label: '冷却速率', value: '2.5°C/min', status: '窗口 2–3.5', score: 84, confidence: 95, detail: '受压冷却控制PEEK结晶度和翘曲。', evidence: 'DSC结晶度34.8% · 翘曲0.42 mm', accent: '#b74868' },
      { key: 'vacuum', label: '真空度', value: '-92 kPa', status: '规格 ≤ -88', score: 94, confidence: 98, detail: '真空预压阶段排出铺层间空气和挥发物。', evidence: '真空泄漏率0.8 kPa/min · 设备点检', accent: '#2f8690' },
    ],
  },
  'lab-notebook': {
    label: 'NiFe-LDH-HT-018电子实验记录',
    instruction: '选择实验段查看操作、观察现象和签名证据。',
    items: [
      { key: 'solution', label: '前驱液配置', value: 'Ni:Fe = 3:1', status: '双人复核', score: 96, confidence: 99, detail: '硝酸盐溶液澄清，无可见沉淀，称量由两人复核。', evidence: '天平BL-04 · 原料批NIF-0718 · 09:14', accent: '#258b7e' },
      { key: 'ph', label: 'pH调节', value: '10.2', status: '稳定 18 min', score: 90, confidence: 97, detail: '滴加氨水控制成核速率，溶液由浅绿转为均匀乳浊。', evidence: 'pH-02在线曲线 · 加料泵日志', accent: '#3978b8' },
      { key: 'hydrothermal', label: '水热反应', value: '140°C / 10h', status: '温差 1.6°C', score: 94, confidence: 98, detail: '反应釜升温平稳，保温阶段压力维持0.42 MPa。', evidence: 'HTR-03温压曲线 · 10:08–20:12', accent: '#b74868' },
      { key: 'wash', label: '洗涤离心', value: '电导 18 μS/cm', status: '终点达标', score: 87, confidence: 96, detail: '五次水洗后上清液电导率满足残余离子控制要求。', evidence: '离心机CF-07 · 上清液电导记录', accent: '#6f65a8' },
      { key: 'yield', label: '干燥与收率', value: '8.42 g', status: '收率 91.6%', score: 92, confidence: 98, detail: '真空干燥后粉体呈均匀墨绿色，无硬团聚。', evidence: 'VO-05 · 成品称量 · 操作员电子签名', accent: '#2f8690' },
    ],
  },
  'data-quality': {
    label: '材料数据可信度规则扫描',
    instruction: '选择规则查看受影响对象、修复建议和审计证据。',
    items: [
      { key: 'sample-id', label: '样品编号缺失', value: '3条', status: '阻断导入', score: 38, confidence: 99, detail: '三条EIS结果未绑定样品二维码，无法进入性能主表。', evidence: 'EIS-08导入任务IMP-0711-06', accent: '#b74868' },
      { key: 'unit', label: '单位不一致', value: '14条', status: '可自动修复', score: 72, confidence: 98, detail: '导热系数存在W/mK与W·m⁻¹·K⁻¹混用。', evidence: '单位字典UD-4.2 · 修复规则QR-UNIT-08', accent: '#b37b28' },
      { key: 'duplicate', label: '重复图谱', value: '2组', status: '待人工确认', score: 54, confidence: 96, detail: '两组XRD文件哈希相同但样品编号不同。', evidence: 'XRD-034.raw / XRD-035.raw SHA256一致', accent: '#6f65a8' },
      { key: 'range', label: '性能异常值', value: '5条', status: '超物理边界', score: 46, confidence: 95, detail: '五条离子电导率记录超过同体系历史P99。', evidence: '规则QR-EIS-12 · 历史样本n=842', accent: '#b74868' },
      { key: 'timestamp', label: '时间顺序冲突', value: '1条', status: '需修正', score: 61, confidence: 97, detail: '测试完成时间早于样品接收时间。', evidence: '样品S017 · 测试单TST-0718-44', accent: '#b37b28' },
      { key: 'equipment', label: '设备校准过期', value: '2条', status: '结果隔离', score: 42, confidence: 99, detail: '两条密度结果来自校准过期设备DEN-02。', evidence: '设备校准证书到期2026-07-05', accent: '#b74868' },
      { key: 'operator', label: '操作员签名缺失', value: '4条', status: '待补签', score: 68, confidence: 98, detail: '四条批次环境记录缺少复核人签名。', evidence: '批次BAT-LLZO-2607-B05', accent: '#6f65a8' },
      { key: 'trace', label: '批次链路断点', value: '1处', status: '高优先级', score: 35, confidence: 97, detail: '包覆粉批次未关联前驱体来料批号。', evidence: 'NCM811-PC-024 · 追溯规则TR-02', accent: '#b74868' },
      { key: 'complete', label: '证据完整度', value: '94%', status: '目标 ≥ 96%', score: 94, confidence: 99, detail: '当前主要缺口集中在操作签名和原料批号。', evidence: '全库扫描2026-07-11 20:30', accent: '#258b7e' },
    ],
  },
  'data-import': {
    label: '设备文件到材料对象映射',
    instruction: '选择文件查看解析器、字段映射和目标样品。',
    items: [
      { key: 'eis', label: 'EIS阻抗CSV', value: '24文件', status: '映射 98%', score: 98, confidence: 99, detail: '频率、Z实部和Z虚部已映射，1文件缺少温度字段。', evidence: 'EIS-08 · parser-eis-v3.4 · LLZO-S017', accent: '#258b7e' },
      { key: 'xrd', label: 'XRD原始谱', value: '18文件', status: '映射 100%', score: 100, confidence: 99, detail: '2θ、强度、步长和管压管流元数据完整。', evidence: 'XRD-02 · Bruker RAW · 6个样品', accent: '#3978b8' },
      { key: 'dsc', label: 'DSC/TGA文本', value: '8文件', status: '单位待归一', score: 86, confidence: 97, detail: '温度与热流已解析，残重字段需统一为质量百分比。', evidence: 'STA-04 · parser-thermal-v2.8', accent: '#b37b28' },
      { key: 'sem', label: 'SEM图像与元数据', value: '36文件', status: '样品已绑定', score: 94, confidence: 98, detail: 'TIFF图像已提取倍率、加速电压和工作距离。', evidence: 'SEM-03 · OME元数据 · 12视场', accent: '#6f65a8' },
      { key: 'psd', label: '粒度批量CSV', value: '12文件', status: '2列待映射', score: 82, confidence: 95, detail: '粒径与累计分布已识别，折射率和分散介质需人工确认。', evidence: 'PSD-05 · Malvern模板V7', accent: '#b74868' },
    ],
  },
  'data-export': {
    label: 'Ta-LLZO项目证据导出包',
    instruction: '选择资料包查看包含对象、脱敏状态和完整性校验。',
    items: [
      { key: 'formula', label: '配方版本包', value: '6版本', status: '已脱敏', score: 96, confidence: 99, detail: '包含配方差异、原料批号和审批记录，隐藏供应商价格。', evidence: 'EXP-LLZO-0711-F · AES-256 · SHA256', accent: '#258b7e' },
      { key: 'batch', label: '批次过程包', value: '14批', status: '签名完整', score: 98, confidence: 99, detail: '包含称量、温程、设备环境和物料衡算记录。', evidence: 'EXP-LLZO-0711-B · 42份电子签名', accent: '#3978b8' },
      { key: 'raw', label: '原始测试数据', value: '126文件', status: '只读封装', score: 94, confidence: 98, detail: 'XRD、SEM、密度与EIS原始文件保持设备格式。', evidence: '总计4.8 GB · 清单manifest.json', accent: '#6f65a8' },
      { key: 'report', label: '验证报告包', value: '18份', status: '水印已加', score: 92, confidence: 98, detail: '报告按客户验证、内部门禁和复测结论分类。', evidence: 'PDF/A-2b · 动态水印 · 报告签章', accent: '#b37b28' },
      { key: 'audit', label: '审计清单', value: '214项', status: '校验通过', score: 100, confidence: 99, detail: '逐项记录文件哈希、导出人、用途和授权范围。', evidence: 'AUD-EXP-260711-09 · 审批流AP-4412', accent: '#b74868' },
    ],
  },
}

function materialDataExplorerFor(module) {
  const profile = materialDataExplorerProfiles[module.key]
  if (!profile) return null
  return {
    type: module.key,
    label: profile.label,
    instruction: profile.instruction,
    items: profile.items.map((item, index) => ({
      ...item,
      accent: item.accent || ['#258b7e', '#3978b8', '#b37b28', '#b74868'][index % 4],
    })),
  }
}

const knowledgeExplorerProfiles = {
  literature: {
    label: '先进材料文献证据簇',
    items: [
      { key: 'llzo-doping', label: 'Ta-LLZO掺杂窗口', value: '126篇', status: '高一致证据', score: 94, confidence: 97, topic: '固态电解质', material: 'Ta-LLZO', method: 'XRD / EIS', detail: '主流研究集中在Ta取代量0.4–0.7 mol与锂补偿5%–10%的立方相稳定窗口。', evidence: '近5年126篇 · 38组可复现实验 · 中位电导率0.82 mS/cm', accent: '#278b7d' },
      { key: 'llzo-interface', label: '锂金属/LLZO界面', value: '89篇', status: '界面热点', score: 91, confidence: 95, topic: '固态界面', material: 'Li / LLZO', method: 'EIS / XPS', detail: 'Li₃PO₄、Au和聚合物过渡层是降低界面阻抗的主要路线。', evidence: '界面阻抗P50 42 Ω·cm² · 14组长循环证据', accent: '#3978b8' },
      { key: 'sulfide-film', label: '硫化物干法成膜', value: '64篇', status: '快速增长', score: 88, confidence: 92, topic: '硫化物电解质', material: 'LPSCl', method: '干法纤维化', detail: '干法纤维化与低粘结剂路线快速增长，核心问题是针孔和水氧暴露。', evidence: '年度增长42% · 膜厚30–80 μm · 针孔率0.8%–2.6%', accent: '#b74868' },
      { key: 'ncm-coating', label: 'NCM811表面包覆', value: '218篇', status: '成熟主题', score: 96, confidence: 98, topic: '高镍正极', material: 'NCM811', method: 'TEM / 循环', detail: 'Al₂O₃、LiNbO₃与磷酸盐包覆可降低残碱和高电压副反应。', evidence: '100圈保持率提升中位数6.8% · 包覆量0.5%–1.2%', accent: '#6f65a8' },
      { key: 'aln-epoxy', label: 'AlN/环氧导热网络', value: '152篇', status: '配方证据充分', score: 92, confidence: 96, topic: '导热复合材料', material: 'AlN / EP', method: '流变 / Hot Disk', detail: '双峰粒径和硅烷界面处理是兼顾导热率与加工黏度的主要策略。', evidence: '填充55%–68 wt% · 导热率P50 4.9 W/mK', accent: '#b37b28' },
      { key: 'cf-peek', label: 'CF/PEEK可回收层合板', value: '73篇', status: '工程化关注', score: 83, confidence: 91, topic: '热塑复合材料', material: 'CF / PEEK', method: '热压 / 力学', detail: '研究从强度提升转向可修复、可回收和多次热循环后的界面保持。', evidence: '二次成形强度保持86%–94% · 12项工艺窗口', accent: '#2f8690' },
      { key: 'nife-ldh', label: 'NiFe-LDH活性位', value: '191篇', status: '机理争议', score: 79, confidence: 88, topic: '电催化', material: 'NiFe-LDH', method: '原位Raman / XAS', detail: 'Fe位点价态与OER真实活性中心仍有分歧，需要结合原位表征验证。', evidence: '过电位中位数238 mV · 27组原位谱证据', accent: '#8a7040' },
    ],
  },
  'patent-risk': {
    label: '先进材料专利权利边界',
    items: [
      { key: 'llzo-composition', label: 'LLZO掺杂组成', value: '重叠 82%', status: '高风险', score: 82, confidence: 96, family: '固态电解质', jurisdiction: 'CN/US/EP', owner: '国际电池材料企业', detail: '独立权利要求覆盖Ta/Nb取代范围与锂补偿计量，当前配方落入多个从属区间。', evidence: '同族17件 · 有效权利要求43项 · FTO-LLZO-2607-03', accent: '#b74868' },
      { key: 'llzo-tape', label: 'LLZO薄片流延', value: '重叠 68%', status: '中高风险', score: 68, confidence: 93, family: '陶瓷薄片', jurisdiction: 'CN/JP', owner: '陶瓷电子材料企业', detail: '权利要求集中在浆料固含、载体膜和连续脱脂温程。', evidence: '同族9件 · 关键特征6项 · 可规避特征2项', accent: '#b37b28' },
      { key: 'llzo-interface', label: '锂/LLZO过渡层', value: '重叠 74%', status: '高风险', score: 74, confidence: 95, family: '固态界面', jurisdiction: 'US/EP', owner: '固态电池企业', detail: '金属润湿层与磷酸盐复合界面存在较强权利要求交叉。', evidence: '同族12件 · 引证网络86条 · 法律状态有效', accent: '#b74868' },
      { key: 'sulfide-dry', label: '硫化物干法成膜', value: '重叠 88%', status: '红色壁垒', score: 88, confidence: 97, family: '硫化物电解质', jurisdiction: 'CN/US/KR', owner: '头部电池企业', detail: '纤维化粘结剂、无溶剂混炼和辊压成膜形成连续权利壁垒。', evidence: '核心专利族6组 · 独立权利要求21项', accent: '#a93f5c' },
      { key: 'ncm-coating', label: 'NCM纳米包覆', value: '重叠 61%', status: '可设计规避', score: 61, confidence: 92, family: '高镍正极', jurisdiction: 'CN/JP/KR', owner: '正极材料企业', detail: '湿法沉积与二次烧结条件重叠，但包覆前驱体和加料顺序存在规避空间。', evidence: '对比权利特征15项 · 建议调整3项', accent: '#6f65a8' },
      { key: 'aln-treatment', label: 'AlN硅烷改性', value: '重叠 43%', status: '低风险', score: 43, confidence: 90, family: '导热复材', jurisdiction: 'CN', owner: '封装材料企业', detail: '核心权利要求偏向特定双硅烷组合，当前单硅烷路线差异明确。', evidence: 'FTO差异特征5项 · 无阻断独立权利要求', accent: '#278b7d' },
      { key: 'cf-peek-weld', label: 'CF/PEEK感应焊接', value: '重叠 57%', status: '关注', score: 57, confidence: 89, family: '热塑复材', jurisdiction: 'EP/US', owner: '航空复材企业', detail: '线圈结构与界面发热层受保护，基础热压层合路线不受影响。', evidence: '同族8件 · 2项有效独立权利要求', accent: '#3978b8' },
      { key: 'perovskite', label: '钙钛矿阻隔封装', value: '重叠 71%', status: '中高风险', score: 71, confidence: 91, family: '光电材料', jurisdiction: 'CN/US', owner: '显示材料企业', detail: '多层无机/有机阻隔堆叠与边封结构存在范围交叉。', evidence: '关键专利族4组 · 规避建议采用梯度层', accent: '#b37b28' },
      { key: 'nife-synthesis', label: 'NiFe-LDH水热合成', value: '重叠 29%', status: '开放空间', score: 29, confidence: 88, family: '催化材料', jurisdiction: 'CN', owner: '高校与研究机构', detail: '常规水热组成公开充分，主要风险集中在特定载体原位生长。', evidence: '现有技术证据34篇 · 可专利改进点6项', accent: '#278b7d' },
    ],
  },
  standards: {
    label: '新材料测试与追溯标准映射',
    items: [
      { key: 'eis', label: 'NM-STD-EIS-01', value: '离子电导率', status: '有效 / V3.2', score: 98, confidence: 99, scope: 'Ta-LLZO陶瓷片', method: '阻挡电极EIS', validity: '2027-12', detail: '统一样品厚度、电极面积、频率范围和等效电路拟合口径。', evidence: '映射EIS-08 · 关联测试单126份 · 复核人周工', accent: '#278b7d' },
      { key: 'xrd', label: 'NM-STD-XRD-02', value: '立方相定量', status: '有效 / V2.1', score: 96, confidence: 99, scope: '石榴石电解质', method: 'Rietveld精修', validity: '2028-03', detail: '规定扫描步长、内标物和立方相纯度判定阈值。', evidence: '映射XRD-02 · 参考卡与精修模板已锁定', accent: '#3978b8' },
      { key: 'thermal', label: 'ISO 22007-2', value: '导热系数', status: '有效', score: 94, confidence: 98, scope: 'AlN/EP复合料', method: '瞬态平面热源', validity: '持续有效', detail: '用于导热复合材料热扩散率和导热系数测试。', evidence: '映射HD-03 · 试片尺寸与温控要求已固化', accent: '#6f65a8' },
      { key: 'breakdown', label: 'IEC 60243-1', value: '击穿强度', status: '有效', score: 92, confidence: 98, scope: '绝缘复合材料', method: '短时升压法', validity: '持续有效', detail: '定义电极、介质环境、升压速率和击穿判据。', evidence: '映射BD-02 · 客户规格CS-ALN-04', accent: '#b37b28' },
      { key: 'grain', label: 'ASTM E112', value: '晶粒尺寸', status: '客户补充条款', score: 87, confidence: 96, scope: '金属与陶瓷组织', method: '截线与比较法', validity: '2027-06复核', detail: '用于金属晶粒度评价，陶瓷样品采用内部补充图像分割条款。', evidence: '映射EBSD/SEM · 补充条款NM-GRAIN-A', accent: '#b74868' },
      { key: 'trace', label: 'NM-STD-TRACE-04', value: '样品追溯', status: '有效 / V4.0', score: 100, confidence: 99, scope: '全部研发样品', method: '二维码与证据链', validity: '2028-12', detail: '规定配方、批次、样品、测试与原始文件的唯一标识关系。', evidence: '覆盖1260件样品 · 完整率94% · 审计规则TR-04', accent: '#2f8690' },
    ],
  },
  achievement: {
    label: '先进材料成果归档与转化',
    items: [
      { key: 'llzo-formula', label: 'Ta-LLZO配方冻结包', value: '完整度 98%', status: '可授权复用', score: 98, confidence: 99, type: '配方成果', owner: '固态电解质项目组', conversion: '中试验证', detail: '包含V3.2配方、原料规范、三批复现和离子电导放行证据。', evidence: 'ACH-LLZO-2607-01 · 42份文件 · 6项电子签名', accent: '#278b7d' },
      { key: 'llzo-process', label: 'LLZO连续烧结规范', value: '完整度 91%', status: '待设备复核', score: 91, confidence: 96, type: '工艺成果', owner: '陶瓷工艺组', conversion: '公斤级放大', detail: '保护粉覆盖、氧气露点与三段温程已形成工艺规范。', evidence: 'PROC-LLZO-04 · 设备HTF-04/07差异待关闭', accent: '#3978b8' },
      { key: 'ncm-report', label: 'NCM811客户验证报告', value: '完整度 96%', status: '可对外交付', score: 96, confidence: 99, type: '验证成果', owner: '高镍正极项目组', conversion: '客户B样', detail: '低残碱包覆路线完成5Ah软包和100圈循环验证。', evidence: 'VAL-NCM-2607-08 · 客户规格12项全部通过', accent: '#6f65a8' },
      { key: 'aln-package', label: 'AlN/EP中试工艺包', value: '完整度 93%', status: '转化评估', score: 93, confidence: 97, type: '中试成果', owner: '导热复材项目组', conversion: '量产报价', detail: '包含双峰填料配方、真空混合窗口和绝缘放行方法。', evidence: 'PILOT-ALN-016 · 50 kg批次3批 · 良率92%', accent: '#b37b28' },
      { key: 'patent', label: '硫化物干法膜专利交底', value: '完整度 84%', status: '需补对比实验', score: 84, confidence: 92, type: '知识产权', owner: '固态电池前沿组', conversion: '专利申请', detail: '已形成梯度纤维化与低针孔辊压方案，需补充对比路线。', evidence: 'IDF-SSE-2607-03 · 缺2组对比实验', accent: '#b74868' },
      { key: 'manifest', label: '原始数据审计清单', value: '完整度 100%', status: '只读封存', score: 100, confidence: 99, type: '数据成果', owner: '材料数据组', conversion: '长期归档', detail: '汇总配方、批次、测试与表征原始文件哈希。', evidence: 'MANIFEST-260711 · 214项 · SHA256校验通过', accent: '#2f8690' },
    ],
  },
}

function knowledgeExplorerFor(module) {
  const profile = knowledgeExplorerProfiles[module.key]
  if (!profile) return null
  return {
    type: module.key,
    label: profile.label,
    items: profile.items,
  }
}

const labExplorerProfiles = {
  'equipment-booking': {
    label: '新材料实验设备与样品排程',
    items: [
      { key: 'xrd', code: 'XRD-02', label: '粉末X射线衍射仪', category: '结构表征', material: 'Ta-LLZO-S017', task: '立方相定量 / Rietveld精修', value: '09:00–11:30', slot: '今日 09:00–11:30', start: 8, span: 24, load: 81, queue: 3, status: '运行中', conflict: false, capability: '2θ 10°–90° / 步长0.02°', environment: '室温 / 密封样品台', score: 81, confidence: 99, detail: '当前样品完成立方相含量与杂相判定，后续原始谱图自动回写样品S017。', evidence: '预约BK-0711-09 · 方法XRD-LLZO-V2.1 · 校准有效至2027-03', accent: '#278b7d' },
      { key: 'sem', code: 'SEM-03', label: '场发射扫描电镜', category: '形貌与元素', material: 'NCM811-PC-024', task: '包覆层形貌 / EDS面扫', value: '10:30–13:00', slot: '今日 10:30–13:00', start: 20, span: 26, load: 92, queue: 5, status: '存在冲突', conflict: true, capability: '1 kV–30 kV / EDS', environment: '真空 / 导电喷金', score: 92, confidence: 98, detail: 'NCM811包覆粉与CF/PEEK断口样占用窗口重叠，需要优先完成易吸湿正极样。', evidence: '冲突CF-0711-02 · 样品密封剩余4.2 h · 建议延后断口任务', accent: '#b74868' },
      { key: 'eis', code: 'EIS-08', label: '电化学工作站', category: '离子传输', material: 'Ta-LLZO-Li对称电池', task: '界面阻抗 / 温变EIS', value: '13:00–17:30', slot: '今日 13:00–17:30', start: 48, span: 38, load: 86, queue: 4, status: '待环境确认', conflict: false, capability: '1 MHz–10 mHz / ±10 V', environment: '25°C / Ar手套箱转移', score: 86, confidence: 97, detail: '测试需确认转移盒露点低于-60°C，避免LLZO锂界面在排程等待期间劣化。', evidence: '测试单EIS-260711-18 · 转移盒TB-06 · 露点记录待签名', accent: '#3978b8' },
      { key: 'sps', code: 'SPS-02', label: '放电等离子烧结炉', category: '陶瓷致密化', material: 'Ta-LLZO-TA06粉体', task: '50 mm薄片致密化', value: '08:00–12:00', slot: '明日 08:00–12:00', start: 4, span: 36, load: 68, queue: 2, status: '预约锁定', conflict: false, capability: '最高2000°C / 100 kN', environment: '真空 / 石墨模具', score: 68, confidence: 99, detail: '已锁定1150°C、45 MPa和8 min保温窗口，模具及保护粉批次均已绑定。', evidence: '工艺卡SPS-LLZO-034 · 模具D50-07 · 保护粉PF-260710', accent: '#6f65a8' },
      { key: 'furnace', code: 'HTF-04', label: '高温管式炉', category: '热处理', material: 'NCM811-PC-024', task: '氧气二次烧结', value: '明日 08:00–20:00', slot: '明日 08:00–20:00', start: 12, span: 68, load: 88, queue: 3, status: '气路冲突', conflict: true, capability: '最高1200°C / 三气路', environment: 'O₂ 1.5 L/min / 露点-45°C', score: 88, confidence: 96, detail: '同一氧气主管另有LLZO退火任务，当前流量裕度不足以同时满足两条温程。', evidence: '冲突CF-0712-01 · O₂主管上限2.2 L/min · 两任务需求2.7 L/min', accent: '#b37b28' },
      { key: 'hotdisk', code: 'HD-03', label: '瞬态平面热源仪', category: '热物性', material: 'AlN/EP-HTC-016', task: '导热系数 / 热扩散率', value: '14:00–15:30', slot: '明日 14:00–15:30', start: 56, span: 18, load: 64, queue: 2, status: '待样品调温', conflict: false, capability: '0.01–500 W/mK', environment: '23±1°C / 50%RH', score: 64, confidence: 98, detail: '两片试样需在恒温环境平衡4小时，当前厚度与表面平整度已通过检查。', evidence: '样品ALN-016-A/B · 方法ISO 22007-2 · 调温柜ENV-03', accent: '#2f8690' },
      { key: 'mill', code: 'BM-03', label: '行星式球磨机', category: '粉体制备', material: 'Li₇La₃Zr₂O₁₂前驱粉', task: '湿法混料 / 粒径收敛', value: '15:30–18:00', slot: '明日 15:30–18:00', start: 70, span: 24, load: 72, queue: 2, status: '罐体待核验', conflict: false, capability: '4×500 mL / 600 rpm', environment: '无水乙醇 / ZrO₂罐', score: 72, confidence: 95, detail: '需要核验氧化锆罐上一任务为镍盐体系，清洗空白必须先通过ICP抽检。', evidence: '清洗单CL-BM03-0711 · ICP空白阈值Ni<0.5 ppm', accent: '#8a7040' },
    ],
  },
  'reagent-safety': {
    label: '新材料试剂相容与领用证据',
    items: [
      { key: 'lpscl', code: 'R-SSE-018', label: 'Li₆PS₅Cl硫化物电解质', category: '水反应固体', material: '硫化物固态电池', value: '1.8 kg', stock: 1.8, unit: 'kg', min: 1.2, expiry: '2026-10-18', hazard: '遇水释放H₂S', storage: 'Ar手套箱 / 密封双层瓶', training: 'SSE专项 100%', status: '红色管控', alert: true, score: 96, confidence: 99, detail: '开封、称量和废料封装必须在H₂S联锁手套箱内完成，禁止与酸性试剂共区。', evidence: 'MSDS-SSE-018 V4.1 · H₂S联锁校验2026-07-08 · 领用双签', accent: '#b74868' },
      { key: 'lithium', code: 'R-LI-006', label: '金属锂带', category: '自燃/遇水反应', material: 'LLZO锂对称电池', value: '420 g', stock: 420, unit: 'g', min: 180, expiry: '2027-02-28', hazard: '遇水燃烧', storage: 'Ar手套箱 / 矿物油备用', training: '锂金属专项 92%', status: '培训缺口', alert: true, score: 91, confidence: 98, detail: '两名新成员尚未完成锂金属切片实操，当前领用权限保持关闭。', evidence: '培训TR-LI-22 · 未完成人员2名 · 手套箱O₂/H₂O均<0.1 ppm', accent: '#b37b28' },
      { key: 'nmp', code: 'R-SOL-031', label: 'N-甲基吡咯烷酮 NMP', category: '生殖毒性溶剂', material: 'NCM811正极浆料', value: '28 L', stock: 28, unit: 'L', min: 10, expiry: '2026-08-12', hazard: '吸入与皮肤暴露', storage: '防爆溶剂柜 B2', training: '溶剂操作 100%', status: '临期预警', alert: true, score: 84, confidence: 99, detail: '其中12 L将在32天内到期，应优先绑定7月正极浆料批次并限制重复开封。', evidence: '批号NMP-2602-B · VOC柜排风0.52 m/s · 到期预警AL-18', accent: '#c06a35' },
      { key: 'nickel', code: 'R-NI-014', label: '硝酸镍六水合物', category: '致敏/重金属', material: 'NiFe-LDH催化剂', value: '6.4 kg', stock: 6.4, unit: 'kg', min: 2.0, expiry: '2027-01-06', hazard: '氧化性与镍暴露', storage: '氧化剂柜 O1', training: '镍盐专项 96%', status: '在库正常', alert: false, score: 72, confidence: 98, detail: '称量台需使用专用吸风罩，废液单独进入含镍重金属收集桶。', evidence: 'MSDS-NI-014 V3.3 · 废液桶HW17-06 · PPE检查通过', accent: '#6f65a8' },
      { key: 'ta2o5', code: 'R-LLZO-022', label: '五氧化二钽 Ta₂O₅', category: '高纯氧化物粉体', material: 'Ta掺杂LLZO', value: '3.2 kg', stock: 3.2, unit: 'kg', min: 1.0, expiry: '2028-05-18', hazard: '可吸入粉尘', storage: '干燥柜 D4 / 原包装', training: '粉体操作 100%', status: '在库正常', alert: false, score: 48, confidence: 99, detail: '5N原料按批次绑定ICP证书，称量使用局部负压和P3级呼吸防护。', evidence: '批号TA5N-2604 · ICP证书COA-2218 · 含水量0.03 wt%', accent: '#278b7d' },
      { key: 'li2co3', code: 'R-LLZO-019', label: '碳酸锂 Li₂CO₃', category: '碱性粉体', material: 'LLZO锂源补偿', value: '8.6 kg', stock: 8.6, unit: 'kg', min: 4.0, expiry: '2027-09-30', hazard: '粉尘与碱性刺激', storage: '干燥柜 D2', training: '粉体操作 100%', status: '水分复验', alert: false, score: 58, confidence: 97, detail: '开封累计超过30天，下一批LLZO投料前需复验水分并修正锂过量补偿。', evidence: '批号LC-2605-07 · 开封42天 · KF水分复验单待生成', accent: '#3978b8' },
      { key: 'kh560', code: 'R-SIL-011', label: 'KH560硅烷偶联剂', category: '易燃刺激液体', material: 'AlN/EP界面改性', value: '12 L', stock: 12, unit: 'L', min: 4, expiry: '2026-12-09', hazard: '易燃与皮肤刺激', storage: '防爆柜 B1', training: '溶剂操作 100%', status: '在库正常', alert: false, score: 61, confidence: 98, detail: '用于AlN表面处理，领用后需同步记录水解时间、pH和处理粉体批号。', evidence: 'MSDS-SIL-011 · 批号KH560-2603 · 防爆柜温度22.6°C', accent: '#2f8690' },
    ],
  },
}

function labExplorerFor(module) {
  const profile = labExplorerProfiles[module.key]
  if (!profile) return null
  return {
    type: module.key,
    label: profile.label,
    items: profile.items,
  }
}

const governanceExplorerProfiles = {
  'approval-flow': {
    label: '新材料研发审批与证据链',
    items: [
      { key: 'llzo-formula', code: 'AP-260711-42', label: 'Ta-LLZO V3.2配方变更', category: '敏感配方', material: 'Ta₁.₅LLZO 50 μm薄片', owner: '固态电解质组', node: '材料负责人复核', elapsed: '4.6 h', value: '待材料负责人', status: '审批中', returned: false, score: 82, confidence: 99, detail: 'Ta掺杂量由0.55调整为0.60 mol，同时修改锂补偿和1150°C烧结窗口。', evidence: '差异版本FML-LLZO-V3.1→V3.2 · DOE-0711-06 · 原始EIS 18组', accent: '#3978b8' },
      { key: 'ncm-release', code: 'AP-260711-38', label: 'NCM811-PC-024客户送样放行', category: '客户交付', material: '5 Ah软包验证样', owner: '高镍正极组', node: '质量签发完成', elapsed: '1.2 d', value: '已签发', status: '已完成', returned: false, score: 96, confidence: 99, detail: '残碱、包覆均匀性和100圈循环结果已满足客户B样规格。', evidence: 'VAL-NCM-2607-08 · 12项规格通过 · 电子签章QA-118', accent: '#278b7d' },
      { key: 'sulfide-outsource', code: 'AP-260711-35', label: 'Li₆PS₅Cl外协XPS测试', category: '危化外协', material: '硫化物电解质密封样', owner: '固态电池前沿组', node: '安全条件退回', elapsed: '9.3 h', value: '退回补充', status: '运输方案缺失', returned: true, score: 91, confidence: 98, detail: '申请未包含H₂S应急卡、双层密封验证和外协实验室危化接收资质。', evidence: '退回意见RT-260711-09 · MSDS V4.1 · 缺3项运输附件', accent: '#b74868' },
      { key: 'aln-supplier', code: 'AP-260711-31', label: 'AlN填料备用供应商导入', category: '供应变更', material: 'AlN-F08双峰填料', owner: '导热复材组', node: '采购与技术会签', elapsed: '6.8 h', value: '会签中', status: '需小试验证', returned: false, score: 74, confidence: 97, detail: '备用供方氧含量上限高0.08 wt%，需补充导热和黏度对照批。', evidence: '供应商Q-ALN-07 · COA差异5项 · 验证批ALN-PV-02', accent: '#b37b28' },
      { key: 'cfpeek-freeze', code: 'AP-260711-27', label: 'CF/PEEK热压窗口冻结', category: '工艺冻结', material: 'CF/PEEK层合板L08', owner: '热塑复材组', node: '中试平台主管', elapsed: '15.4 h', value: '待中试签名', status: '临近超时', returned: false, score: 86, confidence: 98, detail: '390°C、1.2 MPa和28 min窗口已完成三批复现，等待设备差异确认。', evidence: 'PROC-CFP-08 · 批次3/3通过 · 剩余SLA 2.6 h', accent: '#c06a35' },
      { key: 'ai-proposal', code: 'AP-260711-24', label: 'AI生成LLZO下一轮DOE', category: 'AI建议', material: 'Ta-LLZO掺杂窗口', owner: '材料智能组', node: '人工复核', elapsed: '2.1 h', value: '待专家确认', status: '模型建议', returned: false, score: 68, confidence: 94, detail: 'AI建议将Ta水平收敛至0.55–0.65 mol，需专家确认边界与原料批次适用性。', evidence: 'Agent RUN-0711-128 · 证据引用42条 · 模型NM-DOE-3.4', accent: '#6f65a8' },
    ],
  },
  roles: {
    label: '材料对象与敏感字段权限',
    items: [
      { key: 'formula-owner', code: 'RL-MAT-01', label: '固态电解质配方负责人', category: '材料角色', material: 'Ta-LLZO配方域', user: '周工 / 固态电解质组', role: '配方数据所有者', field: '组分、原料批号、烧结窗口', access: '读取 / 编辑 / 发布申请', value: '高敏权限', status: '有效', score: 94, confidence: 99, detail: '可编辑LLZO配方与工艺窗口，但供应商价格和客户资料保持遮蔽。', evidence: '角色策略POL-MAT-01 · 项目LLZO-2026 · 最近复核2026-07-01', accent: '#278b7d' },
      { key: 'test-analyst', code: 'RL-ANA-04', label: '结构表征分析员', category: '测试角色', material: 'XRD/SEM/Raman原始数据', user: '陈工 / 表征平台', role: '测试数据分析员', field: '原始谱图、峰位、解析结论', access: '读取 / 标注 / 复核', value: '受控编辑', status: '有效', score: 88, confidence: 99, detail: '允许标注谱图和提交解析结论，不可修改样品配方及删除原始文件。', evidence: '设备域ANA-XRD-SEM · WORM存储策略 · 双人复核', accent: '#3978b8' },
      { key: 'customer-view', code: 'RL-CUS-03', label: '客户验证协同角色', category: '外部协同', material: 'NCM811客户验证包', user: '客户B联合验证组', role: '脱敏资料查看者', field: '放行指标、报告、样品状态', access: '只读 / 水印下载', value: '外部只读', status: '2026-08到期', score: 79, confidence: 98, detail: '仅可查看脱敏后的性能与放行数据，原料供应商和配方比例不可见。', evidence: '数据空间DS-CUS-B · NDA-2603-18 · 动态水印开启', accent: '#6f65a8' },
      { key: 'cost-controller', code: 'RL-CST-02', label: '材料成本控制员', category: '经营角色', material: 'AlN/EP BOM与供应商', user: '赵工 / 采购协同', role: '成本字段维护者', field: '单耗、报价、交期、替代料', access: '读取 / 编辑成本', value: '成本敏感', status: '需季度复核', score: 83, confidence: 97, detail: '可维护报价和供应风险，不可读取配方精确比例与客户测试原始数据。', evidence: '字段策略F-COST-07 · 最近使用2026-07-10 · 季度复核Q3', accent: '#b37b28' },
      { key: 'ai-agent', code: 'RL-AI-06', label: '材料研发AI Agent', category: '机器角色', material: '跨项目材料证据', user: 'NM-Agent / 服务账户', role: '受限检索与建议生成', field: '已授权摘要、指标、证据索引', access: '检索 / 生成草稿', value: '最小权限', status: '策略锁定', score: 72, confidence: 99, detail: 'Agent不可直接写入配方主表，所有结构化写回必须进入人工复核队列。', evidence: '服务账户SA-NM-AGENT · 工具白名单6项 · 写回需AP审批', accent: '#2f8690' },
      { key: 'former-member', code: 'RL-REV-09', label: '离组成员历史授权', category: '回收审计', material: 'CF/PEEK中试数据', user: '历史成员账户U-184', role: '已撤销项目成员', field: '项目文档与实验数据', access: '无', value: '权限已回收', status: '已关闭', score: 100, confidence: 99, detail: '离组后项目、文件和导出令牌均已失效，历史操作保留审计记录。', evidence: '回收单RV-260708-04 · Token 3/3撤销 · 审计封存', accent: '#b74868' },
    ],
  },
  'system-log': {
    label: '材料数据操作与AI审计链',
    items: [
      { key: 'formula-edit', code: 'AU-0711-1428', label: 'Ta-LLZO配方V3.2字段修改', category: '配方修改', material: 'Ta含量 / 锂补偿', actor: '周工', channel: '配方工作台', time: '22:14:08', value: '2字段变更', status: '审批已关联', anomalous: false, calls: 18, score: 38, confidence: 99, detail: 'Ta由0.55调整至0.60 mol，锂补偿由7%调整至8%，变更单已进入审批。', evidence: 'Before/After哈希 · AP-260711-42 · 客户端10.20.8.14', accent: '#278b7d' },
      { key: 'raw-download', code: 'AU-0711-1416', label: 'NCM811原始循环数据批量下载', category: '数据导出', material: '5 Ah软包循环原始数据', actor: '账户U-207', channel: '研发数据导出', time: '21:48:32', value: '4.8 GB', status: '异常复核', anomalous: true, calls: 6, score: 92, confidence: 99, detail: '单次下载126个原始文件，规模高于该账户近30日P99，已触发二次认证。', evidence: '导出单EXP-0711-18 · IP 10.20.18.73 · MFA复核待完成', accent: '#b74868' },
      { key: 'ai-query', code: 'AU-0711-1402', label: 'AI检索固态界面失效证据', category: 'AI调用', material: 'Li/LLZO界面阻抗', actor: 'NM-Agent', channel: '材料知识检索', time: '21:16:04', value: '42条证据', status: '工具链正常', anomalous: false, calls: 42, score: 46, confidence: 98, detail: 'Agent调用文献、专利和内部EIS证据，未访问成本与客户敏感字段。', evidence: 'RUN-0711-128 · 工具4项 · Token 18.6k · 无越权', accent: '#3978b8' },
      { key: 'role-change', code: 'AU-0711-1377', label: 'AlN成本字段角色授权', category: '权限变更', material: 'AlN/EP BOM成本域', actor: '系统管理员', channel: '角色权限管理', time: '20:34:19', value: '新增1人', status: '双签完成', anomalous: false, calls: 3, score: 52, confidence: 99, detail: '新增成本控制员仅获得报价与交期字段权限，配方比例保持遮蔽。', evidence: '角色RL-CST-02 · 审批AP-260711-29 · 双签ADM/PM', accent: '#b37b28' },
      { key: 'failed-login', code: 'AU-0711-1338', label: '离组账户访问CF/PEEK项目', category: '访问异常', material: 'CF/PEEK中试工艺包', actor: '历史账户U-184', channel: '项目资料库', time: '19:52:40', value: '拒绝3次', status: '已阻断', anomalous: true, calls: 0, score: 88, confidence: 99, detail: '已撤销账户连续请求历史书签，策略层完成阻断且未返回任何材料数据。', evidence: '策略DENY-RV-09 · 请求3次 · 数据返回0 B', accent: '#a93f5c' },
      { key: 'report-share', code: 'AU-0711-1294', label: 'NCM811客户月报分发', category: '资料分发', material: '客户B验证月报', actor: '报告服务', channel: '订阅分发', time: '18:30:00', value: '12人送达', status: '水印完成', anomalous: false, calls: 12, score: 34, confidence: 99, detail: '报告按内外部接收人应用两套字段策略，外部版本隐藏供应商与配方信息。', evidence: '报告RP-NCM-07 · 内部8人 / 外部4人 · 送达率100%', accent: '#6f65a8' },
      { key: 'unit-fix', code: 'AU-0711-1231', label: 'EIS电导率单位批量修复', category: '数据修复', material: 'Ta-LLZO EIS记录14条', actor: '数据质量服务', channel: '规则扫描', time: '17:42:16', value: '14条修复', status: '人工确认', anomalous: false, calls: 14, score: 41, confidence: 98, detail: '将S·cm⁻¹和mS/cm统一为标准单位，原值与转换公式保留审计快照。', evidence: '规则QR-UNIT-08 · 人工复核U-118 · 误差0', accent: '#2f8690' },
    ],
  },
  'report-center': {
    label: '新材料研发报表与订阅交付',
    items: [
      { key: 'llzo-weekly', code: 'RP-LLZO-W27', label: '固态电解质项目周报', category: '项目进展', material: 'Ta-LLZO配方/批次/EIS', recipient: '项目组 / 管理层', schedule: '每周五 18:00', channel: '系统 + 邮件', value: '订阅 18人', status: '已生成', delivered: '18/18', score: 96, confidence: 99, detail: '联动配方版本、烧结批次、立方相和离子电导趋势，突出界面阻抗风险。', evidence: '模板TPL-LLZO-03 · 数据截止2026-07-11 17:30 · 签发PM-07', accent: '#278b7d' },
      { key: 'ncm-customer', code: 'RP-NCM-M07', label: 'NCM811客户验证月报', category: '客户验证', material: '包覆粉/5 Ah软包/规格', recipient: '客户B联合组', schedule: '每月末', channel: '加密数据空间', value: '订阅 12人', status: '已送达', delivered: '12/12', score: 100, confidence: 99, detail: '对外版本包含12项规格达成和循环结论，隐藏原料供方及精确包覆比例。', evidence: '外部模板TPL-CUS-08 · 动态水印 · 下载审计开启', accent: '#3978b8' },
      { key: 'aln-pilot', code: 'RP-ALN-P16', label: 'AlN/EP中试质量日报', category: '中试质量', material: '50 kg批次/导热/黏度/良率', recipient: '中试与质量团队', schedule: '每日 20:30', channel: '系统订阅', value: '订阅 9人', status: '待一项复核', delivered: '8/9', score: 84, confidence: 98, detail: '当前批次导热和绝缘达标，真空混合时间偏差尚未完成质量复核。', evidence: '批次PILOT-ALN-016 · 偏差DEV-18 · 缺QA签名1项', accent: '#b37b28' },
      { key: 'sulfide-risk', code: 'RP-SSE-R04', label: '硫化物安全风险日报', category: '风险预警', material: 'Li₆PS₅Cl/H₂S/手套箱', recipient: 'EHS / 固态电池组', schedule: '事件触发', channel: '系统 + 短信', value: '订阅 14人', status: '实时监听', delivered: '最近14/14', score: 98, confidence: 99, detail: '汇总H₂S联锁、露点、危化领用和外协运输审批，红色事件即时分发。', evidence: '规则RISK-SSE-04 · 最近触发2026-07-11 16:05 · 全部确认', accent: '#b74868' },
      { key: 'portfolio', code: 'RP-NM-Q3', label: '新材料项目组合月报', category: '经营分析', material: 'TRL/预算/资源/专利风险', recipient: '研发管理委员会', schedule: '每月1日', channel: '系统 + PDF/A', value: '订阅 21人', status: '下期排程', delivered: '上期21/21', score: 92, confidence: 98, detail: '对固态电解质、高镍正极、导热复材等项目按TRL和资源强度排序。', evidence: '模板TPL-PORT-06 · 数据域6个 · 委员会签阅率95%', accent: '#6f65a8' },
      { key: 'data-quality', code: 'RP-DQ-W27', label: '材料数据质量周报', category: '数据治理', material: '样品/批次/图谱/单位规则', recipient: '材料数据管理员', schedule: '每周一 09:00', channel: '系统订阅', value: '订阅 8人', status: '已归档', delivered: '8/8', score: 94, confidence: 99, detail: '统计样品追溯、单位一致性、重复图谱和设备校准证据的修复闭环。', evidence: '规则集QR-V4.2 · 本周修复26项 · 遗留高风险1项', accent: '#2f8690' },
    ],
  },
}

function governanceExplorerFor(module) {
  const profile = governanceExplorerProfiles[module.key]
  if (!profile) return null
  return {
    type: module.key,
    label: profile.label,
    items: profile.items,
  }
}

const commercialExplorerProfiles = {
  'customer-samples': {
    label: '新材料客户样品与规格闭环',
    items: [
      { key: 'ncm-b', code: 'CUS-NCM-B04', label: 'NCM811-PC-024客户B样', customer: '动力电池客户B', material: '低残碱Al₂O₃包覆NCM811', batch: '5 Ah软包 / 12只', stage: '客户验证', progress: 86, delivery: '2026-07-18', target: '100圈保持率 ≥92%', actual: '93.8%', match: '12/12项通过', value: '规格匹配 100%', status: '验证中', issue: '低温DCIR仍需补测', feedback: '常温循环达标，要求补充-20°C倍率和DCIR。', action: '追加低温环境箱排程，保持当前包覆配方不变。', score: 96, confidence: 99, detail: '送样包含12只5 Ah软包及完整批次、包覆均匀性和循环证据，客户已完成首轮评审。', evidence: 'VAL-NCM-2607-08 · 样品SH-NCM-B04 · 客户反馈FB-0710-12', accent: '#278b7d' },
      { key: 'llzo-sheet', code: 'CUS-LLZO-A02', label: 'Ta-LLZO 50 μm薄片样', customer: '固态电池客户A', material: 'Ta₁.₅LLZO柔性支撑薄片', batch: '薄片20片 / φ30 mm', stage: '规格复核', progress: 68, delivery: '2026-07-22', target: '电导率 ≥8.0×10⁻⁴ S/cm', actual: '7.6×10⁻⁴ S/cm', match: '8/10项通过', value: '规格匹配 80%', status: '需改进', issue: '室温电导低5%', feedback: '厚度和致密度满足要求，界面阻抗及电导仍低于目标。', action: 'Ta水平0.55–0.65 mol DOE并复核锂补偿8%。', score: 80, confidence: 98, detail: '首批薄片几何与平整度达标，但离子传输指标不足，客户允许一次配方改进复送。', evidence: '样品LLZO-SH-050-A02 · EIS-08 20片 · 改进单CAPA-LLZO-07', accent: '#b37b28' },
      { key: 'aln-potting', code: 'CUS-ALN-C07', label: 'AlN/EP高导热灌封样', customer: '功率模块客户C', material: '双峰AlN/环氧灌封胶', batch: '500 g套装 / 8组', stage: '问题关闭', progress: 92, delivery: '2026-07-15', target: '导热 ≥4.5 W/mK / 黏度 ≤35 Pa·s', actual: '4.9 W/mK / 32 Pa·s', match: '9/10项通过', value: '规格匹配 90%', status: '待关闭', issue: '85°C储存后沉降', feedback: '初始性能达标，85°C/168 h后底部填料沉降超限。', action: '提高触变剂0.15 phr并调整双峰粒径比例。', score: 90, confidence: 98, detail: '客户装配试验通过，长期储存稳定性是唯一未关闭项。', evidence: '样品ALN-HTC-016 · Hot Disk HD-03 · 储存试验ST-85-168', accent: '#6f65a8' },
      { key: 'cfpeek-coupon', code: 'CUS-CFP-D03', label: 'CF/PEEK航空层合板试样', customer: '航空结构客户D', material: '[0/45/90]s CF/PEEK层合板', batch: '300×300 mm板 / 6块', stage: '送样准备', progress: 54, delivery: '2026-07-28', target: '孔隙率 ≤1.5% / ILSS ≥72 MPa', actual: '1.2% / 75 MPa', match: '7/8项通过', value: '规格匹配 88%', status: '待送样', issue: '冲击后压缩待外协', feedback: '客户要求补充CAI和二次热循环后的层间性能。', action: '绑定外协冲击试验和热循环试样编号。', score: 88, confidence: 97, detail: '基础力学和孔隙指标满足要求，缺少航空客户指定的冲击后压缩证据。', evidence: '批次CFP-L08 · CT孔隙报告 · 外协申请AP-260711-46', accent: '#3978b8' },
      { key: 'copper-paste', code: 'CUS-CU-E05', label: '低银烧结铜浆验证样', customer: '功率封装客户E', material: 'Cu-Ag 3 wt%烧结浆料', batch: '50 g针筒 / 10支', stage: '配方改进', progress: 61, delivery: '2026-08-02', target: '剪切 ≥35 MPa / 电阻率 ≤5 μΩ·cm', actual: '38 MPa / 4.6 μΩ·cm', match: '6/8项通过', value: '规格匹配 75%', status: '需复送', issue: '开放时间与印刷边缘', feedback: '烧结性能达标，但连续印刷2小时后边缘塌落。', action: '调整有机载体挥发窗口并降低触变恢复时间。', score: 75, confidence: 95, detail: '电性能和连接强度已达到目标，印刷工艺稳定性需要下一轮样品验证。', evidence: '样品CUAG-03-E05 · 印刷窗口PRT-12 · 失效图像SEM-071', accent: '#b74868' },
      { key: 'perovskite-film', code: 'CUS-PSC-F02', label: '钙钛矿阻隔封装膜', customer: '显示材料客户F', material: '无机/有机梯度阻隔膜', batch: 'A4膜片 / 30张', stage: '需求澄清', progress: 35, delivery: '待客户冻结', target: 'WVTR ≤1×10⁻⁵ g/m²·d', actual: '8×10⁻⁶ g/m²·d', match: '4/6项已确认', value: '规格匹配 67%', status: '规格待冻结', issue: '弯折寿命口径未统一', feedback: '阻隔性能满足，客户尚未冻结弯折半径和循环次数。', action: '提供R=3/5/10 mm三档寿命对照并确认判定口径。', score: 67, confidence: 92, detail: '基础阻隔数据可用，但需求边界尚不完整，不应提前锁定量产膜层结构。', evidence: '需求单REQ-PSC-F02 · MOCON报告 · 待确认条款2项', accent: '#2f8690' },
    ],
  },
  competitor: {
    label: '先进材料竞品基线与路线差距',
    items: [
      { key: 'llzo-tape', code: 'CMP-SSE-01', label: '竞品A·LLZO连续薄片', competitor: '海外固态电解质企业A', material: '40 μm Ta/Nb共掺LLZO', route: '流延 + 连续烧结', performance: '电导 9.2×10⁻⁴ S/cm', cost: '¥1,180/m²', certification: '客户A样通过', supply: '月产600 m²', value: '综合 91', status: '性能领先', gap: '薄片连续性和室温电导分别领先12%与21%。', recommendation: '优先攻关连续脱脂和锂挥发补偿，不复制受专利保护的共掺区间。', score: 91, confidence: 96, detail: '竞品采用连续流延与多层保护粉烧结，薄片平整度和电导均高于当前50 μm方案。', evidence: '样品逆向CMP-SSE-A-04 · XRD/EIS/截面SEM · FTO-LLZO-2607-03', accent: '#b74868' },
      { key: 'ncm-single', code: 'CMP-NCM-02', label: '竞品B·单晶NCM811', competitor: '正极材料企业B', material: '低残碱单晶NCM811', route: '单晶前驱体 + 磷酸盐包覆', performance: '100圈保持 94.6%', cost: '¥168/kg', certification: '车规验证中', supply: '年产2万吨', value: '综合 88', status: '循环领先', gap: '循环领先0.8%，但残碱和成本高于本方案。', recommendation: '保持Al₂O₃低成本包覆，追加高温储存和气体产率优势证据。', score: 88, confidence: 97, detail: '竞品循环略优，但表面残碱0.24 wt%且单位成本高6.3%。', evidence: '同条件5 Ah软包 · ICP/XPS · 供应报价Q-NCM-B-07', accent: '#6f65a8' },
      { key: 'aln-filler', code: 'CMP-TIM-03', label: '竞品C·球形AlN填料', competitor: '导热填料企业C', material: '球形AlN D50 18 μm', route: '等离子球化 + 氮化处理', performance: '复材导热 5.2 W/mK', cost: '¥286/kg', certification: '功率模块量产', supply: '交期45天', value: '综合 85', status: '导热领先', gap: '导热领先6%，但浆料黏度高18%且交期更长。', recommendation: '采用本地片状/球形双峰复配，以流变和交付稳定性形成差异。', score: 85, confidence: 96, detail: '球形度带来高导热网络，但高填充下黏度和进口交期是主要短板。', evidence: 'Hot Disk同条件测试 · 流变曲线 · 三家供方报价', accent: '#b37b28' },
      { key: 'cfpeek', code: 'CMP-CFP-04', label: '竞品D·航空CF/PEEK板', competitor: '航空复材企业D', material: 'APC-2级CF/PEEK层合板', route: '双带连续压机', performance: 'ILSS 78 MPa / 孔隙0.8%', cost: '¥1,420/kg', certification: '适航材料库', supply: '最小订单200 kg', value: '综合 87', status: '认证领先', gap: '材料库和CAI证据领先，成本高22%。', recommendation: '优先建立热循环/冲击证据包，利用短交期和成本进入非主承力场景。', score: 87, confidence: 95, detail: '竞品适航证据完整，当前路线在成本和定制小批交付上更有优势。', evidence: '公开材料库 / 逆向DSC与CT / 客户访谈3份', accent: '#3978b8' },
      { key: 'sulfide-film', code: 'CMP-SSE-05', label: '竞品E·硫化物干法膜', competitor: '头部电池企业E', material: 'LPSCl 35 μm自支撑膜', route: 'PTFE纤维化 + 辊压', performance: '电导 3.8 mS/cm', cost: '未公开', certification: '内部中试', supply: '未商业供货', value: '综合 82', status: '路线壁垒高', gap: '膜厚与电导领先，但专利重叠88%且尚无外部供货。', recommendation: '转向梯度纤维化和非PTFE粘结剂，先完成FTO与水氧窗口验证。', score: 82, confidence: 91, detail: '技术指标领先但商业可得性低，当前最大风险来自成膜专利边界。', evidence: '专利族9组 · 公开中试数据 · FTO-SSE-2607-05', accent: '#a93f5c' },
      { key: 'copper-paste', code: 'CMP-PKG-06', label: '竞品F·纳米银烧结膏', competitor: '封装材料企业F', material: '无压纳米银浆', route: '纳米银 + 低温烧结', performance: '剪切 48 MPa', cost: '¥8.6/g', certification: 'IGBT量产', supply: '交期21天', value: '综合 79', status: '成熟但昂贵', gap: '强度领先26%，材料成本为低银铜浆5.4倍。', recommendation: '坚持低银铜路线，以功率循环和抗氧化证据换取成本优势。', score: 79, confidence: 98, detail: '纳米银方案成熟可靠，但无法满足客户降本目标，适合作为性能上限基线。', evidence: '同条件烧结与剪切 · 功率循环500次 · 客户目标成本', accent: '#2f8690' },
    ],
  },
}

function commercialExplorerFor(module) {
  const profile = commercialExplorerProfiles[module.key]
  if (!profile) return null
  return {
    type: module.key,
    label: profile.label,
    items: profile.items,
  }
}

export function materialFamilyForModule(module) {
  const title = module.title
  if (title.includes('电池')) return '电池材料 / 固态电解质 / 正负极'
  if (title.includes('半导体')) return '半导体关键材料'
  if (title.includes('复合') || title.includes('导热')) return '石墨烯导热复合材料'
  if (title.includes('陶瓷') || title.includes('烧结')) return '功能陶瓷材料'
  if (title.includes('碳')) return '低碳新材料与绿色工艺'
  return '先进新材料研发体系'
}

function metricNumber(metric, fallback) {
  const match = String(metric).match(/[\d.]+/)
  if (!match) return fallback
  return Number.parseFloat(match[0])
}

function normalizeSeries(values) {
  const max = Math.max(...values, 1)
  return values.map((value) => Math.max(8, Math.round((value / max) * 100)))
}

function withTrendAxes(panels) {
  return panels.map((panel) => {
    const values = [...panel.series, ...(panel.compareSeries || [])].map((item) => item.value)
    const max = Math.max(...values, 1)
    const step = Math.max(10, Math.ceil(max / 40) * 10)

    return {
      ...panel,
      xAxis: panel.series.map((item) => item.label),
      yAxis: [0, step, step * 2, step * 3, step * 4],
    }
  })
}

function baseChartSeries(module) {
  const rawValues = module.metrics.map((metric, index) => metricNumber(metric, 24 + index * 18))
  const normalized = normalizeSeries(rawValues)
  return module.metrics.map((metric, index) => ({
    label: metric.replace(/\s+[\d.]+.*$/, ''),
    value: rawValues[index],
    display: metric,
    percent: normalized[index],
  }))
}

function categoryLine(module) {
  const seed = module.index * 7
  return [1, 2, 3, 4, 5, 6].map((month, index) => ({
    label: `${month}月`,
    value: 42 + ((seed + index * 11) % 48),
  }))
}

function createFlow(labels, module) {
  return labels.map((label, index) => ({
    no: String(index + 1).padStart(2, '0'),
    title: label,
    text: `${module.title}：${module.metrics[index % module.metrics.length]}，${module.focus}`,
  }))
}

function createTemplateCards(module) {
  return module.metrics.map((metric, index) => ({
    label: ['主指标', '复核项', 'AI建议'][index],
    value: metric,
    tone: ['cyan', 'amber', 'violet'][index],
  }))
}

function createAiWorkflowVisual(module) {
  return {
    type: 'ai-workflow',
    title: `${module.title}智能协同`,
    fields: [
      { label: '材料对象', value: materialFamilyForModule(module) },
      { label: '意图识别', value: createAiHints(module)[0] },
      { label: '结构化字段', value: module.metrics.join(' / ') },
    ],
    flow: createFlow(['对话输入', '工具识别', '字段写入', '结果复核'], module),
    tools: ['material-parser', createAiPreview(module).tool, 'record-writer', 'risk-checker'],
    resultCards: createTemplateCards(module),
  }
}

function createProjectBoardVisual(module) {
  return {
    type: 'project-board',
    title: `${module.title}阶段看板`,
    lanes: ['概念验证', '小试推进', '中试放大', '客户验证'].map((lane, index) => ({
      name: lane,
      count: 3 + ((module.index + index) % 7),
      accent: ['#22d3ee', '#3b82f6', '#f59e0b', '#ec4899'][index],
      cards: createRows(module).map((row, rowIndex) => ({
        title: `${lane}${rowIndex + 1}`,
        desc: row.material,
        result: module.metrics[(index + rowIndex) % module.metrics.length],
      })),
    })),
  }
}

function createDataConsoleVisual(module) {
  return {
    type: 'data-console',
    title: `${module.title}数据台账`,
    records: createRows(module).map((row, index) => ({
      code: `MAT-${module.index}${index + 1}0${index + 3}`,
      name: row.name,
      material: row.material,
      stage: row.stage,
      result: row.result,
    })),
    route: createFlow(['样品登记', '批次流转', '测试绑定', '数据归档'], module),
    audits: [
      { label: '完整性', value: 92 - (module.index % 9) },
      { label: '一致性', value: 86 + (module.index % 8) },
      { label: '可追溯', value: 90 - (module.index % 6) },
    ],
  }
}

function createProcessMapVisual(module) {
  return {
    type: 'process-map',
    title: `${module.title}工艺窗口`,
    parameters: [
      { label: '温度窗口', value: `${420 + module.index}C`, range: 78 },
      { label: '时间窗口', value: `${8 + (module.index % 5)}h`, range: 62 },
      { label: '压力/气氛', value: 'Ar/N2', range: 54 },
      { label: '良率预测', value: `${74 + (module.index % 18)}%`, range: 86 },
    ],
    stages: createFlow(['实验设计', '批次执行', '偏差分析', '窗口固化'], module),
  }
}

function createAnalysisConsoleVisual(module) {
  return {
    type: 'analysis-console',
    title: `${module.title}测试判读`,
    trend: categoryLine(module),
    thresholds: [
      { label: '目标线', value: module.metrics[0], status: '达标判断' },
      { label: '异常点', value: module.metrics[1], status: '复测队列' },
      { label: '可靠性', value: module.metrics[2], status: '模型校准' },
    ],
    specimens: createRows(module),
  }
}

function createNetworkConsoleVisual(module) {
  return {
    type: 'network-console',
    title: `${module.title}关联网络`,
    nodes: [
      { label: module.title, level: 'core' },
      { label: '材料体系', level: 'strong' },
      { label: '结构特征', level: 'normal' },
      { label: '工艺路线', level: 'normal' },
      { label: '性能指标', level: 'strong' },
      { label: '应用场景', level: 'normal' },
      { label: '知识证据', level: 'alert' },
    ],
    insights: createTemplateCards(module),
  }
}

function createOperationsConsoleVisual(module) {
  return {
    type: 'operations-console',
    title: `${module.title}协同运营`,
    queues: createFlow(['需求接收', '资源协调', '风险处置', '闭环交付'], module),
    cards: createTemplateCards(module),
    gauges: [
      { label: '响应', value: 78 + (module.index % 16) },
      { label: '吞吐', value: 64 + (module.index % 22) },
      { label: '风险', value: 26 + (module.index % 18) },
    ],
  }
}

function createLabConsoleVisual(module) {
  return {
    type: 'lab-console',
    title: `${module.title}实验资源台`,
    resources: [
      { label: '设备占用', value: module.metrics[0], percent: 82 },
      { label: '安全预警', value: module.metrics[1], percent: 58 },
      { label: '排程冲突', value: module.metrics[2], percent: 46 },
    ],
    schedule: createFlow(['预约申请', '安全校验', '实验执行', '释放归还'], module),
  }
}

const materialAiWorkspace = {
  intents: [
    {
      key: 'gate',
      label: '阶段门判定',
      description: '核对指标、证据成熟度和未决问题，形成放行边界。',
      moduleKey: 'stage-review',
      moduleLabel: '材料阶段门评审',
      tools: ['读取项目门禁', '核验证据成熟度', '生成放行草稿'],
    },
    {
      key: 'formula',
      label: '配方偏差归因',
      description: '对齐配方版本、批次参数和结构性能偏差。',
      moduleKey: 'formula-optimization',
      moduleLabel: '配方智能优化',
      tools: ['对齐配方版本', '检索批次偏差', '生成DOE建议'],
    },
    {
      key: 'experiment',
      label: '实验方案补强',
      description: '围绕证据缺口生成最小实验集和样品编码。',
      moduleKey: 'experiment-plan',
      moduleLabel: 'AI实验方案生成',
      tools: ['读取设备时隙', '生成实验矩阵', '绑定样品编码'],
    },
    {
      key: 'risk',
      label: '风险闭环',
      description: '识别材料风险传播链，明确责任动作和关闭证据。',
      moduleKey: 'risk-alert',
      moduleLabel: '材料研发风险预警',
      tools: ['识别传播链', '计算风险等级', '生成关闭动作'],
    },
  ],
  contexts: [
    {
      key: 'llzo',
      code: 'MAT-LLZO-042',
      title: 'Ta-LLZO V3.2薄片',
      project: 'BGT-LLZO-2026',
      family: '固态电解质',
      stage: '中试准入',
      owner: '周工',
      target: '离子电导率≥0.90 mS/cm / 厚度50μm',
      readiness: 84,
      evidence: 'EVI-LLZO-118',
      evidenceStatus: '待复测',
      signals: [
        { label: '离子电导率', value: '0.82 mS/cm', limit: '≥0.90', status: '偏离' },
        { label: '相对密度', value: '97.6%', limit: '≥97%', status: '达标' },
        { label: '界面ASR', value: '31 Ω·cm²', limit: '≤28', status: '关注' },
      ],
      decisions: {
        gate: { verdict: '条件放行', confidence: 89, summary: '致密度已满足中试基线，但离子电导率与界面ASR仍需复测确认。', finding: '烧结致密化有效，电导偏差集中在薄片界面。', risk: '直接放行会把界面阻抗风险传入中试装配。', action: '复测3片并补齐EIS温度扫描，结果达标后自动转放行。' },
        formula: { verdict: '调整掺杂与热程', confidence: 86, summary: 'Ta掺杂量保持0.6 mol%，优先收窄烧结保温窗口。', finding: 'V3.2批次密度稳定，偏差更可能来自晶界与表面处理。', risk: '继续提高Ta含量可能放大第二相并增加原料成本。', action: '以1160/1180℃和4/6h组成四组最小DOE。' },
        experiment: { verdict: '补做界面验证集', confidence: 92, summary: '新增3片薄片复测、2组对称电池和1组截面SEM即可关闭缺口。', finding: '现有体相证据充分，缺口主要位于薄片界面。', risk: '重复全量材料实验会占用SPS和EIS时隙。', action: '锁定SPS-02与EIS-04时隙并生成LLZO-V32-R01~R06样品码。' },
        risk: { verdict: '保留红色风险', confidence: 88, summary: '界面ASR未达到关闭阈值，风险继续阻塞中试正式放行。', finding: '风险由薄片表面状态传播至锂对称电池装配。', risk: '若直接进入中试，批量装配后返工成本将显著增加。', action: '周工负责复测，7月15日前提交EIS与截面证据。' },
      },
    },
    {
      key: 'ncm811',
      code: 'MAT-NCM-087',
      title: 'NCM811-PC-024包覆粉',
      project: 'BGT-NCM90-2026',
      family: '高镍正极',
      stage: '客户B样',
      owner: '陈工',
      target: '0.5C≥200 mAh/g / 300周保持率≥90%',
      readiness: 92,
      evidence: 'EVI-NCM-226',
      evidenceStatus: '已复核',
      signals: [
        { label: '0.5C容量', value: '203 mAh/g', limit: '≥200', status: '达标' },
        { label: '300周保持率', value: '89.4%', limit: '≥90%', status: '临界' },
        { label: '残碱', value: '0.18%', limit: '≤0.20%', status: '达标' },
      ],
      decisions: {
        gate: { verdict: '放行客户B样', confidence: 93, summary: '容量与残碱达标，循环保持率偏差在客户验证容差内。', finding: '包覆路线已稳定改善首效和残碱。', risk: '高温循环仍可能放大0.6个百分点的保持率差距。', action: '放行5Ah B样，同时附带45℃循环跟踪条件。' },
        formula: { verdict: '维持包覆量', confidence: 90, summary: '保持0.8 wt%包覆量，不在客户批次前变更主配方。', finding: '当前偏差来自长循环阶段，不支持立即调整主体成分。', risk: '配方变更会破坏客户样与前序验证的一致性。', action: '仅优化二次烧结氧分压，并保留原配方版本。' },
        experiment: { verdict: '追加高温循环', confidence: 91, summary: '补充45℃ 1C循环与拆解后截面分析，验证包覆层稳定性。', finding: '常温证据已足够，缺口集中在高温寿命。', risk: '全套复测会推迟客户交付窗口。', action: '生成NCM-PC024-HT01~HT04并并行预约电化学站。' },
        risk: { verdict: '黄色跟踪', confidence: 87, summary: '循环保持率临界但不阻塞送样，转为客户验证期跟踪风险。', finding: '当前没有安全或残碱红线风险。', risk: '高温工况下保持率可能继续下降。', action: '陈工每50周回写一次循环节点，低于88.5%触发配方复盘。' },
      },
    },
    {
      key: 'cfpeek',
      code: 'MAT-CFPEEK-031',
      title: 'CF/PEEK热压层合板',
      project: 'BGT-CFPEEK-2026',
      family: '高性能复合材料',
      stage: '中试放大',
      owner: '赵工',
      target: '孔隙率≤1.0% / 0°拉伸≥1900MPa',
      readiness: 76,
      evidence: 'EVI-CFP-074',
      evidenceStatus: '待补证',
      signals: [
        { label: '孔隙率', value: '1.4%', limit: '≤1.0%', status: '偏离' },
        { label: '0°拉伸', value: '1980MPa', limit: '≥1900', status: '达标' },
        { label: '结晶度', value: '34%', limit: '32~36%', status: '达标' },
      ],
      decisions: {
        gate: { verdict: '暂缓工艺冻结', confidence: 91, summary: '强度与结晶度达标，但孔隙率不满足中试冻结门槛。', finding: '材料本体性能稳定，缺口来自热压排气与铺层含气。', risk: '冻结当前窗口会固化批量孔隙缺陷。', action: '完成两轮排气窗口验证后重新提交阶段门。' },
        formula: { verdict: '不改材料配方', confidence: 88, summary: '维持树脂与纤维体系，优先调整预浸料含胶与热压程序。', finding: '拉伸强度证明界面体系有效，孔隙问题偏工艺侧。', risk: '盲目提高树脂含量会降低纤维体积分数。', action: '对照含胶34/36%与两段真空排气，不变更树脂牌号。' },
        experiment: { verdict: '生成排气窗口DOE', confidence: 94, summary: '以含胶量、预压温度和真空保持时间形成8组正交实验。', finding: '现有证据可直接缩小到热压排气变量。', risk: '设备升温一致性会干扰孔隙率归因。', action: '绑定热压机HP-03并生成CFP-VAC-01~08批次。' },
        risk: { verdict: '阻塞中试冻结', confidence: 92, summary: '孔隙率超限0.4个百分点，保持工艺风险为红色。', finding: '缺陷会传播到疲劳寿命和客户超声验收。', risk: '放大后返工与报废成本预计增加18%。', action: '赵工关闭排气DOE和CT孔隙证据后再申请冻结。' },
      },
    },
  ],
  runs: [
    { id: 'AI-RUN-0712-18', contextKey: 'ncm811', intentKey: 'gate', verdict: '放行客户B样', owner: '陈工', time: '12:18', status: '已写回' },
    { id: 'AI-RUN-0712-16', contextKey: 'llzo', intentKey: 'experiment', verdict: '补做界面验证集', owner: '周工', time: '11:42', status: '待复核' },
    { id: 'AI-RUN-0712-13', contextKey: 'cfpeek', intentKey: 'risk', verdict: '阻塞中试冻结', owner: '赵工', time: '10:26', status: '已派发' },
    { id: 'AI-RUN-0711-39', contextKey: 'llzo', intentKey: 'formula', verdict: '调整掺杂与热程', owner: '周工', time: '17:36', status: '已写回' },
    { id: 'AI-RUN-0711-34', contextKey: 'ncm811', intentKey: 'risk', verdict: '黄色跟踪', owner: '陈工', time: '16:08', status: '已关闭' },
  ],
}

const materialFormWorkspace = {
  sources: [
    {
      key: 'llzo-eln',
      kind: '电子实验记录',
      code: 'ELN-LLZO-0712',
      title: 'Ta-LLZO V3.2烧结与EIS记录',
      material: 'Ta-LLZO V3.2薄片',
      materialCode: 'MAT-LLZO-042',
      project: 'BGT-LLZO-2026',
      batch: 'LLZO-SIN-071',
      evidence: 'EVI-LLZO-118',
      owner: '周工',
      target: '实验批次记录',
      targetModule: 'batch-records',
      readiness: 86,
      excerpt: 'Ta掺杂量0.6 mol%，粉体经1150℃预烧后在1180℃保温5 h。薄片厚度50 μm，25℃离子电导率0.82 mS/cm，相对密度97.6%。',
      fields: [
        { key: 'formula', label: '配方版本', value: 'Ta-LLZO-0.6 V3.2', source: '实验标题与配方引用', target: '材料配方主数据', confidence: 98, status: 'ready', candidates: ['V3.2', 'V3.1'] },
        { key: 'batch', label: '烧结批次', value: 'LLZO-SIN-071', source: '批次页眉', target: '实验批次记录', confidence: 99, status: 'ready', candidates: ['LLZO-SIN-071'] },
        { key: 'temperature', label: '烧结温度', value: '1180 ℃', source: '热程段落', target: '工艺参数窗口', confidence: 96, status: 'ready', candidates: ['1180 ℃', '1150 ℃'] },
        { key: 'conductivity', label: '离子电导率', value: '0.82 mS/cm', source: 'EIS结果表', target: '性能测试结果', confidence: 94, status: 'review', candidates: ['0.82 mS/cm', '0.86 mS/cm'] },
        { key: 'density', label: '相对密度', value: '97.6%', source: '阿基米德法记录', target: '性能测试结果', confidence: 97, status: 'ready', candidates: ['97.6%'] },
        { key: 'operator', label: '实验责任人', value: '周工', source: '电子签名', target: '批次责任人', confidence: 100, status: 'ready', candidates: ['周工'] },
      ],
    },
    {
      key: 'ncm-customer',
      kind: '客户送样单',
      code: 'CS-NCM-024-B',
      title: 'NCM811-PC-024客户B样申请',
      material: 'NCM811-PC-024包覆粉',
      materialCode: 'MAT-NCM-087',
      project: 'BGT-NCM90-2026',
      batch: 'NCM-PC-024',
      evidence: 'EVI-NCM-226',
      owner: '陈工',
      target: '客户样品管理',
      targetModule: 'customer-samples',
      readiness: 91,
      excerpt: '客户B样5 kg，0.5C容量不低于200 mAh/g，残碱不高于0.20 wt%。申请7月16日前完成放行，循环保持率沿用300周节点。',
      fields: [
        { key: 'material', label: '材料牌号', value: 'NCM811-PC-024', source: '送样标题', target: '客户样品主档', confidence: 99, status: 'ready', candidates: ['NCM811-PC-024'] },
        { key: 'quantity', label: '送样数量', value: '5 kg', source: '需求正文', target: '样品数量', confidence: 98, status: 'ready', candidates: ['5 kg'] },
        { key: 'capacity', label: '0.5C容量', value: '≥200 mAh/g', source: '客户规格条款', target: '验收规格', confidence: 97, status: 'ready', candidates: ['≥200 mAh/g'] },
        { key: 'alkali', label: '表面残碱', value: '≤0.20 wt%', source: '客户规格条款', target: '验收规格', confidence: 95, status: 'ready', candidates: ['≤0.20 wt%', '≤0.25 wt%'] },
        { key: 'retention', label: '循环保持率', value: '300周节点', source: '历史规格引用', target: '验收规格', confidence: 78, status: 'review', candidates: ['300周≥90%', '沿用客户A样'] },
        { key: 'deadline', label: '计划交付日', value: '2026-07-16', source: '交付要求', target: '送样计划', confidence: 99, status: 'ready', candidates: ['2026-07-16'] },
      ],
    },
    {
      key: 'cfpeek-report',
      kind: '测试报告',
      code: 'TR-CFP-074',
      title: 'CF/PEEK热压层合板孔隙与力学报告',
      material: 'CF/PEEK热压层合板',
      materialCode: 'MAT-CFPEEK-031',
      project: 'BGT-CFPEEK-2026',
      batch: 'CFP-LAM-008',
      evidence: 'EVI-CFP-074',
      owner: '赵工',
      target: '性能测试管理',
      targetModule: 'property-tests',
      readiness: 74,
      excerpt: '0°拉伸强度1980 MPa，孔隙率1.4%，结晶度34%。报告未填写热压机编号；CT与金相孔隙率结果存在0.2个百分点差异。',
      fields: [
        { key: 'sample', label: '样品批次', value: 'CFP-LAM-008', source: '报告页眉', target: '测试样品', confidence: 99, status: 'ready', candidates: ['CFP-LAM-008'] },
        { key: 'tensile', label: '0°拉伸强度', value: '1980 MPa', source: '力学结果表', target: '力学性能', confidence: 97, status: 'ready', candidates: ['1980 MPa'] },
        { key: 'void', label: '孔隙率', value: '1.4%', source: 'CT与金相结果', target: '结构表征', confidence: 72, status: 'review', candidates: ['CT 1.4%', '金相 1.2%'] },
        { key: 'crystal', label: '结晶度', value: '34%', source: 'DSC结果表', target: '热学性能', confidence: 95, status: 'ready', candidates: ['34%'] },
        { key: 'press', label: '热压设备', value: '待补录', source: '报告未识别', target: '工艺设备', confidence: 0, status: 'missing', candidates: [] },
        { key: 'evidence', label: '证据编号', value: 'EVI-CFP-074', source: '报告归档信息', target: '研发证据链', confidence: 100, status: 'ready', candidates: ['EVI-CFP-074'] },
      ],
    },
  ],
}

const specializedProfiles = {
  'ai-assistant': { kind: 'command', layout: 'ai-command', steps: ['需求解析', '工具选择', '知识检索', '指令回写'] },
  'ai-form-fill': { kind: 'form', layout: 'form-autofill', steps: ['语义抽取', '字段匹配', '缺项提醒', '表单写入'] },
  'material-comparison': { kind: 'compare', layout: 'material-compare', steps: ['候选导入', '维度归一', '权重评分', '推荐输出'] },
  'formula-optimization': { kind: 'radar', layout: 'formula-radar', steps: ['目标约束', 'DOE组合', '收敛预测', '配方建议'] },
  'experiment-plan': { kind: 'plate', layout: 'experiment-plate', steps: ['变量设定', '样品编码', '测试排程', '方案生成'] },
  'project-portfolio': { kind: 'portfolio', layout: 'portfolio-map', steps: ['方向筛选', 'TRL评估', '资源分配', '组合复盘'] },
  'project-initiation': { kind: 'gate', layout: 'initiation-gate', steps: ['痛点录入', '指标校验', '价值评分', '立项结论'] },
  'stage-review': { kind: 'gate', layout: 'stage-gate', steps: ['资料核验', '门禁评分', '专家意见', '放行决策'] },
  'task-kanban': { kind: 'kanban', layout: 'task-kanban', steps: ['任务拆分', '责任分派', '异常处理', '完成归档'] },
  'risk-alert': { kind: 'risk', layout: 'risk-quadrant', steps: ['风险识别', '等级判定', '责任闭环', '预警沉淀'] },
  budget: { kind: 'budget', layout: 'budget-flow', steps: ['预算拆解', '费用归集', '超支预警', '节省复盘'] },
  'material-library': { kind: 'formula', layout: 'formula-library', steps: ['配方登记', '组分维护', '版本固化', '知识标签'] },
  'sample-tracking': { kind: 'timeline', layout: 'sample-timeline', steps: ['样品制备', '封样流转', '测试留样', '报废归档'] },
  'batch-records': { kind: 'ledger', layout: 'batch-ledger', steps: ['批次登记', '环境记录', '操作签名', '复现实验'] },
  'property-tests': { kind: 'test-ledger', layout: 'property-test-ledger', steps: ['样品接收', '项目绑定', '复测校验', '报告归档'] },
  characterization: { kind: 'spectrum', layout: 'characterization-spectrum', steps: ['图谱导入', '峰位识别', '缺陷预警', 'AI解析'] },
  'process-parameters': { kind: 'parameter', layout: 'process-window', steps: ['窗口录入', '偏移检查', '参数固化', '批次引用'] },
  'lab-notebook': { kind: 'notebook', layout: 'lab-notebook', steps: ['过程记录', '图片绑定', '签名确认', '实验复盘'] },
  'data-quality': { kind: 'quality', layout: 'quality-rules', steps: ['字段扫描', '单位校验', '重复检测', '规则修复'] },
  'data-import': { kind: 'import', layout: 'import-mapping', steps: ['文件解析', '字段映射', '样品绑定', '导入复核'] },
  'data-export': { kind: 'export', layout: 'export-package', steps: ['范围选择', '资料打包', '加密校验', '审计留痕'] },
  'doe-design': { kind: 'matrix', layout: 'doe-matrix', steps: ['因子选择', '水平配置', '矩阵生成', '实验锁定'] },
  'high-throughput': { kind: 'plate', layout: 'screening-plate', steps: ['矩阵铺板', '阈值筛选', '命中复核', '候选入库'] },
  'simulation-tasks': { kind: 'queue', layout: 'compute-queue', steps: ['模型提交', '队列调度', '结果回收', '实验映射'] },
  'scale-up': { kind: 'scale', layout: 'scale-up-flow', steps: ['小试基线', '设备适配', '放大验证', '工艺冻结'] },
  'pilot-batches': { kind: 'pilot', layout: 'pilot-batch', steps: ['批次计划', '中试执行', '客户送样', '异常关闭'] },
  'thermal-window': { kind: 'thermal-window', layout: 'thermal-window', steps: ['升温曲线', '保温窗口', '晶相判断', '工艺建议'] },
  'coating-process': { kind: 'coating', layout: 'coating-film', steps: ['浆料参数', '涂布间隙', '干燥曲线', '膜厚复核'] },
  'printing-parameters': { kind: 'printing', layout: 'printing-3d', steps: ['粉末粒径', '激光功率', '扫描速度', '成形缺陷'] },
  'particle-size': { kind: 'distribution', layout: 'particle-distribution', steps: ['D10/D50/D90', '团聚识别', '批间对比', '筛分建议'] },
  electrochemical: { kind: 'cycle', layout: 'electrochemical-cycle', steps: ['容量判读', '倍率评估', 'EIS分析', '寿命预测'] },
  mechanical: { kind: 'curve', layout: 'stress-strain', steps: ['拉伸记录', '屈服判断', '疲劳对比', '失效关联'] },
  thermal: { kind: 'thermal', layout: 'thermal-profile', steps: ['Tg/Tm判读', '热稳定', '残重分析', '窗口推荐'] },
  optical: { kind: 'spectrum', layout: 'optical-spectrum', steps: ['透过率', '雾度', '折射率', '寿命评估'] },
  reliability: { kind: 'reliability', layout: 'reliability-grid', steps: ['环境应力', '失效判定', '寿命外推', '通过归档'] },
  'failure-analysis': { kind: 'fishbone', layout: 'failure-rootcause', steps: ['现象录入', '根因假设', '验证实验', '纠正措施'] },
  'battery-materials': { kind: 'topic', layout: 'battery-topic', steps: ['体系拆解', '正负极关联', '电解质匹配', '软包验证'] },
  semiconductor: { kind: 'wafer', layout: 'semiconductor-topic', steps: ['洁净等级', '杂质控制', '前驱体批次', '封装验证'] },
  polymer: { kind: 'polymer', layout: 'polymer-topic', steps: ['单体记录', '分子量分布', '流变窗口', '改性建议'] },
  alloy: { kind: 'phase', layout: 'alloy-topic', steps: ['成分牌号', '相图校验', '热处理路线', '力学验证'] },
  ceramic: { kind: 'sinter', layout: 'ceramic-topic', steps: ['粉体制备', '成型压力', '烧结曲线', '介电性能'] },
  nanomaterial: { kind: 'nano', layout: 'nano-topic', steps: ['粒径分散', '表面修饰', '团聚风险', '安全评估'] },
  composite: { kind: 'layer', layout: 'composite-topic', steps: ['基体选择', '增强体界面', '铺层结构', '缺陷复核'] },
  biomaterial: { kind: 'bio', layout: 'bio-topic', steps: ['相容性', '降解速率', '灭菌验证', '合规约束'] },
  catalyst: { kind: 'catalyst', layout: 'catalyst-topic', steps: ['活性组分', '载体筛选', '转化率', '循环稳定'] },
  literature: { kind: 'knowledge', layout: 'literature-mining', steps: ['文献采集', '性能抽取', '热点聚类', '课题关联'] },
  'patent-risk': { kind: 'ip-risk', layout: 'patent-wall', steps: ['专利检索', '权利要求拆解', '壁垒判断', '规避建议'] },
  standards: { kind: 'standard', layout: 'standard-map', steps: ['标准登记', '过期预警', '客户规格', '试验映射'] },
  'knowledge-graph': { kind: 'network', layout: 'knowledge-graph', steps: ['实体抽取', '关系构建', '推理路径', '证据回链'] },
  achievement: { kind: 'archive', layout: 'achievement-vault', steps: ['成果登记', '资料补齐', '转化评估', '归档留痕'] },
  'customer-samples': { kind: 'customer', layout: 'customer-sample', steps: ['需求接收', '样品交付', '反馈关闭', '改进追踪'] },
  competitor: { kind: 'benchmark', layout: 'competitor-benchmark', steps: ['竞品采集', '性能对标', '短板识别', '路线建议'] },
  'cost-supply': { kind: 'supply', layout: 'supply-cost', steps: ['BOM拆解', '价格波动', '供应风险', '降本机会'] },
  'carbon-footprint': { kind: 'carbon', layout: 'carbon-footprint', steps: ['边界设定', '排放归集', '降碳方案', '报告输出'] },
  'equipment-booking': { kind: 'resource', layout: 'equipment-calendar', steps: ['预约申请', '冲突检测', '排程锁定', '设备释放'] },
  'reagent-safety': { kind: 'safety', layout: 'reagent-safety', steps: ['MSDS绑定', '库存预警', '领用审批', '安全培训'] },
  'approval-flow': { kind: 'approval', layout: 'approval-flow', steps: ['流程发起', '节点审批', '异常退回', '审计归档'] },
  roles: { kind: 'roles', layout: 'role-permission', steps: ['角色维护', '字段授权', '敏感控制', '权限复核'] },
  'system-log': { kind: 'audit', layout: 'system-audit', steps: ['日志采集', '行为筛选', '异常定位', '审计导出'] },
  'report-center': { kind: 'report', layout: 'report-center', steps: ['指标订阅', '报表生成', '消息分发', '沉淀复盘'] },
}

const specializedKinds = [
  'command',
  'form',
  'compare',
  'radar',
  'plate',
  'portfolio',
  'gate',
  'kanban',
  'risk',
  'budget',
  'formula',
  'timeline',
  'ledger',
  'test-ledger',
  'spectrum',
  'parameter',
  'notebook',
  'quality',
  'import',
  'export',
  'matrix',
  'queue',
  'scale',
  'pilot',
  'thermal-window',
  'coating',
  'printing',
  'distribution',
  'cycle',
  'curve',
  'thermal',
  'reliability',
  'fishbone',
  'topic',
  'network',
  'resource',
]

function fallbackSpecializedProfile(module) {
  const kind = specializedKinds[module.index % specializedKinds.length]
  return {
    kind,
    layout: `${kind}-${module.key}`,
    steps: ['数据录入', '智能分析', '复核确认', '结果归档'],
  }
}

function createSpecializedVisual(module) {
  const profile = specializedProfiles[module.key] || fallbackSpecializedProfile(module)
  const semantics = materialSemanticsFor(module, { type: 'specialized', mainKind: profile.kind })
  const rows = createRows(module)
  const series = baseChartSeries(module)
  const trend = categoryLine(module)
  const accents = ['#22c1b8', '#3b82f6', '#f59e0b', '#c24170']

  return enrichMaterialVisualModel({
    type: 'specialized',
    signature: module.key,
    layout: profile.layout,
    mainKind: profile.kind,
    title: `${module.title} · ${semantics.view}`,
    subtitle: module.focus,
    topicExplorer: materialTopicExplorerFor(module),
    analysisExplorer: analysisExplorerFor(module),
    projectExplorer: projectExplorerFor(module),
    dataExplorer: materialDataExplorerFor(module),
    knowledgeExplorer: knowledgeExplorerFor(module),
    labExplorer: labExplorerFor(module),
    governanceExplorer: governanceExplorerFor(module),
    commercialExplorer: commercialExplorerFor(module),
    aiWorkspace: module.key === 'ai-assistant' ? materialAiWorkspace : null,
    formWorkspace: module.key === 'ai-form-fill' ? materialFormWorkspace : null,
    metrics: module.metrics.map((metric, index) => ({
      label: semantics.metrics[index],
      value: metric,
      accent: accents[index],
    })),
    series,
    trend,
    records: rows.map((row, index) => ({
      code: `NM-${String(module.index).padStart(2, '0')}-${index + 1}`,
      title: row.name,
      material: row.material,
      stage: row.stage,
      result: row.result,
      score: 58 + ((module.index * 9 + index * 13) % 38),
    })),
    steps: createFlow(profile.steps, module),
    matrix: Array.from({ length: 9 }, (_, index) => ({
      label: semantics.dimensions[index],
      value: 28 + ((module.index * 11 + index * 7) % 70),
    })),
    lanes: profile.steps.map((step, index) => ({
      name: step,
      value: 3 + ((module.index + index * 2) % 8),
      accent: accents[index % accents.length],
      text: module.metrics[index % module.metrics.length],
    })),
    nodes: [
      module.title,
      materialFamilyForModule(module),
      module.metrics[0],
      module.metrics[1],
      module.metrics[2],
      profile.steps[0],
      profile.steps[profile.steps.length - 1],
    ],
  }, module)
}

export function createVisualModel(module) {
  if (module.key === 'overview-workbench') {
    return {
      type: 'workbench',
      title: '总览工作台',
      subtitle: '围绕研发总览的筛选、记录、AI指令和复核操作',
    }
  }

  if (module.key === 'overview') {
    return {
      type: 'dashboard',
      title: '新材料研发项目智能驾驶舱',
      subtitle: '项目组合、里程碑门禁、实验资源、风险闭环与AI决策集中协同',
      perspectives: [
        {
          key: 'portfolio',
          label: '项目组合',
          scope: '项目组合全局健康度',
        },
        {
          key: 'milestone',
          label: '里程碑',
          scope: '研发计划与阶段门执行',
          hero: {
            title: '里程碑按期率',
            value: '84%',
            unit: '71 / 84 个节点按期完成',
            rate: '+6.0%',
            caption: '计划基线 / 关键路径 / 阶段门 / 交付物智能追踪',
            moduleKey: 'milestone-gantt',
            moduleLabel: '项目里程碑甘特图',
            actionLabel: '查看里程碑计划',
          },
          orbitCards: [
            { title: '需求立项', value: '92%', rate: '11 / 12', status: '1项待补技术目标', moduleKey: 'project-initiation', moduleLabel: '新材料立项评审', actionLabel: '查看立项节点' },
            { title: '配方冻结', value: '81%', rate: '13 / 16', status: '3项等待配方复核', moduleKey: 'material-library', moduleLabel: '材料配方库', actionLabel: '查看配方门禁' },
            { title: '性能验证', value: '74%', rate: '14 / 19', status: '5项待复测验证', moduleKey: 'property-tests', moduleLabel: '性能测试管理', actionLabel: '查看验证节点' },
            { title: '阶段门评审', value: '88%', rate: '14 / 16', status: '2项阶段门阻塞', moduleKey: 'stage-review', moduleLabel: '材料阶段门评审', actionLabel: '处理阶段门' },
          ],
          kpis: [
            { label: '本周到期', value: '12', trend: '+3', status: '交付节点', detail: '本周共有12个里程碑到期，覆盖配方冻结、测试报告和中试评审。', moduleKey: 'milestone-gantt', moduleLabel: '项目里程碑甘特图', actionLabel: '查看本周节点' },
            { label: '按期完成', value: '9', trend: '+2', status: '进度稳定', detail: '9个到期节点已按计划完成并绑定交付证据。', moduleKey: 'milestone-gantt', moduleLabel: '项目里程碑甘特图', actionLabel: '查看完成节点' },
            { label: '逾期节点', value: '2', trend: '-1', status: '需要协调', detail: '2个节点因设备排队和复测结论未回写产生延期。', moduleKey: 'task-kanban', moduleLabel: '材料研发任务看板', actionLabel: '协调逾期任务' },
            { label: '待评审', value: '4', trend: '+1', status: '阶段门决策', detail: '4个项目等待技术、成本和风险联合评审。', moduleKey: 'stage-review', moduleLabel: '材料阶段门评审', actionLabel: '进入阶段评审' },
            { label: 'AI追踪', value: '18', trend: '+6', status: '智能催办', detail: 'AI已识别18项依赖关系并生成责任人催办建议。', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手', actionLabel: '查看AI追踪' },
            { label: '关键路径', value: '3', trend: '0', status: '持续监控', detail: '3条关键路径涉及高镍正极、LLZO和先进封装胶项目。', moduleKey: 'milestone-gantt', moduleLabel: '项目里程碑甘特图', actionLabel: '分析关键路径' },
          ],
        },
        {
          key: 'risk',
          label: '风险闭环',
          scope: '项目风险识别与责任闭环',
          hero: {
            title: '风险闭环率',
            value: '76%',
            unit: '16 / 21 项风险已关闭',
            rate: '+9.0%',
            caption: '性能偏离 / 工艺窗口 / 供应安全 / 资源冲突智能研判',
            moduleKey: 'risk-alert',
            moduleLabel: '材料研发风险预警',
            actionLabel: '进入风险闭环',
          },
          orbitCards: [
            { title: '性能偏离', value: '2项', rate: '高风险', status: '循环寿命和界面阻抗待复测', moduleKey: 'property-tests', moduleLabel: '性能测试管理', actionLabel: '查看性能偏离' },
            { title: '工艺窗口', value: '2项', rate: '关注', status: '热处理温区与保温时间超窗', moduleKey: 'process-parameters', moduleLabel: '工艺参数窗口', actionLabel: '复核工艺窗口' },
            { title: '供应安全', value: '1项', rate: '高风险', status: '高纯前驱体存在单一来源', moduleKey: 'cost-supply', moduleLabel: '成本与供应链', actionLabel: '处置供应风险' },
            { title: '设备冲突', value: '2项', rate: '待协调', status: 'SEM和管式炉排程冲突', moduleKey: 'equipment-booking', moduleLabel: '设备预约管理', actionLabel: '协调设备资源' },
          ],
          kpis: [
            { label: '重大风险', value: '5', trend: '-2', status: '持续收敛', detail: '5项重大风险均已绑定责任人、关闭期限和验证证据。', moduleKey: 'risk-alert', moduleLabel: '材料研发风险预警', actionLabel: '处置重大风险' },
            { label: '本周关闭', value: '7', trend: '+3', status: '闭环提速', detail: '本周关闭7项性能、工艺和供应风险。', moduleKey: 'risk-alert', moduleLabel: '材料研发风险预警', actionLabel: '查看关闭记录' },
            { label: '平均周期', value: '3.8天', trend: '-1.4天', status: '处置缩短', detail: 'AI辅助归因后，风险平均关闭周期由5.2天下降到3.8天。', moduleKey: 'system-log', moduleLabel: '系统审计日志', actionLabel: '追溯处置时效' },
            { label: 'AI诊断', value: '31', trend: '+8', status: '根因建议', detail: 'AI已生成31份异常归因和验证建议，其中24份已被项目组采纳。', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手', actionLabel: '查看AI诊断' },
            { label: '待复测', value: '5', trend: '-1', status: '证据补齐', detail: '5项风险等待同批次平行样、原条件复现或跨设备对照。', moduleKey: 'property-tests', moduleLabel: '性能测试管理', actionLabel: '发起复测' },
            { label: '责任覆盖', value: '100%', trend: '+8%', status: '全部认领', detail: '当前开放风险均已明确项目负责人和技术责任人。', moduleKey: 'task-kanban', moduleLabel: '材料研发任务看板', actionLabel: '查看责任分工' },
          ],
        },
        {
          key: 'ai',
          label: 'AI协同',
          scope: 'AI项目决策与研发协同',
          hero: {
            title: 'AI协同任务',
            value: '128',
            unit: '项本周材料研发智能任务',
            rate: '+31',
            caption: '配方建议 / 异常诊断 / 数据补齐 / 报告生成直接服务项目决策',
            moduleKey: 'ai-assistant',
            moduleLabel: 'AI材料研发助手',
            actionLabel: '进入AI协同',
          },
          orbitCards: [
            { title: '配方建议', value: '42项', rate: '采纳 81%', status: '已关联16个在研项目', moduleKey: 'formula-optimization', moduleLabel: '配方智能优化', actionLabel: '查看配方建议' },
            { title: '异常诊断', value: '31项', rate: '采纳 77%', status: '覆盖性能、工艺和设备异常', moduleKey: 'failure-analysis', moduleLabel: '失效分析', actionLabel: '查看异常诊断' },
            { title: '数据补齐', value: '37项', rate: '完成 92%', status: '补齐批号、工艺参数和测试口径', moduleKey: 'ai-form-fill', moduleLabel: 'AI项目表单填报', actionLabel: '查看数据补齐' },
            { title: '报告生成', value: '18项', rate: '复核 83%', status: '已生成阶段评审和测试结论', moduleKey: 'report-center', moduleLabel: '研发报表中心', actionLabel: '查看智能报告' },
          ],
          kpis: [
            { label: '自动完成', value: '118', trend: '+28', status: '直接交付', detail: '118项AI任务已生成结构化结果并写回对应研发项目。', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手', actionLabel: '查看完成任务' },
            { label: '待人工复核', value: '10', trend: '-3', status: '专家确认', detail: '10项高影响建议等待技术负责人确认后进入项目计划。', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手', actionLabel: '进入人工复核' },
            { label: '建议采纳率', value: '78%', trend: '+6%', status: '持续提升', detail: 'AI建议采纳率按项目阶段和材料体系进行分层统计。', moduleKey: 'system-log', moduleLabel: '系统审计日志', actionLabel: '查看采纳记录' },
            { label: '提前识别', value: '12', trend: '+4', status: '风险前移', detail: 'AI在阶段门前识别12项潜在性能和排程风险。', moduleKey: 'risk-alert', moduleLabel: '材料研发风险预警', actionLabel: '查看预警证据' },
            { label: '节省工时', value: '186h', trend: '+42h', status: '本周估算', detail: '由表单补齐、数据判读和报告生成节省的人工工时估算。', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手', actionLabel: '查看效率分析' },
            { label: '覆盖项目', value: '29', trend: '+5', status: '智能协同', detail: '36个在研项目中已有29个接入AI研判或自动化流程。', moduleKey: 'project-portfolio', moduleLabel: '新材料项目组合', actionLabel: '查看AI覆盖项目' },
          ],
        },
      ],
      hero: {
        title: '项目组合健康度',
        value: '87.6%',
        unit: '36个在研项目智能汇总',
        rate: '+4.2%',
        caption: '立项 / 里程碑 / 实验 / 中试 / 交付智能汇总',
        moduleKey: 'project-portfolio',
        moduleLabel: '新材料项目组合',
        actionLabel: '查看项目组合',
      },
      orbitCards: [
        { title: '待立项评审', value: '4项', rate: 'AI建议 3项', status: '2项本周需完成技术决策', moduleKey: 'project-initiation', moduleLabel: '新材料立项评审', actionLabel: '处理立项评审' },
        { title: '按期里程碑', value: '84%', rate: '71 / 84', status: '2项关键节点存在阻塞', moduleKey: 'milestone-gantt', moduleLabel: '项目里程碑甘特图', actionLabel: '查看里程碑' },
        { title: '性能门禁通过', value: '23项', rate: '通过 64%', status: '5项指标需要复测验证', moduleKey: 'property-tests', moduleLabel: '性能测试管理', actionLabel: '查看性能门禁' },
        { title: '中试转化', value: '7项', rate: '本月 +2', status: '4项达到客户送样条件', moduleKey: 'pilot-batches', moduleLabel: '中试批次管理', actionLabel: '查看中试转化' },
      ],
      trendPanels: withTrendAxes([
        {
          title: '项目立项与结项趋势',
          label: '月趋势',
          unit: '项',
          detail: '按月对比新材料项目立项与结项数量，反映项目组合扩张和阶段收口节奏。',
          moduleKey: 'project-portfolio',
          moduleLabel: '新材料项目组合',
          actionLabel: '查看项目组合',
          series: [
            { label: '1月', value: 4 },
            { label: '2月', value: 6 },
            { label: '3月', value: 5 },
            { label: '4月', value: 8 },
            { label: '5月', value: 7 },
            { label: '6月', value: 10 },
          ],
          compareSeries: [
            { label: '1月', value: 3 },
            { label: '2月', value: 4 },
            { label: '3月', value: 6 },
            { label: '4月', value: 5 },
            { label: '5月', value: 7 },
            { label: '6月', value: 8 },
          ],
          primaryLabel: '立项',
          secondaryLabel: '结项',
        },
        {
          title: 'AI项目决策闭环趋势',
          label: '月趋势',
          unit: '次',
          detail: 'AI项目研判与完成闭环任务对照，未完成差额进入专家复核队列。',
          moduleKey: 'ai-assistant',
          moduleLabel: 'AI材料研发助手',
          actionLabel: '处理AI任务',
          series: [
            { label: '1月', value: 38 },
            { label: '2月', value: 64 },
            { label: '3月', value: 52 },
            { label: '4月', value: 91 },
            { label: '5月', value: 116 },
            { label: '6月', value: 128 },
          ],
          compareSeries: [
            { label: '1月', value: 24 },
            { label: '2月', value: 52 },
            { label: '3月', value: 45 },
            { label: '4月', value: 70 },
            { label: '5月', value: 104 },
            { label: '6月', value: 118 },
          ],
          primaryLabel: '研判',
          secondaryLabel: '闭环',
        },
        {
          title: '实验资源负载趋势',
          label: '周趋势',
          unit: '%',
          detail: '设备与人员负载对照，超过85%时触发实验排程冲突预警。',
          moduleKey: 'equipment-booking',
          moduleLabel: '设备预约管理',
          actionLabel: '查看设备排程',
          series: [
            { label: '周一', value: 62 },
            { label: '周二', value: 78 },
            { label: '周三', value: 86 },
            { label: '周四', value: 71 },
            { label: '周五', value: 92 },
            { label: '周六', value: 69 },
          ],
          compareSeries: [
            { label: '周一', value: 44 },
            { label: '周二', value: 69 },
            { label: '周三', value: 72 },
            { label: '周四', value: 88 },
            { label: '周五', value: 63 },
            { label: '周六', value: 82 },
          ],
          primaryLabel: '设备',
          secondaryLabel: '人员',
        },
        {
          title: '中试验证与项目交付趋势',
          label: '月趋势',
          unit: '批',
          detail: '中试验证与项目交付批次对照，用于判断研发项目进入客户验证的节奏。',
          moduleKey: 'customer-samples',
          moduleLabel: '客户样品管理',
          actionLabel: '查看送样进度',
          series: [
            { label: '1月', value: 18 },
            { label: '2月', value: 22 },
            { label: '3月', value: 26 },
            { label: '4月', value: 31 },
            { label: '5月', value: 37 },
            { label: '6月', value: 45 },
          ],
          compareSeries: [
            { label: '1月', value: 14 },
            { label: '2月', value: 18 },
            { label: '3月', value: 25 },
            { label: '4月', value: 22 },
            { label: '5月', value: 33 },
            { label: '6月', value: 41 },
          ],
          primaryLabel: '验证',
          secondaryLabel: '交付',
        },
      ]),
      kpis: [
        { label: '在研项目', value: '36', trend: '+4', status: '8个材料方向', detail: '覆盖高镍正极、固态电解质、先进陶瓷、导热复材等8个材料方向。', moduleKey: 'project-portfolio', moduleLabel: '新材料项目组合', actionLabel: '查看在研项目' },
        { label: '里程碑按期', value: '84%', trend: '+6%', status: '71个节点完成', detail: '84个项目节点中71个按期完成，2个关键节点需要跨部门协调。', moduleKey: 'milestone-gantt', moduleLabel: '项目里程碑甘特图', actionLabel: '查看里程碑计划' },
        { label: '风险待闭环', value: '5', trend: '-2', status: '责任已落实', detail: '2项性能偏离、2项工艺窗口异常和1项供应风险等待验证关闭。', moduleKey: 'risk-alert', moduleLabel: '材料研发风险预警', actionLabel: '处置项目风险' },
        { label: 'AI项目决策', value: '128', trend: '+31', status: '本周任务', detail: '包含配方建议42项、异常诊断31项、数据补齐37项和报告生成18项。', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手', actionLabel: '处理AI决策' },
        { label: '实验资源负载', value: '78%', trend: '+6%', status: 'SEM/XRD紧张', detail: 'SEM占用92%、XRD占用81%，结构表征任务平均等待1.8天。', moduleKey: 'equipment-booking', moduleLabel: '设备预约管理', actionLabel: '协调设备冲突' },
        { label: '中试转化', value: '7', trend: '+2', status: '4项可送样', detail: '4个电池材料批次、2个陶瓷批次和1个导热复材批次进入中试转化。', moduleKey: 'pilot-batches', moduleLabel: '中试批次管理', actionLabel: '查看中试项目' },
      ],
      commandCenter: {
        alerts: [
          { text: '半导体封装胶 2 个批次热老化失效，建议复核固化窗口。', moduleKey: 'failure-analysis', moduleLabel: '失效分析', actionLabel: '进入根因分析' },
          { text: '管式炉本周占用率 86%，中试热处理批次需错峰排程。', moduleKey: 'equipment-booking', moduleLabel: '设备预约管理', actionLabel: '调整设备排程' },
          { text: '高镍正极 DOE 第 4 轮预测提升 12%，可进入复测验证。', moduleKey: 'experiment-plan', moduleLabel: 'AI实验方案生成', actionLabel: '查看DOE方案' },
        ],
        focus: [
          { label: '待评审项目', value: '4', moduleKey: 'stage-review', moduleLabel: '材料阶段门评审' },
          { label: '阻塞里程碑', value: '2', moduleKey: 'milestone-gantt', moduleLabel: '项目里程碑甘特图' },
          { label: 'AI待复核', value: '10', moduleKey: 'ai-assistant', moduleLabel: 'AI材料研发助手' },
          { label: '资源冲突', value: '2', moduleKey: 'equipment-booking', moduleLabel: '设备预约管理' },
        ],
      },
      charts: [
        {
          kind: 'bar',
          title: '材料方向项目投入',
          detail: '综合在研项目数、实验批次和本月资源投入形成各材料方向项目投入指数。',
          moduleKey: 'project-portfolio',
          moduleLabel: '新材料项目组合',
          actionLabel: '查看项目组合',
          series: [
            { label: '电池', value: 36, percent: 92, detail: '高镍正极、固态电解质和硅碳负极为当前资源投入重点。', moduleKey: 'battery-materials', moduleLabel: '电池材料专题', actionLabel: '查看电池项目' },
            { label: '半导体', value: 24, percent: 62, detail: '聚焦先进封装胶、低介电材料与高纯前驱体。', moduleKey: 'semiconductor', moduleLabel: '半导体材料专题', actionLabel: '查看半导体项目' },
            { label: '高分子', value: 19, percent: 49, detail: '覆盖耐高温树脂、固态聚合物电解质和功能膜。', moduleKey: 'polymer', moduleLabel: '高分子材料专题', actionLabel: '查看高分子项目' },
            { label: '陶瓷', value: 15, percent: 38, detail: '覆盖LLZO、AlN、SiC与低温共烧陶瓷体系。', moduleKey: 'ceramic', moduleLabel: '陶瓷材料专题', actionLabel: '查看陶瓷项目' },
          ],
        },
        {
          kind: 'line',
          title: 'AI决策与风险闭环趋势',
          detail: 'AI项目决策持续增加，同时重大风险关闭周期由5.2天下降至3.8天。',
          moduleKey: 'system-log',
          moduleLabel: '系统审计日志',
          actionLabel: '追溯AI处理记录',
          series: [
            { label: '1月', value: 38 },
            { label: '2月', value: 54 },
            { label: '3月', value: 73 },
            { label: '4月', value: 91 },
            { label: '5月', value: 116 },
            { label: '6月', value: 128 },
          ],
        },
        {
          kind: 'donut',
          title: '项目阶段分布',
          detail: '按新材料项目当前阶段统计，观察小试向中试和客户验证的转化结构。',
          moduleKey: 'project-portfolio',
          moduleLabel: '新材料项目组合',
          actionLabel: '查看阶段分布',
          series: [
            { label: '小试', value: 42, detail: '以配方筛选、结构表征和性能基线建立为主。', moduleKey: 'project-initiation', moduleLabel: '新材料立项评审', actionLabel: '查看小试立项' },
            { label: '中试', value: 28, detail: '已冻结关键工艺参数并进入设备适配验证。', moduleKey: 'pilot-batches', moduleLabel: '中试批次管理', actionLabel: '查看中试批次' },
            { label: '客户验证', value: 18, detail: '已生成客户样包并绑定规格符合性报告。', moduleKey: 'customer-samples', moduleLabel: '客户样品管理', actionLabel: '查看客户验证' },
            { label: '归档', value: 12, detail: '结题资料、原始数据和知识产权证据已完成归档。', moduleKey: 'achievement', moduleLabel: '研发成果归档', actionLabel: '查看归档成果' },
          ],
        },
        {
          kind: 'heatmap',
          title: '项目组合风险热力',
          detail: '综合性能偏离、工艺窗口、供应和安全风险计算各材料方向项目风险指数。',
          moduleKey: 'risk-alert',
          moduleLabel: '材料研发风险预警',
          actionLabel: '查看风险预警',
          series: [
            { label: '电池', value: 86, level: 'high', detail: '高镍正极残碱和固态界面阻抗是当前主要风险源。', moduleKey: 'risk-alert', moduleLabel: '材料研发风险预警', actionLabel: '处置电池风险' },
            { label: '半导体', value: 74, level: 'high', detail: '封装胶热老化和高纯原料单一来源需要优先关闭。', moduleKey: 'failure-analysis', moduleLabel: '失效分析', actionLabel: '分析封装胶失效' },
            { label: '高分子', value: 46, level: 'medium', detail: '批间黏度与固化收缩处于关注区间。', moduleKey: 'polymer', moduleLabel: '高分子材料专题', actionLabel: '查看高分子风险' },
            { label: '陶瓷', value: 38, level: 'medium', detail: '烧结炉负载和晶粒异常长大需持续监控。', moduleKey: 'ceramic', moduleLabel: '陶瓷材料专题', actionLabel: '查看陶瓷风险' },
            { label: '复合', value: 28, level: 'low', detail: '界面空隙率与填料分散总体稳定。', moduleKey: 'composite', moduleLabel: '复合材料专题', actionLabel: '查看复材风险' },
            { label: '生物', value: 18, level: 'low', detail: '细胞相容性和降解周期均处于验证计划内。', moduleKey: 'biomaterial', moduleLabel: '生物材料专题', actionLabel: '查看生物材料风险' },
          ],
        },
        {
          kind: 'gauge',
          title: '关键实验资源负载',
          detail: '显示未来7天已预约时长占可用时长比例，超过85%进入冲突协调。',
          moduleKey: 'equipment-booking',
          moduleLabel: '设备预约管理',
          actionLabel: '协调设备排程',
          series: [
            { label: 'SEM', value: 92, detail: '积压12个样品，建议将常规形貌任务分流至SEM-03。' },
            { label: 'XRD', value: 81, detail: 'Rietveld精修任务集中，平均等待1.6天。' },
            { label: '管式炉', value: 86, detail: 'LLZO烧结与高镍氧气热处理存在时段冲突。' },
            { label: '电化学站', value: 69, detail: 'EIS与循环通道仍有31%可用容量。' },
          ],
        },
        {
          kind: 'rank',
          title: 'AI项目决策优先级',
          detail: '按风险等级、项目阶段和阻塞时间计算AI项目协同任务优先级。',
          moduleKey: 'ai-assistant',
          moduleLabel: 'AI材料研发助手',
          actionLabel: '处理AI待办',
          series: [
            { label: '风险批次复核', value: 19, detail: '优先处理窗口外热处理批次和性能异常复测结论。', moduleKey: 'risk-alert', moduleLabel: '材料研发风险预警', actionLabel: '复核风险批次' },
            { label: '配方字段补齐', value: 16, detail: '缺失原料批号、固含量和设备参数的实验记录待补齐。', moduleKey: 'ai-form-fill', moduleLabel: 'AI项目表单填报', actionLabel: '补齐配方字段' },
            { label: '竞品对标结论', value: 12, detail: '需要人工确认性能口径与样品状态后写入对标结论。', moduleKey: 'competitor', moduleLabel: '竞品材料对标', actionLabel: '复核对标结论' },
            { label: '碳足迹边界确认', value: 9, detail: '待确认锂盐、烧结能耗和运输半径的核算边界。', moduleKey: 'carbon-footprint', moduleLabel: '碳足迹评估', actionLabel: '确认核算边界' },
          ],
        },
      ],
    }
  }

  if (module.key === 'milestone-gantt') {
    const projects = [
      {
        key: 'llzo',
        objectId: 'MAT-P-2026-022',
        label: 'LLZO低温烧结路线',
        family: '固态电池 / 氧化物电解质',
        owner: '陈工',
        target: '相对密度>96%，离子电导率>0.6 mS/cm',
        nextGate: '中试准入',
        tasks: [
          { phase: '配方冻结', code: 'M1', owner: '材料工程师', start: 2, end: 12, progress: 100, risk: '正常', slack: 6, deliverable: '3Li助烧配方V4', acceptance: 'Li:La:Zr=7:3:2，配方版本受控', actual: '版本V4已冻结并完成签审', evidenceStatus: '已验收', evidenceId: 'FRM-LLZO-3LI-V4', evidenceEntityType: 'formula', evidenceTypeLabel: '配方', evidenceTitle: 'LLZO-3Li助烧配方V4', evidenceModule: 'material-library' },
          { phase: '薄片制备', code: 'M2', owner: '实验平台', start: 10, end: 25, progress: 84, risk: '设备占用', slack: 3, deliverable: '50 μm LLZO薄片样品', acceptance: '厚度CV≤5%，相对密度≥96%', actual: '样品17密度96.4%，厚度CV 4.6%', evidenceStatus: '待复核', evidenceId: 'SMP-LLZO-2607-017', evidenceEntityType: 'sample', evidenceTypeLabel: '样品', evidenceTitle: 'LLZO低温烧结样品17', evidenceModule: 'sample-tracking' },
          { phase: '晶相表征', code: 'M3', owner: '表征中心', start: 22, end: 36, progress: 76, risk: '排队', slack: 2, deliverable: 'XRD/Rietveld晶相报告', acceptance: 'LLZO主相≥95%，无异常副相', actual: '主相96.1%，复核晶界杂相', evidenceStatus: '待复核', evidenceId: 'CHR-XRD-LLZO-034', evidenceEntityType: 'characterization', evidenceTypeLabel: '表征', evidenceTitle: 'LLZO低温烧结XRD/Rietveld表征034', evidenceModule: 'characterization' },
          { phase: 'EIS性能验证', code: 'M4', owner: '性能测试组', start: 34, end: 52, progress: 58, risk: '待复测', slack: 1, deliverable: '室温晶界阻抗测试报告', acceptance: '25℃离子电导率≥0.6 mS/cm', actual: '首测0.72 mS/cm，等待平行样复测', evidenceStatus: '待补证', evidenceId: 'TST-EIS-2607-118', evidenceEntityType: 'test', evidenceTypeLabel: '测试', evidenceTitle: 'LLZO晶界阻抗EIS测试118', evidenceModule: 'electrochemical' },
          { phase: '中试准入', code: 'G1', owner: '项目经理', start: 50, end: 66, progress: 32, risk: '资料补齐', slack: 0, deliverable: '中试准入评审包', acceptance: '配方、样品、表征、测试证据全部签审', actual: '缺EIS平行样和设备连续烧结窗口', evidenceStatus: '待补证', evidenceId: 'MAT-P-2026-022', evidenceEntityType: 'project', evidenceTypeLabel: '项目', evidenceTitle: '固态电解质LLZO低温烧结路线', evidenceModule: 'project-portfolio' },
        ],
      },
      {
        key: 'ncm90',
        objectId: 'MAT-P-2026-001',
        label: '低钴NCM90正极',
        family: '高比能电池 / 高镍正极',
        owner: '周博士',
        target: '300圈保持率≥88%，高温气体风险关闭',
        nextGate: '客户验证放行',
        tasks: [
          { phase: '包覆配方冻结', code: 'M1', owner: '正极材料组', start: 2, end: 11, progress: 100, risk: '正常', slack: 5, deliverable: '硼锆梯度包覆配方V3', acceptance: '包覆量1.2 wt%，版本受控', actual: 'V3已冻结，B/Zr比例完成复核', evidenceStatus: '已验收', evidenceId: 'FRM-NCM90-BZR-V3', evidenceEntityType: 'formula', evidenceTypeLabel: '配方', evidenceTitle: 'NCM90硼锆梯度包覆配方V3', evidenceModule: 'material-library' },
          { phase: '批次制备', code: 'M2', owner: '粉体中试线', start: 9, end: 24, progress: 92, risk: '正常', slack: 4, deliverable: '复合包覆批次C11', acceptance: '首效≥91%，残碱≤0.18%', actual: '首效91.2%，残碱0.16%', evidenceStatus: '已验收', evidenceId: 'BAT-NCM90-2607-C11', evidenceEntityType: 'batch', evidenceTypeLabel: '批次', evidenceTitle: 'NCM90复合包覆批次C11', evidenceModule: 'batch-records' },
          { phase: '包覆界面表征', code: 'M3', owner: '电镜平台', start: 21, end: 36, progress: 81, risk: '微裂纹关注', slack: 2, deliverable: 'TEM包覆连续性报告', acceptance: '覆盖率≥92%，无贯穿裂纹', actual: '覆盖率94%，发现2处局部微裂纹', evidenceStatus: '待复核', evidenceId: 'CHR-TEM-NCM90-061', evidenceEntityType: 'characterization', evidenceTypeLabel: '表征', evidenceTitle: 'NCM90梯度包覆TEM表征061', evidenceModule: 'characterization' },
          { phase: '高温循环验证', code: 'M4', owner: '电化学组', start: 33, end: 56, progress: 68, risk: '气体风险', slack: 1, deliverable: '45℃循环与气体析出报告', acceptance: '300圈保持率≥88%，气体风险关闭', actual: '保持率88%，气体风险仍有1项', evidenceStatus: '待补证', evidenceId: 'TST-CYCLE-2607-203', evidenceEntityType: 'test', evidenceTypeLabel: '测试', evidenceTitle: 'NCM90高温循环测试203', evidenceModule: 'electrochemical' },
          { phase: '客户验证放行', code: 'G1', owner: '项目经理', start: 54, end: 68, progress: 46, risk: '条件放行', slack: 1, deliverable: '客户样批与放行评审包', acceptance: '高温风险关闭，客户样批记录完整', actual: '样批已准备，等待气体风险关闭', evidenceStatus: '待补证', evidenceId: 'MAT-P-2026-001', evidenceEntityType: 'project', evidenceTypeLabel: '项目', evidenceTitle: '高镍低钴三元正极材料循环寿命提升', evidenceModule: 'project-portfolio' },
        ],
      },
      {
        key: 'aln',
        objectId: 'MAT-P-2026-035',
        label: 'AlN高导热绝缘复材',
        family: '电子封装 / 功能陶瓷',
        owner: '孙工',
        target: '导热率≥8 W/mK，击穿强度≥25 kV/mm',
        nextGate: '中试稳定性确认',
        tasks: [
          { phase: '低氧配方冻结', code: 'M1', owner: '陶瓷材料组', start: 2, end: 12, progress: 100, risk: '正常', slack: 6, deliverable: 'AlN低氧烧结配方F2', acceptance: 'AlN 96 wt%，助剂配比受控', actual: 'F2已冻结并绑定原料批次', evidenceStatus: '已验收', evidenceId: 'FRM-ALN-LOWO2-F2', evidenceEntityType: 'formula', evidenceTypeLabel: '配方', evidenceTitle: 'AlN低氧烧结配方F2', evidenceModule: 'material-library' },
          { phase: '中试批次制备', code: 'M2', owner: '流延中试线', start: 10, end: 29, progress: 88, risk: '翘曲关注', slack: 3, deliverable: '18 kg中试批次P03', acceptance: '良率≥80%，翘曲≤0.35 mm', actual: '良率79%，翘曲0.32 mm', evidenceStatus: '待复核', evidenceId: 'PILOT-ALN-2606-P03', evidenceEntityType: 'batch', evidenceTypeLabel: '中试批次', evidenceTitle: '氮化铝基板中试批次P03', evidenceModule: 'pilot-batches' },
          { phase: '晶相孔隙表征', code: 'M3', owner: '表征中心', start: 26, end: 39, progress: 90, risk: '正常', slack: 4, deliverable: 'XRD/SEM晶相孔隙报告', acceptance: 'AlN主相≥98%，孔隙率≤2%', actual: '主相98.8%，孔隙率1.8%', evidenceStatus: '已验收', evidenceId: 'CHR-XRD-ALN-052', evidenceEntityType: 'characterization', evidenceTypeLabel: '表征', evidenceTitle: 'AlN低氧粉体XRD/SEM表征052', evidenceModule: 'characterization' },
          { phase: '导热绝缘验证', code: 'M4', owner: '热学测试组', start: 36, end: 52, progress: 82, risk: '批间离散', slack: 2, deliverable: '导热与击穿性能报告', acceptance: '导热≥8 W/mK，击穿≥25 kV/mm', actual: '导热8.6 W/mK，击穿28 kV/mm', evidenceStatus: '待复核', evidenceId: 'TST-LFA-2607-027', evidenceEntityType: 'test', evidenceTypeLabel: '测试', evidenceTitle: '氮化铝基板激光导热测试27', evidenceModule: 'thermal' },
          { phase: '中试稳定性确认', code: 'G1', owner: '项目经理', start: 50, end: 66, progress: 64, risk: '良率门槛', slack: 1, deliverable: '三批一致性与放行评审包', acceptance: '连续3批良率≥80%，性能CV≤5%', actual: '已完成2批，当前良率79%–82%', evidenceStatus: '待补证', evidenceId: 'MAT-P-2026-035', evidenceEntityType: 'project', evidenceTypeLabel: '项目', evidenceTitle: 'AlN环氧高导热绝缘复合材料', evidenceModule: 'project-portfolio' },
        ],
      },
    ]
    return {
      type: 'gantt',
      title: '材料项目里程碑与证据验收',
      projects,
      tasks: projects[0].tasks,
    }
  }

  if (module.pageType === 'module') {
    return createSpecializedVisual(module)
  }

  if (module.category === '智能管理') {
    return createAiWorkflowVisual(module)
  }

  if (module.category === '项目管理') {
    return createProjectBoardVisual(module)
  }

  if (module.category === '材料数据') {
    return createDataConsoleVisual(module)
  }

  if (module.category === '实验与工艺') {
    return createProcessMapVisual(module)
  }

  if (module.category === '测试分析') {
    return createAnalysisConsoleVisual(module)
  }

  if (module.category === '材料专题' || module.category === '知识产权') {
    return createNetworkConsoleVisual(module)
  }

  if (module.category === '产业化协同' || module.category === '系统治理') {
    return createOperationsConsoleVisual(module)
  }

  if (module.category === '实验室管理') {
    return createLabConsoleVisual(module)
  }

  const series = baseChartSeries(module)
  const line = categoryLine(module)
  return {
    type: 'charts',
    title: `${module.title}可视分析`,
    charts: [
      {
        kind: module.category === '测试分析' ? 'line' : 'bar',
        title: module.category === '测试分析' ? '性能变化趋势' : '核心指标对比',
        series: module.category === '测试分析' ? line : series,
      },
      {
        kind: 'donut',
        title: module.category === '产业化协同' ? '产业化风险占比' : '记录状态占比',
        series: [
          { label: '正常', value: 58 + (module.index % 12) },
          { label: '待复核', value: 24 + (module.index % 8) },
          { label: '预警', value: 10 + (module.index % 6) },
        ],
      },
    ],
  }
}

export function createTraceSteps(module) {
  const moduleTraceProfiles = {
    'customer-samples': ['客户规格冻结', '送样批次交付', '反馈问题关闭', '改进版本确认'],
    competitor: ['竞品基线建档', '同条件样品对标', '性能成本差距', '技术路线决策'],
    'cost-supply': ['材料BOM核算', '关键供应评估', '替代料验证', '降本方案固化'],
    'carbon-footprint': ['核算边界设定', '活动数据归集', '材料碳足迹核算', '减排方案验证'],
  }
  if (moduleTraceProfiles[module.key]) {
    return createFlow(moduleTraceProfiles[module.key], module)
  }
  const specializedProfile = specializedProfiles[module.key]
  if (specializedProfile?.steps?.length) {
    return createFlow(specializedProfile.steps, module)
  }
  if (module.category === '智能管理') {
    return createFlow(['自然语言输入', 'AI工具调用', '结构化写入', '人工复核'], module)
  }
  if (module.category === '材料数据') {
    return createFlow(['样品流转登记', '批次数据绑定', '异常复核', '归档追溯'], module)
  }
  if (module.category === '项目管理') {
    return createFlow(['目标拆解', '里程碑推进', '风险处置', '阶段评审'], module)
  }
  if (module.category === '测试分析') {
    return createFlow(['样品接收', '测试判读', '复测校验', '报告沉淀'], module)
  }
  if (module.category === '实验与工艺') {
    return createFlow(['参数设计', '实验执行', '偏差分析', '工艺固化'], module)
  }
  if (module.category === '知识产权' || module.category === '材料专题') {
    return createFlow(['知识抽取', '证据关联', '风险判断', '成果沉淀'], module)
  }
  if (module.category === '产业化协同') {
    return createFlow(['需求对齐', '样品交付', '成本验证', '客户闭环'], module)
  }
  if (module.category === '实验室管理') {
    return createFlow(['资源预约', '安全校验', '实验执行', '设备释放'], module)
  }
  return createFlow(['业务录入', '智能处理', '复核确认', '归档追踪'], module)
}

export function createWorkbenchModel(module) {
  const preview = createAiPreview(module)
  const isOverviewWorkbench = module.key === 'overview-workbench'
  const overviewOps = isOverviewWorkbench
    ? {
        focusFilters: [
          { label: '在研项目', value: '电池 / 固态 / 陶瓷 / 封装', count: 36 },
          { label: '研发阶段', value: '小试 14 / 中试 8 / 客验 5', count: 27 },
          { label: '风险待办', value: '重大 5 / 关注 7 / 一般 6', count: 18 },
          { label: 'AI项目协同', value: '待复核 10 / 已闭环 118', count: 128 },
        ],
        lanes: [
          { name: '今日待办', value: 18, text: '高镍正极循环异常、LLZO烧结偏移、封装胶老化复测', accent: '#22c1b8' },
          { name: '里程碑待办', value: 12, text: '配方冻结 3、性能验证 5、阶段门评审 4', accent: '#3b82f6' },
          { name: '项目风险', value: 5, text: '性能偏离、工艺窗口、设备冲突和供应风险联动复核', accent: '#f59e0b' },
          { name: 'AI协同建议', value: 12, text: '配方对比、风险摘要、DOE补测和表单自动填报', accent: '#8b5cf6' },
        ],
        queue: [
          { code: 'NM-OV-01', title: '固态电解质LLZO烧结窗口复核', tag: '风险', progress: 78 },
          { code: 'NM-OV-02', title: '高镍正极循环寿命异常归因', tag: '测试', progress: 64 },
          { code: 'NM-OV-03', title: '导热复合材料候选配方对比', tag: '配方', progress: 86 },
          { code: 'NM-OV-04', title: '封装胶耐湿热样品流转追踪', tag: '样品', progress: 52 },
        ],
        alerts: [
          { title: '设备冲突', value: 'SEM / XRD 同日排队 7 次', level: '中' },
          { title: '数据缺口', value: '3 个批次缺少热处理气氛记录', level: '高' },
          { title: '成本偏移', value: '导热填料采购价较基线 +8.6%', level: '中' },
        ],
        aiQueue: [
          '生成项目组合风险周报',
          '补齐里程碑交付证据',
          '按项目阶段汇总AI决策结果',
          '输出本周项目复核清单',
        ],
      }
    : null
  return {
    title: isOverviewWorkbench ? '项目总览工作台' : `${module.title}工作台`,
    module: isOverviewWorkbench ? '新材料研发项目智能驾驶舱' : module.title,
    category: module.category,
    fields: [
      { label: '材料体系', value: isOverviewWorkbench ? '高镍正极 / 固态电解质 / 封装胶 / 陶瓷复合' : materialFamilyForModule(module) },
      { label: '目标指标', value: isOverviewWorkbench ? '在研项目 36 / 里程碑按期 84% / AI决策 128' : module.metrics.join(' / ') },
      { label: '工艺/测试约束', value: isOverviewWorkbench ? '项目阶段、性能门禁、设备冲突和风险闭环联动' : '结构-工艺-性能联动分析' },
      { label: 'AI工具', value: preview.tool },
    ],
    records: createRows(module),
    ai: {
      hints: createAiHints(module),
      preview,
    },
    overviewOps,
  }
}

export function createAiHints(module) {
  if (module.key === 'overview-workbench') {
    return ['筛选本周高风险项目', '生成里程碑待办复核清单', '按项目阶段汇总AI决策结果']
  }
  if (module.key === 'overview') {
    return ['生成本周项目风险热力摘要', '按研发阶段汇总项目进展', '找出AI协同量最高的阻塞项目']
  }
  if (module.key === 'milestone-gantt') {
    return ['识别延期里程碑和阻塞原因', '按阶段重排甘特计划', '生成下周样品制备排程']
  }
  if (module.key === 'carbon-footprint') {
    return ['计算当前材料碳足迹边界', '给出降碳替代工艺', '对比原料运输与制备排放']
  }
  if (module.key === 'material-comparison' || module.title.includes('对比')) {
    return ['按性能/成本/成熟度排序', '解释候选材料短板', '生成竞品对标结论']
  }
  if (module.key === 'formula-optimization' || module.title.includes('优化') || module.title.includes('DOE')) {
    return ['生成下一轮DOE因子', '约束成本后优化配方', '解释预测提升来源']
  }
  const specializedProfile = specializedProfiles[module.key]
  if (specializedProfile?.steps?.length >= 4) {
    const [prepare, analyze, verify, close] = specializedProfile.steps
    return [
      `核对${prepare}：${module.metrics[0]}`,
      `研判${analyze}与${verify}的材料上下游影响`,
      `生成${close}证据补齐清单`,
    ]
  }
  if (module.category === '测试分析') {
    return ['解释异常测试点', '生成复测建议', `按${module.metrics[0]}判断达标状态`]
  }
  if (module.category === '实验与工艺') {
    return ['推荐下一批工艺窗口', '分析批次偏差', '生成实验步骤和质控点']
  }
  if (module.category === '知识产权') {
    return ['提取文献性能数据', '识别专利规避路线', '生成成果归档清单']
  }
  return [`补齐${module.title}字段`, `总结${module.metrics[0]}变化`, '生成下一步研发建议']
}

export function createAiPreview(module) {
  const hints = createAiHints(module)
  const toolMap = {
    overview: 'local-dashboard-analyst',
    'overview-workbench': 'local-overview-workbench',
    'milestone-gantt': 'local-gantt-scheduler',
    'carbon-footprint': 'local-carbon-estimator',
  }
  const tool = toolMap[module.key] || `local-${module.category.replace(/[^\u4e00-\u9fa5a-zA-Z0-9]/g, '')}-assistant`
  return {
    tool,
    answer: `${module.title}已载入专用AI上下文：${hints[0]}；${hints[1]}。`,
    data: JSON.stringify(
      {
        page: module.title,
        focus: module.focus,
        metrics: module.metrics,
        suggested_actions: hints,
      },
      null,
      2,
    ),
  }
}

export function promptForModule(module) {
  if (module.key === 'overview-workbench') {
    return '请在项目总览工作台筛选本周高风险项目，补齐里程碑、配方、测试证据和AI建议字段，并生成项目复核清单。'
  }
  if (module.key === 'overview') {
    return '请基于新材料研发项目智能驾驶舱生成项目组合研判与风险热力摘要，指出阻塞里程碑、重大风险、资源冲突和本周应优先闭环的AI决策。'
  }
  if (module.key === 'milestone-gantt') {
    return '请检查新材料里程碑甘特图，识别延期节点、设备占用冲突，并重新安排配方筛选、样品制备和性能验证计划。'
  }
  if (module.key === 'carbon-footprint') {
    return '请评估当前材料碳足迹边界，拆分原料、制备、测试和运输排放，并给出三条可执行降碳方案。'
  }
  if (module.key === 'material-comparison') {
    return '请对比固态电解质LLZO和硫化物电解质，重点看离子电导率、空气稳定性和成本。'
  }
  if (module.key === 'ai-form-fill') {
    return '帮我填写一个石墨烯导热复合材料研发项目表单，目标导热系数大于8W/mK。'
  }
  if (module.key === 'formula-optimization') {
    return '请为高镍三元正极材料生成配方优化DOE建议，目标提升循环寿命并降低钴含量。'
  }
  if (module.category === '测试分析') {
    return `请分析${module.title}中的${module.metrics.join('、')}，判断是否达标，并给出异常点复测建议。`
  }
  if (module.category === '实验与工艺') {
    return `请根据${module.title}页面的${module.focus}，生成下一轮实验参数、质控点和风险提示。`
  }
  return `请分析${module.title}页面中的${module.focus}，结合${module.metrics.join('、')}给出下一步操作建议。`
}
