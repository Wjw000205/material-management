from __future__ import annotations

from datetime import date, timedelta
from typing import Any


def _metric_value(module: dict[str, Any], index: int, fallback: str) -> str:
    metrics = module.get("metrics") or []
    if index >= len(metrics):
        return fallback
    parts = str(metrics[index]).split(maxsplit=1)
    return parts[1] if len(parts) > 1 else str(metrics[index])


def _detect_material_family(text: str, module: dict[str, Any]) -> str:
    lowered = text.lower()
    if "llzo" in lowered:
        return "LLZO"
    if "latp" in lowered:
        return "LATP"
    if "peo" in lowered:
        return "PEO"
    candidates = [
        ("高镍", "高镍正极"),
        ("石墨烯", "石墨烯复合材料"),
        ("陶瓷", "陶瓷基复合材料"),
        ("半导体", "半导体功能材料"),
        ("生物", "生物相容材料"),
        ("催化", "催化材料"),
        ("纳米", "纳米材料"),
    ]
    source = f"{module.get('title', '')} {module.get('focus', '')} {text}"
    for keyword, family in candidates:
        if keyword in source:
            return family
    return "固态电解质"


def _common_ai_hints(module: dict[str, Any]) -> list[str]:
    title = module.get("title", "当前模块")
    return [
        f"根据{title}当前指标，智能填写本页业务表单",
        f"从已有项目、材料、实验和测试记录中补齐{title}缺失字段",
        f"生成{title}的提交说明、风险点和下一步办理建议",
    ]


def _field(
    key: str,
    label: str,
    field_type: str = "text",
    *,
    required: bool = False,
    placeholder: str = "",
    options: list[str] | None = None,
    default: Any = "",
) -> dict[str, Any]:
    return {
        "key": key,
        "label": label,
        "type": field_type,
        "required": required,
        "placeholder": placeholder,
        "options": options or [],
        "default": default,
    }


def _operation(
    key: str,
    label: str,
    description: str,
    fields: list[dict[str, Any]],
    *,
    ai_action_label: str,
    submit_label: str,
    focus: str,
) -> dict[str, Any]:
    return {
        "key": key,
        "label": label,
        "description": description,
        "fields": fields,
        "ai_action_label": ai_action_label,
        "submit_label": submit_label,
        "ai_hints": [
            f"根据当前研发对象和页面指标，自动补齐{label}所需的{focus}",
            f"关联材料、样品、批次、实验和测试记录，校验{focus}",
            f"生成{label}草稿、风险提示和人工复核清单",
        ],
    }


def _material_entry_title(module: dict[str, Any]) -> str:
    key = module.get("key", "")
    title = module.get("title", "新材料")
    key_titles = {
        "material-library": "材料配方库信息导入",
        "sample-tracking": "样品流转追踪登记",
        "batch-records": "实验批次记录录入",
        "characterization": "结构表征数据绑定",
        "process-parameters": "工艺参数窗口维护",
        "data-quality": "材料数据质量复核",
    }
    if key in key_titles:
        return key_titles[key]
    if "样品" in title:
        return f"{title}登记"
    if "批次" in title:
        return f"{title}录入"
    if "表征" in title or "结构" in title:
        return f"{title}绑定"
    if "工艺" in title or "参数" in title:
        return f"{title}维护"
    if "质量" in title:
        return f"{title}复核"
    if "配方" in title:
        return f"{title}信息导入"
    return f"{title}信息导入"


def _material_entry_description(module: dict[str, Any]) -> str:
    title = module.get("title", "新材料")
    return f"支持{title}的配方、样品、批次、结构表征、工艺参数和数据来源导入/修改"


def _project_template(module: dict[str, Any]) -> dict[str, Any]:
    module_key = module.get("key", "")
    module_meta = {
        "project-portfolio": (
            "材料研发组合决策",
            "管理候选材料项目入池、价值评分、资源调配和退出复盘",
        ),
        "project-initiation": (
            "新材料立项决策",
            "围绕应用痛点、目标性能、候选路线和专家意见形成可执行立项边界",
        ),
        "milestone-gantt": (
            "材料研发排程维护",
            "维护配方、制样、表征、测试和中试节点的基线、依赖、纠偏与发布",
        ),
        "stage-review": (
            "材料阶段门放行",
            "提交阶段评审包、核验门禁指标、关闭未决问题并完成放行签审",
        ),
        "task-kanban": (
            "材料研发任务执行",
            "创建研发任务、编排实验依赖、回填进展并按证据完成验收",
        ),
        "risk-alert": (
            "材料研发风险闭环",
            "登记性能与批次风险、配置预警规则、执行处置并完成风险关闭",
        ),
        "budget": (
            "材料研发预算控制",
            "编制材料研发预算、申请实验费用、调整额度并复核阶段成本",
        ),
    }
    title, description = module_meta.get(
        module_key,
        ("项目填写与分发", "支持项目申报、外部项目导入、研发任务分发和阶段材料补录"),
    )
    return {
        "template_id": f"{module_key}-entry" if module_key in module_meta else "project-business-entry",
        "title": title,
        "description": description,
        "operations": _project_operations_for(module),
        "fields": [
            _field("project_name", "项目名称", required=True, placeholder="如：高镍正极长循环寿命提升项目"),
            _field("material_family", "材料体系", "select", required=True, options=["高镍正极", "LLZO", "石墨烯复合材料", "陶瓷基复合材料", "半导体功能材料"]),
            _field("target_property", "目标性能", required=True, placeholder="如：循环保持率>92%，电导率>1e-3 S/cm"),
            _field("owner", "负责人", required=True, placeholder="项目经理或材料工程师"),
            _field("stage", "当前阶段", "select", options=["概念验证", "小试推进", "中试放大", "客户验证", "归档复盘"], default="概念验证"),
            _field("due_date", "计划节点", "date"),
            _field("priority", "优先级", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
            _field("description", "申报/分发说明", "textarea", placeholder="说明项目背景、样品批次、目标窗口和交付物"),
        ],
    }


def _material_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "material-data-entry",
        "title": _material_entry_title(module),
        "description": _material_entry_description(module),
        "operations": _material_operations(),
        "fields": [
            _field("material_name", "材料名称", required=True, placeholder="如：LLZO固态电解质粉体"),
            _field("material_family", "材料体系", "select", required=True, options=["LLZO", "高镍正极", "半导体材料", "高分子材料", "陶瓷材料", "纳米材料"]),
            _field("composition", "组成/配比", required=True, placeholder="如：Li7La3Zr2O12 + Al掺杂"),
            _field("sample_code", "样品编号", required=True, placeholder="如：NM-260708-01"),
            _field("process_route", "制备工艺", "textarea", placeholder="混料、烧结、包覆、退火等关键步骤"),
            _field("data_source", "数据来源", "select", options=["实验室导入", "测试中心回传", "供应商资料", "历史项目迁移"], default="实验室导入"),
            _field("quality_status", "质量状态", "select", options=["待复核", "已复核", "异常复核", "归档"], default="待复核"),
        ],
    }


def _experiment_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "experiment-process-entry",
        "title": "实验室/工艺信息填写",
        "description": "支持DOE实验设计、工艺窗口、设备资源、实验批次和实验室信息导入/修改",
        "operations": _experiment_operations(),
        "fields": [
            _field("experiment_goal", "实验目标", required=True, placeholder="如：提升LLZO室温离子电导率"),
            _field("material_family", "材料体系", "select", required=True, options=["LLZO", "高镍正极", "陶瓷基复合材料", "催化材料", "涂层材料"]),
            _field("variables", "变量因素", "textarea", placeholder="掺杂比例、烧结温度、保温时间、球磨转速"),
            _field("equipment", "设备/工位", "select", options=["SEM/XRD", "管式炉", "手套箱", "涂布线", "3D打印机"], default="管式炉"),
            _field("batch_size", "批次数量", "number", default=3),
            _field("process_window", "工艺窗口", required=True, placeholder="如：850-950℃ / 4-8h / 氧气气氛"),
            _field("owner", "实验负责人", required=True, placeholder="实验工程师"),
            _field("safety_notes", "安全约束", "textarea", placeholder="试剂、气氛、设备联锁和废液处理要求"),
        ],
    }


def _test_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "test-analysis-entry",
        "title": "测试委托与结果录入",
        "description": "支持性能测试申请、测试数据导入、复测申请和报告结论沉淀",
        "operations": _test_operations(),
        "fields": [
            _field("sample_code", "样品编号", required=True, placeholder="如：NM-BAT-026"),
            _field("test_type", "测试类型", "select", required=True, options=["电化学性能", "热学性能", "力学性能", "光学性能", "粒径分布", "可靠性"]),
            _field("condition", "测试条件", "textarea", placeholder="温度、倍率、循环次数、载荷、气氛等"),
            _field("target_metric", "目标指标", required=True, placeholder="如：容量184mAh/g，效率99.3%"),
            _field("result_value", "测试结果", placeholder="待测时可为空，导入结果时填写"),
            _field("retest_reason", "复测/异常说明", "textarea", placeholder="异常峰、离群点、样品污染或设备偏差"),
            _field("report_owner", "报告负责人", placeholder="测试工程师"),
        ],
    }


def _lab_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "lab-resource-entry",
        "title": "实验室资源信息维护",
        "description": "支持设备、试剂、安全培训、MSDS、库存和预约规则导入/修改",
        "operations": _lab_operations(),
        "fields": [
            _field("resource_name", "资源名称", required=True, placeholder="如：高温管式炉 / NMP溶剂 / SEM工位"),
            _field("resource_type", "资源类型", "select", required=True, options=["设备", "试剂", "耗材", "安全资料", "培训记录"]),
            _field("location", "位置/库存", required=True, placeholder="楼栋、房间、柜位或库存数量"),
            _field("owner", "责任人", required=True, placeholder="实验室管理员"),
            _field("availability", "可用状态", "select", options=["可预约", "维护中", "受限使用", "停用"], default="可预约"),
            _field("safety_level", "安全等级", "select", options=["普通", "关注", "危险", "高危"], default="关注"),
            _field("notes", "维护说明", "textarea", placeholder="维护周期、领用规则、培训要求或MSDS绑定"),
        ],
    }


def _governance_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "governance-entry",
        "title": "流程与权限维护",
        "description": "支持审批流、角色权限、审计日志、报表配置和研发数据导出申请",
        "operations": [
            {
                "key": "approval_request",
                "label": "审批提交",
                "description": "发起立项、阶段门、数据导出或成果归档审批，并指定完整审批链。",
                "ai_action_label": "AI生成审批材料",
                "submit_label": "提交审批",
                "ai_hints": [
                    "根据当前研发对象补齐审批事项、审批人、数据范围和风险说明",
                    "识别当前阶段需要的专家复核节点并生成审批链",
                    "汇总关联材料、实验和测试证据，生成阶段门审批说明",
                ],
                "fields": [
                    _field("request_name", "审批事项", required=True, placeholder="如：LLZO项目中试阶段门审批"),
                    _field("process_type", "审批类型", "select", required=True, options=["立项审批", "阶段门", "数据导出", "成果归档"]),
                    _field("approver", "审批链", required=True, placeholder="项目经理 -> 专家组 -> 研发负责人"),
                    _field("permission_scope", "审批范围", "textarea", required=True, placeholder="关联项目、材料、样品、批次和测试证据"),
                    _field("audit_reason", "申请说明", "textarea", required=True, placeholder="说明业务目标、达标证据、风险和放行条件"),
                    _field("priority", "紧急程度", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                    _field("effective_date", "期望完成日期", "date"),
                ],
            },
            {
                "key": "role_grant",
                "label": "权限调整",
                "description": "按人员、角色和研发对象授予、变更或回收数据访问权限。",
                "ai_action_label": "AI核对权限范围",
                "submit_label": "提交权限变更",
                "ai_hints": [
                    "根据当前研发对象生成最小权限范围和到期时间",
                    "检查申请角色与材料、样品、测试数据范围是否匹配",
                    "识别敏感字段并生成临时授权与自动回收建议",
                ],
                "fields": [
                    _field("request_name", "变更事项", required=True, placeholder="如：LLZO中试数据临时授权"),
                    _field("subject_user", "用户/团队", required=True, placeholder="姓名、工号或研发团队"),
                    _field("target_role", "目标角色", "select", required=True, options=["项目经理", "材料工程师", "测试工程师", "外部协作方", "只读审阅人"]),
                    _field("permission_action", "变更方式", "select", required=True, options=["授予", "变更", "回收", "临时授权"], default="临时授权"),
                    _field("permission_scope", "数据权限范围", "textarea", required=True, placeholder="限定项目、材料体系、样品批次、字段与操作权限"),
                    _field("effective_date", "生效日期", "date"),
                    _field("expiry_date", "到期日期", "date"),
                    _field("audit_reason", "变更原因", "textarea", required=True, placeholder="说明业务需要、敏感数据控制和到期处理方式"),
                ],
            },
            {
                "key": "audit_note",
                "label": "审计记录",
                "description": "登记流程、权限、数据变更与导出行为的审计事实和整改结论。",
                "ai_action_label": "AI整理审计证据",
                "submit_label": "归档审计记录",
                "ai_hints": [
                    "从当前研发对象的办理记录中整理审计时间线和证据编号",
                    "识别权限越界、字段缺失和未复核操作并生成整改项",
                    "生成审计结论、责任人和复核截止日期",
                ],
                "fields": [
                    _field("request_name", "审计记录标题", required=True, placeholder="如：LLZO批次B04数据变更审计"),
                    _field("audit_type", "审计类型", "select", required=True, options=["流程审计", "权限审计", "数据变更", "导出追踪", "AI操作复核"]),
                    _field("audit_object", "审计对象", required=True, placeholder="项目、材料、样品、批次、用户或操作编号"),
                    _field("audit_result", "审计结论", "select", required=True, options=["通过", "有条件通过", "需整改", "高风险阻断"]),
                    _field("evidence_refs", "证据与日志", "textarea", required=True, placeholder="日志编号、变更前后值、审批单、测试报告和附件"),
                    _field("audit_reason", "发现与整改要求", "textarea", required=True, placeholder="记录问题、影响范围、责任人和整改动作"),
                    _field("approver", "复核人", required=True, placeholder="审计员 / 系统管理员 / 研发负责人"),
                    _field("effective_date", "审计日期", "date"),
                ],
            },
            {
                "key": "report_request",
                "label": "报表申请",
                "description": "配置研发报表的数据口径、生成周期、格式和订阅接收范围。",
                "ai_action_label": "AI生成报表口径",
                "submit_label": "创建报表任务",
                "ai_hints": [
                    "根据当前研发对象生成阶段进展、性能、风险和成本指标口径",
                    "从项目、材料、实验和测试记录中补齐报表数据范围",
                    "生成报表结构、订阅周期、接收人和异常提醒规则",
                ],
                "fields": [
                    _field("request_name", "报表名称", required=True, placeholder="如：LLZO中试阶段研发周报"),
                    _field("report_type", "报表类型", "select", required=True, options=["项目进展", "材料性能", "实验批次", "风险复核", "成本与碳足迹", "综合周报"]),
                    _field("report_period", "统计周期", "select", required=True, options=["本周", "本月", "当前阶段", "自定义周期"], default="本周"),
                    _field("permission_scope", "数据范围", "textarea", required=True, placeholder="项目、材料、实验、测试、客户样品等范围"),
                    _field("metric_scope", "指标口径", "textarea", required=True, placeholder="进度、性能达标率、风险、成本、碳排和待复核项"),
                    _field("output_format", "输出格式", "select", required=True, options=["在线报表", "PDF", "Excel", "PDF + Excel"], default="在线报表"),
                    _field("delivery_cycle", "订阅周期", "select", options=["仅生成一次", "每日", "每周", "每月"], default="每周"),
                    _field("recipient", "接收人/团队", required=True, placeholder="项目组、专家组、管理层或客户接口人"),
                    _field("effective_date", "首次生成日期", "date"),
                    _field("audit_reason", "申请说明", "textarea", placeholder="说明用途、保密要求和异常提醒规则"),
                ],
            },
        ],
        "fields": [
            _field("request_name", "申请名称", required=True, placeholder="如：LLZO项目阶段门审批"),
            _field("process_type", "流程类型", "select", required=True, options=["立项审批", "阶段门", "权限变更", "数据导出", "审计复核"]),
            _field("approver", "审批人/角色", required=True, placeholder="项目经理、专家组、系统管理员"),
            _field("permission_scope", "数据范围", "textarea", placeholder="项目、材料、实验、测试、客户样品等范围"),
            _field("audit_reason", "申请/审计原因", "textarea", required=True, placeholder="说明业务原因、风险控制和交付要求"),
            _field("effective_date", "生效日期", "date"),
        ],
    }


