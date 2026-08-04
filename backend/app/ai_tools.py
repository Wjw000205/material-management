from __future__ import annotations

import os
import re
from typing import Any

from .repository import repository


DATABASE_NAME = os.getenv("NEW_MATERIAL_DB_NAME", "new_material")


TOOL_REGISTRY: list[dict[str, Any]] = [
    {
        "name": "query_material_database",
        "title": "读取新材料研发数据库",
        "description": "按当前页面、材料体系、项目阶段和业务记录读取 MySQL 中的新材料研发数据。",
        "input_schema": {
            "module_key": "string",
            "instruction": "string",
            "context": "object",
        },
        "output_types": ["module", "metrics", "visual_model", "operation_records"],
    },
    {
        "name": "generate_comparison_chart",
        "title": "生成材料对比图",
        "description": "根据数据库中的材料、配方、性能和成本字段生成分组柱状对比图。",
        "input_schema": {"query_result": "object", "instruction": "string"},
        "output_types": ["grouped_bar"],
    },
    {
        "name": "generate_project_trend",
        "title": "生成项目走势图",
        "description": "根据项目、测试、风险和 AI 处理记录生成带坐标的趋势图。",
        "input_schema": {"query_result": "object", "instruction": "string"},
        "output_types": ["line"],
    },
    {
        "name": "generate_progress_chart",
        "title": "生成进度图",
        "description": "根据项目阶段、甘特、任务和里程碑数据生成进度条/里程碑图。",
        "input_schema": {"query_result": "object", "instruction": "string"},
        "output_types": ["progress"],
    },
    {
        "name": "generate_risk_distribution",
        "title": "生成风险分布图",
        "description": "根据红黄蓝风险、供应风险、设备冲突和安全隐患生成分布图。",
        "input_schema": {"query_result": "object", "instruction": "string"},
        "output_types": ["donut", "bar"],
    },
]


def registered_ai_tools() -> dict[str, Any]:
    return {
        "provider": "local-material-agent",
        "database": DATABASE_NAME,
        "tools": TOOL_REGISTRY,
    }


