from __future__ import annotations

import re
import unicodedata
from typing import Any

from .business_models import STAGE_BY_LABEL
from .material_search import build_material_search_index


LINEAGE_STAGES = [
    ("material", "材料定义", "material-library"),
    ("formula", "配方版本", "material-library"),
    ("project", "研发项目", "project-portfolio"),
    ("sample", "样品制备", "sample-tracking"),
    ("batch", "批次工艺", "batch-records"),
    ("characterization", "结构表征", "characterization"),
    ("test", "性能测试", "property-tests"),
]

MATERIAL_MARKERS = {
    "llzo": ["llzo", "氧化物固态电解质"],
    "latp": ["latp", "磷酸盐电解质"],
    "peo": ["peo", "litfsi", "聚合物电解质"],
    "ncm": ["ncm", "高镍正极", "镍钴锰", "高镍", "三元正极", "低钴"],
    "graphene": ["石墨烯", "grpi", "导热复合"],
    "aln": ["aln", "氮化铝", "功能陶瓷"],
    "polyimide": ["聚酰亚胺", "pi薄膜", "高分子薄膜"],
    "catalyst": ["co-n-c", "conc", "单原子催化", "催化材料"],
    "sulfide": ["硫化物固态电解质", "lps"],
    "silica": ["二氧化硅", "sio2", "气凝胶"],
    "solid-electrolyte": ["固态电解质"],
}

COMPOSITION_TERMS = ["配方", "掺杂", "助烧", "包覆", "复合", "比例", "组分", "原料"]
PROCESS_TERMS = ["烧结", "保温", "分散", "涂布", "成型", "气氛", "压力", "温度", "二次", "工艺"]
STRUCTURE_TERMS = ["主相", "晶相", "晶粒", "粒径", "晶界", "孔隙", "缺陷", "形貌", "界面", "密度", "团聚", "膜厚", "阻抗"]
PERFORMANCE_TERMS = [
    "电导率",
    "导热",
    "强度",
    "容量",
    "首效",
    "循环",
    "稳定性",
    "转化率",
    "选择性",
    "绝缘",
    "Tg",
    "Td",
    "残重",
]

RELATIONSHIP_LABELS = {
    "composition": "成分体系",
    "process": "制备工艺",
    "structure": "结构状态",
    "performance": "性能响应",
    "application": "应用目标",
}


def material_object_profile(object_id: str) -> dict[str, Any] | None:
    entities = build_material_search_index()
    selected = next((item for item in entities if item.get("id") == object_id), None)
    if selected is None:
        return None

    related = _related_entities(selected, entities)
    lineage = _lineage(related)
    properties = _properties(selected, related)
    evidence = _evidence(related)
    relationships = _relationships(selected, related)
    relationship_summary = _relationship_summary(relationships)
    risk_count = sum(1 for item in related if _is_risk_status(str(item.get("status", ""))))
    gate_readiness = _gate_readiness(selected, related, relationships, risk_count)
    represented_types = len({item.get("entity_type") for item in related})
    completeness = min(100, 34 + represented_types * 10 + len(evidence) * 4)

    return {
        "object": _public_entity(selected),
        "summary": {
            "related_count": len(related) - 1,
            "evidence_count": len(evidence),
            "risk_count": risk_count,
            "completeness": completeness,
            **relationship_summary,
            "gate_score": gate_readiness["score"],
            "gate_verdict": gate_readiness["verdict"],
        },
        "lineage": lineage,
        "properties": properties,
        "evidence": evidence,
        "relationships": relationships,
        "gate_readiness": gate_readiness,
        "routes": _routes(related),
        "decision": _decision(selected, risk_count, completeness, relationship_summary, gate_readiness),
        "actions": _actions(selected, related, risk_count, gate_readiness),
    }