def _ai_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "ai-agent-entry",
        "title": "AI智能办理入口",
        "description": "支持AI智能填写表单、材料对比、智能排程、总结和自动生成报表",
        "operations": _ai_operations(),
        "fields": [
            _field("instruction", "AI办理指令", "textarea", required=True, placeholder="描述要填写、对比、排程或总结的研发事项"),
            _field("project_name", "关联项目", placeholder="如：固态电解质量产验证"),
            _field("material_family", "材料体系", "select", options=["LLZO", "高镍正极", "石墨烯复合材料", "陶瓷材料", "生物材料"]),
            _field("objective", "办理目标", required=True, placeholder="如：自动补齐立项表单并生成复核清单"),
            _field("source_data", "引用数据", "textarea", placeholder="粘贴材料、实验、测试或供应链数据片段"),
            _field("human_review", "人工复核", "select", options=["需要", "不需要", "仅异常复核"], default="需要"),
        ],
    }


def _topic_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "material-topic-entry",
        "title": "材料专题信息维护",
        "description": "支持专题材料体系、结构特征、应用场景、风险约束和知识证据录入",
        "operations": _topic_operations(),
        "fields": [
            _field("topic_name", "专题名称", required=True, placeholder="如：纳米硅碳负极专题"),
            _field("material_family", "材料体系", required=True, placeholder="材料类别、组成或结构"),
            _field("structure_feature", "结构特征", "textarea", placeholder="粒径、晶型、孔结构、界面层或官能团"),
            _field("application_scene", "应用场景", "textarea", placeholder="电池、催化、生物医用、半导体或高温结构件"),
            _field("risk_constraint", "风险约束", "textarea", placeholder="法规、可靠性、成本、供应链或安全约束"),
            _field("evidence_source", "知识来源", "select", options=["文献", "专利", "实验数据", "客户反馈", "竞品资料"], default="实验数据"),
        ],
    }


def _knowledge_template(module: dict[str, Any]) -> dict[str, Any]:
    module_key = module.get("key", "")
    meta = {
        "literature": ("材料文献证据工作流", "检索材料文献、提取结构性能证据、关联研发假设并完成引用归档"),
        "patent-risk": ("材料专利与FTO分析", "检索相关专利、对比权利要求、评估实施风险并形成规避路线"),
        "standards": ("材料标准符合性管理", "维护标准版本、映射条款、校验研发证据并跟踪标准变更"),
        "knowledge-graph": ("材料知识图谱治理", "抽取材料实体、复核结构工艺性能关系、发布图谱并治理冲突"),
        "achievement": ("材料研发成果沉淀", "登记研发成果、组卷证据、完成价值评审并归档发布"),
    }
    title, description = meta[module_key]
    operations = _knowledge_operations_for(module)
    return {
        "template_id": f"{module_key}-entry",
        "title": title,
        "description": description,
        "operations": operations,
        "fields": operations[0]["fields"],
    }


def _industry_template(module: dict[str, Any]) -> dict[str, Any]:
    module_key = module.get("key", "")
    meta = {
        "customer-samples": ("客户材料样品协同", "登记客户需求、制定样品方案、跟踪交付验证并沉淀客户反馈"),
        "competitor": ("竞品材料对标决策", "建立竞品基线、执行样品对标、分析性能差距并生成路线建议"),
        "cost-supply": ("材料成本与供应决策", "核算材料BOM、评估供应商、验证替代材料并完成降本决策"),
        "carbon-footprint": ("材料碳足迹核算", "设定核算边界、维护排放因子、计算材料碳足迹并生成减排方案"),
    }
    title, description = meta[module_key]
    operations = _industry_operations_for(module)
    return {
        "template_id": f"{module_key}-entry",
        "title": title,
        "description": description,
        "operations": operations,
        "fields": operations[0]["fields"],
    }


def _overview_template(module: dict[str, Any]) -> dict[str, Any]:
    return {
        "template_id": "overview-command-entry",
        "title": "总览调度与批量导入",
        "description": "支持跨项目筛选、材料记录导入、任务分发、复核清单和AI周报生成",
        "operations": _overview_operations(),
        "fields": [
            _field("batch_name", "批量任务名称", required=True, placeholder="如：本周高风险材料复核"),
            _field("material_family", "材料方向", "select", options=["电池材料", "固态电解质", "陶瓷材料", "封装材料", "半导体材料"], default="固态电解质"),
            _field("scope", "处理范围", "textarea", placeholder="项目、材料、测试、风险或待办筛选条件"),
            _field("owner", "接收人/团队", required=True, placeholder="项目经理、材料工程师、测试中心"),
            _field("deadline", "完成期限", "date"),
            _field("output_type", "输出类型", "select", options=["任务清单", "导入记录", "复核清单", "周报草稿"], default="任务清单"),
        ],
    }


