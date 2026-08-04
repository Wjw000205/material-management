from __future__ import annotations

import re
from typing import Any

from .catalog import MATERIALS
from .tools import autofill_project, compare_materials, generate_experiment_plan


def _contains_any(text: str, words: list[str]) -> bool:
    lowered = text.lower()
    return any(word.lower() in lowered for word in words)


def classify_agent_intent(instruction: str, module_key: str) -> str:
    if _contains_any(instruction, ["材料研发协同研判", "材料智能协同研判"]):
        return "material_ai_workspace"
    if _contains_any(instruction, ["材料研发资金智能研判", "材料预算研判", "研发资金研判"]):
        return "material_budget_decision"
    if _contains_any(instruction, ["材料研发任务调度研判", "材料任务调度研判"]):
        return "material_task_dispatch"
    if _contains_any(instruction, ["新材料立项智能研判", "材料立项研判"]):
        return "material_project_initiation"
    if _contains_any(instruction, ["材料研发风险关闭研判", "风险关闭研判"]):
        return "material_risk_closure"
    if _contains_any(instruction, ["材料里程碑偏差研判", "里程碑偏差研判"]):
        return "material_milestone_deviation"
    if _contains_any(instruction, ["材料阶段门准入研判", "阶段门准入研判"]):
        return "stage_gate_readiness"
    if _contains_any(instruction, ["材料项目组合研判", "项目组合研判"]):
        return "project_portfolio_decision"
    if _contains_any(instruction, ["材料五元关联研判", "五元关联研判"]):
        return "material_relationship"
    if "当前值" in instruction and _contains_any(instruction, ["性能偏差分析", "目标规格", "目标偏差"]):
        return "metric_deviation"
    if _contains_any(instruction, ["周报", "月报", "报表", "汇报", "报告"]):
        return "report"
    if _contains_any(instruction, ["对比", "比较", "优劣", "竞品", "推荐"]):
        return "comparison"
    if _contains_any(instruction, ["排程", "甘特", "计划", "里程碑", "下周", "负责人", "调度"]):
        return "schedule"
    if _contains_any(instruction, ["填写", "填报", "表单", "补全", "录入"]):
        return "form_fill"
    if _contains_any(instruction, ["任务", "待办", "行动项", "派发"]):
        return "task_generation"
    if _contains_any(instruction, ["总结", "摘要", "复盘", "归纳"]):
        return "summary"
    if module_key in {"ai-form-fill", "project-initiation"}:
        return "form_fill"
    if module_key in {"material-comparison", "competitor"}:
        return "comparison"
    if module_key in {"task-kanban", "milestone-gantt"}:
        return "schedule"
    if module_key == "report-center":
        return "report"
    return "summary"


def _page_title(context: dict[str, Any] | None, module_key: str) -> str:
    context = context or {}
    return str(context.get("page") or context.get("title") or module_key)


def _research_object(context: dict[str, Any] | None) -> dict[str, Any] | None:
    raw = (context or {}).get("research_object")
    if not isinstance(raw, dict):
        return None

    title = str(raw.get("title") or "").strip()
    object_id = str(raw.get("id") or "").strip()
    if not title and not object_id:
        return None

    return {
        key: value
        for key, value in {
            "id": object_id,
            "entity_type": str(raw.get("entity_type") or "material").strip(),
            "type_label": str(raw.get("type_label") or "研发对象").strip(),
            "title": title or object_id,
            "family": str(raw.get("family") or "").strip(),
            "stage": str(raw.get("stage") or "").strip(),
            "status": str(raw.get("status") or "").strip(),
            "description": str(raw.get("description") or "").strip(),
            "metrics": raw.get("metrics") if isinstance(raw.get("metrics"), list) else [],
            "module_key": str(raw.get("module_key") or "").strip(),
        }.items()
        if value not in ("", [], None)
    }


def _contextual_instruction(instruction: str, context: dict[str, Any] | None) -> str:
    research_object = _research_object(context)
    comparison = (context or {}).get("material_comparison")
    if research_object is None:
        if isinstance(comparison, dict):
            objects = comparison.get("objects") if isinstance(comparison.get("objects"), list) else []
            titles = "、".join(
                str(item.get("object", {}).get("title") or "")
                for item in objects[:4]
                if isinstance(item, dict)
            )
            recommendation = comparison.get("recommendation") if isinstance(comparison.get("recommendation"), dict) else {}
            details = [f"当前对比对象：{titles}"] if titles else []
            if recommendation.get("boundary"):
                details.append(f"决策边界：{recommendation['boundary']}")
            return f"{instruction}\n{'；'.join(details)}。" if details else instruction
        return instruction

    details = [
        f"当前研发对象：{research_object['title']}",
        f"编号：{research_object.get('id', '未编号')}",
    ]
    if research_object.get("family"):
        details.append(f"材料体系：{research_object['family']}")
    if research_object.get("stage"):
        details.append(f"研发阶段：{research_object['stage']}")
    if research_object.get("status"):
        details.append(f"当前状态：{research_object['status']}")
    research_profile = (context or {}).get("research_profile") or {}
    properties = research_profile.get("properties") if isinstance(research_profile, dict) else []
    evidence = research_profile.get("evidence") if isinstance(research_profile, dict) else []
    decision = research_profile.get("decision") if isinstance(research_profile, dict) else {}
    if isinstance(properties, list) and properties:
        metrics = "、".join(str(item.get("raw") or "") for item in properties[:4] if isinstance(item, dict))
        if metrics:
            details.append(f"关键性能：{metrics}")
    if isinstance(evidence, list) and evidence:
        details.append(f"关联证据：{len(evidence)}条")
    if isinstance(decision, dict) and decision.get("headline"):
        details.append(f"当前决策：{decision['headline']}")
    if isinstance(comparison, dict):
        details.append("当前页面包含多对象研发成熟度对比结果")
    return f"{instruction}\n{'；'.join(details)}。"


def _material_candidates(instruction: str) -> list[dict[str, Any]]:
    custom = {
        "LLZO": {
            "name": "LLZO固态电解质",
            "family": "氧化物电解质",
            "ionic_conductivity": 0.7,
            "air_stability": 92,
            "cost": 78,
        },
        "LATP": {
            "name": "LATP磷酸钛铝锂",
            "family": "磷酸盐电解质",
            "ionic_conductivity": 0.9,
            "air_stability": 76,
            "cost": 58,
        },
        "PEO": {
            "name": "PEO聚合物电解质",
            "family": "聚合物电解质",
            "ionic_conductivity": 0.03,
            "air_stability": 84,
            "cost": 35,
        },
    }
    selected = [value for key, value in custom.items() if key.lower() in instruction.lower()]
    if selected:
        return selected
    if "电解质" in instruction:
        return [item for item in MATERIALS if "电解质" in item["family"] or "电解质" in item["name"]]
    return MATERIALS[:3]