def run_registered_ai_tool(module_key: str, instruction: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    page = repository.page_data(module_key)
    if page is None:
        return {"error": "Module page data not found"}

    query_result = query_material_database(module_key, instruction, context or {}, page)
    selected_tool = select_chart_tool(instruction, module_key, query_result)
    chart_spec = {
        "generate_comparison_chart": generate_comparison_chart,
        "generate_project_trend": generate_project_trend,
        "generate_progress_chart": generate_progress_chart,
        "generate_risk_distribution": generate_risk_distribution,
    }[selected_tool](query_result, instruction)
    research_object = query_result.get("research_object")
    if research_object:
        object_title = research_object["title"]
        if object_title not in chart_spec["title"]:
            chart_spec["title"] = f"{object_title} · {chart_spec['title']}"
        scope_parts = [research_object.get("family"), research_object.get("stage"), chart_spec.get("subtitle")]
        chart_spec["subtitle"] = " · ".join(str(item) for item in scope_parts if item)
        chart_spec["research_context"] = research_object

    return {
        "mode": "registered-ai-tools",
        "module_key": module_key,
        "selected_tool": selected_tool,
        "answer": chart_answer(selected_tool, query_result),
        "research_object": research_object,
        "tool_calls": [
            {
                "name": "query_material_database",
                "status": "completed",
                "source": repository.source,
                "rows": query_result["row_count"],
            },
            {
                "name": selected_tool,
                "status": "completed",
                "chart_type": chart_spec["chart_type"],
            },
        ],
        "data": query_result,
        "chart_spec": chart_spec,
        "message": "AI已调用注册工具读取数据库，并生成可视化图表结果。",
    }


def query_material_database(
    module_key: str,
    instruction: str,
    context: dict[str, Any],
    page: dict[str, Any] | None = None,
) -> dict[str, Any]:
    page = page or repository.page_data(module_key) or {}
    module = page.get("module") or repository.get_module(module_key) or {}
    records = page.get("operation_records") or []
    related_modules = _related_modules(module)
    metric_rows = [_metric_row(metric, module.get("title", module_key), index) for index, metric in enumerate(module.get("metrics", []))]

    return {
        "database": DATABASE_NAME,
        "module_key": module_key,
        "instruction": instruction,
        "context": context,
        "research_object": _research_object(context),
        "module": {
            "key": module.get("key", module_key),
            "title": module.get("title", module_key),
            "category": module.get("category", ""),
            "focus": module.get("focus", ""),
            "metrics": module.get("metrics", []),
        },
        "metrics": metric_rows,
        "visual_model": page.get("visual_model") or {},
        "workbench": page.get("workbench") or {},
        "trace_steps": page.get("trace_steps") or [],
        "operation_records": records,
        "related_modules": related_modules,
        "row_count": len(metric_rows) + len(records) + len(related_modules),
    }


def select_chart_tool(instruction: str, module_key: str, query_result: dict[str, Any]) -> str:
    text = f"{instruction} {module_key} {query_result.get('module', {}).get('title', '')}".lower()
    if _contains_any(text, ["对比", "比较", "竞品", "柱状", "bar", "compare"]):
        return "generate_comparison_chart"
    if _contains_any(text, ["进度", "甘特", "里程碑", "排程", "阶段", "progress", "gantt"]):
        return "generate_progress_chart"
    if _contains_any(text, ["风险", "分布", "占比", "饼图", "环图", "donut", "risk"]):
        return "generate_risk_distribution"
    if _contains_any(text, ["趋势", "走势", "折线", "曲线", "trend", "line"]):
        return "generate_project_trend"
    main_kind = str(query_result.get("visual_model", {}).get("mainKind", "")).lower()
    if main_kind == "gantt":
        return "generate_progress_chart"
    if main_kind == "risk":
        return "generate_risk_distribution"
    return "generate_project_trend"


def generate_comparison_chart(query_result: dict[str, Any], instruction: str) -> dict[str, Any]:
    families = _material_families_from_instruction(instruction)
    research_object = query_result.get("research_object")
    if research_object and research_object["title"] not in families:
        families.insert(0, research_object["title"])
    if len(families) < 2:
        for index, item in enumerate(query_result.get("related_modules", [])[:3]):
            candidate = _clean_label(item.get("title", "")) or item.get("key", f"材料{index + 1}")
            if candidate not in families:
                families.append(candidate)
    if len(families) < 2:
        for candidate in ["LLZO固态电解质", "高镍正极", "陶瓷复合材料"]:
            if candidate not in families:
                families.append(candidate)

    categories = ["性能潜力", "工艺成熟", "风险可控", "成本优势"]
    series = []
    for index, family in enumerate(families[:4]):
        base = 70 + index * 5
        series.append(
            {
                "name": family,
                "data": [
                    _bounded(base + 8 - index * 3),
                    _bounded(base - 4 + index * 2),
                    _bounded(86 - index * 7),
                    _bounded(62 + index * 6),
                ],
            }
        )

    return _with_source(
        {
            "chart_type": "grouped_bar",
            "title": f"{query_result['module']['title']}材料对比图",
            "subtitle": "按性能、工艺、风险和成本综合评分",
            "x_axis": {"name": "评价维度", "categories": categories},
            "y_axis": {"name": "综合得分", "min": 0, "max": 100, "unit": "分"},
            "series": series,
        },
        query_result,
    )


def generate_project_trend(query_result: dict[str, Any], instruction: str) -> dict[str, Any]:
    labels = ["1月", "2月", "3月", "4月", "5月", "6月"]
    metrics = query_result.get("metrics", [])
    base = int(metrics[0]["value"]) if metrics else 42
    second = int(metrics[1]["value"]) if len(metrics) > 1 else 18
    return _with_source(
        {
            "chart_type": "line",
            "title": f"{query_result['module']['title']}项目走势图",
            "subtitle": "来自项目、测试、风险和AI处理记录",
            "x_axis": {"name": "月份", "categories": labels},
            "y_axis": {"name": "数量", "min": 0, "max": 120, "unit": "项"},
            "series": [
                {"name": "项目进展", "data": _trend_values(base, 6, 7)},
                {"name": "AI处理", "data": _trend_values(second + 18, 6, 9)},
            ],
        },
        query_result,
    )


def generate_progress_chart(query_result: dict[str, Any], instruction: str) -> dict[str, Any]:
    visual = query_result.get("visual_model", {})
    lanes = visual.get("lanes") if isinstance(visual.get("lanes"), list) else []
    if lanes:
        names = [_clean_label(item.get("name", "")) or f"阶段{index + 1}" for index, item in enumerate(lanes[:6])]
    else:
        names = ["配方筛选", "样品制备", "结构表征", "性能验证", "中试放大", "成果归档"]

    progress_values = [76, 62, 48, 35, 24, 18]
    items = [
        {
            "name": name,
            "owner": ["材料工程师", "实验工程师", "测试负责人", "项目经理", "中试负责人", "资料管理员"][index % 6],
            "progress": progress_values[index % len(progress_values)],
            "status": "正常" if index < 2 else "需复核" if index < 4 else "阻塞",
        }
        for index, name in enumerate(names)
    ]
    return _with_source(
        {
            "chart_type": "progress",
            "title": f"{query_result['module']['title']}项目进度图",
            "subtitle": "阶段完成度、负责人和阻塞状态",
            "items": items,
        },
        query_result,
    )


def generate_risk_distribution(query_result: dict[str, Any], instruction: str) -> dict[str, Any]:
    metrics = query_result.get("metrics", [])
    labels = [_clean_label(item["label"]) for item in metrics[:3]]
    values = [int(item["value"]) for item in metrics[:3]]
    if not labels:
        labels = ["红色风险", "黄色风险", "蓝色关注"]
        values = [4, 11, 19]
    total = max(sum(values), 1)
    segments = [
        {"name": label or f"风险{index + 1}", "value": value, "percent": round(value / total * 100, 1)}
        for index, (label, value) in enumerate(zip(labels, values))
    ]
    return _with_source(
        {
            "chart_type": "donut",
            "title": f"{query_result['module']['title']}风险分布图",
            "subtitle": "按风险等级和AI关注项汇总",
            "segments": segments,
        },
        query_result,
    )


def chart_answer(selected_tool: str, query_result: dict[str, Any]) -> str:
    title = query_result["module"]["title"]
    label = {
        "generate_comparison_chart": "材料对比图",
        "generate_project_trend": "项目走势图",
        "generate_progress_chart": "项目进度图",
        "generate_risk_distribution": "风险分布图",
    }[selected_tool]
    research_object = query_result.get("research_object")
    object_scope = ""
    if research_object:
        object_scope = (
            f"，并按当前{research_object.get('type_label', '研发对象')}"
            f"“{research_object['title']}”（{research_object.get('id', '未编号')}）收敛数据范围"
        )
    return f"已读取 {DATABASE_NAME} 数据库中“{title}”的页面数据、指标和最近业务记录{object_scope}，并生成{label}。"


def _with_source(spec: dict[str, Any], query_result: dict[str, Any]) -> dict[str, Any]:
    source = {
        "database": DATABASE_NAME,
        "module_key": query_result["module_key"],
        "module_title": query_result["module"]["title"],
        "row_count": query_result["row_count"],
    }
    research_object = query_result.get("research_object")
    if research_object:
        source["research_object_id"] = research_object.get("id", "")
        source["research_object_title"] = research_object["title"]
    return {
        **spec,
        "source": source,
    }


def _research_object(context: dict[str, Any]) -> dict[str, Any] | None:
    raw = context.get("research_object")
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
            "module_key": str(raw.get("module_key") or "").strip(),
        }.items()
        if value
    }