def _project_operations() -> list[dict[str, Any]]:
    material_options = ["固态电解质", "高镍正极", "LLZO", "石墨烯复合材料", "陶瓷基复合材料", "半导体功能材料"]
    return [
        _operation(
            "project_declare",
            "项目申报",
            "建立新材料研发目标、技术路线、阶段门与责任体系。",
            [
                _field("project_name", "项目名称", required=True, placeholder="如：高镍正极长循环寿命提升项目"),
                _field("material_family", "材料体系", "select", required=True, options=material_options),
                _field("target_property", "目标性能", required=True, placeholder="量化性能、成本与可靠性目标"),
                _field("owner", "项目负责人", required=True, placeholder="项目经理或首席材料工程师"),
                _field("stage", "起始阶段", "select", required=True, options=["概念验证", "配方筛选", "小试推进", "中试放大"], default="概念验证"),
                _field("due_date", "阶段节点", "date", required=True),
                _field("priority", "优先级", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("description", "申报依据与技术路线", "textarea", required=True, placeholder="市场需求、材料路线、关键实验、交付物和风险"),
            ],
            ai_action_label="AI生成申报材料",
            submit_label="提交项目申报",
            focus="目标性能、技术路线、阶段门和责任人",
        ),
        _operation(
            "project_import",
            "项目导入",
            "将PLM、LIMS或合作方项目映射为统一的新材料研发对象。",
            [
                _field("source_system", "来源系统", "select", required=True, options=["PLM", "LIMS", "ERP", "Excel模板", "合作方接口"]),
                _field("external_project_code", "外部项目编号", required=True, placeholder="来源系统中的唯一编号"),
                _field("project_name", "项目名称", required=True),
                _field("material_family", "材料体系", "select", required=True, options=material_options),
                _field("field_mapping", "字段映射与缺失项", "textarea", required=True, placeholder="外部字段 -> 系统字段，以及待人工补齐项"),
                _field("owner", "导入负责人", required=True),
                _field("description", "来源与导入说明", "textarea", placeholder="数据版本、附件、去重规则和异常处理"),
            ],
            ai_action_label="AI识别字段映射",
            submit_label="确认导入项目",
            focus="来源编号、字段映射、材料体系和数据完整性",
        ),
        _operation(
            "task_dispatch",
            "项目分发",
            "把材料研发目标拆分为配方、制样、表征、测试和复核任务包。",
            [
                _field("project_name", "关联项目", required=True),
                _field("task_package", "任务包", "select", required=True, options=["配方设计", "样品制备", "结构表征", "性能测试", "中试验证", "数据复核"]),
                _field("assignee_team", "执行团队", required=True, placeholder="材料组 / 工艺组 / 测试中心"),
                _field("owner", "任务负责人", required=True),
                _field("due_date", "完成期限", "date", required=True),
                _field("priority", "优先级", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("acceptance_criteria", "验收标准", "textarea", required=True, placeholder="样品数量、性能阈值、证据和复核要求"),
                _field("description", "任务说明", "textarea", placeholder="输入物、设备资源、依赖关系和交付物"),
            ],
            ai_action_label="AI拆解任务包",
            submit_label="分发研发任务",
            focus="任务依赖、执行团队、期限和验收标准",
        ),
        _operation(
            "stage_update",
            "阶段补录",
            "补录阶段门结论、证据链、风险变化和下一阶段条件。",
            [
                _field("project_name", "关联项目", required=True),
                _field("stage", "研发阶段", "select", required=True, options=["概念验证", "配方筛选", "小试推进", "中试放大", "客户验证", "归档复盘"]),
                _field("milestone_result", "阶段结论", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停", "终止"]),
                _field("evidence_refs", "关键证据", "textarea", required=True, placeholder="样品、批次、表征、测试报告和审批编号"),
                _field("risk_change", "风险变化", "textarea", placeholder="新增、关闭、升级或降级的风险"),
                _field("owner", "补录负责人", required=True),
                _field("due_date", "下一节点", "date"),
                _field("description", "阶段说明", "textarea", required=True, placeholder="达标情况、未决事项和下一阶段准入条件"),
            ],
            ai_action_label="AI汇总阶段证据",
            submit_label="保存阶段结论",
            focus="阶段结论、性能证据、风险变化和准入条件",
        ),
    ]


def _project_operations_for(module: dict[str, Any]) -> list[dict[str, Any]]:
    builders = {
        "project-portfolio": _portfolio_operations,
        "project-initiation": _initiation_operations,
        "milestone-gantt": _milestone_operations,
        "stage-review": _stage_review_operations,
        "task-kanban": _task_board_operations,
        "risk-alert": _risk_operations,
        "budget": _budget_operations,
    }
    return builders.get(module.get("key", ""), _project_operations)()


def _portfolio_operations() -> list[dict[str, Any]]:
    material_options = ["固态电解质", "高镍正极", "LLZO", "石墨烯复合材料", "陶瓷基复合材料", "半导体功能材料"]
    return [
        _operation(
            "project_declare",
            "组合入池",
            "将候选材料研发课题纳入项目组合，并明确目标性能、阶段与投入优先级。",
            [
                _field("project_name", "候选课题", required=True, placeholder="如：LLZO界面阻抗降低项目"),
                _field("material_family", "材料方向", "select", required=True, options=material_options),
                _field("target_property", "组合目标", required=True, placeholder="性能增益、技术成熟度和产业价值目标"),
                _field("stage", "当前成熟度", "select", required=True, options=["概念验证", "配方筛选", "小试推进", "中试放大"], default="概念验证"),
                _field("priority", "组合优先级", "select", required=True, options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("owner", "课题负责人", required=True),
                _field("due_date", "下次组合评审", "date", required=True),
                _field("description", "入池依据", "textarea", required=True, placeholder="应用痛点、候选路线、资源诉求与阶段交付物"),
            ],
            ai_action_label="AI生成入池评估",
            submit_label="确认组合入池",
            focus="材料方向、目标性能、成熟度、资源价值和优先级",
        ),
        _operation(
            "portfolio_score",
            "价值评分",
            "按性能潜力、成熟度、知识产权、成本和产业化价值更新组合评分。",
            [
                _field("project_name", "评分课题", required=True),
                _field("comparison_dimensions", "评分维度", "textarea", required=True),
                _field("weight_strategy", "权重规则", "textarea", required=True),
                _field("target_property", "当前达成度", required=True),
                _field("risk_level", "组合风险", "select", required=True, options=["绿色", "黄色", "红色"], default="黄色"),
                _field("owner", "评分负责人", required=True),
                _field("description", "评分说明", "textarea", required=True, placeholder="评分证据、短板与建议排序"),
            ],
            ai_action_label="AI计算组合评分",
            submit_label="保存价值评分",
            focus="评分维度、权重、性能达成、风险和排序依据",
        ),
        _operation(
            "resource_rebalance",
            "资源调配",
            "根据组合优先级重新安排材料工程、实验设备、测试和中试资源。",
            [
                _field("project_name", "目标课题", required=True),
                _field("resource_constraints", "资源缺口", "textarea", required=True),
                _field("assignee_team", "调配团队", required=True),
                _field("priority", "调配优先级", "select", required=True, options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("due_date", "资源到位日期", "date", required=True),
                _field("owner", "协调负责人", required=True),
                _field("description", "调配方案", "textarea", required=True, placeholder="人员、设备、样品和外协测试的调整方案"),
            ],
            ai_action_label="AI生成资源调配方案",
            submit_label="发布资源调配",
            focus="优先级、资源缺口、责任团队、到位日期和影响范围",
        ),
        _operation(
            "portfolio_exit",
            "退出复盘",
            "对暂停、终止或完成的材料项目形成退出结论并沉淀可复用证据。",
            [
                _field("project_name", "退出课题", required=True),
                _field("milestone_result", "退出结论", "select", required=True, options=["完成退出", "暂停观察", "路线合并", "终止"], default="暂停观察"),
                _field("evidence_refs", "复盘证据", "textarea", required=True),
                _field("risk_change", "遗留风险", "textarea", required=True),
                _field("owner", "复盘负责人", required=True),
                _field("due_date", "归档日期", "date", required=True),
                _field("description", "经验沉淀", "textarea", required=True, placeholder="有效假设、失败边界、样品数据和可复用工艺"),
            ],
            ai_action_label="AI汇总退出复盘",
            submit_label="归档退出结论",
            focus="退出原因、证据链、遗留风险和可复用研发知识",
        ),
    ]


def _initiation_operations() -> list[dict[str, Any]]:
    material_options = ["固态电解质", "高镍正极", "LLZO", "石墨烯复合材料", "陶瓷基复合材料", "半导体功能材料"]
    return [
        _operation(
            "project_declare",
            "需求立项",
            "将应用痛点转化为材料体系、目标性能和验证周期明确的立项需求。",
            [
                _field("project_name", "立项课题", required=True),
                _field("material_family", "候选材料体系", "select", required=True, options=material_options),
                _field("application_scene", "应用痛点", "textarea", required=True),
                _field("target_property", "量化目标", required=True),
                _field("owner", "立项负责人", required=True),
                _field("due_date", "评审日期", "date", required=True),
                _field("description", "立项假设", "textarea", required=True, placeholder="问题边界、技术假设、验证方法和预期价值"),
            ],
            ai_action_label="AI生成立项需求",
            submit_label="提交立项需求",
            focus="应用痛点、材料体系、量化目标、技术假设和评审日期",
        ),
        _operation(
            "route_assessment",
            "路线评估",
            "对候选材料路线进行性能潜力、可制造性、成本和风险边界比较。",
            [
                _field("project_name", "关联课题", required=True),
                _field("candidate_materials", "候选路线", "textarea", required=True),
                _field("comparison_dimensions", "评估维度", "textarea", required=True),
                _field("threshold_conditions", "淘汰阈值", "textarea", required=True),
                _field("risk_constraint", "关键约束", "textarea", required=True),
                _field("owner", "路线负责人", required=True),
                _field("description", "路线建议", "textarea", required=True),
            ],
            ai_action_label="AI对比候选路线",
            submit_label="保存路线评估",
            focus="候选材料、评估维度、淘汰阈值、关键约束和推荐路线",
        ),
        _operation(
            "expert_review",
            "专家评审",
            "组织材料、工艺、测试和产业专家基于证据完成立项评审。",
            [
                _field("project_name", "评审课题", required=True),
                _field("evidence_refs", "评审证据", "textarea", required=True),
                _field("review_standard", "评审标准", "textarea", required=True),
                _field("milestone_result", "专家结论", "select", required=True, options=["通过", "有条件通过", "补充论证", "不通过"], default="有条件通过"),
                _field("approver", "主审专家", required=True),
                _field("due_date", "意见截止", "date", required=True),
                _field("description", "专家意见", "textarea", required=True),
            ],
            ai_action_label="AI整理专家意见",
            submit_label="提交专家评审",
            focus="评审证据、判定标准、专家结论、未决事项和截止日期",
        ),
        _operation(
            "initiation_decision",
            "立项决策",
            "固化立项范围、阶段目标、风险条件和首个研发节点。",
            [
                _field("project_name", "决策课题", required=True),
                _field("milestone_result", "立项结论", "select", required=True, options=["正式立项", "条件立项", "暂缓", "不立项"], default="条件立项"),
                _field("target_property", "立项目标", required=True),
                _field("risk_change", "前置条件", "textarea", required=True),
                _field("owner", "项目负责人", required=True),
                _field("due_date", "首个阶段门", "date", required=True),
                _field("description", "决策边界", "textarea", required=True, placeholder="范围、资源、目标、停止条件与首阶段交付物"),
            ],
            ai_action_label="AI生成立项决策单",
            submit_label="发布立项结论",
            focus="立项结论、目标边界、前置条件、负责人和阶段门",
        ),
    ]


def _milestone_operations() -> list[dict[str, Any]]:
    task_options = ["配方设计", "样品制备", "结构表征", "性能测试", "中试验证", "客户送样"]
    return [
        _operation(
            "milestone_baseline",
            "排程基线",
            "建立配方、样品、表征、测试和中试任务的时间基线与交付标准。",
            [
                _field("project_name", "关联项目", required=True),
                _field("stage", "研发阶段", "select", required=True, options=["概念验证", "配方筛选", "小试推进", "中试放大", "客户验证"]),
                _field("task_package", "关键节点", "select", required=True, options=task_options),
                _field("owner", "节点负责人", required=True),
                _field("due_date", "计划完成", "date", required=True),
                _field("acceptance_criteria", "节点交付物", "textarea", required=True),
                _field("description", "排程说明", "textarea", required=True, placeholder="前置输入、计划周期、样品数量和测试出口"),
            ],
            ai_action_label="AI生成研发排程",
            submit_label="保存排程基线",
            focus="研发阶段、关键节点、负责人、周期、交付物和依赖",
        ),
        _operation(
            "dependency_update",
            "依赖调整",
            "调整样品、设备、测试和数据复核之间的前后依赖。",
            [
                _field("project_name", "关联项目", required=True),
                _field("task_package", "调整节点", "select", required=True, options=task_options),
                _field("experiment_scope", "前置任务", "textarea", required=True),
                _field("resource_constraints", "资源约束", "textarea", required=True),
                _field("due_date", "调整后节点", "date", required=True),
                _field("owner", "调整负责人", required=True),
                _field("description", "依赖变更说明", "textarea", required=True),
            ],
            ai_action_label="AI分析关键依赖",
            submit_label="更新任务依赖",
            focus="前置任务、设备资源、样品流转、调整日期和影响范围",
        ),
        _operation(
            "delay_recovery",
            "延期纠偏",
            "针对低裕量节点生成赶工、替代资源、复测并行和基线调整方案。",
            [
                _field("project_name", "关联项目", required=True),
                _field("risk_type", "延期原因", "select", required=True, options=["设备资源", "样品制备", "测试复测", "资料交付", "技术性能"]),
                _field("trigger_condition", "触发事实", "textarea", required=True),
                _field("mitigation_action", "纠偏动作", "textarea", required=True),
                _field("owner", "纠偏负责人", required=True),
                _field("due_date", "恢复日期", "date", required=True),
                _field("description", "基线影响", "textarea", required=True),
            ],
            ai_action_label="AI生成纠偏方案",
            submit_label="发布延期纠偏",
            focus="延期原因、触发事实、纠偏动作、恢复日期和基线影响",
        ),
        _operation(
            "baseline_publish",
            "基线发布",
            "冻结已确认的里程碑版本并通知材料、实验、测试和项目团队。",
            [
                _field("project_name", "关联项目", required=True),
                _field("milestone_result", "基线状态", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停"]),
                _field("evidence_refs", "基线证据", "textarea", required=True),
                _field("recipient", "通知团队", required=True),
                _field("due_date", "生效日期", "date", required=True),
                _field("owner", "发布负责人", required=True),
                _field("description", "版本说明", "textarea", required=True),
            ],
            ai_action_label="AI校验排程基线",
            submit_label="发布里程碑基线",
            focus="基线状态、关联证据、通知范围、生效日期和版本说明",
        ),
    ]


def _stage_review_operations() -> list[dict[str, Any]]:
    stage_options = ["概念验证", "配方筛选", "小试推进", "中试放大", "客户验证"]
    return [
        _operation(
            "review_package",
            "评审包提交",
            "汇集阶段目标、样品批次、原始数据、测试报告和风险清单。",
            [
                _field("project_name", "评审项目", required=True),
                _field("stage", "当前阶段", "select", required=True, options=stage_options),
                _field("evidence_refs", "阶段证据", "textarea", required=True),
                _field("target_property", "指标达成", required=True),
                _field("owner", "材料包负责人", required=True),
                _field("due_date", "评审日期", "date", required=True),
                _field("description", "评审包说明", "textarea", required=True),
            ],
            ai_action_label="AI整理阶段评审包",
            submit_label="提交阶段评审包",
            focus="阶段目标、样品批次、性能证据、风险清单和评审日期",
        ),
        _operation(
            "gate_scoring",
            "门禁评分",
            "按性能阈值、配方冻结、样品一致性、工艺窗口和风险关闭评分。",
            [
                _field("project_name", "评审项目", required=True),
                _field("threshold_conditions", "门禁指标", "textarea", required=True),
                _field("review_standard", "评分规则", "textarea", required=True),
                _field("milestone_result", "评分结论", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停"]),
                _field("approver", "评分专家", required=True),
                _field("due_date", "评分日期", "date", required=True),
                _field("description", "评分说明", "textarea", required=True),
            ],
            ai_action_label="AI计算门禁评分",
            submit_label="保存门禁评分",
            focus="门禁指标、评分规则、达标证据、专家结论和短板",
        ),
        _operation(
            "remediation",
            "整改闭环",
            "将未决问题转为责任人、验证动作、完成日期和关闭证据明确的整改项。",
            [
                _field("project_name", "评审项目", required=True),
                _field("risk_level", "问题等级", "select", required=True, options=["绿色", "黄色", "红色"], default="黄色"),
                _field("risk_change", "未决问题", "textarea", required=True),
                _field("mitigation_action", "整改动作", "textarea", required=True),
                _field("owner", "整改负责人", required=True),
                _field("due_date", "关闭期限", "date", required=True),
                _field("evidence_refs", "关闭证据", "textarea", required=True),
                _field("description", "复核说明", "textarea"),
            ],
            ai_action_label="AI拆解整改事项",
            submit_label="发布整改清单",
            focus="未决问题、风险等级、整改动作、关闭期限和证据",
        ),
        _operation(
            "stage_update",
            "放行签审",
            "固化阶段门决策、签审角色、适用边界和下一阶段准入条件。",
            [
                _field("project_name", "评审项目", required=True),
                _field("milestone_result", "放行结论", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停", "终止"]),
                _field("approver", "签审人", required=True),
                _field("evidence_refs", "签审证据", "textarea", required=True),
                _field("due_date", "决策日期", "date", required=True),
                _field("risk_change", "附带条件", "textarea", required=True),
                _field("description", "放行边界", "textarea", required=True),
            ],
            ai_action_label="AI生成放行决策",
            submit_label="完成放行签审",
            focus="放行结论、签审证据、附带条件、适用边界和下一阶段",
        ),
    ]


def _task_board_operations() -> list[dict[str, Any]]:
    task_options = ["配方设计", "样品制备", "结构表征", "性能测试", "中试验证", "数据复核"]
    return [
        _operation(
            "task_dispatch",
            "任务创建",
            "将材料研发目标拆成具备输入、负责人、期限和验收标准的任务。",
            [
                _field("project_name", "关联项目", required=True),
                _field("task_package", "任务类型", "select", required=True, options=task_options),
                _field("assignee_team", "执行团队", required=True),
                _field("owner", "任务负责人", required=True),
                _field("due_date", "完成期限", "date", required=True),
                _field("priority", "任务优先级", "select", required=True, options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("acceptance_criteria", "验收标准", "textarea", required=True),
                _field("description", "任务输入与交付", "textarea", required=True),
            ],
            ai_action_label="AI拆解研发任务",
            submit_label="创建研发任务",
            focus="任务输入、执行团队、优先级、期限、交付物和验收标准",
        ),
        _operation(
            "dependency_link",
            "依赖编排",
            "绑定配方、样品、设备、表征和测试任务之间的先后关系。",
            [
                _field("project_name", "关联项目", required=True),
                _field("task_package", "目标任务", "select", required=True, options=task_options),
                _field("experiment_scope", "前置输入", "textarea", required=True),
                _field("resource_constraints", "资源与并行约束", "textarea", required=True),
                _field("owner", "编排负责人", required=True),
                _field("due_date", "最晚启动日", "date", required=True),
                _field("description", "依赖说明", "textarea", required=True),
            ],
            ai_action_label="AI分析任务依赖",
            submit_label="保存依赖关系",
            focus="前置输入、并行条件、设备资源、最晚启动日和阻塞出口",
        ),
        _operation(
            "progress_update",
            "进度回填",
            "回填任务进展、阶段结果、关联证据和阻塞变化。",
            [
                _field("project_name", "关联项目", required=True),
                _field("task_package", "回填任务", "select", required=True, options=task_options),
                _field("stage", "当前阶段", "select", required=True, options=["概念验证", "配方筛选", "小试推进", "中试放大", "客户验证"]),
                _field("milestone_result", "执行状态", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停"]),
                _field("evidence_refs", "进展证据", "textarea", required=True),
                _field("risk_change", "阻塞与风险", "textarea", required=True),
                _field("owner", "回填人", required=True),
                _field("description", "进展说明", "textarea", required=True),
            ],
            ai_action_label="AI汇总任务进展",
            submit_label="更新任务进度",
            focus="执行状态、阶段结果、关联证据、阻塞风险和下一动作",
        ),
        _operation(
            "task_accept",
            "任务验收",
            "依据样品、测试数据和人工复核记录完成任务验收。",
            [
                _field("project_name", "关联项目", required=True),
                _field("task_package", "验收任务", "select", required=True, options=task_options),
                _field("acceptance_criteria", "验收标准", "textarea", required=True),
                _field("milestone_result", "验收结论", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停"]),
                _field("evidence_refs", "验收证据", "textarea", required=True),
                _field("approver", "验收人", required=True),
                _field("description", "验收意见", "textarea", required=True),
            ],
            ai_action_label="AI核对验收证据",
            submit_label="完成任务验收",
            focus="验收标准、样品与测试证据、验收结论和未关闭事项",
        ),
    ]


def _risk_operations() -> list[dict[str, Any]]:
    risk_types = ["技术性能", "批次一致性", "设备资源", "数据质量", "供应链", "安全合规"]
    return [
        _operation(
            "risk_register",
            "风险登记",
            "登记材料性能、批次、设备、数据或供应链风险并明确影响边界。",
            [
                _field("project_name", "关联项目", required=True),
                _field("risk_type", "风险类型", "select", required=True, options=risk_types),
                _field("risk_level", "风险等级", "select", required=True, options=["绿色", "黄色", "红色"], default="黄色"),
                _field("trigger_condition", "风险事实", "textarea", required=True),
                _field("impact_scope", "影响范围", "textarea", required=True),
                _field("owner", "风险负责人", required=True),
                _field("due_date", "计划关闭", "date", required=True),
                _field("description", "风险说明", "textarea", required=True),
            ],
            ai_action_label="AI识别风险边界",
            submit_label="登记研发风险",
            focus="风险类型、等级、触发事实、影响范围、负责人和关闭日期",
        ),
        _operation(
            "alert_rule",
            "预警规则",
            "配置性能阈值、批间波动、任务延期和数据异常的自动预警规则。",
            [
                _field("project_name", "关联项目", required=True),
                _field("risk_type", "监控风险", "select", required=True, options=risk_types),
                _field("trigger_condition", "触发条件", "textarea", required=True),
                _field("threshold_conditions", "指标阈值", "textarea", required=True),
                _field("recipient", "通知对象", required=True),
                _field("owner", "规则负责人", required=True),
                _field("description", "升级规则", "textarea", required=True),
            ],
            ai_action_label="AI生成预警阈值",
            submit_label="启用预警规则",
            focus="监控对象、触发条件、指标阈值、通知范围和升级规则",
        ),
        _operation(
            "mitigation_plan",
            "处置计划",
            "制定复测、工艺修正、替代资源和阶段阻断等风险处置方案。",
            [
                _field("project_name", "关联项目", required=True),
                _field("risk_level", "当前等级", "select", required=True, options=["绿色", "黄色", "红色"], default="黄色"),
                _field("mitigation_action", "处置动作", "textarea", required=True),
                _field("resource_constraints", "资源需求", "textarea", required=True),
                _field("owner", "处置负责人", required=True),
                _field("due_date", "处置期限", "date", required=True),
                _field("description", "验证与降级条件", "textarea", required=True),
            ],
            ai_action_label="AI生成风险处置",
            submit_label="发布处置计划",
            focus="风险等级、处置动作、资源需求、期限和降级条件",
        ),
        _operation(
            "risk_close",
            "风险关闭",
            "基于复测结果、工艺验证和人工复核完成风险关闭或降级。",
            [
                _field("project_name", "关联项目", required=True),
                _field("evidence_refs", "关闭证据", "textarea", required=True),
                _field("review_standard", "关闭标准", "textarea", required=True),
                _field("milestone_result", "复核结论", "select", required=True, options=["通过", "有条件通过", "继续验证", "暂停"]),
                _field("approver", "复核人", required=True),
                _field("due_date", "复核日期", "date", required=True),
                _field("description", "关闭说明", "textarea", required=True),
            ],
            ai_action_label="AI核对关闭证据",
            submit_label="完成风险关闭",
            focus="关闭证据、判定标准、复核结论、遗留条件和复核人",
        ),
    ]


def _budget_operations() -> list[dict[str, Any]]:
    material_options = ["固态电解质", "高镍正极", "LLZO", "石墨烯复合材料", "陶瓷基复合材料", "半导体功能材料"]
    return [
        _operation(
            "budget_plan",
            "预算编制",
            "按材料、制样、表征测试、设备和外协费用编制阶段预算。",
            [
                _field("project_name", "预算项目", required=True),
                _field("material_family", "材料方向", "select", required=True, options=material_options),
                _field("budget_total", "预算总额", required=True),
                _field("material_cost", "材料与制样", required=True),
                _field("equipment_cost", "设备与工装", required=True),
                _field("external_test_cost", "外协测试", required=True),
                _field("owner", "预算负责人", required=True),
                _field("due_date", "预算周期截止", "date", required=True),
                _field("description", "编制依据", "textarea", required=True),
            ],
            ai_action_label="AI生成预算结构",
            submit_label="提交研发预算",
            focus="材料方向、预算总额、制样、设备、外协测试和编制依据",
        ),
        _operation(
            "expense_request",
            "费用申请",
            "申请原材料、样品制备、设备使用、测试或外协服务费用。",
            [
                _field("project_name", "关联项目", required=True),
                _field("expense_category", "费用类别", "select", required=True, options=["原材料与样品制备", "设备使用", "表征测试", "外协服务", "中试验证"]),
                _field("budget_amount", "申请金额", required=True),
                _field("scope", "费用用途", "textarea", required=True),
                _field("recipient", "供应方/执行方", required=True),
                _field("owner", "申请人", required=True),
                _field("due_date", "需要日期", "date", required=True),
                _field("description", "必要性说明", "textarea", required=True),
            ],
            ai_action_label="AI核对费用依据",
            submit_label="提交费用申请",
            focus="费用类别、金额、用途、执行方、需要日期和必要性",
        ),
        _operation(
            "budget_adjust",
            "预算调整",
            "根据路线变更、复测、中试或供应价格变化调整阶段预算。",
            [
                _field("project_name", "关联项目", required=True),
                _field("budget_delta", "调整额度", required=True),
                _field("cost_reason", "调整原因", "textarea", required=True),
                _field("impact_scope", "研发影响", "textarea", required=True),
                _field("approver", "审批人", required=True),
                _field("due_date", "生效日期", "date", required=True),
                _field("description", "调整后结构", "textarea", required=True),
            ],
            ai_action_label="AI分析预算偏差",
            submit_label="提交预算调整",
            focus="调整额度、变化原因、研发影响、审批人和调整后结构",
        ),
        _operation(
            "cost_review",
            "成本复核",
            "复核阶段实际支出、预算偏差、材料成本和下一阶段资金需求。",
            [
                _field("project_name", "复核项目", required=True),
                _field("metric_scope", "成本口径", "textarea", required=True),
                _field("evidence_refs", "费用证据", "textarea", required=True),
                _field("conclusion", "偏差结论", "textarea", required=True),
                _field("owner", "复核负责人", required=True),
                _field("due_date", "复核日期", "date", required=True),
                _field("description", "下一阶段建议", "textarea", required=True),
            ],
            ai_action_label="AI汇总成本偏差",
            submit_label="完成成本复核",
            focus="成本口径、支出证据、预算偏差、复核结论和下一阶段需求",
        ),
    ]


def _material_operations() -> list[dict[str, Any]]:
    family_options = ["固态电解质", "LLZO", "高镍正极", "半导体材料", "高分子材料", "陶瓷材料", "纳米材料"]
    quality_options = ["待复核", "已复核", "异常复核", "归档"]
    return [
        _operation(
            "material_import",
            "材料导入",
            "建立材料主数据、组成配比、牌号与来源证据。",
            [
                _field("material_name", "材料名称", required=True, placeholder="如：LLZO固态电解质粉体"),
                _field("material_family", "材料体系", "select", required=True, options=family_options),
                _field("material_grade", "牌号/版本", required=True, placeholder="研发牌号、配方版本或供应牌号"),
                _field("sample_code", "关联样品编号", placeholder="已有样品上下文时自动关联"),
                _field("composition", "组成/配比", required=True, placeholder="主材、掺杂、包覆与添加剂比例"),
                _field("data_source", "数据来源", "select", required=True, options=["实验室导入", "测试中心回传", "供应商资料", "历史项目迁移"]),
                _field("source_data", "来源证据", "textarea", required=True, placeholder="原始记录、文献、供应商报告或项目编号"),
                _field("quality_status", "质量状态", "select", options=quality_options, default="待复核"),
            ],
            ai_action_label="AI解析材料主数据",
            submit_label="导入材料",
            focus="材料名称、组成配比、牌号、来源和质量状态",
        ),
        _operation(
            "sample_register",
            "样品登记",
            "登记样品谱系、来源批次、制备路线和存储条件。",
            [
                _field("sample_code", "样品编号", required=True, placeholder="如：SMP-LLZO-2607-017"),
                _field("material_name", "材料/配方", required=True),
                _field("parent_batch", "来源批次", required=True, placeholder="原料批次或实验批次编号"),
                _field("composition", "样品组成", required=True),
                _field("process_route", "制备路线", "textarea", required=True, placeholder="混料、成型、烧结、包覆和后处理"),
                _field("storage_condition", "存储条件", required=True, placeholder="温湿度、气氛、容器和有效期"),
                _field("quality_status", "样品状态", "select", options=quality_options, default="待复核"),
            ],
            ai_action_label="AI补齐样品谱系",
            submit_label="登记样品",
            focus="样品编号、来源批次、制备路线和存储条件",
        ),
        _operation(
            "batch_update",
            "批次修改",
            "维护实验批次的工艺窗口、偏差、责任人和放行状态。",
            [
                _field("batch_name", "批次编号", required=True, placeholder="如：BAT-LLZO-2607-B04"),
                _field("material_name", "材料/配方", required=True),
                _field("process_route", "实际工艺路线", "textarea", required=True),
                _field("process_window", "关键参数窗口", "textarea", required=True, placeholder="温度、时间、气氛、压力和设备"),
                _field("deviation_notes", "偏差与处置", "textarea", placeholder="计划值、实际值、偏差原因和处置结果"),
                _field("owner", "批次负责人", required=True),
                _field("quality_status", "批次状态", "select", options=quality_options, default="待复核"),
            ],
            ai_action_label="AI识别批次偏差",
            submit_label="保存批次变更",
            focus="工艺实绩、参数偏差、责任人和批次放行状态",
        ),
        _operation(
            "characterization_bind",
            "表征绑定",
            "将XRD、SEM、TEM、Raman等结构证据绑定到样品谱系。",
            [
                _field("sample_code", "样品编号", required=True),
                _field("characterization_type", "表征类型", "select", required=True, options=["XRD", "SEM", "TEM", "Raman", "XPS", "FTIR", "CT"]),
                _field("instrument", "仪器/工位", required=True),
                _field("result_id", "结果编号", required=True, placeholder="原始数据或报告唯一编号"),
                _field("structure_summary", "结构结论", "textarea", required=True, placeholder="晶相、形貌、缺陷、界面和粒径结论"),
                _field("evidence_refs", "原始证据", "textarea", required=True, placeholder="数据文件、图谱、处理方法和复核记录"),
                _field("quality_status", "判读状态", "select", options=quality_options, default="待复核"),
            ],
            ai_action_label="AI提取表征结论",
            submit_label="绑定表征证据",
            focus="样品谱系、仪器数据、结构结论和证据完整性",
        ),
    ]


def _experiment_operations() -> list[dict[str, Any]]:
    family_options = ["固态电解质", "LLZO", "高镍正极", "陶瓷基复合材料", "催化材料", "涂层材料"]
    return [
        _operation(
            "experiment_plan",
            "实验方案",
            "设计材料假设、DOE变量、工艺窗口和质量门。",
            [
                _field("experiment_goal", "实验目标", required=True),
                _field("material_family", "材料体系", "select", required=True, options=family_options),
                _field("hypothesis", "材料假设", "textarea", required=True, placeholder="组成/结构/工艺如何影响目标性能"),
                _field("variables", "变量与水平", "textarea", required=True, placeholder="因素、水平、对照和重复次数"),
                _field("process_window", "工艺窗口", required=True),
                _field("batch_size", "实验组合数", "number", required=True, default=3),
                _field("owner", "实验负责人", required=True),
                _field("safety_notes", "安全与质量门", "textarea", required=True),
            ],
            ai_action_label="AI生成DOE方案",
            submit_label="创建实验方案",
            focus="材料假设、变量水平、工艺窗口和质量门",
        ),
        _operation(
            "lab_import",
            "实验室导入",
            "导入外部实验室批次、设备、原始字段与质量状态。",
            [
                _field("source_lab", "来源实验室", required=True),
                _field("external_batch_code", "外部批次编号", required=True),
                _field("material_family", "材料体系", "select", required=True, options=family_options),
                _field("imported_fields", "导入字段", "textarea", required=True, placeholder="配方、工艺、设备、环境和结果字段"),
                _field("equipment", "关联设备", required=True),
                _field("owner", "导入负责人", required=True),
                _field("quality_status", "数据状态", "select", options=["待复核", "已复核", "异常复核", "归档"], default="待复核"),
            ],
            ai_action_label="AI映射实验字段",
            submit_label="导入实验记录",
            focus="外部批次、字段映射、设备和数据质量",
        ),
        _operation(
            "process_window",
            "工艺窗口",
            "定义材料工艺参数的上下限、目标值与证据依据。",
            [
                _field("material_family", "材料体系", "select", required=True, options=family_options),
                _field("process_stage", "工艺阶段", "select", required=True, options=["混料", "成型", "烧结", "包覆", "退火", "涂布", "后处理"]),
                _field("parameter_name", "参数名称", required=True, placeholder="温度、时间、压力、气氛或速度"),
                _field("lower_limit", "下限", required=True),
                _field("target_value", "目标值", required=True),
                _field("upper_limit", "上限", required=True),
                _field("evidence_refs", "窗口依据", "textarea", required=True, placeholder="DOE结果、历史批次、文献或设备能力"),
                _field("owner", "工艺负责人", required=True),
            ],
            ai_action_label="AI计算参数窗口",
            submit_label="发布工艺窗口",
            focus="工艺阶段、参数上下限、目标值和证据依据",
        ),
        _operation(
            "equipment_update",
            "设备修改",
            "维护实验设备状态、校准、可用性和影响批次。",
            [
                _field("equipment", "设备/工位", required=True),
                _field("equipment_status", "设备状态", "select", required=True, options=["可用", "受限使用", "维护中", "校准中", "停用"]),
                _field("location", "位置", required=True),
                _field("calibration_date", "最近校准日期", "date"),
                _field("availability", "预约状态", "select", options=["可预约", "维护中", "受限使用", "停用"], default="可预约"),
                _field("owner", "设备责任人", required=True),
                _field("notes", "变更说明", "textarea", required=True, placeholder="维护原因、影响批次、替代设备和恢复条件"),
            ],
            ai_action_label="AI评估设备影响",
            submit_label="保存设备变更",
            focus="设备状态、校准、影响批次和替代方案",
        ),
    ]


def _test_operations() -> list[dict[str, Any]]:
    test_options = ["电化学性能", "热学性能", "力学性能", "光学性能", "粒径分布", "可靠性"]
    return [
        _operation(
            "test_submit",
            "测试申请",
            "提交样品、测试条件、目标指标和交付要求。",
            [
                _field("sample_code", "样品编号", required=True),
                _field("test_type", "测试类型", "select", required=True, options=test_options),
                _field("condition", "测试条件", "textarea", required=True),
                _field("target_metric", "目标指标", required=True),
                _field("report_owner", "测试负责人", required=True),
                _field("due_date", "报告期限", "date", required=True),
                _field("priority", "优先级", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P2-中"),
            ],
            ai_action_label="AI生成测试委托",
            submit_label="提交测试申请",
            focus="样品、测试条件、目标指标和报告期限",
        ),
        _operation(
            "result_import",
            "结果导入",
            "绑定原始数据、结果值、不确定度和判读结论。",
            [
                _field("sample_code", "样品编号", required=True),
                _field("test_type", "测试类型", "select", required=True, options=test_options),
                _field("result_value", "测试结果", required=True),
                _field("data_file", "原始数据编号", required=True, placeholder="文件、任务或仪器数据编号"),
                _field("condition", "实测条件", "textarea", required=True),
                _field("uncertainty", "不确定度/离散性", required=True),
                _field("conclusion", "判读结论", "textarea", required=True),
                _field("report_owner", "判读人", required=True),
            ],
            ai_action_label="AI判读测试结果",
            submit_label="导入测试结果",
            focus="原始数据、结果值、不确定度和判读结论",
        ),
        _operation(
            "retest_request",
            "复测申请",
            "针对离群点、设备偏差或样品异常发起复测。",
            [
                _field("sample_code", "样品编号", required=True),
                _field("test_type", "测试类型", "select", required=True, options=test_options),
                _field("original_result", "原测试结果", required=True),
                _field("retest_reason", "复测原因", "textarea", required=True),
                _field("retest_scope", "复测范围", "textarea", required=True, placeholder="样品数量、条件、设备和对照组"),
                _field("report_owner", "复测负责人", required=True),
                _field("due_date", "复测期限", "date", required=True),
            ],
            ai_action_label="AI定位异常原因",
            submit_label="发起复测",
            focus="原始结果、异常原因、复测范围和对照条件",
        ),
        _operation(
            "report_summary",
            "报告总结",
            "沉淀测试结论、证据等级、风险和下一步动作。",
            [
                _field("sample_code", "样品编号", required=True),
                _field("test_type", "测试类型", "select", required=True, options=test_options),
                _field("result_value", "核心结果", required=True),
                _field("conclusion", "报告结论", "textarea", required=True),
                _field("evidence_refs", "证据与报告编号", "textarea", required=True),
                _field("risk_constraint", "风险与限制", "textarea"),
                _field("next_action", "下一步动作", "textarea", required=True),
                _field("report_owner", "报告负责人", required=True),
            ],
            ai_action_label="AI提炼报告结论",
            submit_label="沉淀报告结论",
            focus="核心结果、证据等级、风险限制和下一步动作",
        ),
    ]


def _lab_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "resource_register",
            "资源登记",
            "登记设备、试剂、耗材和安全资料的责任与可用状态。",
            [
                _field("resource_name", "资源名称", required=True),
                _field("resource_type", "资源类型", "select", required=True, options=["设备", "试剂", "耗材", "安全资料", "培训记录"]),
                _field("resource_id", "资源编号", required=True),
                _field("location", "位置/库存", required=True),
                _field("owner", "责任人", required=True),
                _field("availability", "可用状态", "select", options=["可预约", "维护中", "受限使用", "停用"], default="可预约"),
                _field("safety_level", "安全等级", "select", options=["普通", "关注", "危险", "高危"], default="关注"),
                _field("notes", "登记说明", "textarea"),
            ],
            ai_action_label="AI识别资源属性",
            submit_label="登记实验资源",
            focus="资源编号、位置、责任人、可用性和安全等级",
        ),
        _operation(
            "resource_update",
            "信息修改",
            "更新资源状态、校准、库存位置和影响范围。",
            [
                _field("resource_id", "资源编号", required=True),
                _field("resource_name", "资源名称", required=True),
                _field("availability", "变更后状态", "select", required=True, options=["可预约", "维护中", "受限使用", "停用"]),
                _field("location", "位置/库存", required=True),
                _field("calibration_date", "校准/盘点日期", "date"),
                _field("owner", "责任人", required=True),
                _field("notes", "修改原因与影响", "textarea", required=True),
            ],
            ai_action_label="AI评估资源影响",
            submit_label="保存资源变更",
            focus="资源状态、校准库存、影响实验和恢复条件",
        ),
        _operation(
            "booking_rule",
            "预约规则",
            "配置设备资格、预约窗口、最长时长和冲突处置。",
            [
                _field("resource_name", "设备/工位", required=True),
                _field("booking_window", "可预约窗口", required=True, placeholder="工作日08:00-22:00"),
                _field("max_duration", "单次最长时长", required=True, placeholder="如：8小时"),
                _field("qualification", "使用资格", "textarea", required=True, placeholder="培训、授权、材料类型和安全等级"),
                _field("conflict_strategy", "冲突规则", "textarea", required=True, placeholder="优先级、取消、候补和维护时段"),
                _field("owner", "规则维护人", required=True),
                _field("notes", "补充说明", "textarea"),
            ],
            ai_action_label="AI生成预约规则",
            submit_label="发布预约规则",
            focus="预约窗口、使用资格、时长限制和冲突策略",
        ),
        _operation(
            "safety_training",
            "安全培训",
            "登记材料危害、设备操作和实验室准入培训。",
            [
                _field("training_name", "培训主题", required=True),
                _field("safety_level", "安全等级", "select", required=True, options=["普通", "关注", "危险", "高危"]),
                _field("target_team", "培训对象", required=True),
                _field("trainer", "讲师/负责人", required=True),
                _field("training_date", "培训日期", "date", required=True),
                _field("expiry_date", "资质到期日", "date"),
                _field("evidence_refs", "签到与考核证据", "textarea", required=True),
                _field("notes", "材料危害与操作要点", "textarea", required=True),
            ],
            ai_action_label="AI生成安全要点",
            submit_label="归档培训记录",
            focus="材料危害、设备操作、培训对象和准入证据",
        ),
    ]


def _ai_operations() -> list[dict[str, Any]]:
    review_options = ["需要", "不需要", "仅异常复核"]
    return [
        _operation(
            "ai_form_fill",
            "AI填表",
            "根据当前研发对象补齐指定业务表单并生成复核清单。",
            [
                _field("instruction", "填写指令", "textarea", required=True),
                _field("target_form", "目标表单", "select", required=True, options=["项目申报", "材料主数据", "实验方案", "测试申请", "阶段门审批"]),
                _field("project_name", "关联项目"),
                _field("material_family", "材料体系"),
                _field("objective", "填写目标", required=True),
                _field("source_data", "引用数据", "textarea", required=True),
                _field("human_review", "人工复核", "select", options=review_options, default="需要"),
            ],
            ai_action_label="AI解析并填表",
            submit_label="生成表单草稿",
            focus="目标表单、引用数据、缺失字段和复核规则",
        ),
        _operation(
            "ai_compare",
            "AI对比",
            "按性能、工艺、成本、碳足迹和风险对比候选材料。",
            [
                _field("instruction", "对比指令", "textarea", required=True),
                _field("candidate_materials", "候选材料", "textarea", required=True, placeholder="每行一个材料、配方或样品编号"),
                _field("comparison_dimensions", "对比维度", "textarea", required=True),
                _field("weight_strategy", "权重策略", required=True, placeholder="性能40% / 工艺25% / 风险20% / 成本15%"),
                _field("threshold_conditions", "硬约束", "textarea", placeholder="必须满足的阈值和淘汰条件"),
                _field("objective", "推荐目标", required=True),
                _field("human_review", "人工复核", "select", options=review_options, default="需要"),
            ],
            ai_action_label="AI运行材料对比",
            submit_label="生成对比草稿",
            focus="候选材料、评价维度、权重和硬约束",
        ),
        _operation(
            "ai_schedule",
            "AI排程",
            "结合样品、设备、人员与质量门生成研发排程。",
            [
                _field("instruction", "排程指令", "textarea", required=True),
                _field("project_name", "关联项目", required=True),
                _field("experiment_scope", "实验与测试范围", "textarea", required=True),
                _field("resource_constraints", "资源约束", "textarea", required=True, placeholder="设备、人员、物料、气氛和并行限制"),
                _field("due_date", "目标完成日期", "date", required=True),
                _field("priority", "优先级", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("objective", "排程目标", required=True),
                _field("human_review", "人工复核", "select", options=review_options, default="需要"),
            ],
            ai_action_label="AI生成研发排程",
            submit_label="生成排程草稿",
            focus="任务依赖、资源约束、质量门和目标日期",
        ),
        _operation(
            "ai_report",
            "生成报表",
            "从研发证据链生成阶段、性能、风险或综合报表。",
            [
                _field("instruction", "报表指令", "textarea", required=True),
                _field("report_type", "报表类型", "select", required=True, options=["项目进展", "材料性能", "实验批次", "风险复核", "成本与碳足迹", "综合周报"]),
                _field("report_period", "统计周期", "select", required=True, options=["本周", "本月", "当前阶段", "自定义周期"], default="本周"),
                _field("metric_scope", "指标口径", "textarea", required=True),
                _field("output_format", "输出格式", "select", options=["在线报表", "PDF", "Excel", "PDF + Excel"], default="在线报表"),
                _field("recipient", "接收人/团队", required=True),
                _field("objective", "报表用途", required=True),
                _field("human_review", "人工复核", "select", options=review_options, default="需要"),
            ],
            ai_action_label="AI生成报表结构",
            submit_label="生成报表草稿",
            focus="统计周期、指标口径、证据来源和接收范围",
        ),
    ]


def _topic_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "topic_create",
            "专题建档",
            "建立材料体系、结构特征、应用场景和知识边界。",
            [
                _field("topic_name", "专题名称", required=True),
                _field("material_family", "材料体系", required=True),
                _field("structure_feature", "结构特征", "textarea", required=True),
                _field("application_scene", "应用场景", "textarea", required=True),
                _field("risk_constraint", "风险约束", "textarea", required=True),
                _field("evidence_source", "首要知识来源", "select", options=["文献", "专利", "实验数据", "客户反馈", "竞品资料"], default="实验数据"),
            ],
            ai_action_label="AI构建专题框架",
            submit_label="创建材料专题",
            focus="材料体系、结构特征、应用场景和知识边界",
        ),
        _operation(
            "evidence_import",
            "证据导入",
            "导入文献、专利、实验或客户证据并标注可信度。",
            [
                _field("topic_name", "关联专题", required=True),
                _field("evidence_source", "证据类型", "select", required=True, options=["文献", "专利", "实验数据", "客户反馈", "竞品资料"]),
                _field("evidence_title", "证据标题", required=True),
                _field("evidence_id", "DOI/专利/记录编号", required=True),
                _field("evidence_date", "证据日期", "date"),
                _field("evidence_summary", "与材料研发的关联结论", "textarea", required=True),
                _field("confidence_level", "可信等级", "select", required=True, options=["A-直接证据", "B-可复现证据", "C-间接证据", "D-待验证"]),
            ],
            ai_action_label="AI提取知识证据",
            submit_label="导入专题证据",
            focus="来源编号、关联结论、可信等级和可追溯性",
        ),
        _operation(
            "application_update",
            "场景维护",
            "维护应用需求、客户约束、验证阶段和竞品路线。",
            [
                _field("topic_name", "关联专题", required=True),
                _field("application_scene", "应用场景", "textarea", required=True),
                _field("target_customer", "目标客户/行业", required=True),
                _field("key_requirements", "关键需求", "textarea", required=True, placeholder="性能、可靠性、法规、成本和交付"),
                _field("validation_stage", "验证阶段", "select", required=True, options=["需求确认", "样品验证", "客户测试", "中试导入", "量产评估"]),
                _field("competing_route", "竞品/替代路线", "textarea"),
                _field("risk_constraint", "场景约束", "textarea", required=True),
            ],
            ai_action_label="AI匹配应用需求",
            submit_label="更新应用场景",
            focus="客户需求、验证阶段、替代路线和场景约束",
        ),
        _operation(
            "risk_review",
            "风险复核",
            "复核技术、工艺、供应、安全、法规和知识产权风险。",
            [
                _field("topic_name", "关联专题", required=True),
                _field("risk_type", "风险类型", "select", required=True, options=["技术性能", "工艺放大", "供应链", "安全环保", "法规认证", "知识产权"]),
                _field("risk_level", "风险等级", "select", required=True, options=["红色", "黄色", "蓝色", "已关闭"]),
                _field("trigger_condition", "触发条件", "textarea", required=True),
                _field("impact_scope", "影响范围", "textarea", required=True),
                _field("mitigation_action", "缓解与验证动作", "textarea", required=True),
                _field("evidence_refs", "复核证据", "textarea", required=True),
                _field("owner", "风险责任人", required=True),
            ],
            ai_action_label="AI识别专题风险",
            submit_label="保存风险复核",
            focus="风险类型、触发条件、影响范围和验证动作",
        ),
    ]


def _knowledge_operations_for(module: dict[str, Any]) -> list[dict[str, Any]]:
    builders = {
        "literature": _literature_operations,
        "patent-risk": _patent_operations,
        "standards": _standard_operations,
        "knowledge-graph": _knowledge_graph_operations,
        "achievement": _achievement_operations,
    }
    return builders[module["key"]]()


def _industry_operations_for(module: dict[str, Any]) -> list[dict[str, Any]]:
    builders = {
        "customer-samples": _customer_sample_operations,
        "competitor": _competitor_operations,
        "cost-supply": _cost_supply_operations,
        "carbon-footprint": _carbon_operations,
    }
    return builders[module["key"]]()


def _literature_operations() -> list[dict[str, Any]]:
    confidence_options = ["A-直接证据", "B-可复现证据", "C-间接证据", "D-待验证"]
    return [
        _operation(
            "literature_search",
            "文献检索",
            "围绕材料组成、结构、工艺和目标性能建立可复现检索策略。",
            [
                _field("search_query", "检索式", "textarea", required=True),
                _field("database_scope", "文献数据库", "select", required=True, options=["Web of Science", "Scopus", "CNKI", "多库联合"]),
                _field("year_range", "时间范围", required=True),
                _field("material_family", "材料体系", required=True),
                _field("objective", "检索目标", "textarea", required=True),
                _field("owner", "检索负责人", required=True),
                _field("description", "纳入与排除规则", "textarea", required=True),
            ],
            ai_action_label="AI生成材料检索式",
            submit_label="执行文献检索",
            focus="检索词、数据库、时间范围、材料体系和筛选规则",
        ),
        _operation(
            "evidence_extract",
            "证据提取",
            "从文献中提取材料组成、结构、工艺、性能和适用边界。",
            [
                _field("evidence_title", "文献标题", required=True),
                _field("evidence_id", "DOI/文献编号", required=True),
                _field("evidence_summary", "核心结论", "textarea", required=True),
                _field("structure_feature", "结构与工艺信息", "textarea", required=True),
                _field("target_property", "性能数据", required=True),
                _field("confidence_level", "证据等级", "select", required=True, options=confidence_options),
                _field("owner", "提取人", required=True),
                _field("evidence_date", "发表日期", "date"),
            ],
            ai_action_label="AI提取结构性能证据",
            submit_label="保存文献证据",
            focus="来源编号、材料组成、结构工艺、性能数据和证据等级",
        ),
        _operation(
            "hypothesis_link",
            "假设关联",
            "将文献证据关联到当前材料研发假设和待验证实验。",
            [
                _field("project_name", "关联项目", required=True),
                _field("material_family", "材料体系", required=True),
                _field("hypothesis", "研发假设", "textarea", required=True),
                _field("evidence_refs", "支持与反证文献", "textarea", required=True),
                _field("experiment_scope", "建议验证实验", "textarea", required=True),
                _field("owner", "假设负责人", required=True),
                _field("description", "适用边界", "textarea", required=True),
            ],
            ai_action_label="AI关联研发假设",
            submit_label="写入假设证据链",
            focus="研发假设、支持证据、反证、验证实验和适用边界",
        ),
        _operation(
            "citation_archive",
            "引用归档",
            "形成可追溯的专题引用包并同步给项目、实验和报告使用。",
            [
                _field("topic_name", "归档专题", required=True),
                _field("evidence_refs", "引用清单", "textarea", required=True),
                _field("confidence_level", "整体证据等级", "select", required=True, options=confidence_options),
                _field("recipient", "同步范围", required=True),
                _field("owner", "归档负责人", required=True),
                _field("due_date", "归档日期", "date", required=True),
                _field("description", "引用说明", "textarea", required=True),
            ],
            ai_action_label="AI生成引用证据包",
            submit_label="归档文献证据",
            focus="引用清单、证据等级、同步范围、版本日期和引用说明",
        ),
    ]


def _patent_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "patent_search",
            "专利检索",
            "围绕材料组成、制备工艺、结构设计和应用权利要求检索专利。",
            [
                _field("search_query", "专利检索式", "textarea", required=True),
                _field("database_scope", "专利数据库", "select", required=True, options=["CNIPA", "WIPO", "Espacenet", "多库联合"]),
                _field("year_range", "公开时间范围", required=True),
                _field("material_family", "材料体系", required=True),
                _field("applicant_scope", "申请人范围", required=True),
                _field("owner", "检索负责人", required=True),
                _field("description", "分类号与筛选规则", "textarea", required=True),
            ],
            ai_action_label="AI生成专利检索式",
            submit_label="执行专利检索",
            focus="检索式、数据库、分类号、申请人、时间范围和材料体系",
        ),
        _operation(
            "claim_compare",
            "权利要求对比",
            "对比核心权利要求与当前材料组成、工艺路线及预期用途。",
            [
                _field("patent_number", "核心专利号", required=True),
                _field("claim_scope", "权利要求范围", "textarea", required=True),
                _field("competing_route", "当前技术路线", "textarea", required=True),
                _field("comparison_dimensions", "重叠维度", "textarea", required=True),
                _field("evidence_refs", "对比证据", "textarea", required=True),
                _field("owner", "对比负责人", required=True),
                _field("description", "差异说明", "textarea", required=True),
            ],
            ai_action_label="AI拆解权利要求",
            submit_label="保存权利要求对比",
            focus="专利号、权利要求、技术路线、重叠点和差异证据",
        ),
        _operation(
            "fto_assessment",
            "FTO评估",
            "评估目标市场中的专利有效性、实施覆盖和侵权风险。",
            [
                _field("project_name", "关联项目", required=True),
                _field("target_market", "目标市场", required=True),
                _field("risk_level", "FTO风险", "select", required=True, options=["绿色", "黄色", "红色"], default="黄色"),
                _field("trigger_condition", "风险权利要求", "textarea", required=True),
                _field("impact_scope", "影响范围", "textarea", required=True),
                _field("approver", "法务复核人", required=True),
                _field("description", "FTO结论", "textarea", required=True),
            ],
            ai_action_label="AI生成FTO初评",
            submit_label="提交FTO复核",
            focus="目标市场、有效专利、覆盖权利要求、风险等级和影响范围",
        ),
        _operation(
            "avoidance_strategy",
            "规避路线",
            "形成成分、结构、工艺或应用侧的专利规避与验证方案。",
            [
                _field("project_name", "关联项目", required=True),
                _field("risk_constraint", "受限权利要求", "textarea", required=True),
                _field("mitigation_action", "规避策略", "textarea", required=True),
                _field("experiment_scope", "验证实验", "textarea", required=True),
                _field("owner", "路线负责人", required=True),
                _field("due_date", "验证期限", "date", required=True),
                _field("description", "残余风险", "textarea", required=True),
            ],
            ai_action_label="AI生成规避建议",
            submit_label="发布规避验证方案",
            focus="受限权利要求、规避策略、验证实验、责任人和残余风险",
        ),
    ]


def _standard_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "standard_register",
            "标准入库",
            "登记材料、测试、工艺或产品标准的版本、适用范围和生效状态。",
            [
                _field("standard_number", "标准编号", required=True),
                _field("standard_name", "标准名称", required=True),
                _field("standard_scope", "适用材料与阶段", "textarea", required=True),
                _field("effective_date", "生效日期", "date", required=True),
                _field("owner", "标准负责人", required=True),
                _field("description", "版本与来源说明", "textarea", required=True),
            ],
            ai_action_label="AI识别标准元数据",
            submit_label="登记材料标准",
            focus="标准编号、版本、适用材料、研发阶段、生效日期和来源",
        ),
        _operation(
            "clause_mapping",
            "条款映射",
            "将标准条款映射到材料主数据、实验、测试和阶段门证据。",
            [
                _field("standard_number", "标准编号", required=True),
                _field("clause_scope", "关键条款", "textarea", required=True),
                _field("target_form", "映射对象", required=True),
                _field("evidence_refs", "现有证据", "textarea", required=True),
                _field("owner", "映射负责人", required=True),
                _field("due_date", "映射期限", "date", required=True),
                _field("description", "缺口说明", "textarea", required=True),
            ],
            ai_action_label="AI映射标准条款",
            submit_label="保存条款映射",
            focus="关键条款、业务对象、现有证据、缺口和映射期限",
        ),
        _operation(
            "compliance_check",
            "符合性校验",
            "依据标准条款核验材料指标、测试条件、原始数据和报告结论。",
            [
                _field("project_name", "关联项目", required=True),
                _field("standard_number", "适用标准", required=True),
                _field("review_standard", "校验条款", "textarea", required=True),
                _field("evidence_refs", "符合性证据", "textarea", required=True),
                _field("conclusion", "校验结论", "textarea", required=True),
                _field("approver", "复核人", required=True),
                _field("description", "整改要求", "textarea", required=True),
            ],
            ai_action_label="AI核对符合性证据",
            submit_label="完成符合性校验",
            focus="适用条款、材料指标、测试证据、校验结论和整改要求",
        ),
        _operation(
            "standard_change_alert",
            "变更提醒",
            "跟踪标准版本变化并评估对材料、测试、工艺和客户交付的影响。",
            [
                _field("standard_number", "变更标准", required=True),
                _field("trigger_condition", "变更内容", "textarea", required=True),
                _field("impact_scope", "影响范围", "textarea", required=True),
                _field("recipient", "通知对象", required=True),
                _field("owner", "跟踪负责人", required=True),
                _field("effective_date", "新版本生效日", "date", required=True),
                _field("description", "过渡方案", "textarea", required=True),
            ],
            ai_action_label="AI分析标准变更",
            submit_label="发布标准变更提醒",
            focus="版本变化、影响对象、通知范围、生效日期和过渡方案",
        ),
    ]


def _knowledge_graph_operations() -> list[dict[str, Any]]:
    confidence_options = ["A-直接证据", "B-可复现证据", "C-间接证据", "D-待验证"]
    return [
        _operation(
            "entity_extract",
            "实体抽取",
            "从文献、专利、实验和测试记录中抽取材料、组成、工艺与性能实体。",
            [
                _field("source_data", "数据来源", "textarea", required=True),
                _field("entity_types", "实体类型", required=True),
                _field("extraction_scope", "抽取范围", "textarea", required=True),
                _field("evidence_refs", "来源编号", "textarea", required=True),
                _field("owner", "抽取负责人", required=True),
                _field("description", "消歧规则", "textarea", required=True),
            ],
            ai_action_label="AI抽取材料实体",
            submit_label="写入候选实体",
            focus="数据来源、实体类型、抽取范围、来源编号和消歧规则",
        ),
        _operation(
            "relation_review",
            "关系校验",
            "校验材料组成、结构、工艺、性能和应用之间的关系与证据强度。",
            [
                _field("topic_name", "图谱专题", required=True),
                _field("relation_types", "关系类型", required=True),
                _field("evidence_refs", "关系证据", "textarea", required=True),
                _field("confidence_level", "可信等级", "select", required=True, options=confidence_options),
                _field("owner", "校验负责人", required=True),
                _field("description", "关系结论", "textarea", required=True),
            ],
            ai_action_label="AI校验结构性能关系",
            submit_label="确认图谱关系",
            focus="关系类型、支持证据、反例、可信等级和适用边界",
        ),
        _operation(
            "graph_publish",
            "图谱发布",
            "发布经复核的材料知识子图并同步到检索、对比和AI工具。",
            [
                _field("topic_name", "发布专题", required=True),
                _field("scope", "发布范围", "textarea", required=True),
                _field("version_number", "图谱版本", required=True),
                _field("recipient", "服务范围", required=True),
                _field("owner", "发布负责人", required=True),
                _field("effective_date", "生效日期", "date", required=True),
                _field("description", "版本说明", "textarea", required=True),
            ],
            ai_action_label="AI生成图谱发布摘要",
            submit_label="发布材料知识图谱",
            focus="专题范围、图谱版本、服务对象、生效日期和版本说明",
        ),
        _operation(
            "graph_conflict",
            "冲突治理",
            "处理同义实体、矛盾关系、过期数据和低可信证据。",
            [
                _field("topic_name", "治理专题", required=True),
                _field("conflict_scope", "冲突对象", "textarea", required=True),
                _field("evidence_refs", "冲突证据", "textarea", required=True),
                _field("conclusion", "裁决结论", "textarea", required=True),
                _field("mitigation_action", "治理动作", "textarea", required=True),
                _field("owner", "治理负责人", required=True),
                _field("description", "影响说明", "textarea", required=True),
            ],
            ai_action_label="AI识别图谱冲突",
            submit_label="执行冲突治理",
            focus="冲突实体、矛盾关系、证据优先级、裁决结论和影响范围",
        ),
    ]


def _achievement_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "achievement_register",
            "成果登记",
            "登记材料、配方、工艺、测试方法、专利或样品验证成果。",
            [
                _field("achievement_name", "成果名称", required=True),
                _field("achievement_type", "成果类型", "select", required=True, options=["材料配方", "工艺方法", "测试方法", "专利", "客户验证", "中试成果"]),
                _field("project_name", "来源项目", required=True),
                _field("material_family", "材料体系", required=True),
                _field("evidence_refs", "核心证据", "textarea", required=True),
                _field("owner", "成果负责人", required=True),
                _field("due_date", "形成日期", "date", required=True),
            ],
            ai_action_label="AI整理成果摘要",
            submit_label="登记研发成果",
            focus="成果类型、来源项目、材料体系、核心证据和形成日期",
        ),
        _operation(
            "dossier_build",
            "证据组卷",
            "汇集原始数据、样品批次、报告、审批和知识产权材料形成成果卷宗。",
            [
                _field("achievement_name", "关联成果", required=True),
                _field("evidence_refs", "证据目录", "textarea", required=True),
                _field("scope", "组卷范围", "textarea", required=True),
                _field("review_standard", "完整性标准", "textarea", required=True),
                _field("owner", "组卷负责人", required=True),
                _field("due_date", "组卷期限", "date", required=True),
                _field("description", "缺失项说明", "textarea", required=True),
            ],
            ai_action_label="AI生成成果卷宗",
            submit_label="保存成果证据包",
            focus="证据目录、样品与数据范围、完整性标准、缺失项和期限",
        ),
        _operation(
            "value_review",
            "价值评审",
            "从技术先进性、可复制性、知识产权和产业价值评审成果。",
            [
                _field("achievement_name", "评审成果", required=True),
                _field("comparison_dimensions", "评审维度", "textarea", required=True),
                _field("target_market", "应用市场", required=True),
                _field("conclusion", "价值结论", "textarea", required=True),
                _field("approver", "评审人", required=True),
                _field("description", "转化建议", "textarea", required=True),
            ],
            ai_action_label="AI生成成果价值初评",
            submit_label="提交价值评审",
            focus="技术先进性、可复制性、知识产权、应用市场和转化建议",
        ),
        _operation(
            "archive_release",
            "归档发布",
            "按权限发布成果摘要并将完整卷宗归档到研发知识库。",
            [
                _field("achievement_name", "发布成果", required=True),
                _field("output_format", "发布形式", "select", required=True, options=["在线报表", "PDF", "Excel", "PDF + Excel"]),
                _field("recipient", "发布范围", required=True),
                _field("effective_date", "发布日期", "date", required=True),
                _field("owner", "发布负责人", required=True),
                _field("risk_constraint", "保密与权限约束", "textarea", required=True),
                _field("description", "归档说明", "textarea", required=True),
            ],
            ai_action_label="AI生成成果发布稿",
            submit_label="归档并发布成果",
            focus="发布形式、接收范围、保密权限、发布日期和归档位置",
        ),
    ]


def _customer_sample_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "customer_demand",
            "需求登记",
            "将客户应用工况转化为材料体系、性能阈值和交付边界。",
            [
                _field("target_customer", "客户/行业", required=True),
                _field("material_family", "材料体系", required=True),
                _field("key_requirements", "应用需求", "textarea", required=True),
                _field("target_property", "目标性能", required=True),
                _field("owner", "客户接口人", required=True),
                _field("due_date", "需求确认日", "date", required=True),
                _field("description", "使用工况与限制", "textarea", required=True),
            ],
            ai_action_label="AI结构化客户需求",
            submit_label="登记客户需求",
            focus="应用工况、材料体系、目标性能、交付边界和确认日期",
        ),
        _operation(
            "sample_plan",
            "样品方案",
            "制定候选材料、样品编码、制备路线、验证阶段和验收标准。",
            [
                _field("target_customer", "目标客户", required=True),
                _field("sample_code", "样品编号", required=True),
                _field("candidate_materials", "候选材料", "textarea", required=True),
                _field("process_route", "制样路线", "textarea", required=True),
                _field("validation_stage", "验证阶段", "select", required=True, options=["需求确认", "样品验证", "客户测试", "中试导入", "量产评估"]),
                _field("acceptance_criteria", "客户验收标准", "textarea", required=True),
                _field("owner", "样品负责人", required=True),
                _field("due_date", "计划交付日", "date", required=True),
            ],
            ai_action_label="AI生成客户样品方案",
            submit_label="确认样品方案",
            focus="候选材料、样品编码、制备路线、验证阶段和验收标准",
        ),
        _operation(
            "delivery_track",
            "交付跟踪",
            "跟踪样品制备、质检、发运、客户签收和异常状态。",
            [
                _field("target_customer", "目标客户", required=True),
                _field("sample_code", "样品编号", required=True),
                _field("delivery_status", "交付状态", "select", required=True, options=["制备中", "待质检", "待发运", "已签收", "异常暂停"]),
                _field("recipient", "收样人", required=True),
                _field("due_date", "计划到达日", "date", required=True),
                _field("risk_change", "交付异常", "textarea", required=True),
                _field("owner", "交付负责人", required=True),
            ],
            ai_action_label="AI更新交付状态",
            submit_label="保存交付进展",
            focus="样品状态、质检、发运、收样人、到达日期和异常",
        ),
        _operation(
            "customer_feedback",
            "客户反馈",
            "记录客户测试结果、差距结论、复样动作和关联证据。",
            [
                _field("target_customer", "反馈客户", required=True),
                _field("sample_code", "样品编号", required=True),
                _field("result_value", "客户测试结果", required=True),
                _field("conclusion", "反馈结论", "textarea", required=True),
                _field("next_action", "复样/改进动作", "textarea", required=True),
                _field("owner", "反馈负责人", required=True),
                _field("evidence_refs", "客户证据", "textarea", required=True),
            ],
            ai_action_label="AI整理客户反馈",
            submit_label="写入客户验证结论",
            focus="客户测试结果、差距、复样动作、责任人和客户证据",
        ),
    ]


def _competitor_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "competitor_register",
            "竞品建档",
            "登记竞品材料、牌号、来源、应用场景和公开性能基线。",
            [
                _field("competitor_name", "竞品/厂商", required=True),
                _field("material_name", "竞品材料", required=True),
                _field("material_family", "材料体系", required=True),
                _field("data_source", "数据来源", "select", required=True, options=["供应商资料", "竞品拆解", "公开文献", "客户反馈", "实验室导入"]),
                _field("application_scene", "应用场景", "textarea", required=True),
                _field("owner", "建档负责人", required=True),
                _field("description", "样品与来源说明", "textarea", required=True),
            ],
            ai_action_label="AI补齐竞品基线",
            submit_label="建立竞品档案",
            focus="竞品来源、材料体系、牌号、应用场景和性能基线",
        ),
        _operation(
            "sample_benchmark",
            "样品对标",
            "按统一条件对竞品、内部候选和基准样进行材料性能对标。",
            [
                _field("competitor_name", "对标竞品", required=True),
                _field("candidate_materials", "对标样品", "textarea", required=True),
                _field("comparison_dimensions", "对标维度", "textarea", required=True),
                _field("weight_strategy", "评分权重", "textarea", required=True),
                _field("evidence_refs", "测试证据", "textarea", required=True),
                _field("owner", "对标负责人", required=True),
                _field("description", "测试条件", "textarea", required=True),
            ],
            ai_action_label="AI生成竞品对标矩阵",
            submit_label="保存样品对标",
            focus="样品范围、统一测试条件、对标维度、权重和证据",
        ),
        _operation(
            "gap_analysis",
            "差距分析",
            "分析内部材料相对竞品的领先指标、性能短板和约束边界。",
            [
                _field("competitor_name", "目标竞品", required=True),
                _field("target_property", "目标性能", required=True),
                _field("result_value", "内部/竞品结果", required=True),
                _field("risk_constraint", "差距约束", "textarea", required=True),
                _field("conclusion", "差距结论", "textarea", required=True),
                _field("owner", "分析负责人", required=True),
                _field("description", "优先改进项", "textarea", required=True),
            ],
            ai_action_label="AI识别性能差距",
            submit_label="保存差距分析",
            focus="目标性能、对标结果、领先项、短板、约束和优先级",
        ),
        _operation(
            "benchmark_route",
            "路线建议",
            "将竞品差距转化为配方、结构、工艺和验证实验建议。",
            [
                _field("project_name", "关联项目", required=True),
                _field("competing_route", "竞品路线", "textarea", required=True),
                _field("mitigation_action", "改进路线", "textarea", required=True),
                _field("experiment_scope", "验证实验", "textarea", required=True),
                _field("owner", "路线负责人", required=True),
                _field("due_date", "验证期限", "date", required=True),
                _field("description", "预期收益与风险", "textarea", required=True),
            ],
            ai_action_label="AI生成追赶路线",
            submit_label="发布对标路线建议",
            focus="竞品路线、改进策略、验证实验、预期收益和风险",
        ),
    ]