def _form_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    fields = autofill_project(instruction)
    title = f"{fields['material_family']}项目表单草稿"
    return {
        "intent": "form_fill",
        "answer": f"已生成{fields['material_family']}项目表单草稿，确认后写入{_page_title(context, module_key)}记录。",
        "tool_calls": [{"name": "autofill_project", "status": "completed"}],
        "drafts": [
            {
                "type": "form_fill",
                "title": title,
                "payload": {
                    "fields": fields,
                    "required_review": ["目标性能", "推荐实验", "风险提示"],
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _comparison_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    result = compare_materials(
        _material_candidates(instruction),
        {"ionic_conductivity": 0.4, "air_stability": 0.35, "cost": 0.25},
    )
    return {
        "intent": "comparison",
        "answer": f"已生成材料智能对比草稿：{result['recommendation']}",
        "tool_calls": [{"name": "compare_materials", "status": "completed"}],
        "drafts": [
            {
                "type": "comparison",
                "title": f"{_page_title(context, module_key)}材料对比草稿",
                "payload": {
                    "criteria": result["criteria"],
                    "matrix": result["matrix"],
                    "best": result["best"],
                    "recommendation": result["recommendation"],
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _schedule_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    plan = generate_experiment_plan(instruction)
    milestones = [
        {"day": "D1", "owner": "项目经理", "task": plan["steps"][0], "output": "目标与口径冻结"},
        {"day": "D2-D3", "owner": "材料工程师", "task": plan["steps"][1], "output": "样品编码和配方矩阵"},
        {"day": "D4-D5", "owner": "实验工程师", "task": plan["steps"][2], "output": "批次记录和工艺参数"},
        {"day": "D6-D7", "owner": "测试负责人", "task": plan["steps"][3], "output": "测试数据与异常复核"},
        {"day": "D8", "owner": "AI助手", "task": plan["steps"][4], "output": "下一轮优化建议"},
    ]
    return {
        "intent": "schedule",
        "answer": f"已生成{plan['material_family']}研发排程草稿，确认后写入任务看板。",
        "tool_calls": [{"name": "generate_experiment_plan", "status": "completed"}],
        "drafts": [
            {
                "type": "schedule",
                "title": f"{_page_title(context, module_key)}排程草稿",
                "payload": {
                    "material_family": plan["material_family"],
                    "milestones": milestones,
                    "quality_gates": plan["quality_gates"],
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _report_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    context = context or {}
    metrics = context.get("metrics") or ["在研材料 36", "高风险批次 5", "AI处理 128"]
    sections = [
        {
            "heading": "项目总体进展",
            "content": f"本期围绕{_page_title(context, module_key)}汇总{len(metrics)}项核心指标，重点跟踪材料方向、实验进度和复核记录。",
        },
        {
            "heading": "高风险材料与批次",
            "content": "建议优先复核高风险批次、异常测试结果和设备资源冲突，形成责任人闭环。",
        },
        {
            "heading": "AI处理与下周行动",
            "content": "AI已形成筛选、对比、排程和报告草稿，确认后可写入业务记录并进入下周任务池。",
        },
    ]
    chart_data = [
        {"label": "项目", "value": 36},
        {"label": "风险", "value": 5},
        {"label": "AI处理", "value": 128},
        {"label": "待复核", "value": 12},
    ]
    return {
        "intent": "report",
        "answer": f"已生成{_page_title(context, module_key)}业务报表草稿，确认后写入报表/项目记录。",
        "tool_calls": [{"name": "local-report-generator", "status": "completed"}],
        "drafts": [
            {
                "type": "report",
                "title": f"{_page_title(context, module_key)}业务周报草稿",
                "payload": {
                    "sections": sections,
                    "chart_data": chart_data,
                    "actions": ["复核高风险批次", "补齐测试报告", "生成下周排程", "沉淀可复用结论"],
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _summary_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    context = context or {}
    page = _page_title(context, module_key)
    workflow = context.get("intelligent_workflow") if isinstance(context.get("intelligent_workflow"), dict) else {}
    active_stage = workflow.get("active_stage") if isinstance(workflow.get("active_stage"), dict) else {}
    stages = workflow.get("stages") if isinstance(workflow.get("stages"), list) else []
    active_key = str(active_stage.get("key") or module_key)
    active_index = next(
        (index for index, stage in enumerate(stages) if isinstance(stage, dict) and stage.get("key") == active_key),
        -1,
    )
    next_stage = stages[active_index + 1] if 0 <= active_index < len(stages) - 1 else None
    phase = str(active_stage.get("phase") or "当前研发环节")
    stage_label = str(active_stage.get("label") or page)
    workflow_label = str(workflow.get("label") or "材料研发主链")
    metrics = [str(item) for item in context.get("metrics", []) if str(item)]

    research_object = _research_object(context)
    profile = context.get("research_profile") if isinstance(context.get("research_profile"), dict) else {}
    profile_summary = profile.get("summary") if isinstance(profile.get("summary"), dict) else {}
    relationships = profile.get("relationships") if isinstance(profile.get("relationships"), list) else []
    relationships = [item for item in relationships if isinstance(item, dict)]
    weakest_key = str(profile_summary.get("weakest_dimension_key") or "")
    weakest = next((item for item in relationships if item.get("key") == weakest_key), None)
    if weakest is None and relationships:
        weakest = min(relationships, key=lambda item: int(item.get("coverage") or 0))

    findings = [
        f"{page}当前处于“{workflow_label}”的{phase}环节（{stage_label}），本次结论应服务于该阶段的材料决策出口。",
        (
            f"页面关键指标为{'、'.join(metrics[:4])}，需同时核对指标口径、来源对象和目标规格。"
            if metrics
            else "页面尚未提供可判读指标，需先绑定材料对象、目标规格和原始记录。"
        ),
    ]
    if research_object:
        findings.append(
            f"当前对象为{research_object['title']}（{research_object.get('id', '未编号')}），"
            f"证据完整度{profile_summary.get('completeness', '待计算')}%，"
            f"五元关联完整度{profile_summary.get('relationship_completeness', '待计算')}%。"
        )
    else:
        findings.append("当前未绑定单一材料对象，输出应作为页面级草稿，不能替代具体样品或批次的放行结论。")

    risks: list[str] = []
    risk_count = int(profile_summary.get("risk_count") or 0)
    if risk_count:
        risks.append(f"当前材料谱系存在{risk_count}项待复核关注，需绑定责任人、复核期限和关闭证据。")
    if weakest:
        risks.append(
            f"五元关联薄弱项为{weakest.get('label')}（覆盖{weakest.get('coverage')}%，{weakest.get('status')}）："
            f"{weakest.get('relation')}"
        )
    if not risks:
        risks.append("当前未识别高风险项，但仍需检查批间一致性、原始数据完整性和目标边界。")

    next_actions: list[str] = []
    if weakest:
        next_actions.append(
            f"优先补齐{weakest.get('label')}：核对{weakest.get('source_title') or '来源记录'}"
            f"及证据编号{'、'.join(str(item) for item in weakest.get('evidence_ids', [])) or '待补齐'}。"
        )
    if isinstance(next_stage, dict):
        next_actions.append(
            f"在进入下一环节“{next_stage.get('phase')} / {next_stage.get('label')}”前，"
            "确认当前指标、异常项和验证结论已形成可追溯记录。"
        )
    next_actions.append(f"将{phase}结论拆分为责任人、期限、验收标准和回写页面，确认后进入业务记录。")

    workflow_assessment = {
        "workflow": workflow_label,
        "active_phase": phase,
        "active_label": stage_label,
        "next_phase": next_stage.get("phase") if isinstance(next_stage, dict) else "阶段闭环",
        "object_bound": research_object is not None,
    }
    return {
        "intent": "summary",
        "answer": f"已生成{page}的{phase}材料研判草稿，覆盖阶段位置、关键指标、五元关联缺口和下一步验证动作。",
        "tool_calls": [{"name": "analyze_material_stage", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{page} · {phase}材料研判草稿",
                "payload": {
                    "workflow_assessment": workflow_assessment,
                    "material_relationship_gap": weakest or {},
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _metric_deviation_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    def extract(pattern: str, fallback: str) -> str:
        match = re.search(pattern, instruction)
        return match.group(1).strip() if match else fallback

    page = _page_title(context, module_key)
    metric = extract(r"[“\"]([^”\"]+)[”\"]进行新材料性能偏差分析", "关键性能指标")
    actual = extract(r"当前值([^，。]+)", "待确认")
    target = extract(r"目标规格([^，。]+)", "待补充目标规格")
    verdict = extract(r"判定为([^，。]+)", "待复核")
    delta = extract(r"判定为[^，。]+，([^。]+)", "需要重新计算目标偏差")
    evidence = extract(r"证据来源：([^。]+)", "当前测试记录与原始数据")

    if "临界" in verdict:
        decision = "当前结果位于判定门槛，尚不足以作为稳定放行证据"
    elif verdict == "达标":
        decision = "当前结果满足目标，但仍需确认批间稳定性和证据完整度"
    else:
        decision = "当前结果未形成稳定达标证据，应在放行前完成原因定位和复测"

    findings = [
        f"{metric}当前值为{actual}，目标为{target}，判定{verdict}；{delta}。",
        f"成分候选原因：核查活性组分、掺杂比例、杂质与原料批次是否偏离配方基线；当前证据为{evidence}。",
        "结构候选原因：关联相组成、晶粒/粒径、孔隙、缺陷和界面状态，确认结构变化是否足以解释性能波动。",
    ]
    risks = [
        "工艺候选原因：复核温度、时间、气氛、压力、涂布或成型参数是否落在已冻结的工艺窗口内。",
        "测试候选原因：核对样品前处理、环境、夹具/电极、设备校准、数据处理口径和异常点剔除规则。",
    ]
    next_actions = [
        "按原条件复测同批次至少3个平行样，保留完整原始数据，并增加1组跨设备对照。",
        f"以“{target}”作为复测放行门槛，同时计算均值、离散性和相对原结果的偏差。",
        "若复测仍异常，回溯原料批次、关键结构和工艺窗口；若恢复达标，记录设备或样品原因并关闭风险。",
        "将结论同步到当前项目节点，并更新下游中试的验证条件与放行边界。",
    ]
    return {
        "intent": "metric_deviation",
        "answer": f"{page}的{metric}{actual}，{decision}。已生成原因假设、复测设计和处置草稿。",
        "tool_calls": [{"name": "analyze_metric_deviation", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{page} · {metric}偏差研判草稿",
                "payload": {
                    "metric_assessment": {
                        "metric": metric,
                        "actual": actual,
                        "target": target,
                        "verdict": verdict,
                        "delta": delta,
                        "evidence": evidence,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _material_relationship_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    profile = context.get("research_profile") if isinstance(context.get("research_profile"), dict) else {}
    relationships = profile.get("relationships") if isinstance(profile.get("relationships"), list) else []
    relationships = [item for item in relationships if isinstance(item, dict)]
    selected = next(
        (
            item
            for item in relationships
            if str(item.get("label") or "") and str(item.get("label")) in instruction
        ),
        None,
    )
    if selected is None and relationships:
        selected = min(relationships, key=lambda item: int(item.get("coverage") or 0))
    selected = selected or {
        "key": "relationship",
        "label": "五元关联",
        "value": "待读取",
        "status": "待补齐",
        "coverage": 0,
        "source_title": "当前页面",
        "source_id": "未绑定",
        "relation": "需先建立成分、工艺、结构、性能与应用之间的对象关系。",
        "evidence_ids": [],
    }
    return _material_relationship_result(module_key, context, relationships, selected)


def _stage_gate_readiness_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    profile = context.get("research_profile") if isinstance(context.get("research_profile"), dict) else {}
    gate = profile.get("gate_readiness") if isinstance(profile.get("gate_readiness"), dict) else {}
    criteria = gate.get("criteria") if isinstance(gate.get("criteria"), list) else []
    criteria = [item for item in criteria if isinstance(item, dict)]
    gate_name = str(gate.get("gate") or "材料阶段门")
    stage = str(gate.get("stage") or "当前阶段")
    next_stage = str(gate.get("next_stage") or "下一研发阶段")
    score = int(gate.get("score") or 0)
    verdict = str(gate.get("verdict") or "待评审")
    blockers = [str(item) for item in gate.get("blocking_items", []) if str(item)]
    evidence_refs = [str(item) for item in gate.get("evidence_refs", []) if str(item)]

    criteria_findings = [
        (
            f"{item.get('label')}覆盖{item.get('coverage')}%，准入门槛{item.get('threshold')}%，"
            f"状态{item.get('status')}，{'满足门槛' if item.get('passed') else '尚未满足门槛'}。"
        )
        for item in criteria
    ]
    if not criteria_findings:
        criteria_findings.append("尚未读取五元准入条件，需先绑定材料对象并生成关系证据。")

    if verdict == "通过":
        decision = f"可进入{next_stage}，提交签审时需固化适用边界和证据版本"
    elif verdict == "有条件通过":
        decision = f"可在附带条件下进入{next_stage}，但必须先关闭待复核证据并设置到期阻断"
    else:
        decision = f"当前不建议进入{next_stage}，应完成补证和复核后重新评分"

    findings = [
        f"{gate_name}当前就绪度{score}分，系统结论为{verdict}；{decision}。",
        *criteria_findings,
    ]
    risks = blockers or ["当前未登记显式阻断项，仍需核对原始数据、版本签名和批间一致性。"]
    next_actions = [
        *[f"关闭未决项：{item}，并绑定责任人、期限和关闭证据。" for item in blockers[:3]],
        f"将证据编号{'、'.join(evidence_refs[:8]) or '待补齐'}写入{gate_name}评审包。",
        f"由材料、工艺、测试和项目负责人联合确认后，提交{verdict}签审并明确{next_stage}准入边界。",
    ]
    page = _page_title(context, module_key)
    return {
        "intent": "stage_gate_readiness",
        "answer": f"{page}的{gate_name}准入结论：{verdict}（{score}分）。{decision}。",
        "tool_calls": [{"name": "analyze_stage_gate", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{page} · {gate_name}准入研判草稿",
                "payload": {
                    "gate_assessment": {
                        "gate": gate_name,
                        "stage": stage,
                        "next_stage": next_stage,
                        "score": score,
                        "verdict": verdict,
                        "passed_count": gate.get("passed_count", 0),
                        "criteria_count": gate.get("criteria_count", len(criteria)),
                        "project_id": gate.get("project_id"),
                        "project_title": gate.get("project_title"),
                    },
                    "criteria": criteria,
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "stage-review",
                },
            }
        ],
    }


def _project_portfolio_decision_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    project = context.get("project_decision") if isinstance(context.get("project_decision"), dict) else {}
    title = str(project.get("title") or "当前新材料研发项目")
    object_id = str(project.get("object_id") or "未绑定项目编号")
    family = str(project.get("family") or "待定义材料方向")
    status = str(project.get("status") or "待组合评审")
    next_gate = str(project.get("next_gate") or "下一阶段门")
    trl = int(project.get("trl") or 0)
    mrl = int(project.get("mrl") or 0)
    commercial = int(project.get("commercial") or 0)
    evidence_readiness = int(project.get("evidence_readiness") or 0)
    gate_score = int(project.get("gate_score") or 0)
    risk = int(project.get("risk") or 0)
    resource = int(project.get("resource") or 0)
    confidence = int(project.get("confidence") or 0)
    maturity_gap = max(0, trl - mrl)

    if gate_score >= 82 and evidence_readiness >= 80 and risk <= 45:
        decision = "加速推进"
        decision_detail = f"材料证据与工程成熟度支持进入{next_gate}，建议锁定资源并缩短等待时间。"
    elif gate_score >= 70 and evidence_readiness >= 70 and risk <= 60:
        decision = "条件推进"
        decision_detail = f"可继续推进至{next_gate}，但需将成熟度差距和风险关闭设为门禁前置条件。"
    elif commercial >= 82 and risk <= 75:
        decision = "补证观察"
        decision_detail = "商业潜力仍高，但当前证据与工程成熟度不足，不宜直接扩大资源投入。"
    else:
        decision = "退出整合"
        decision_detail = "当前成熟度、证据或风险组合不支持独立推进，应并入相近技术路线或结束投入。"

    findings = [
        f"{title}当前TRL {trl}、MRL {mrl}，技术到工程成熟度差距为{maturity_gap}级。",
        f"证据完备度{evidence_readiness}%，阶段门{gate_score}分，下一门禁为{next_gate}。",
        f"商业价值{commercial}，风险敞口{risk}，资源投入{resource}%，当前组合状态为{status}。",
    ]
    risks = []
    if maturity_gap >= 2:
        risks.append(f"TRL与MRL相差{maturity_gap}级，存在技术结果无法稳定迁移到工程批次的风险。")
    if evidence_readiness < 80:
        risks.append(f"证据完备度仅{evidence_readiness}%，尚不足以支撑{next_gate}正式决策。")
    if risk > 50:
        risks.append(f"风险敞口{risk}偏高，应在资源加码前关闭首要材料、工艺或安全风险。")
    if not risks:
        risks.append("当前未识别组合级阻断项，仍需维持批次重复性和边界条件监控。")

    next_actions = []
    if maturity_gap:
        next_actions.append(f"围绕MRL {mrl}→{min(9, mrl + 1)}补齐设备适配、批间一致性和制造窗口验证。")
    if evidence_readiness < 90:
        next_actions.append(f"将证据完备度从{evidence_readiness}%提升至至少90%，补齐原始数据、版本签名和复核结论。")
    if risk > 45:
        next_actions.append("将最高风险拆分为责任人、关闭期限和验证证据，逾期自动阻断阶段门。")
    next_actions.extend(
        [
            f"按{decision}结论调整组合资源，并在{next_gate}前重新计算TRL/MRL与门禁分。",
            f"将{object_id}的组合结论回写项目档案，供材料、工艺、测试和项目负责人联合确认。",
        ]
    )

    return {
        "intent": "project_portfolio_decision",
        "answer": f"{title}的材料项目组合结论：{decision}。{decision_detail}",
        "tool_calls": [{"name": "analyze_project_portfolio", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{title} · 材料项目组合研判草稿",
                "payload": {
                    "project_assessment": {
                        "object_id": object_id,
                        "title": title,
                        "family": family,
                        "status": status,
                        "trl": trl,
                        "mrl": mrl,
                        "maturity_gap": maturity_gap,
                        "commercial": commercial,
                        "evidence_readiness": evidence_readiness,
                        "gate_score": gate_score,
                        "risk": risk,
                        "resource": resource,
                        "confidence": confidence,
                        "next_gate": next_gate,
                        "decision": decision,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "project-portfolio",
                },
            }
        ],
    }


def _material_project_initiation_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    initiation = context.get("initiation_decision") if isinstance(context.get("initiation_decision"), dict) else {}
    proposal_id = str(initiation.get("proposal_id") or "未绑定候选编号")
    title = str(initiation.get("title") or "当前新材料候选课题")
    family = str(initiation.get("family") or "待定义材料方向")
    application = str(initiation.get("application") or "待定义应用场景")
    sponsor = str(initiation.get("sponsor") or "待确认需求方")
    material_id = str(initiation.get("material_id") or "未绑定材料编号")
    material_title = str(initiation.get("material_title") or "当前材料体系")
    owner = str(initiation.get("owner") or "候选课题负责人")
    due = str(initiation.get("due") or "待确定")
    score = int(initiation.get("score") or 0)
    confidence = int(initiation.get("confidence") or 0)
    target_gate = str(initiation.get("target_gate") or "首个阶段门")
    cycle = str(initiation.get("cycle") or "待测算")
    budget = float(initiation.get("budget") or 0)
    evidence_id = str(initiation.get("evidence_id") or "待绑定")
    evidence_status = str(initiation.get("evidence_status") or "待补证")
    evidence = str(initiation.get("evidence") or "技术证据待补充")
    route = initiation.get("selected_route") if isinstance(initiation.get("selected_route"), dict) else {}
    route_label = str(route.get("label") or "待选择工艺路线")
    route_score = int(route.get("score") or 0)
    route_risk = str(route.get("risk") or "待识别")
    requirements = initiation.get("requirements") if isinstance(initiation.get("requirements"), list) else []
    criteria = initiation.get("criteria") if isinstance(initiation.get("criteria"), list) else []
    conditions = [str(item) for item in initiation.get("conditions", []) if str(item).strip()] if isinstance(initiation.get("conditions"), list) else []

    def requirement_met(item: dict[str, Any]) -> bool:
        try:
            current = float(item.get("current") or 0)
            target = float(item.get("target") or 0)
        except (TypeError, ValueError):
            return False
        return current >= target if item.get("direction") == "min" else current <= target

    valid_requirements = [item for item in requirements if isinstance(item, dict)]
    unmet_requirements = [item for item in valid_requirements if not requirement_met(item)]
    valid_criteria = [item for item in criteria if isinstance(item, dict)]
    blocking_criteria = [
        item for item in valid_criteria
        if "阻塞" in str(item.get("status") or "") or int(item.get("score") or 0) < 60
    ]
    criterion_floor = min((int(item.get("score") or 0) for item in valid_criteria), default=0)

    if blocking_criteria or (score < 75 and evidence_status == "待补证"):
        decision = "暂缓补证"
        decision_detail = "存在安全、合规或关键证据阻塞项，当前不具备创建正式研发项目的边界。"
    elif not unmet_requirements and route_score >= 85 and criterion_floor >= 80 and evidence_status in {"已复核", "已验收"}:
        decision = "建议立项"
        decision_detail = "技术门槛、候选路线、证据和准入评审均满足项目创建条件。"
    else:
        decision = "条件立项"
        decision_detail = "课题价值与主路线成立，但仍需把未达标指标和补证动作写入首个阶段门。"

    findings = [
        f"{title}（{proposal_id}）面向{application}，关联{material_title}（{material_id}），需求发起方为{sponsor}。",
        f"当前选定路线为“{route_label}”，综合{route_score}分，主要风险为“{route_risk}”。",
        f"{len(valid_requirements) - len(unmet_requirements)}/{len(valid_requirements)}项技术门槛已满足，准入评审最低{criterion_floor}分，证据{evidence_id}状态为{evidence_status}。",
        f"候选课题可行度{score}%、证据置信度{confidence}%，申请预算{budget:g}万，拟定周期{cycle}。",
    ]
    risks: list[str] = []
    for item in unmet_requirements[:4]:
        operator = "≥" if item.get("direction") == "min" else "≤"
        risks.append(
            f"{item.get('label') or '技术指标'}当前{item.get('current')}{item.get('unit') or ''}，尚未满足{operator}{item.get('target')}{item.get('unit') or ''}的立项目标。"
        )
    for item in blocking_criteria[:3]:
        risks.append(f"{item.get('label') or '准入条件'}为“{item.get('status') or '阻塞'}”：{item.get('evidence') or '阻塞证据待补充'}")
    if evidence_status not in {"已复核", "已验收"}:
        risks.append(f"证据{evidence_id}当前为{evidence_status}，尚不能作为{target_gate}的正式审签输入。")
    if not risks:
        risks.append("当前未发现阻塞项，项目创建后仍需按阶段门持续核验材料、工艺与性能证据。")

    next_actions = [
        f"由{owner}在{due}前确认“{route_label}”为项目基线，并将路线风险“{route_risk}”写入风险台账。",
        f"将{len(unmet_requirements)}项未达标技术指标和{len(conditions)}项前置条件写入{target_gate}验收清单。",
    ]
    next_actions.extend(f"补齐立项条件：{condition}。" for condition in conditions[:4])
    next_actions.append(
        f"将“{decision}”回写候选课题{proposal_id}；{'满足条件后创建项目主记录' if decision != '暂缓补证' else '关闭阻塞证据后重新发起立项评审'}。"
    )

    return {
        "intent": "material_project_initiation",
        "answer": f"{title}的立项研判结论：{decision}。{decision_detail}",
        "tool_calls": [{"name": "analyze_material_initiation", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{title} · 新材料立项研判草稿",
                "payload": {
                    "initiation_assessment": {
                        "proposal_id": proposal_id,
                        "title": title,
                        "family": family,
                        "application": application,
                        "material_id": material_id,
                        "material_title": material_title,
                        "selected_route": route_label,
                        "route_score": route_score,
                        "unmet_requirement_count": len(unmet_requirements),
                        "blocking_criterion_count": len(blocking_criteria),
                        "evidence_id": evidence_id,
                        "evidence_status": evidence_status,
                        "target_gate": target_gate,
                        "budget": budget,
                        "decision": decision,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "project-initiation",
                    "evidence_summary": evidence,
                },
            }
        ],
    }


def _material_task_dispatch_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    task = context.get("task_dispatch") if isinstance(context.get("task_dispatch"), dict) else {}
    task_id = str(task.get("task_id") or "未绑定任务编号")
    title = str(task.get("title") or "当前材料研发任务")
    phase = str(task.get("phase") or "当前环节")
    family = str(task.get("family") or "待定义材料方向")
    project_id = str(task.get("project_id") or "未绑定项目编号")
    project_title = str(task.get("project_title") or "当前新材料研发项目")
    material_id = str(task.get("material_id") or "未绑定材料编号")
    material_title = str(task.get("material_title") or "当前材料体系")
    owner = str(task.get("owner") or "任务负责人")
    team = str(task.get("team") or "研发团队")
    due = str(task.get("due") or "待确定")
    lane = str(task.get("lane") or "ready")
    progress = int(task.get("progress") or 0)
    priority = str(task.get("priority") or "P2")
    dependencies = task.get("dependencies") if isinstance(task.get("dependencies"), list) else []
    downstream = task.get("downstream") if isinstance(task.get("downstream"), list) else []
    resource = task.get("resource") if isinstance(task.get("resource"), dict) else {}
    resource_label = str(resource.get("label") or "待分配资源")
    resource_code = str(resource.get("code") or "待编号")
    resource_load = int(resource.get("load") or 0)
    resource_slot = str(resource.get("slot") or "待排期")
    resource_wait = str(resource.get("wait") or "待确认")
    deliverable = str(task.get("deliverable") or "待定义交付物")
    acceptance = str(task.get("acceptance") or "待定义验收口径")
    actual = str(task.get("actual") or "待补充当前结果")
    evidence_id = str(task.get("evidence_id") or "待绑定")
    evidence_status = str(task.get("evidence_status") or "待补证")
    handoff = task.get("handoff") if isinstance(task.get("handoff"), dict) else {}
    blocked = bool(task.get("blocked"))
    blocker_progress = int(task.get("blocker_progress") or 0)
    blocker = task.get("blocker") if isinstance(task.get("blocker"), dict) else {}
    blocker_type = str(blocker.get("type") or "未登记阻塞")
    blocker_reason = str(blocker.get("reason") or "无")
    blocker_impact = str(blocker.get("impact") or "无")
    actions = blocker.get("actions") if isinstance(blocker.get("actions"), list) else []
    pending_actions = [
        item for item in actions
        if isinstance(item, dict) and not (item.get("completed") is True or item.get("status") == "已完成")
    ]

    if lane == "done" and evidence_status == "已验收":
        decision = "验收关闭"
        decision_detail = "任务结果、验收口径和交接证据均已闭环，可转入已完成并释放资源。"
    elif blocked and blocker_progress < 100:
        decision = "阻塞重排"
        decision_detail = "阻塞动作尚未关闭，继续沿用原时隙会把偏差传递至下游测试或阶段门。"
    elif resource_load >= 90 and priority == "P0":
        decision = "资源插队"
        decision_detail = "任务位于关键优先级且资源负载进入预警区，应启用备用设备或加急时隙。"
    elif lane == "testing" and evidence_status != "已验收":
        decision = "条件推进"
        decision_detail = "可并行准备下游材料，但正式交接必须等待测试证据完成复核和签收。"
    else:
        decision = "保持排程"
        decision_detail = "当前依赖、资源与执行状态可控，按现有时隙推进并持续回写批次证据。"

    findings = [
        f"{title}（{task_id}）属于{project_title}（{project_id}）的{phase}任务，关联{material_title}（{material_id}）。",
        f"当前环节{lane}、进度{progress}%、优先级{priority}，责任人为{owner}/{team}，期限{due}。",
        f"资源{resource_label}（{resource_code}）负载{resource_load}%，时隙{resource_slot}，等待状态{resource_wait}。",
        f"交付物“{deliverable}”按“{acceptance}”验收，当前结果“{actual}”，证据{evidence_id}状态为{evidence_status}。",
    ]
    risks: list[str] = []
    if blocked:
        risks.append(f"{blocker_type}尚未关闭：{blocker_reason}；将影响{blocker_impact}。")
    if pending_actions:
        risks.append(f"仍有{len(pending_actions)}项纠偏动作未完成：" + "、".join(str(item.get("label") or "未命名动作") for item in pending_actions[:4]) + "。")
    if resource_load >= 85:
        risks.append(f"{resource_label}负载{resource_load}%，原时隙可能受到插单、故障或跨项目竞争影响。")
    if evidence_status not in {"已验收", "已复核"}:
        risks.append(f"证据{evidence_id}当前为{evidence_status}，不能直接交接至下游阶段门。")
    if not risks:
        risks.append("当前未发现阻塞项，仍需保持任务、材料批次和原始证据编号一致。")

    next_actions = [
        f"由{owner}/{team}在{due}前按“{acceptance}”核验“{actual}”，并将结果绑定{evidence_id}。",
        f"确认{resource_label}（{resource_code}）的{resource_slot}时隙；资源负载{resource_load}%时同步准备备用资源。",
    ]
    for action in pending_actions[:3]:
        next_actions.append(
            f"完成{action.get('label') or '纠偏动作'}，责任人{action.get('owner') or owner}，期限{action.get('due') or due}。"
        )
    if downstream:
        next_actions.append(
            "完成后向下游交接：" + "、".join(f"{item.get('label')}（{item.get('status')}）" for item in downstream[:3] if isinstance(item, dict)) + "。"
        )
    next_actions.append(f"将“{decision}”回写任务{task_id}，同步更新项目{project_id}的任务流、资源排程和证据状态。")

    return {
        "intent": "material_task_dispatch",
        "answer": f"{title}的任务调度结论：{decision}。{decision_detail}",
        "tool_calls": [{"name": "analyze_material_task", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{title} · 材料任务调度研判草稿",
                "payload": {
                    "task_assessment": {
                        "task_id": task_id,
                        "title": title,
                        "phase": phase,
                        "family": family,
                        "project_id": project_id,
                        "material_id": material_id,
                        "lane": lane,
                        "progress": progress,
                        "priority": priority,
                        "resource_code": resource_code,
                        "resource_load": resource_load,
                        "blocked": blocked,
                        "blocker_progress": blocker_progress,
                        "evidence_id": evidence_id,
                        "evidence_status": evidence_status,
                        "handoff_status": str(handoff.get("status") or "待交接"),
                        "decision": decision,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "task-kanban",
                },
            }
        ],
    }


def _material_ai_workspace_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    workspace = context.get("material_ai_workspace") if isinstance(context.get("material_ai_workspace"), dict) else {}
    object_code = str(workspace.get("object_code") or "未绑定材料对象")
    title = str(workspace.get("title") or "当前材料研发对象")
    project_id = str(workspace.get("project_id") or "未绑定项目")
    family = str(workspace.get("family") or "待定义材料体系")
    stage = str(workspace.get("stage") or "当前研发阶段")
    owner = str(workspace.get("owner") or "材料负责人")
    target = str(workspace.get("target") or "待定义目标")
    readiness = int(workspace.get("readiness") or 0)
    evidence_id = str(workspace.get("evidence_id") or "待绑定证据")
    evidence_status = str(workspace.get("evidence_status") or "待补证")
    intent_key = str(workspace.get("intent_key") or "summary")
    intent_label = str(workspace.get("intent_label") or "材料综合研判")
    writeback_target = str(workspace.get("writeback_target") or module_key)
    writeback_label = str(workspace.get("writeback_label") or "当前业务页面")
    writeback_drafted = bool(workspace.get("writeback_drafted"))
    signals = workspace.get("signals") if isinstance(workspace.get("signals"), list) else []
    tools = workspace.get("tools") if isinstance(workspace.get("tools"), list) else []
    direct = workspace.get("direct_decision") if isinstance(workspace.get("direct_decision"), dict) else {}

    verdict = str(direct.get("verdict") or "需要人工复核")
    confidence = int(direct.get("confidence") or 0)
    summary = str(direct.get("summary") or f"{title}的{intent_label}已完成初步分析。")
    finding = str(direct.get("finding") or "材料指标与当前研发阶段已完成对齐。")
    risk = str(direct.get("risk") or "需要继续核对材料证据与项目门禁的一致性。")
    action = str(direct.get("action") or f"由{owner}补齐证据后提交人工复核。")

    signal_findings = [
        f"{item.get('label')}当前{item.get('value')}，判定目标{item.get('limit')}，状态{item.get('status')}。"
        for item in signals[:6]
        if isinstance(item, dict)
    ]
    pending_signals = [
        item for item in signals
        if isinstance(item, dict) and str(item.get("status")) not in {"达标", "通过", "稳定"}
    ]
    findings = [
        f"{title}（{object_code}）关联项目{project_id}，材料体系{family}，当前处于{stage}。",
        f"当前目标为{target}，证据{evidence_id}状态{evidence_status}，成熟度{readiness}%。",
        finding,
        *signal_findings,
    ]
    risks = [risk]
    if evidence_status not in {"已复核", "已验收", "已签审"}:
        risks.append(
            f"证据{evidence_id}当前为{evidence_status}，尚未完成正式复核，不能直接作为{writeback_label}最终放行依据。"
        )
    if pending_signals:
        risks.append("仍需关注" + "、".join(str(item.get("label") or "未命名指标") for item in pending_signals[:4]) + "。")

    next_actions = [action]
    if tools:
        next_actions.append("按工具链执行：" + " → ".join(str(item) for item in tools) + "。")
    next_actions.append(
        f"将“{verdict}”生成{writeback_label}写回草稿，由{owner}人工确认后写入{writeback_target}。"
    )

    return {
        "intent": "material_ai_workspace",
        "answer": f"{title}的{intent_label}结论：{verdict}。{summary}",
        "tool_calls": [
            {"name": str(tool), "status": "completed"}
            for tool in tools
        ] or [{"name": "analyze_material_workspace", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{title} · {intent_label}研判草稿",
                "payload": {
                    "workspace_assessment": {
                        "object_code": object_code,
                        "project_id": project_id,
                        "family": family,
                        "stage": stage,
                        "owner": owner,
                        "target": target,
                        "readiness": readiness,
                        "evidence_id": evidence_id,
                        "evidence_status": evidence_status,
                        "intent_key": intent_key,
                        "intent_label": intent_label,
                        "verdict": verdict,
                        "confidence": confidence,
                    },
                    "signals": signals,
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": writeback_target,
                    "writeback_label": writeback_label,
                    "writeback_drafted": writeback_drafted,
                    "source_instruction": str(workspace.get("instruction") or instruction),
                },
            }
        ],
    }


def _material_budget_decision_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    budget = context.get("budget_decision") if isinstance(context.get("budget_decision"), dict) else {}
    budget_id = str(budget.get("budget_id") or "未绑定预算编号")
    project_id = str(budget.get("project_id") or "未绑定项目编号")
    project_title = str(budget.get("project_title") or budget.get("title") or "当前新材料研发项目")
    title = str(budget.get("title") or project_title)
    family = str(budget.get("family") or "待定义材料方向")
    material_id = str(budget.get("material_id") or "未绑定材料编号")
    material_title = str(budget.get("material_title") or "当前材料体系")
    stage = str(budget.get("stage") or "当前研发阶段")
    next_gate = str(budget.get("next_gate") or "下一阶段门")
    owner = str(budget.get("owner") or "项目负责人 / 财务BP")
    due = str(budget.get("due") or "待确定")
    planned = float(budget.get("planned") or 0)
    spent = float(budget.get("spent") or 0)
    committed = float(budget.get("committed") or 0)
    occupied = float(budget.get("occupied") or spent + committed)
    forecast = float(budget.get("forecast") or 0)
    effective_forecast = float(budget.get("effective_forecast") or forecast)
    variance = effective_forecast - planned
    execution = int(budget.get("execution") or (round(occupied / planned * 100) if planned else 0))
    confidence = int(budget.get("confidence") or 0)
    evidence_readiness = int(budget.get("evidence_readiness") or 0)
    evidence_id = str(budget.get("evidence_id") or "待绑定")
    evidence_status = str(budget.get("evidence_status") or "待补证")
    evidence = str(budget.get("evidence") or "资金与技术证据待补充")
    gate = budget.get("gate") if isinstance(budget.get("gate"), dict) else {}
    gate_label = str(gate.get("label") or next_gate)
    gate_tranche = float(gate.get("tranche") or 0)
    gate_readiness = int(gate.get("readiness") or evidence_readiness)
    gate_threshold = int(gate.get("threshold") or 100)
    gate_ready = bool(budget.get("gate_ready"))
    gate_requested = bool(budget.get("gate_requested"))
    gate_requirements = gate.get("requirements") if isinstance(gate.get("requirements"), list) else []
    pending_requirements = [
        item for item in gate_requirements
        if isinstance(item, dict) and not bool(item.get("met"))
    ]
    categories = budget.get("categories") if isinstance(budget.get("categories"), list) else []
    drivers = budget.get("drivers") if isinstance(budget.get("drivers"), list) else []
    selected_saving = budget.get("selected_saving") if isinstance(budget.get("selected_saving"), dict) else {}
    saving_label = str(selected_saving.get("label") or "未选择降本方案")
    saving_amount = float(selected_saving.get("amount") or 0)
    saving_confidence = int(selected_saving.get("confidence") or 0)
    saving_risk = str(selected_saving.get("risk") or "待评估")
    saving_adopted = bool(budget.get("saving_adopted"))

    if saving_adopted and saving_amount > 0:
        decision = "执行降本方案"
        residual = max(0.0, variance)
        decision_detail = (
            f"已采用“{saving_label}”，有效完工预测调整为{effective_forecast:g}万"
            + (f"，仍有{residual:g}万超支需同步压降。" if residual > 0 else "，项目回到预算边界内。")
        )
    elif variance > 0 and not gate_ready:
        decision = "冻结并纠偏"
        decision_detail = f"完工预测超预算{variance:g}万且{gate_label}证据未达到拨款门槛，暂停新增承诺并先关闭费用与技术偏差。"
    elif variance > 0:
        decision = "预算重排"
        decision_detail = f"完工预测超预算{variance:g}万，但阶段证据可用，应在项目组合内重排资金而非中断关键验证。"
    elif not gate_ready:
        decision = "条件拨款"
        decision_detail = f"预算仍有余量，但{gate_label}就绪度{gate_readiness}%低于门槛{gate_threshold}%或证据未签审，仅保留必要验证资金。"
    else:
        decision = "按计划拨款"
        decision_detail = (
            f"{gate_label}证据已满足，{gate_tranche:g}万拨款申请已进入审批。"
            if gate_requested
            else f"预算预测与阶段证据均可控，可按{gate_label}释放下一笔{gate_tranche:g}万资金。"
        )

    findings = [
        f"{title}（{budget_id}）关联{project_title}（{project_id}）与{material_title}（{material_id}），当前处于{stage}。",
        f"预算{planned:g}万，已支付{spent:g}万、已承诺{committed:g}万，资金占用{occupied:g}万，执行率{execution}%。",
        f"原完工预测{forecast:g}万，当前有效预测{effective_forecast:g}万，{('超预算' + format(variance, 'g') + '万') if variance > 0 else ('节余' + format(abs(variance), 'g') + '万') if variance < 0 else '与预算持平'}。",
        f"{gate_label}就绪度{gate_readiness}%/门槛{gate_threshold}%，证据{evidence_id}状态为{evidence_status}。",
    ]
    risks: list[str] = []
    if variance > 0:
        risks.append(f"完工预测超预算{variance:g}万，新增采购或委外承诺会进一步扩大资金缺口。")
    if pending_requirements:
        risks.append("阶段拨款仍缺少" + "、".join(str(item.get("label") or "未命名要求") for item in pending_requirements[:4]) + "。")
    if evidence_status not in {"已复核", "已验收"}:
        risks.append(f"证据{evidence_id}当前为{evidence_status}，不能作为正式拨款签审依据。")
    if saving_adopted and saving_confidence < 80:
        risks.append(f"降本方案“{saving_label}”置信度{saving_confidence}%，需控制{saving_risk}风险并设置回退条件。")
    if not risks:
        risks.append("当前未发现资金或门禁阻塞，仍需保持费用凭证、材料批次和测试证据编号一致。")

    driver_actions = [
        f"核对{item.get('label')}（影响{item.get('impact')}万）：{item.get('action')}"
        for item in drivers[:2] if isinstance(item, dict)
    ]
    next_actions = [
        f"由{owner}在{due}前复核{budget_id}的已支付、已承诺和完工预测，锁定新增资金承诺边界。",
        *driver_actions,
    ]
    if pending_requirements:
        next_actions.append("补齐阶段门要求：" + "、".join(str(item.get("label") or "未命名要求") for item in pending_requirements[:4]) + "。")
    if saving_adopted:
        next_actions.append(f"执行“{saving_label}”，按预计节省{saving_amount:g}万更新资金基线，并保留技术性能回退条件。")
    elif variance > 0 and saving_amount > 0:
        next_actions.append(f"评审“{saving_label}”降本方案，可覆盖{saving_amount:g}万资金缺口，置信度{saving_confidence}%。")
    next_actions.append(f"将“{decision}”回写{budget_id}，同步更新项目{project_id}、{gate_label}和证据{evidence_id}。")

    return {
        "intent": "material_budget_decision",
        "answer": f"{title}的资金决策结论：{decision}。{decision_detail}",
        "tool_calls": [{"name": "analyze_material_budget", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{title} · 材料研发资金研判草稿",
                "payload": {
                    "budget_assessment": {
                        "budget_id": budget_id,
                        "project_id": project_id,
                        "family": family,
                        "material_id": material_id,
                        "planned": planned,
                        "occupied": occupied,
                        "forecast": forecast,
                        "effective_forecast": effective_forecast,
                        "variance": variance,
                        "gate": gate_label,
                        "gate_ready": gate_ready,
                        "gate_requested": gate_requested,
                        "evidence_id": evidence_id,
                        "evidence_status": evidence_status,
                        "saving": saving_label,
                        "saving_adopted": saving_adopted,
                        "decision": decision,
                    },
                    "categories": categories,
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "budget",
                    "evidence_summary": evidence,
                },
            }
        ],
    }


def _material_milestone_deviation_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    milestone = context.get("milestone_decision") if isinstance(context.get("milestone_decision"), dict) else {}
    project_id = str(milestone.get("project_id") or "未绑定项目编号")
    project_title = str(milestone.get("project_title") or "当前新材料研发项目")
    family = str(milestone.get("family") or "待定义材料体系")
    next_gate = str(milestone.get("next_gate") or "下一阶段门")
    phase = str(milestone.get("phase") or "当前里程碑")
    code = str(milestone.get("code") or "待编号")
    owner = str(milestone.get("owner") or "项目负责人")
    progress = int(milestone.get("progress") or 0)
    slack = int(milestone.get("slack") or 0)
    risk = str(milestone.get("risk") or "待识别")
    deliverable = str(milestone.get("deliverable") or "待定义交付物")
    acceptance = str(milestone.get("acceptance") or "待定义验收口径")
    actual = str(milestone.get("actual") or "待补充当前结果")
    evidence_status = str(milestone.get("evidence_status") or "待补证")
    evidence_id = str(milestone.get("evidence_id") or "待绑定")
    duration = max(0, int(milestone.get("end") or 0) - int(milestone.get("start") or 0))

    hard_block_risks = {"待复测", "资料补齐", "气体风险", "良率门槛"}
    if evidence_status == "已验收" and progress >= 90:
        decision = "按期放行"
        decision_detail = f"{phase}的交付物和验收证据已闭环，可作为{next_gate}的有效输入。"
        gate_impact = f"不阻塞{next_gate}，保持原计划推进。"
    elif slack <= 1 or risk in hard_block_risks or evidence_status == "待补证":
        decision = "阻塞纠偏"
        decision_detail = f"{phase}已进入低裕量或证据不完备状态，当前结果不足以直接支撑{next_gate}。"
        gate_impact = f"关闭证据缺口前阻塞{next_gate}正式放行。"
    else:
        decision = "条件推进"
        decision_detail = f"{phase}可继续执行，但必须在剩余{slack}天裕量内完成复核并锁定验收结论。"
        gate_impact = f"允许并行准备{next_gate}，正式放行仍以证据验收为前置条件。"

    findings = [
        f"{project_title}（{project_id}）的{code}节点“{phase}”当前完成{progress}%，计划周期{duration}天，裕量{slack}天。",
        f"交付物为“{deliverable}”，验收口径为“{acceptance}”，当前结果为“{actual}”。",
        f"证据{evidence_id}状态为{evidence_status}，节点风险为{risk}；研判结论为{decision}。",
    ]
    risks: list[str] = []
    if slack <= 1:
        risks.append(f"计划裕量仅{slack}天，任何复测、排队或签审延迟都会进入关键路径。")
    if evidence_status == "待补证":
        risks.append(f"证据{evidence_id}尚未满足验收要求，当前交付物不可直接写入阶段门正式评审包。")
    elif evidence_status == "待复核":
        risks.append(f"证据{evidence_id}已有结果但缺少复核结论，需确认原始数据、样品/批次和验收口径一致。")
    if risk != "正常":
        risks.append(f"节点风险“{risk}”可能影响{family}路线的可重复性或下一阶段放行边界。")
    if not risks:
        risks.append("当前无阻塞风险，仍需保持版本、原始数据与签审记录一致。")

    next_actions = [
        f"由{owner}在1个工作日内确认{phase}的责任人、关闭期限和证据{evidence_id}的复核状态。",
        f"按“{acceptance}”核验“{actual}”，补齐原始数据、对象编号、版本和人工签审。",
        f"将{decision}结论回写{project_id}里程碑，并同步更新{next_gate}的准入状态；{gate_impact}",
    ]
    if decision == "阻塞纠偏":
        next_actions.insert(1, f"立即冻结{phase}后续放行，优先关闭“{risk}”与证据缺口，再重新计算关键路径。")

    return {
        "intent": "material_milestone_deviation",
        "answer": f"{project_title}的{phase}研判结论：{decision}。{decision_detail}{gate_impact}",
        "tool_calls": [{"name": "analyze_material_milestone", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{project_title} · {phase}偏差研判草稿",
                "payload": {
                    "milestone_assessment": {
                        "project_id": project_id,
                        "project_title": project_title,
                        "family": family,
                        "phase": phase,
                        "code": code,
                        "owner": owner,
                        "progress": progress,
                        "slack": slack,
                        "risk": risk,
                        "evidence_status": evidence_status,
                        "evidence_id": evidence_id,
                        "next_gate": next_gate,
                        "decision": decision,
                        "gate_impact": gate_impact,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "milestone-gantt",
                },
            }
        ],
    }


def _material_risk_closure_draft(
    instruction: str, module_key: str, context: dict[str, Any] | None
) -> dict[str, Any]:
    context = context or {}
    risk = context.get("risk_decision") if isinstance(context.get("risk_decision"), dict) else {}
    risk_id = str(risk.get("risk_id") or "未绑定风险编号")
    title = str(risk.get("title") or "当前材料研发风险")
    risk_type = str(risk.get("risk_type") or "待分类")
    status = str(risk.get("status") or "待判定")
    project_id = str(risk.get("project_id") or "未绑定项目编号")
    project_title = str(risk.get("project_title") or "当前新材料研发项目")
    material_id = str(risk.get("material_id") or "未绑定材料编号")
    material_title = str(risk.get("material_title") or "当前材料体系")
    family = str(risk.get("family") or "待定义材料方向")
    stage = str(risk.get("stage") or "当前阶段")
    next_gate = str(risk.get("next_gate") or "下一阶段门")
    owner = str(risk.get("owner") or "风险责任人")
    due = str(risk.get("due") or "待确定")
    probability = int(risk.get("probability") or 0)
    impact = int(risk.get("impact") or 0)
    score = int(risk.get("score") or 0)
    closure_progress = int(risk.get("closure_progress") or 0)
    signal_label = str(risk.get("signal_label") or "风险监测信号")
    signal_actual = float(risk.get("signal_actual") or 0)
    signal_threshold = float(risk.get("signal_threshold") or 0)
    signal_unit = str(risk.get("signal_unit") or "")
    signal_direction = str(risk.get("signal_direction") or "max")
    cause = str(risk.get("cause") or "根因待补充")
    closure_criteria = str(risk.get("closure_criteria") or "关闭标准待定义")
    evidence_id = str(risk.get("evidence_id") or "待绑定")
    evidence_status = str(risk.get("evidence_status") or "待补证")
    controls = risk.get("controls") if isinstance(risk.get("controls"), list) else []
    completed_controls = [
        control for control in controls
        if isinstance(control, dict) and (control.get("completed") is True or control.get("status") == "已完成")
    ]
    pending_controls = [
        control for control in controls
        if isinstance(control, dict) and control not in completed_controls
    ]
    signal_closed = signal_actual >= signal_threshold if signal_direction == "min" else signal_actual <= signal_threshold
    threshold_operator = "≥" if signal_direction == "min" else "≤"

    if signal_closed and closure_progress >= 90 and not pending_controls and evidence_status == "已验收":
        decision = "可以关闭"
        decision_detail = "监测信号、责任动作与关闭证据均满足标准，风险可转入已关闭并保留观察。"
        gate_impact = f"不再阻塞{next_gate}，可作为正式评审输入。"
    elif signal_closed and closure_progress >= 70 and evidence_status != "待补证":
        decision = "条件关闭"
        decision_detail = "核心监测信号已回到阈值，但仍有动作或签审证据需要在观察期内完成。"
        gate_impact = f"允许{next_gate}条件推进，未完成项继续作为附带条件跟踪。"
    else:
        decision = "继续阻塞"
        decision_detail = "当前监测信号、处置动作或关闭证据尚未满足风险关闭标准。"
        gate_impact = f"保持对{next_gate}的阻塞或条件限制，关闭前不得转为正式放行。"

    findings = [
        f"{title}（{risk_id}）关联{project_title}（{project_id}）与{material_title}（{material_id}），当前处于{stage}。",
        f"风险等级为{status}，概率P{probability}、影响I{impact}、风险分{score}，关闭进度{closure_progress}%。",
        f"{signal_label}当前为{signal_actual:g}{signal_unit}，关闭阈值为{threshold_operator}{signal_threshold:g}{signal_unit}；监测信号{'已达标' if signal_closed else '未达标'}。",
        f"{len(completed_controls)}/{len(controls)}项处置动作完成，证据{evidence_id}状态为{evidence_status}。",
    ]
    risks: list[str] = []
    if not signal_closed:
        risks.append(f"{signal_label}尚未回到{threshold_operator}{signal_threshold:g}{signal_unit}的关闭范围，不能只凭处置动作完成度关闭风险。")
    if pending_controls:
        pending_labels = "、".join(str(item.get("label") or "未命名动作") for item in pending_controls[:4])
        risks.append(f"仍有{len(pending_controls)}项责任动作未完成：{pending_labels}。")
    if evidence_status != "已验收":
        risks.append(f"证据{evidence_id}当前为{evidence_status}，尚不能作为{next_gate}的正式关闭凭证。")
    if not risks:
        risks.append("风险已满足关闭条件，后续仍需按材料批次维持观察期监测，防止重复发生。")

    next_actions = [
        f"由{owner}在{due}前按“{closure_criteria}”逐项核验，并将结果绑定风险{risk_id}。",
        f"复核根因“{cause}”是否已被控制措施覆盖，避免只关闭告警而未消除材料与工艺根因。",
    ]
    for control in pending_controls[:3]:
        next_actions.append(
            f"完成{control.get('label') or '待办动作'}，责任人{control.get('owner') or owner}，期限{control.get('due') or due}，关闭证据为{control.get('evidence') or '待补充'}。"
        )
    next_actions.append(f"将“{decision}”结论回写风险台账，并同步更新{project_id}的{next_gate}状态；{gate_impact}")

    return {
        "intent": "material_risk_closure",
        "answer": f"{title}的风险关闭结论：{decision}。{decision_detail}{gate_impact}",
        "tool_calls": [{"name": "analyze_material_risk", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{title} · 风险关闭研判草稿",
                "payload": {
                    "risk_assessment": {
                        "risk_id": risk_id,
                        "title": title,
                        "risk_type": risk_type,
                        "status": status,
                        "project_id": project_id,
                        "project_title": project_title,
                        "material_id": material_id,
                        "material_title": material_title,
                        "family": family,
                        "stage": stage,
                        "next_gate": next_gate,
                        "probability": probability,
                        "impact": impact,
                        "score": score,
                        "closure_progress": closure_progress,
                        "signal_closed": signal_closed,
                        "evidence_status": evidence_status,
                        "decision": decision,
                        "gate_impact": gate_impact,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": "risk-alert",
                },
            }
        ],
    }


def _material_relationship_result(
    module_key: str,
    context: dict[str, Any],
    relationships: list[dict[str, Any]],
    selected: dict[str, Any],
) -> dict[str, Any]:
    index = relationships.index(selected) if selected in relationships else -1
    upstream = relationships[index - 1] if index > 0 else None
    downstream = relationships[index + 1] if 0 <= index < len(relationships) - 1 else None
    label = str(selected.get("label") or "五元关联")
    value = str(selected.get("value") or "待补齐")
    status = str(selected.get("status") or "待复核")
    coverage = int(selected.get("coverage") or 0)
    source_title = str(selected.get("source_title") or "当前页面")
    source_id = str(selected.get("source_id") or "未绑定")
    evidence_ids = [str(item) for item in selected.get("evidence_ids", []) if str(item)]

    if status in {"待补齐", "待补强"} or coverage < 70:
        decision = "当前关联不足以支撑阶段门判断，需先补齐来源记录和验证证据"
    elif status == "需复核":
        decision = "当前关联已形成但存在待复核证据，不建议直接用于中试放行"
    else:
        decision = "当前关联具备初步可追溯性，可作为阶段评审输入并继续验证稳定性"

    upstream_text = (
        f"上游{upstream.get('label')}为“{upstream.get('value')}”，需确认其边界是否被当前记录继承。"
        if upstream
        else "该维度位于关联链起点，应先冻结材料定义、版本和来源批次。"
    )
    downstream_text = (
        f"下游{downstream.get('label')}为“{downstream.get('value')}”，当前变化应同步评估其响应和放行边界。"
        if downstream
        else "该维度直接面向应用与项目阶段门，应回写目标达成和放行结论。"
    )
    action_by_key = {
        "composition": "冻结配方版本、关键组分范围和原料批次，建立与制备批次的一对一追溯。",
        "process": "复核温度、时间、气氛、压力或成型参数，并补做边界条件对照。",
        "structure": "补齐晶相、粒径/晶粒、孔隙、界面或缺陷证据，并与同批次样品对齐。",
        "performance": "按目标规格执行平行样复测和跨设备对照，保留原始数据与判读口径。",
        "application": "补齐应用场景、目标规格、阶段门和中试放行边界，并反向校核材料路线。",
    }
    next_actions = [
        action_by_key.get(str(selected.get("key") or ""), "补齐当前维度的来源、责任人和验证记录。"),
        f"将{label}与其上下游对象编号同时写入验证记录，避免只保留孤立指标。",
        "由材料工程师与测试/工艺负责人联合复核，确认后再更新项目阶段门和中试条件。",
    ]
    findings = [
        f"{label}当前值为“{value}”，来源于{source_title}（{source_id}），覆盖度{coverage}%，状态为{status}。",
        upstream_text,
        downstream_text,
    ]
    risks = [
        f"现有证据为{'、'.join(evidence_ids) if evidence_ids else '待补齐'}；需确认来源版本、原始记录和对象编号一致。",
        str(selected.get("relation") or "上下游材料关系尚未形成可验证解释。"),
    ]
    page = _page_title(context, module_key)
    return {
        "intent": "material_relationship",
        "answer": f"{page}的{label}关联判定：{decision}。已生成上下游影响、证据缺口和验证动作。",
        "tool_calls": [{"name": "analyze_material_relationship", "status": "completed"}],
        "drafts": [
            {
                "type": "summary",
                "title": f"{page} · {label}关联研判草稿",
                "payload": {
                    "relationship_assessment": {
                        "dimension": label,
                        "value": value,
                        "status": status,
                        "coverage": coverage,
                        "source_title": source_title,
                        "source_id": source_id,
                        "evidence_ids": evidence_ids,
                        "decision": decision,
                    },
                    "findings": findings,
                    "risks": risks,
                    "next_actions": next_actions,
                    "writeback_target": module_key,
                },
            }
        ],
    }


def _task_generation_draft(instruction: str, module_key: str, context: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "intent": "task_generation",
        "answer": f"已生成{_page_title(context, module_key)}行动项草稿，确认后写入任务记录。",
        "tool_calls": [{"name": "local-task-generator", "status": "completed"}],
        "drafts": [
            {
                "type": "task_generation",
                "title": f"{_page_title(context, module_key)}行动项草稿",
                "payload": {
                    "tasks": [
                        {"owner": "材料工程师", "title": "补齐材料体系字段", "priority": "P1"},
                        {"owner": "测试负责人", "title": "复核异常测试批次", "priority": "P1"},
                        {"owner": "项目经理", "title": "确认下周里程碑", "priority": "P2"},
                    ],
                    "writeback_target": module_key,
                },
            }
        ],
    }


def build_agent_response(module_key: str, instruction: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    intent = classify_agent_intent(instruction, module_key)
    builders = {
        "form_fill": _form_draft,
        "comparison": _comparison_draft,
        "schedule": _schedule_draft,
        "report": _report_draft,
        "summary": _summary_draft,
        "metric_deviation": _metric_deviation_draft,
        "material_relationship": _material_relationship_draft,
        "stage_gate_readiness": _stage_gate_readiness_draft,
        "project_portfolio_decision": _project_portfolio_decision_draft,
        "material_project_initiation": _material_project_initiation_draft,
        "material_task_dispatch": _material_task_dispatch_draft,
        "material_ai_workspace": _material_ai_workspace_draft,
        "material_budget_decision": _material_budget_decision_draft,
        "material_milestone_deviation": _material_milestone_deviation_draft,
        "material_risk_closure": _material_risk_closure_draft,
        "task_generation": _task_generation_draft,
    }
    research_object = _research_object(context)
    response = builders[intent](_contextual_instruction(instruction, context), module_key, context)
    comparison_context = (context or {}).get("material_comparison")
    if isinstance(comparison_context, dict):
        objects = comparison_context.get("objects") if isinstance(comparison_context.get("objects"), list) else []
        comparison_summary = {
            "object_count": len(objects),
            "recommendation": comparison_context.get("recommendation") or {},
        }
        response["material_comparison"] = comparison_summary
        response["answer"] = f"已基于{len(objects)}个研发对象的成熟度与原始属性矩阵生成结果。{response['answer']}"
        for draft in response.get("drafts", []):
            draft["payload"]["material_comparison"] = comparison_summary
    object_links: list[dict[str, str]] = []
    if research_object is not None:
        object_title = research_object["title"]
        object_label = research_object.get("type_label", "研发对象")
        response["research_object"] = research_object
        research_profile = (context or {}).get("research_profile")
        profile_summary = research_profile.get("summary", {}) if isinstance(research_profile, dict) else {}
        evidence_count = profile_summary.get("evidence_count") if isinstance(profile_summary, dict) else None
        evidence_scope = f"，并结合{evidence_count}条关联证据" if evidence_count is not None else ""
        response["research_profile_summary"] = profile_summary
        response["answer"] = f"已围绕当前{object_label}“{object_title}”{evidence_scope}生成结果。{response['answer']}"
        for draft in response.get("drafts", []):
            draft["payload"]["research_context"] = research_object
            draft["payload"]["research_profile_summary"] = profile_summary
            if object_title not in draft["title"]:
                draft["title"] = f"{object_title} · {draft['title']}"
        if research_object.get("module_key"):
            object_links.append(
                {
                    "label": f"返回{object_label}对象页",
                    "module_key": research_object["module_key"],
                }
            )

    recommended_links = [
        *object_links,
        {"label": "查看页面数据", "module_key": module_key},
        {"label": "进入任务看板", "module_key": "task-kanban"},
    ]
    unique_links = list({item["module_key"]: item for item in reversed(recommended_links)}.values())
    unique_links.reverse()
    response.update(
        {
            "module_key": module_key,
            "confirm_required": True,
            "recommended_links": unique_links,
        }
    )
    return response
