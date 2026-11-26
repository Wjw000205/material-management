from __future__ import annotations

import re
import math
from typing import Any

from .catalog import MATERIALS


def _contains_any(text: str, words: list[str]) -> bool:
    return any(word.lower() in text.lower() for word in words)


def _extract_material_family(prompt: str) -> str:
    candidates = [
        "高镍三元正极材料",
        "石墨烯导热复合材料",
        "LLZO",
        "固态电解质",
        "硫化物电解质",
        "磷酸铁锂",
        "半导体封装材料",
        "陶瓷介电材料",
        "纳米催化材料",
    ]
    for candidate in candidates:
        if candidate in prompt:
            return candidate
    if "高镍" in prompt and "正极" in prompt:
        return "高镍三元正极材料"
    if "石墨烯" in prompt:
        return "石墨烯导热复合材料"
    if "电解质" in prompt:
        return "固态电解质"
    return "待识别新材料体系"


def _extract_targets(prompt: str) -> list[str]:
    targets: list[str] = []
    labels = ["循环寿命", "钴含量", "导热系数", "离子电导率", "成本", "碳足迹"]
    for label in labels:
        if label in prompt:
            targets.append(label)
    return targets or ["目标性能待AI追问确认"]


def _recommended_experiments(prompt: str, family: str) -> list[str]:
    experiments = []
    if _contains_any(prompt + family, ["正极", "电池", "电解质", "循环", "扣电"]):
        experiments.extend(["扣电测试", "EIS阻抗谱", "倍率性能测试", "热稳定性测试"])
    if _contains_any(prompt + family, ["导热", "复合"]):
        experiments.extend(["导热系数测试", "绝缘电阻测试", "流变性能测试", "界面形貌SEM"])
    if _contains_any(prompt + family, ["陶瓷", "LLZO", "烧结"]):
        experiments.extend(["XRD晶相分析", "相对密度测试", "晶界阻抗测试"])
    return list(dict.fromkeys(experiments or ["配方小试", "结构表征", "关键性能复测"]))


def autofill_project(prompt: str) -> dict[str, Any]:
    material_family = _extract_material_family(prompt)
    experiments = _recommended_experiments(prompt, material_family)
    risk_flags = []
    if _contains_any(prompt + material_family, ["高镍", "正极"]):
        risk_flags.extend(["高镍材料需关注残碱、气体析出和热安全窗口", "低钴约束可能影响倍率和循环稳定性"])
    if _contains_any(prompt + material_family, ["石墨烯", "导热"]):
        risk_flags.append("高填料比例可能引起团聚、粘度升高和成型缺陷")
    if _contains_any(prompt + material_family, ["电解质", "LLZO"]):
        risk_flags.append("固态电解质需关注晶界阻抗、空气稳定性和界面接触")
    return {
        "project_name": f"{material_family}智能研发项目",
        "material_family": material_family,
        "application": "新能源、先进制造或高端装备应用场景",
        "target_properties": _extract_targets(prompt),
        "recommended_experiments": experiments,
        "sample_rule": "材料体系-配方版本-工艺批次-测试序号",
        "risk_flags": risk_flags or ["需补充目标性能、基准材料和测试标准后再立项"],
    }