def _cost_supply_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "bom_cost",
            "BOM核算",
            "核算原料、制样、设备、测试和外协服务的材料研发成本。",
            [
                _field("project_name", "关联项目", required=True),
                _field("material_family", "材料体系", required=True),
                _field("bom_scope", "BOM范围", "textarea", required=True),
                _field("material_cost", "原料与制样成本", required=True),
                _field("equipment_cost", "设备与工装成本", required=True),
                _field("external_test_cost", "测试与外协成本", required=True),
                _field("owner", "核算负责人", required=True),
                _field("due_date", "核算日期", "date", required=True),
            ],
            ai_action_label="AI生成材料BOM",
            submit_label="保存BOM核算",
            focus="原料用量、制样、设备、测试、外协和核算日期",
        ),
        _operation(
            "supplier_assessment",
            "供应评估",
            "评估关键原料供应商的质量、交期、成本、产能和合规风险。",
            [
                _field("supplier_name", "供应商", required=True),
                _field("material_name", "供应材料", required=True),
                _field("key_requirements", "质量与交付要求", "textarea", required=True),
                _field("risk_level", "供应风险", "select", required=True, options=["绿色", "黄色", "红色"], default="黄色"),
                _field("evidence_refs", "评估证据", "textarea", required=True),
                _field("owner", "评估负责人", required=True),
                _field("description", "评估结论", "textarea", required=True),
            ],
            ai_action_label="AI生成供应评估",
            submit_label="保存供应商评估",
            focus="质量、交期、成本、产能、合规风险和评估证据",
        ),
        _operation(
            "substitute_validation",
            "替代料验证",
            "对候选替代材料进行性能、工艺兼容、成本和供应风险验证。",
            [
                _field("material_name", "当前材料", required=True),
                _field("candidate_materials", "替代候选", "textarea", required=True),
                _field("comparison_dimensions", "验证维度", "textarea", required=True),
                _field("threshold_conditions", "准入阈值", "textarea", required=True),
                _field("experiment_scope", "验证实验", "textarea", required=True),
                _field("owner", "验证负责人", required=True),
                _field("due_date", "验证期限", "date", required=True),
            ],
            ai_action_label="AI生成替代料方案",
            submit_label="启动替代料验证",
            focus="替代候选、性能阈值、工艺兼容、验证实验和期限",
        ),
        _operation(
            "cost_decision",
            "降本决策",
            "综合成本、性能、供应和验证证据形成降本采用结论。",
            [
                _field("project_name", "关联项目", required=True),
                _field("budget_delta", "预计降本", required=True),
                _field("cost_reason", "降本来源", "textarea", required=True),
                _field("impact_scope", "性能与供应影响", "textarea", required=True),
                _field("conclusion", "采用结论", "textarea", required=True),
                _field("approver", "决策人", required=True),
                _field("description", "导入条件", "textarea", required=True),
            ],
            ai_action_label="AI生成降本决策",
            submit_label="发布降本结论",
            focus="预计降本、来源、性能影响、供应风险、采用结论和导入条件",
        ),
    ]