def _related_entities(selected: dict[str, Any], entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked: list[tuple[int, dict[str, Any]]] = []
    for entity in entities:
        score = _relationship_score(selected, entity)
        if entity.get("id") == selected.get("id") or score >= 55:
            ranked.append((1000 if entity.get("id") == selected.get("id") else score, entity))

    ranked.sort(key=lambda item: (-item[0], _lineage_order(item[1]), str(item[1].get("title", ""))))
    selected_id = selected.get("id")
    selected_item = next(item for _, item in ranked if item.get("id") == selected_id)
    others = [item for _, item in ranked if item.get("id") != selected_id]
    per_type: dict[str, int] = {}
    limited = [selected_item]
    for item in others:
        entity_type = str(item.get("entity_type", ""))
        if per_type.get(entity_type, 0) >= 3:
            continue
        limited.append(item)
        per_type[entity_type] = per_type.get(entity_type, 0) + 1
    return limited


def _relationship_score(left: dict[str, Any], right: dict[str, Any]) -> int:
    if left.get("id") == right.get("id"):
        return 1000
    left_text = _entity_text(left)
    right_text = _entity_text(right)
    shared_markers = _markers(left_text) & _markers(right_text)
    score = sum(35 if marker == "solid-electrolyte" else 90 for marker in shared_markers)
    if _normalize(left.get("family")) == _normalize(right.get("family")):
        score += 70
    left_keywords = {_normalize(item) for item in left.get("keywords", []) if len(_normalize(item)) >= 3}
    right_keywords = {_normalize(item) for item in right.get("keywords", []) if len(_normalize(item)) >= 3}
    score += min(45, len(left_keywords & right_keywords) * 15)
    return score


def _lineage(related: list[dict[str, Any]]) -> list[dict[str, Any]]:
    stages = []
    for entity_type, label, fallback_module in LINEAGE_STAGES:
        items = [_public_entity(item) for item in related if item.get("entity_type") == entity_type]
        stages.append(
            {
                "key": entity_type,
                "label": label,
                "module_key": items[0].get("module_key", fallback_module) if items else fallback_module,
                "status": _stage_status(items),
                "items": items,
            }
        )
    return stages


def _properties(selected: dict[str, Any], related: list[dict[str, Any]]) -> list[dict[str, Any]]:
    candidates = [selected, *[item for item in related if item.get("id") != selected.get("id")]]
    properties: list[dict[str, Any]] = []
    seen: set[str] = set()
    for entity in candidates:
        for raw_metric in entity.get("metrics", []):
            raw = str(raw_metric).strip()
            key = _normalize(raw)
            if not raw or key in seen:
                continue
            seen.add(key)
            parsed = _metric_parts(raw, str(entity.get("type_label", "材料指标")))
            if parsed is None:
                continue
            label, value, unit = parsed
            properties.append(
                {
                    "key": f"metric-{len(properties) + 1}",
                    "label": label,
                    "value": value,
                    "unit": unit,
                    "raw": raw,
                    "progress": _metric_progress(value, raw, len(properties)),
                    "source_id": entity.get("id"),
                    "source_title": entity.get("title"),
                    "module_key": entity.get("module_key"),
                    "status": entity.get("status"),
                }
            )
    return properties


def _evidence(related: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for entity in related:
        entity_type = str(entity.get("entity_type") or "")
        if entity_type not in {"formula", "sample", "batch", "characterization", "test"}:
            continue
        status = str(entity.get("status", ""))
        rows.append(
            {
                **_public_entity(entity),
                "quality": "风险关注" if _is_risk_status(status) else "有效证据",
                "evidence_level": {
                    "characterization": "A",
                    "test": "B",
                    "formula": "B",
                }.get(entity_type, "C"),
            }
        )
    return rows[:10]


def _relationships(selected: dict[str, Any], related: list[dict[str, Any]]) -> list[dict[str, Any]]:
    material = _first_entity(related, "material")
    formula = _first_entity(related, "formula")
    project = _first_entity(related, "project")
    sample = _first_entity(related, "sample")
    batch = _first_entity(related, "batch")
    characterization = _first_entity(related, "characterization")
    test = _first_entity(related, "test")

    composition_scope = _relationship_entity_order(
        related,
        ["formula", "sample", "batch", "material", "characterization", "test", "project"],
    )
    composition_hint = _first_signal(composition_scope, COMPOSITION_TERMS)
    composition_source = formula or material or selected
    composition_value = str(
        composition_source.get("title")
        if formula
        else composition_source.get("family") or composition_source.get("title") or "待定义材料体系"
    )
    composition_evidence = [item for item in [formula, material] if item] or [composition_source]
    if composition_hint:
        hint_entity, hint_text = composition_hint
        hint_value = _compact_clause(hint_text)
        if hint_value and _normalize(hint_value) not in _normalize(composition_value):
            composition_value = f"{composition_value} · {hint_value}"
        composition_evidence.append(hint_entity)
    composition_coverage = 98 if formula else min(96, 76 + (12 if material else 0) + (8 if composition_hint else 0))

    process_source = batch or sample or selected
    process_signal = _signal_for_entity(process_source, PROCESS_TERMS)
    process_value = _compact_clause(process_signal or str(process_source.get("stage") or "待补工艺窗口"))
    process_coverage = 92 if batch else 72 if sample else 46
    process_evidence = [item for item in [batch, sample] if item]

    structure_scope = _relationship_entity_order(
        related,
        ["characterization", "sample", "test", "batch", "material", "formula", "project"],
    )
    structure_signals = _signals(structure_scope, STRUCTURE_TERMS)
    structure_source = characterization or (structure_signals[0][0] if structure_signals else sample or test or selected)
    structure_metric_values = _unique_strings(
        _compact_clause(text)
        for entity, text in structure_signals
        if text in [str(metric) for metric in entity.get("metrics", [])]
        and re.search(r"\d", text)
    )
    structure_values = structure_metric_values or _unique_strings(
        _compact_clause(text) for _, text in structure_signals
    )
    structure_value = " · ".join(structure_values[:2]) or "待补结构表征"
    structure_coverage = min(98 if characterization else 94, (58 if characterization else 48) + len(structure_signals) * 9)
    structure_evidence = [item for item in [characterization, *[entity for entity, _ in structure_signals[:4]]] if item]

    performance_source = test or sample or selected
    performance_signal = _signal_for_entity(performance_source, PERFORMANCE_TERMS, metrics_only=True)
    if not performance_signal:
        performance_signal = next((str(item) for item in performance_source.get("metrics", []) if str(item).strip()), "")
    performance_value = _compact_clause(performance_signal or "待补性能结果")
    performance_coverage = 92 if test else 72 if sample else 54
    performance_evidence = [item for item in [test, sample] if item]

    application_source = project or material or selected
    application_value = _compact_text(
        str(project.get("description")) if project else f"{selected.get('stage') or '当前'}阶段应用约束待补齐",
        limit=42,
    )
    application_coverage = 92 if project else 52
    application_evidence = [item for item in [project, material] if item]

    return [
        _relationship_item(
            "composition",
            composition_value,
            _relationship_summary_text(composition_source, composition_hint),
            "成分与配方边界约束可执行工艺窗口。",
            composition_source,
            composition_coverage,
            composition_evidence,
            risk_entities=[composition_hint[0]] if composition_hint else [],
        ),
        _relationship_item(
            "process",
            process_value,
            str(process_source.get("description") or "尚未记录可追溯的制备工艺参数。"),
            "温度、时间、气氛与成型参数驱动结构形成。",
            process_source,
            process_coverage,
            process_evidence,
            missing=not bool(batch or sample),
        ),
        _relationship_item(
            "structure",
            structure_value,
            str(structure_source.get("description") or "结构证据需与样品和批次记录进一步绑定。"),
            "晶相、缺陷、界面与致密度共同解释性能响应。",
            structure_source,
            structure_coverage,
            structure_evidence,
            missing=not bool(structure_signals),
        ),
        _relationship_item(
            "performance",
            performance_value,
            str(performance_source.get("description") or "性能结果需绑定测试条件和原始数据。"),
            "测试结果决定阶段门、复测与中试放行。",
            performance_source,
            performance_coverage,
            performance_evidence,
            missing=not bool(test),
        ),
        _relationship_item(
            "application",
            application_value,
            str(
                project.get("description")
                if project
                else "当前材料尚未绑定明确的项目规格，需补齐应用场景、目标边界和阶段门。"
            ),
            "项目目标与应用规格反向约束材料路线。",
            application_source,
            application_coverage,
            application_evidence,
            missing=not bool(project),
        ),
    ]


def _relationship_item(
    key: str,
    value: str,
    summary: str,
    relation: str,
    source: dict[str, Any],
    coverage: int,
    evidence: list[dict[str, Any]],
    *,
    risk_entities: list[dict[str, Any]] | None = None,
    missing: bool = False,
) -> dict[str, Any]:
    risk_scope = [source, *(risk_entities or [])]
    if missing:
        status = "待补齐"
    elif any(_is_risk_status(str(item.get("status", ""))) for item in risk_scope if item):
        status = "需复核"
    elif coverage < 70:
        status = "待补强"
    else:
        status = "已关联"
    evidence_ids = _unique_strings(str(item.get("id") or "") for item in evidence if item)
    return {
        "key": key,
        "label": RELATIONSHIP_LABELS[key],
        "value": value,
        "summary": summary,
        "relation": relation,
        "status": status,
        "coverage": coverage,
        "source_id": source.get("id"),
        "source_title": source.get("title"),
        "module_key": source.get("module_key"),
        "evidence_ids": evidence_ids,
    }


def _relationship_summary(relationships: list[dict[str, Any]]) -> dict[str, Any]:
    weakest = min(relationships, key=lambda item: item["coverage"])
    return {
        "relationship_completeness": round(
            sum(item["coverage"] for item in relationships) / len(relationships)
        ),
        "weakest_dimension": weakest["label"],
        "weakest_dimension_key": weakest["key"],
    }


def _gate_readiness(
    selected: dict[str, Any],
    related: list[dict[str, Any]],
    relationships: list[dict[str, Any]],
    risk_count: int,
) -> dict[str, Any]:
    project = _first_entity(related, "project")
    stage = str((project or {}).get("stage") or selected.get("stage") or "概念验证")
    gate_key, gate_name, next_stage, thresholds = _gate_profile(stage)
    criteria = []
    evidence_refs: list[str] = []
    blocking_items: list[str] = []
    for relationship in relationships:
        key = relationship["key"]
        coverage = relationship["coverage"]
        threshold = thresholds[key]
        status = relationship["status"]
        passed = coverage >= threshold and status != "待补齐"
        item = {
            "key": key,
            "label": relationship["label"],
            "coverage": coverage,
            "threshold": threshold,
            "status": status,
            "passed": passed,
            "source_id": relationship["source_id"],
            "source_title": relationship["source_title"],
            "evidence_ids": relationship["evidence_ids"],
        }
        criteria.append(item)
        evidence_refs.extend(str(ref) for ref in item["evidence_ids"] if str(ref))
        if not passed:
            blocking_items.append(f"{item['label']}覆盖{coverage}%，低于门槛{threshold}%")
        elif status in {"需复核", "待补强"}:
            blocking_items.append(f"{item['label']}已达覆盖门槛，但状态为{status}")

    average_coverage = round(sum(item["coverage"] for item in criteria) / len(criteria))
    score = max(0, min(100, average_coverage - min(18, risk_count * 4)))
    passed_count = sum(1 for item in criteria if item["passed"])
    if passed_count < len(criteria):
        verdict = "暂不准入" if score < 70 else "补证后评审"
    elif blocking_items or risk_count:
        verdict = "有条件通过"
    else:
        verdict = "通过"

    if verdict == "通过":
        next_action = f"五元证据满足{gate_name}要求，可提交签审并进入{next_stage}。"
    elif verdict == "有条件通过":
        next_action = f"先关闭待复核证据与{risk_count}项谱系关注，再提交{gate_name}签审。"
    else:
        next_action = f"优先补齐{blocking_items[0] if blocking_items else '关键证据'}，完成后重新计算门禁就绪度。"

    return {
        "key": gate_key,
        "gate": gate_name,
        "stage": stage,
        "next_stage": next_stage,
        "score": score,
        "verdict": verdict,
        "passed_count": passed_count,
        "criteria_count": len(criteria),
        "criteria": criteria,
        "blocking_items": blocking_items[:5],
        "risk_count": risk_count,
        "evidence_refs": _unique_strings(evidence_refs),
        "project_id": (project or {}).get("id"),
        "project_title": (project or {}).get("title"),
        "module_key": "stage-review",
        "next_action": next_action,
    }


def _gate_profile(stage: str) -> tuple[str, str, str, dict[str, int]]:
    code = STAGE_BY_LABEL.get(stage, {
        "配方筛选": "formula", "循环验证": "pilot", "工艺验证": "pilot",
        "中试放大": "scaleup", "中试验证": "scaleup", "工艺放大验证": "scaleup",
        "客户验证": "release", "客户交付": "release",
    }.get(stage, "concept"))
    if code == "release":
        return (
            "customer-release",
            "客户验证放行门",
            "成果归档与量产移交",
            {"composition": 90, "process": 88, "structure": 90, "performance": 92, "application": 92},
        )
    if code == "scaleup":
        return (
            "pilot-entry",
            "中试准入门",
            "中试批次验证",
            {"composition": 90, "process": 85, "structure": 85, "performance": 85, "application": 80},
        )
    if code == "pilot":
        return (
            "lab-validation",
            "小试验证门",
            "工艺放大验证",
            {"composition": 85, "process": 75, "structure": 75, "performance": 78, "application": 75},
        )
    if code == "formula":
        return (
            "formula-freeze",
            "配方冻结门",
            "小试样品验证",
            {"composition": 80, "process": 60, "structure": 55, "performance": 55, "application": 75},
        )
    return (
        "concept-proof",
        "概念验证门",
        "配方筛选",
        {"composition": 65, "process": 40, "structure": 40, "performance": 45, "application": 70},
    )


def _first_entity(related: list[dict[str, Any]], entity_type: str) -> dict[str, Any] | None:
    return next((item for item in related if item.get("entity_type") == entity_type), None)


def _relationship_entity_order(
    related: list[dict[str, Any]], entity_types: list[str]
) -> list[dict[str, Any]]:
    order = {entity_type: index for index, entity_type in enumerate(entity_types)}
    return sorted(related, key=lambda item: order.get(str(item.get("entity_type", "")), len(order)))


def _first_signal(
    related: list[dict[str, Any]], terms: list[str]
) -> tuple[dict[str, Any], str] | None:
    signals = _signals(related, terms)
    return signals[0] if signals else None


def _signals(related: list[dict[str, Any]], terms: list[str]) -> list[tuple[dict[str, Any], str]]:
    results: list[tuple[dict[str, Any], str]] = []
    seen: set[str] = set()
    for entity in related:
        values = [*entity.get("metrics", []), entity.get("description"), entity.get("stage")]
        for value in values:
            text = str(value or "").strip()
            excerpt = _matching_excerpt(text, terms)
            key = _normalize(excerpt)
            if not excerpt or key in seen:
                continue
            seen.add(key)
            results.append((entity, excerpt))
    return results


def _signal_for_entity(entity: dict[str, Any], terms: list[str], *, metrics_only: bool = False) -> str:
    values = [*entity.get("metrics", [])]
    if not metrics_only:
        values.extend([entity.get("description"), entity.get("stage")])
    return next((excerpt for value in values if (excerpt := _matching_excerpt(str(value or ""), terms))), "")


def _matching_excerpt(value: str, terms: list[str]) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    clauses = [item.strip() for item in re.split(r"[，。；;]", text) if item.strip()]
    return next(
        (clause for clause in clauses if any(term.casefold() in clause.casefold() for term in terms)),
        "",
    )


def _relationship_summary_text(
    source: dict[str, Any], hint: tuple[dict[str, Any], str] | None
) -> str:
    source_label = str(source.get("type_label") or "材料定义")
    base = f"已绑定{source_label}“{source.get('title') or source.get('id')}”"
    if not hint:
        return f"{base}，但尚需补齐可追溯的配方版本与原料批次。"
    hint_entity, hint_text = hint
    return f"{base}；{hint_entity.get('title')}记录“{_compact_clause(hint_text, limit=38)}”。"


def _compact_clause(value: str, *, limit: int = 32) -> str:
    text = str(value or "").strip()
    clause = re.split(r"[，。；;]", text, maxsplit=1)[0].strip()
    if len(clause) <= limit:
        return clause
    return f"{clause[: limit - 1]}…"


def _compact_text(value: str, *, limit: int = 42) -> str:
    text = str(value or "").strip()
    if len(text) <= limit:
        return text
    return f"{text[: limit - 1]}…"


def _unique_strings(values: Any) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        text = str(value or "").strip()
        if not text or text in seen:
            continue
        seen.add(text)
        result.append(text)
    return result


def _routes(related: list[dict[str, Any]]) -> list[dict[str, str]]:
    routes: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in related:
        module_key = str(item.get("module_key") or "")
        if not module_key or module_key in seen:
            continue
        seen.add(module_key)
        routes.append({"module_key": module_key, "label": str(item.get("type_label") or "对象页")})
    return routes[:6]


def _actions(
    selected: dict[str, Any],
    related: list[dict[str, Any]],
    risk_count: int,
    gate_readiness: dict[str, Any],
) -> list[dict[str, str]]:
    test_entity = next((item for item in related if item.get("entity_type") == "test"), None)
    test_module = (
        str(selected.get("module_key"))
        if selected.get("entity_type") == "test"
        else str((test_entity or {}).get("module_key") or "failure-analysis")
    )
    title = str(selected.get("title") or "当前研发对象")
    object_id = str(selected.get("id") or "")
    retest_reason = "存在风险或待复核证据" if risk_count else "需要补充交叉验证证据"
    gate_evidence = "、".join(str(item) for item in gate_readiness.get("evidence_refs", [])[:8]) or "待补齐"
    gate_blockers = "；".join(str(item) for item in gate_readiness.get("blocking_items", [])[:3]) or "无阻断项"
    return [
        {
            "key": "stage_gate",
            "label": "提交阶段门",
            "module_key": "stage-review",
            "operation_key": "review_package",
            "tone": "primary" if gate_readiness.get("verdict") == "通过" else "risk",
            "instruction": (
                f"围绕{title}（{object_id}）提交{gate_readiness.get('gate')}评审包。"
                f"当前就绪度{gate_readiness.get('score')}分，结论{gate_readiness.get('verdict')}；"
                f"证据编号：{gate_evidence}；未决项：{gate_blockers}。"
                "请自动填写阶段目标、五元证据、风险清单、评审日期和下一阶段准入条件。"
            ),
        },
        {
            "key": "retest",
            "label": "发起复测",
            "module_key": test_module,
            "operation_key": "retest_request",
            "tone": "risk" if risk_count else "primary",
            "instruction": f"围绕{title}（{object_id}）发起复测：{retest_reason}，请补齐原始结果、复测范围、对照条件和负责人。",
        },
        {
            "key": "task",
            "label": "生成研发任务",
            "module_key": "task-kanban",
            "operation_key": "task_dispatch",
            "tone": "primary",
            "instruction": f"将{title}（{object_id}）下一步验证拆分为材料、制样、表征、测试和复核任务，并给出依赖、期限与验收标准。",
        },
        {
            "key": "report",
            "label": "申请阶段报表",
            "module_key": "report-center",
            "operation_key": "report_request",
            "tone": "neutral",
            "instruction": f"为{title}（{object_id}）创建阶段研发报表，覆盖性能窗口、批次一致性、证据完整度、风险和下一步行动。",
        },
    ]


def _decision(
    selected: dict[str, Any],
    risk_count: int,
    completeness: int,
    relationship_summary: dict[str, Any],
    gate_readiness: dict[str, Any],
) -> dict[str, str]:
    title = str(selected.get("title", "当前研发对象"))
    if risk_count:
        return {
            "headline": f"{gate_readiness.get('gate')}：{gate_readiness.get('verdict')}，存在{risk_count}项待复核关注",
            "next_action": str(gate_readiness.get("next_action") or "优先关闭待复核证据，再进入下一阶段决策。"),
        }
    if int(relationship_summary.get("relationship_completeness", 0)) < 70:
        weakest = str(relationship_summary.get("weakest_dimension") or "五元关联")
        return {
            "headline": f"{title}的{weakest}关联仍需补强",
            "next_action": "补齐来源记录与上下游证据，再由AI复核成分、工艺、结构、性能和应用之间的解释链。",
        }
    if completeness < 75:
        return {
            "headline": f"{title}的证据链完整度仍需提升",
            "next_action": "补齐样品、批次、结构表征与性能测试之间的关联编号。",
        }
    if gate_readiness.get("verdict") != "通过":
        return {
            "headline": f"{title}的{gate_readiness.get('gate')}结论为{gate_readiness.get('verdict')}",
            "next_action": str(gate_readiness.get("next_action") or "补齐门禁证据后重新评审。"),
        }
    return {
        "headline": f"{title}已满足{gate_readiness.get('gate')}要求",
        "next_action": str(gate_readiness.get("next_action") or "提交阶段门签审并进入下一阶段。"),
    }


def _public_entity(entity: dict[str, Any]) -> dict[str, Any]:
    return {
        key: entity.get(key)
        for key in [
            "id",
            "entity_type",
            "type_label",
            "title",
            "family",
            "stage",
            "status",
            "description",
            "metrics",
            "module_key",
        ]
    }


def _stage_status(items: list[dict[str, Any]]) -> str:
    if not items:
        return "待关联"
    if any(_is_risk_status(str(item.get("status", ""))) for item in items):
        return "需复核"
    return "已关联"


def _is_risk_status(status: str) -> bool:
    return status.strip() in {
        "风险关注", "异常", "待复测", "需复核", "待复核", "待补证", "阻断", "预警", "关注",
    }


def _metric_parts(raw: str, fallback_label: str) -> tuple[str, float, str] | None:
    if raw.startswith(("负责人", "进度", "样品", "风险", "待", "异常", "R-")) or re.search(r"\d+\s*[:：]\s*\d+", raw):
        return None
    if "保持" in raw and "%" in raw:
        percent_matches = list(re.finditer(r"(-?\d+(?:\.\d+)?)\s*%", raw))
        if percent_matches:
            return "循环保持率", float(percent_matches[-1].group(1)), "%"
    match = re.search(
        r"(-?\d+(?:\.\d+)?)\s*(mS/cm|W/mK|mAh/g|MPa|g/cm3|Wh/kg|℃|C|kg|nm|μm|圈|%|Ω|h|K)?$", raw,
    )
    if not match or (match.start() == 0 and not match.group(2)):
        return None
    label = raw[: match.start()].strip() or _metric_label(raw, fallback_label)
    return label, float(match.group(1)), match.group(2) or ""


def _metric_label(raw: str, fallback_label: str) -> str:
    labels = [
        ("mS/cm", "离子电导率"),
        ("W/mK", "导热系数"),
        ("mAh/g", "比容量"),
        ("MPa", "力学强度"),
        ("g/cm3", "密度"),
        ("圈", "循环寿命"),
        ("样品", "样品数量"),
        ("kg", "批量规模"),
        ("C", "测试温度"),
        ("℃", "测试温度"),
    ]
    return next((label for unit, label in labels if unit in raw), fallback_label)


def _metric_progress(value: float, raw: str, index: int) -> int:
    if "%" in raw:
        return max(8, min(100, round(value)))
    return 58 + (index * 11) % 37


def _markers(text: str) -> set[str]:
    return {
        marker
        for marker, aliases in MATERIAL_MARKERS.items()
        if any(_normalize(alias) in text for alias in aliases)
    }


def _entity_text(entity: dict[str, Any]) -> str:
    values = [entity.get("title"), entity.get("family"), entity.get("description"), *entity.get("keywords", [])]
    return _normalize(" ".join(str(value or "") for value in values))


def _normalize(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    return re.sub(r"[\s\-_/,.，。:：;；()（）]+", "", text)


def _lineage_order(entity: dict[str, Any]) -> int:
    order = {key: index for index, (key, _, _) in enumerate(LINEAGE_STAGES)}
    return order.get(str(entity.get("entity_type", "")), len(order))