def compare_materials(candidates: list[dict[str, Any]], criteria: dict[str, float] | None = None) -> dict[str, Any]:
    criteria = criteria or {"energy_density": 0.25, "cycle_life": 0.3, "cost": 0.25, "carbon": 0.2}
    if not candidates or any(weight <= 0 or not math.isfinite(weight) for weight in criteria.values()):
        raise ValueError("比较需要候选对象和有效的正权重")

    def observed(candidate, key):
        value = candidate.get(key)
        return value if type(value) in {int, float} and math.isfinite(value) else None

    available = [key for key in criteria if any(observed(candidate, key) is not None for candidate in candidates)]
    bounds = {}
    for key in available:
        values = [observed(candidate, key) for candidate in candidates if observed(candidate, key) is not None]
        bounds[key] = (min(values), max(values))
    total_weight = sum(criteria[key] for key in available)
    matrix = []
    for candidate in candidates:
        observed_keys = [key for key in available if observed(candidate, key) is not None]
        observed_weight = sum(criteria[key] for key in observed_keys)
        score_parts = {}
        for key in observed_keys:
            raw = observed(candidate, key)
            low, high = bounds[key]
            scale = max(abs(high), abs(low), 1)
            ratio = 0.5 if low == high else (raw / scale - low / scale) / (high / scale - low / scale)
            if key in {"cost", "carbon"}:
                ratio = 1 - ratio
            score_parts[key] = round(ratio * criteria[key] / observed_weight * 100, 2)
        coverage = round(100 * observed_weight / total_weight, 2) if total_weight else 0
        matrix.append({
            **candidate, "score": round(sum(score_parts.values()), 2) if score_parts else None,
            "score_parts": score_parts, "coverage": coverage, "eligible": bool(available) and observed_keys == available,
            "risk_status": candidate.get("risk_status") or "待评估",
        })
    ranked = sorted(matrix, key=lambda item: (not item["eligible"], -(item["score"] or 0)))
    winners = [item for item in ranked if item["eligible"] and item["score"] == ranked[0]["score"]]
    best = winners[0] if len(winners) == 1 else None
    recommendation = (
        f"推荐优先推进 {best['name']}" if best else
        "并列第一：" + "、".join(item["name"] for item in winners) if winners else
        "暂无覆盖全部有效维度的候选"
    )
    return {"criteria": available, "matrix": ranked, "best": best, "recommendation": recommendation,
            "tied": [item["name"] for item in winners] if len(winners) > 1 else []}


def optimize_formula(prompt: str) -> dict[str, Any]:
    family = _extract_material_family(prompt)
    return {
        "material_family": family,
        "actions": [
            "锁定主组分窗口，围绕关键添加剂做三水平DOE",
            "将性能、成本、碳足迹作为联合目标函数",
            "每轮实验后用异常值检测剔除不可复现实验",
        ],
        "next_batch": [
            {"factor": "关键添加剂", "levels": ["0.5%", "1.0%", "1.5%"]},
            {"factor": "热处理温度", "levels": ["720C", "760C", "800C"]},
            {"factor": "保温时间", "levels": ["2h", "4h", "6h"]},
        ],
    }


def generate_experiment_plan(prompt: str) -> dict[str, Any]:
    family = _extract_material_family(prompt)
    return {
        "material_family": family,
        "steps": [
            "确认目标性能、基准材料和测试标准",
            "生成配方矩阵并分配样品编码",
            "完成制备工艺记录和关键过程参数采集",
            "执行结构表征、性能测试和可靠性复核",
            "生成材料对比结论和下一轮优化建议",
        ],
        "quality_gates": ["样品编码唯一", "关键参数完整", "测试标准绑定", "异常数据复核"],
    }


def route_material_intent(message: str) -> dict[str, Any]:
    if _contains_any(message, ["对比", "比较", "优劣", "竞品"]):
        if "电解质" in message:
            candidates = [item for item in MATERIALS if "电解质" in item["family"] or "电解质" in item["name"]]
            result = compare_materials(
                candidates,
                {"ionic_conductivity": 0.35, "air_stability": 0.35, "cost": 0.3},
            )
        else:
            result = compare_materials(MATERIALS[:2])
        return {
            "tool": "compare_materials",
            "tool_calls": [{"name": "compare_materials", "arguments": {"message": message}}],
            "answer": f"已完成材料对比：{result['recommendation']}",
            "data": result,
        }
    if _contains_any(message, ["优化", "配方", "DOE", "窗口"]):
        result = optimize_formula(message)
        return {
            "tool": "optimize_formula",
            "tool_calls": [{"name": "optimize_formula", "arguments": {"message": message}}],
            "answer": f"已生成{result['material_family']}配方优化建议，建议先做三因素三水平DOE。",
            "data": result,
        }
    if _contains_any(message, ["实验方案", "测试方案", "计划", "步骤"]):
        result = generate_experiment_plan(message)
        return {
            "tool": "generate_experiment_plan",
            "tool_calls": [{"name": "generate_experiment_plan", "arguments": {"message": message}}],
            "answer": f"已生成{result['material_family']}实验方案，包含{len(result['steps'])}个步骤。",
            "data": result,
        }

    result = autofill_project(message)
    return {
        "tool": "autofill_project",
        "tool_calls": [{"name": "autofill_project", "arguments": {"message": message}}],
        "answer": (
            f"已根据描述填报{result['material_family']}项目："
            f"目标性能包括{'、'.join(result['target_properties'])}，"
            f"建议实验为{'、'.join(result['recommended_experiments'])}。"
        ),
        "data": result,
    }