def _carbon_operations() -> list[dict[str, Any]]:
    return [
        _operation(
            "carbon_boundary",
            "边界设定",
            "设定材料从原料、制备、测试到中试交付的碳足迹核算边界。",
            [
                _field("project_name", "关联项目", required=True),
                _field("material_family", "材料体系", required=True),
                _field("carbon_boundary", "核算边界", "textarea", required=True),
                _field("scope", "生命周期阶段", "textarea", required=True),
                _field("owner", "核算负责人", required=True),
                _field("due_date", "基准日期", "date", required=True),
                _field("description", "排除项与假设", "textarea", required=True),
            ],
            ai_action_label="AI生成核算边界",
            submit_label="确认碳核算边界",
            focus="材料体系、生命周期阶段、系统边界、排除项和基准日期",
        ),
        _operation(
            "factor_entry",
            "因子录入",
            "维护原料、能源、运输、设备和废弃处理的排放因子及来源。",
            [
                _field("material_name", "活动对象", required=True),
                _field("emission_factor", "排放因子", required=True),
                _field("energy_mix", "能源结构", "textarea", required=True),
                _field("data_source", "因子来源", "select", required=True, options=["实验室导入", "供应商资料", "行业数据库", "国家标准", "实测核算"]),
                _field("evidence_refs", "来源证据", "textarea", required=True),
                _field("owner", "录入负责人", required=True),
                _field("description", "地域与时间适用性", "textarea", required=True),
            ],
            ai_action_label="AI匹配排放因子",
            submit_label="保存排放因子",
            focus="活动对象、排放因子、能源结构、来源证据和适用范围",
        ),
        _operation(
            "footprint_calculation",
            "足迹核算",
            "根据活动数据和排放因子计算材料研发阶段碳足迹。",
            [
                _field("project_name", "核算项目", required=True),
                _field("carbon_boundary", "核算边界", "textarea", required=True),
                _field("activity_data", "活动数据", "textarea", required=True),
                _field("total_carbon", "碳足迹结果", required=True),
                _field("uncertainty", "不确定性", "textarea", required=True),
                _field("owner", "计算负责人", required=True),
                _field("description", "热点来源", "textarea", required=True),
            ],
            ai_action_label="AI计算材料碳足迹",
            submit_label="保存足迹结果",
            focus="活动数据、排放因子、碳足迹结果、不确定性和排放热点",
        ),
        _operation(
            "reduction_plan",
            "减排方案",
            "围绕高碳原料、能源、工艺和运输环节生成减排验证方案。",
            [
                _field("project_name", "关联项目", required=True),
                _field("total_carbon", "当前碳足迹", required=True),
                _field("reduction_target", "减排目标", required=True),
                _field("mitigation_action", "减排动作", "textarea", required=True),
                _field("impact_scope", "性能与成本影响", "textarea", required=True),
                _field("owner", "方案负责人", required=True),
                _field("due_date", "验证期限", "date", required=True),
                _field("description", "复核方式", "textarea", required=True),
            ],
            ai_action_label="AI生成减排路径",
            submit_label="发布减排方案",
            focus="当前足迹、减排目标、材料与工艺动作、性能成本影响和验证期限",
        ),
    ]