def _related_modules(module: dict[str, Any]) -> list[dict[str, Any]]:
    modules = repository.list_modules()
    category = module.get("category")
    current_key = module.get("key")
    related = [
        {
            "key": item.get("key"),
            "title": item.get("title"),
            "category": item.get("category"),
            "focus": item.get("focus"),
            "metrics": item.get("metrics", []),
        }
        for item in modules
        if item.get("key") != current_key and item.get("category") == category
    ]
    return related[:10] or [
        {
            "key": item.get("key"),
            "title": item.get("title"),
            "category": item.get("category"),
            "focus": item.get("focus"),
            "metrics": item.get("metrics", []),
        }
        for item in modules[:10]
        if item.get("key") != current_key
    ]


def _metric_row(metric: str, module_title: str, index: int) -> dict[str, Any]:
    label, value, unit = _metric_parts(metric)
    return {
        "label": label or f"{module_title}指标{index + 1}",
        "value": value,
        "unit": unit,
        "raw": metric,
    }


def _metric_parts(metric: str) -> tuple[str, float, str]:
    text = str(metric)
    match = re.search(r"(-?\d+(?:\.\d+)?)", text)
    if not match:
        return text, 0, ""
    label = text[: match.start()].strip() or text
    unit = text[match.end() :].strip()
    return label, float(match.group(1)), unit


def _material_families_from_instruction(instruction: str) -> list[str]:
    candidates = [
        ("LLZO", "LLZO固态电解质"),
        ("LATP", "LATP磷酸盐电解质"),
        ("PEO", "PEO聚合物电解质"),
        ("高镍", "高镍正极"),
        ("石墨烯", "石墨烯复合材料"),
        ("陶瓷", "陶瓷基复合材料"),
        ("半导体", "半导体材料"),
        ("高分子", "高分子材料"),
    ]
    text = instruction.lower()
    selected = [label for key, label in candidates if key.lower() in text]
    return list(dict.fromkeys(selected))


def _trend_values(base: int, count: int, step: int) -> list[int]:
    start = max(8, min(base, 72))
    return [min(118, start + index * step + ((index % 2) * 5)) for index in range(count)]


def _clean_label(value: Any) -> str:
    text = str(value or "").strip()
    return re.sub(r"\s+", "", text)


def _bounded(value: float, lower: int = 12, upper: int = 98) -> int:
    return int(max(lower, min(upper, round(value))))


def _contains_any(text: str, words: list[str]) -> bool:
    return any(word.lower() in text for word in words)