def _overview_operations() -> list[dict[str, Any]]:
    direction_options = ["电池材料", "固态电解质", "陶瓷材料", "封装材料", "半导体材料"]
    return [
        _operation(
            "bulk_project_import",
            "项目导入",
            "批量导入新材料项目并校验方向、负责人和数据完整性。",
            [
                _field("batch_name", "导入任务名称", required=True),
                _field("source_system", "来源系统", "select", required=True, options=["PLM", "LIMS", "ERP", "Excel模板", "合作方接口"]),
                _field("material_family", "材料方向", "select", required=True, options=direction_options),
                _field("scope", "导入范围", "textarea", required=True),
                _field("owner", "导入负责人", required=True),
                _field("deadline", "完成期限", "date", required=True),
                _field("output_type", "导入结果", "select", options=["导入记录", "异常清单", "字段映射报告"], default="导入记录"),
            ],
            ai_action_label="AI校验批量项目",
            submit_label="执行项目导入",
            focus="来源系统、材料方向、字段完整性和去重规则",
        ),
        _operation(
            "batch_task_dispatch",
            "任务分发",
            "按项目风险与资源负荷批量分发研发任务。",
            [
                _field("batch_name", "分发任务名称", required=True),
                _field("scope", "项目/材料范围", "textarea", required=True),
                _field("assignee_team", "执行团队", required=True),
                _field("owner", "调度负责人", required=True),
                _field("deadline", "完成期限", "date", required=True),
                _field("priority", "优先级", "select", options=["P0-紧急", "P1-高", "P2-中", "P3-低"], default="P1-高"),
                _field("acceptance_criteria", "验收标准", "textarea", required=True),
                _field("output_type", "输出类型", "select", options=["任务清单", "排程草稿", "资源冲突清单"], default="任务清单"),
            ],
            ai_action_label="AI计算任务分发",
            submit_label="分发批量任务",
            focus="风险优先级、执行团队、资源负荷和验收标准",
        ),
        _operation(
            "risk_review_list",
            "复核清单",
            "汇总高风险材料、异常批次、离群测试和待补证据。",
            [
                _field("batch_name", "清单名称", required=True),
                _field("material_family", "材料方向", "select", options=direction_options),
                _field("risk_level", "风险等级", "select", required=True, options=["红色", "黄色", "蓝色", "全部待复核"]),
                _field("scope", "筛选范围", "textarea", required=True),
                _field("review_standard", "复核标准", "textarea", required=True),
                _field("owner", "复核负责人", required=True),
                _field("deadline", "复核期限", "date", required=True),
                _field("output_type", "输出类型", "select", options=["复核清单", "风险闭环报告", "升级事项"], default="复核清单"),
            ],
            ai_action_label="AI筛选高风险对象",
            submit_label="生成复核清单",
            focus="风险等级、异常证据、复核标准和责任人",
        ),
        _operation(
            "weekly_report",
            "AI周报",
            "汇总项目进展、材料性能、实验资源、风险和下周行动。",
            [
                _field("batch_name", "周报名称", required=True),
                _field("report_period", "统计周期", "select", required=True, options=["本周", "本月", "当前阶段"], default="本周"),
                _field("scope", "统计范围", "textarea", required=True),
                _field("metric_scope", "指标口径", "textarea", required=True),
                _field("recipient", "接收人/团队", required=True),
                _field("deadline", "生成日期", "date", required=True),
                _field("report_format", "输出格式", "select", options=["在线报表", "PDF", "Excel", "PDF + Excel"], default="在线报表"),
                _field("output_type", "输出类型", "select", options=["周报草稿", "管理简报", "风险专报"], default="周报草稿"),
            ],
            ai_action_label="AI汇总研发周报",
            submit_label="生成AI周报",
            focus="统计范围、指标口径、风险结论和下周行动",
        ),
    ]


def operation_definition(template: dict[str, Any], operation_type: str) -> dict[str, Any] | None:
    return next(
        (item for item in template.get("operations", []) if item.get("key") == operation_type),
        None,
    )


def operation_fields(template: dict[str, Any], operation_type: str) -> list[dict[str, Any]]:
    operation = operation_definition(template, operation_type)
    if operation is None:
        return []
    return operation.get("fields") or template.get("fields", [])


def missing_required_operation_fields(
    template: dict[str, Any],
    operation_type: str,
    values: dict[str, Any],
) -> list[dict[str, Any]]:
    return [
        field
        for field in operation_fields(template, operation_type)
        if field.get("required") and not str(values.get(field["key"], "")).strip()
    ]


def build_operation_template(module: dict[str, Any]) -> dict[str, Any]:
    category = module.get("category", "")
    title = module.get("title", "")
    key = module.get("key", "")
    if key == "experiment-plan" or "实验方案" in title:
        template = _experiment_template(module)
    elif key == "ai-form-fill" or "表单" in title:
        template = _project_template(module)
    elif key in {"material-comparison", "formula-optimization"} or "对比" in title or "优化" in title:
        template = _material_template(module)
    elif category == "研发驾驶舱":
        template = _overview_template(module)
    elif category == "智能管理":
        template = _ai_template(module)
    elif category == "项目管理":
        template = _project_template(module)
    elif key == "property-tests":
        template = _test_template(module)
    elif category == "材料数据":
        template = _material_template(module)
    elif category == "实验与工艺":
        template = _experiment_template(module)
    elif category == "测试分析":
        template = _test_template(module)
    elif category == "实验室管理":
        template = _lab_template(module)
    elif category == "系统治理":
        template = _governance_template(module)
    elif category == "材料专题":
        template = _topic_template(module)
    elif category == "知识产权":
        template = _knowledge_template(module)
    elif category == "产业化协同":
        template = _industry_template(module)
    elif any(word in title for word in ["实验", "工艺", "DOE", "高通量", "模拟"]):
        template = _experiment_template(module)
    else:
        template = _material_template(module)

    template["module_key"] = module["key"]
    template["module_title"] = module["title"]
    template["category"] = category
    template["ai_hints"] = _common_ai_hints(module)
    return template


def ai_fill_operation_values(
    module: dict[str, Any],
    template: dict[str, Any],
    operation_type: str,
    instruction: str,
    current_values: dict[str, Any] | None = None,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    current_values = current_values or {}
    context = context or {}
    research_object = context.get("research_object") or {}
    research_profile = context.get("research_profile") if isinstance(context.get("research_profile"), dict) else {}
    profile_properties = research_profile.get("properties") if isinstance(research_profile.get("properties"), list) else []
    profile_evidence = research_profile.get("evidence") if isinstance(research_profile.get("evidence"), list) else []
    profile_metric_text = "、".join(
        str(item.get("raw") or "") for item in profile_properties[:4] if isinstance(item, dict) and item.get("raw")
    )
    profile_evidence_text = "、".join(
        str(item.get("id") or "") for item in profile_evidence[:5] if isinstance(item, dict) and item.get("id")
    )
    today = date.today()
    family = research_object.get("family") or _detect_material_family(instruction, module)
    research_title = research_object.get("title") or ""
    research_id = research_object.get("id") or ""
    research_type = research_object.get("entity_type") or ""
    title = module.get("title", "新材料研发")
    owner = current_values.get("owner") or module.get("owner") or "材料工程师"
    generated: dict[str, Any] = {
        "project_name": research_title if research_type == "project" else f"{family}{title}项目",
        "material_family": family,
        "target_property": (
            f"{module.get('focus', '关键性能')}；对象性能：{profile_metric_text}"
            if profile_metric_text
            else f"{module.get('focus', '关键性能')}；指标参考：{', '.join(module.get('metrics', [])[:2])}"
        ),
        "owner": owner,
        "stage": "小试推进",
        "due_date": str(today + timedelta(days=14)),
        "priority": "P1-高",
        "description": f"由AI根据{research_title or title}研发上下文生成，覆盖材料、实验、测试和风险复核要求。",
        "material_name": research_title if research_type in {"material", "sample"} else f"{family}候选样品",
        "composition": "主材+掺杂/包覆体系，待实验复核",
        "sample_code": research_id if research_type == "sample" else f"NM-{today.strftime('%y%m%d')}-{module.get('index', 1):02d}",
        "process_route": "原料确认 -> 配方设计 -> 批次制备 -> 表征测试 -> 复核归档",
        "data_source": "实验室导入",
        "quality_status": "待复核",
        "experiment_goal": f"围绕{family}验证{module.get('focus', '目标性能')}",
        "variables": "配比、温度、时间、气氛、粒径和后处理窗口",
        "equipment": "SEM/XRD",
        "batch_size": 3,
        "process_window": "温度850-950℃；保温4-8h；关键样品双人复核",
        "safety_notes": "确认MSDS、设备预约、废液回收和高温操作记录",
        "test_type": "电化学性能",
        "condition": "25℃，倍率0.1C-1C，循环100-500圈，异常样品复测",
        "target_metric": _metric_value(module, 0, "关键指标达标"),
        "result_value": "待导入",
        "retest_reason": "AI建议优先复测离群点和高风险批次",
        "report_owner": owner,
        "resource_name": f"{title}资源",
        "resource_type": "设备",
        "location": "实验楼A-材料实验室",
        "availability": "可预约",
        "safety_level": "关注",
        "notes": f"{title}相关资源由AI生成维护草稿，需管理员复核。",
        "request_name": f"{title}审批申请",
        "process_type": "阶段门",
        "approver": "项目经理",
        "permission_scope": "项目、材料、实验、测试和复核记录",
        "audit_reason": "AI识别到需要补齐流程、责任人和证据链，提交人工审批。",
        "effective_date": str(today),
        "subject_user": "当前研发项目组",
        "target_role": "材料工程师",
        "permission_action": "临时授权",
        "expiry_date": str(today + timedelta(days=30)),
        "audit_type": "数据变更",
        "audit_object": research_title or title,
        "audit_result": "需整改",
        "evidence_refs": (
            f"对象编号：{research_id or '待关联'}；关联证据：{profile_evidence_text}"
            if profile_evidence_text
            else f"对象编号：{research_id or '待关联'}；页面指标与最近办理记录"
        ),
        "report_type": "综合周报",
        "report_period": "本周",
        "metric_scope": "项目进度、材料性能、实验批次、风险、成本和待复核项",
        "output_format": "在线报表",
        "delivery_cycle": "每周",
        "recipient": "项目组、专家组",
        "instruction": instruction,
        "objective": f"完成{title}智能办理并形成可复核业务记录",
        "source_data": (
            f"研发对象：{research_title or title}；关键性能：{profile_metric_text}；证据：{profile_evidence_text or '待关联'}"
            if profile_metric_text
            else f"研发对象：{research_title or title}；页面指标：{'; '.join(module.get('metrics', []))}"
        ),
        "human_review": "需要",
        "topic_name": f"{family}专题",
        "structure_feature": "结构、界面、粒径、晶型和缺陷信息待绑定",
        "application_scene": "结合项目目标匹配电池、结构件、催化或半导体应用场景",
        "risk_constraint": "成本、供应链、安全、可靠性和法规约束同步复核",
        "evidence_source": "实验数据",
        "batch_name": research_title if research_type == "batch" else f"{title}批量办理",
        "scope": f"筛选{family}相关项目、样品、测试和风险记录",
        "deadline": str(today + timedelta(days=7)),
        "output_type": "任务清单",
        "source_system": "LIMS",
        "external_project_code": f"EXT-{today.strftime('%Y%m%d')}-{module.get('index', 1):02d}",
        "field_mapping": "项目名称、材料体系、负责人和阶段字段已映射；性能目标与附件待人工复核。",
        "task_package": "配方设计",
        "assignee_team": "材料研发项目组",
        "acceptance_criteria": "样品与批次可追溯；目标性能达到页面阈值；原始数据和复核记录完整。",
        "milestone_result": "有条件通过",
        "risk_change": "新增1项数据完整性关注，关闭条件为补齐原始数据与复核签名。",
        "material_grade": f"RD-{today.strftime('%y%m')}-V1",
        "parent_batch": research_id if research_type == "batch" else f"BAT-{today.strftime('%y%m%d')}-01",
        "storage_condition": "25℃以下干燥密封保存；湿度<10%RH；样品容器和开封时间可追溯。",
        "deviation_notes": "实际参数均在控制窗口内；异常点需关联设备日志并进行二次复核。",
        "characterization_type": "XRD",
        "instrument": "XRD-06衍射仪",
        "result_id": f"CHAR-{today.strftime('%y%m%d')}-{module.get('index', 1):02d}",
        "structure_summary": "主晶相与目标结构一致；杂相、晶粒尺寸和界面缺陷需结合SEM进一步复核。",
        "hypothesis": f"通过组成与工艺窗口协同调控{family}的结构稳定性，可提升目标性能并降低批间波动。",
        "source_lab": "材料研发中心实验室",
        "external_batch_code": f"LAB-{today.strftime('%y%m%d')}-01",
        "imported_fields": "材料组成、原料批次、工艺参数、设备、环境条件、原始结果和操作人。",
        "process_stage": "烧结",
        "parameter_name": "烧结温度",
        "lower_limit": "850℃",
        "target_value": "900℃",
        "upper_limit": "950℃",
        "equipment_status": "可用",
        "calibration_date": str(today),
        "data_file": f"RAW-{today.strftime('%y%m%d')}-{module.get('index', 1):03d}",
        "uncertainty": "重复测试RSD<3%，仪器校准和空白对照符合要求。",
        "conclusion": "核心指标达到当前阶段目标；异常点需结合批次与结构表征进行复核。",
        "original_result": _metric_value(module, 0, "原始结果待关联"),
        "retest_scope": "同批次3个平行样；保持原条件并增加1组对照；更换设备交叉验证。",
        "next_action": "补齐异常点复测、关联结构表征，并将结论写入下一阶段材料筛选决策。",
        "resource_id": f"RES-{module.get('index', 1):03d}",
        "booking_window": "工作日08:00-22:00",
        "max_duration": "8小时",
        "qualification": "完成设备培训和材料安全培训；高危材料需管理员现场确认。",
        "conflict_strategy": "P0任务优先；中试与客户验证优先；取消后自动通知候补人员。",
        "training_name": f"{family}材料安全与设备操作培训",
        "target_team": "材料工程师、实验工程师和测试工程师",
        "trainer": "实验室安全管理员",
        "training_date": str(today),
        "target_form": "材料主数据",
        "candidate_materials": f"{research_title or family}候选样品\n同体系基准样\n替代材料路线",
        "comparison_dimensions": "目标性能、结构稳定性、工艺成熟度、成本、碳足迹和安全风险",
        "weight_strategy": "性能40% / 工艺20% / 风险20% / 成本与碳足迹20%",
        "threshold_conditions": "目标性能不得低于阶段门阈值；高风险项未关闭的方案不得推荐。",
        "experiment_scope": "配方筛选、样品制备、结构表征、性能测试和异常复核",
        "resource_constraints": "设备预约、人员工时、原料批次、保护气氛和样品前后依赖需同时满足。",
        "evidence_title": f"{research_title or family}研发证据记录",
        "evidence_id": f"EVD-{today.strftime('%y%m%d')}-{module.get('index', 1):03d}",
        "evidence_date": str(today),
        "evidence_summary": "该证据支持当前材料路线、关键结构与性能关系，并明确了适用范围和待验证假设。",
        "confidence_level": "B-可复现证据",
        "target_customer": "新能源与先进制造客户",
        "key_requirements": "性能达标、批次一致、可靠性可验证、成本可接受并满足法规要求。",
        "validation_stage": "样品验证",
        "competing_route": "同体系改性路线与替代材料路线并行对标。",
        "risk_type": "技术性能",
        "risk_level": "黄色",
        "trigger_condition": "关键性能连续两个批次低于阶段门阈值，或批间差超过5%。",
        "impact_scope": "影响材料筛选、实验排程、客户样品交付和中试放大决策。",
        "mitigation_action": "复核原料批次与工艺参数，增加对照实验和交叉测试，关闭后进入下一阶段。",
        "review_standard": "性能阈值、批间一致性、原始数据完整性、设备异常和人工复核状态。",
        "report_format": "在线报表",
        "budget_total": "120万元",
        "material_cost": "48万元",
        "equipment_cost": "32万元",
        "external_test_cost": "18万元",
        "expense_category": "原材料与样品制备",
        "budget_amount": "12万元",
        "budget_delta": "+8万元",
        "cost_reason": "关键原料价格和复测工作量变化，需要同步调整阶段预算结构。",
        "search_query": f"({family} OR {title}) AND (composition OR structure OR process OR performance)",
        "database_scope": "多库联合",
        "year_range": "近10年，重点关注近3年高被引与最新公开记录",
        "applicant_scope": "头部材料企业、高校研究机构及主要竞品申请人",
        "patent_number": f"PAT-{today.strftime('%Y%m%d')}-{module.get('index', 1):03d}",
        "claim_scope": "材料组成范围、关键结构参数、制备工艺窗口和应用用途权利要求。",
        "target_market": "中国、美国、欧洲及主要产业化目标市场",
        "standard_number": f"STD-NM-{module.get('index', 1):03d}",
        "standard_name": f"{family}材料测试与研发数据规范",
        "standard_scope": "适用于材料主数据、样品制备、性能测试、阶段评审和成果交付。",
        "clause_scope": "样品状态、测试条件、原始数据完整性、结果判定和报告追溯条款。",
        "entity_types": "材料、组成、结构、工艺、性能、样品、设备、应用",
        "extraction_scope": "抽取材料组成、结构特征、关键工艺、性能指标及其证据关系。",
        "relation_types": "组成-结构、结构-性能、工艺-结构、材料-应用、样品-证据",
        "version_number": f"KG-{today.strftime('%y%m')}-V1",
        "conflict_scope": "同义材料实体、矛盾性能关系、过期工艺参数和低可信证据。",
        "achievement_name": f"{research_title or family}{title}阶段研发成果",
        "achievement_type": "工艺方法",
        "delivery_status": "待发运",
        "competitor_name": "行业标杆材料与主要竞品厂商",
        "bom_scope": "关键原料、添加剂、样品制备、设备工时、表征测试和外协服务。",
        "supplier_name": f"{family}关键原料供应商",
        "carbon_boundary": "原料获取、实验室制备、设备能耗、表征测试、运输和废弃处理。",
        "emission_factor": "2.85 kgCO2e/kg（待供应商与行业数据库复核）",
        "energy_mix": "电力、天然气、保护气体和高温设备能耗按实际工时归集。",
        "activity_data": "原料用量、设备功率与工时、测试次数、运输距离和废弃物重量。",
        "total_carbon": "18.6 kgCO2e/批次",
        "reduction_target": "单位样品碳足迹降低15%，关键性能不低于阶段门阈值。",
    }

    if operation_type == "portfolio_exit":
        generated["milestone_result"] = "暂停观察"
    if operation_type == "initiation_decision":
        generated["milestone_result"] = "条件立项"
    if operation_type in {"project_import", "bulk_project_import"}:
        generated["description"] = "AI已按导入场景补齐外部项目来源、材料体系和字段映射说明。"
    if operation_type == "bulk_project_import":
        generated["output_type"] = "导入记录"
    if operation_type in {"task_dispatch", "batch_task_dispatch"}:
        generated["output_type"] = "任务清单"
        generated["description"] = "AI已按风险、复核路径和设备资源生成任务分发草稿。"
    if operation_type in {"ai_compare", "risk_review", "risk_review_list"}:
        generated["objective"] = "对候选材料进行性能、成本、风险和可制造性对比"
    if operation_type == "risk_review_list":
        generated["output_type"] = "复核清单"
    if operation_type in {"ai_report", "weekly_report", "report_summary"}:
        generated["output_type"] = "周报草稿"
        generated["objective"] = "生成包含项目进展、材料风险、AI建议和下周行动的报表草稿"
    if operation_type == "approval_request":
        generated["request_name"] = f"{research_title or title}阶段门审批"
        generated["audit_reason"] = "基于当前研发阶段、性能证据和风险项申请人工评审与阶段放行。"
    if operation_type == "role_grant":
        generated["request_name"] = f"{research_title or title}数据权限调整"
        generated["audit_reason"] = "按最小权限原则限定研发对象、字段范围和授权期限，到期自动回收。"
    if operation_type == "audit_note":
        generated["request_name"] = f"{research_title or title}数据变更审计"
        generated["audit_reason"] = "核对操作日志、审批链和字段变更，异常项进入整改与二次复核。"
    if operation_type == "report_request":
        generated["request_name"] = f"{research_title or title}研发综合周报"
        generated["audit_reason"] = "用于项目组和专家组跟踪研发进展、性能达标、风险及待复核事项。"

    fields = operation_fields(template, operation_type)
    values: dict[str, Any] = {}
    for field in fields:
        key = field["key"]
        values[key] = current_values.get(key) or generated.get(key) or field.get("default") or ""
    return values
