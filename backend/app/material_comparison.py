from __future__ import annotations

from .material_profile import material_object_profile

DIMENSIONS = [
    ("property_coverage", "性能覆盖", 0.25),
    ("lineage_coverage", "谱系完整", 0.20),
    ("evidence_maturity", "有效证据", 0.20),
    ("risk_control", "风险处理", 0.20),
    ("data_completeness", "字段完整", 0.15),
]
EVIDENCE_LEVEL_SCORES = {"A": 100, "B": 82, "C": 64, "D": 42}


def compare_material_objects(object_ids, *, profiles=None):
    from .object_views import metric_matrix

    if profiles is None:
        profiles = [material_object_profile(object_id) for object_id in object_ids]
        if any(profile is None for profile in profiles):
            return None

    properties = [{(metric["label"], metric.get("unit"), metric.get("condition", ""))
                   for metric in profile["properties"] if metric.get("status") != "待补原始文件"}
                  for profile in profiles]
    metrics = set().union(*properties)
    objects = []
    for profile, present in zip(profiles, properties):
        summary = profile["summary"]
        evidence = profile["evidence"]
        evidence_total = sum(EVIDENCE_LEVEL_SCORES.get(item.get("evidence_level", "D")[:1], 42)
                             for item in evidence)
        scores = {
            "property_coverage": round(100 * len(present) / len(metrics)) if metrics else None,
            "lineage_coverage": round(100 * sum(bool(stage["items"]) for stage in profile["lineage"])
                                      / len(profile["lineage"])),
            "evidence_maturity": round(evidence_total / len(evidence)) if evidence else None,
            "risk_control": None if summary.get("risk_status") == "待评估" else
                            (0 if summary["risk_count"] else 100),
            "data_completeness": summary["completeness"],
        }
        objects.append({"object": profile["object"], "summary": summary, "scores": scores})
    shared = [(key, label, weight) for key, label, weight in DIMENSIONS
              if all(item["scores"][key] is not None for item in objects)]
    total_weight = sum(weight for _, _, weight in shared)
    for item in objects:
        scores = item["scores"]
        item["coverage"] = round(100 * sum(weight for key, _, weight in DIMENSIONS if scores[key] is not None))
        item["total_score"] = round(sum(scores[key] * weight for key, _, weight in shared) / total_weight, 1)
        for field, chooser in (("strength", max), ("gap", min)):
            key, label, _ = chooser(shared, key=lambda dimension: scores[dimension[0]])
            item[field] = {"key": key, "label": label, "score": scores[key]}

    ranked = sorted(objects, key=lambda item: (-item["total_score"], item["object"]["title"]))
    for index, item in enumerate(ranked):
        item["rank"] = ranked[index - 1]["rank"] if index and (
            item["total_score"] == ranked[index - 1]["total_score"]
        ) else index + 1
    winners = [item for item in ranked if item["rank"] == 1]
    best = winners[0]
    tied = len(winners) > 1
    if "valid_evidence_count" in profiles[0]["summary"]:
        matrix = metric_matrix(profiles)
    else:
        matrix = _demo_matrix(profiles)
    return {
        "object_ids": object_ids,
        "dimensions": [
            {"key": key, "label": label, "weight": round(100 * weight / total_weight, 1) if (
                key in {dimension[0] for dimension in shared}
            ) else 0} for key, label, weight in DIMENSIONS
        ],
        "objects": ranked, "property_matrix": matrix,
        "recommendation": {
            "best_object_id": None if tied else best["object"]["id"],
            "best_object_ids": [item["object"]["id"] for item in winners],
            "headline": "、".join(item["object"]["title"] for item in winners) + (
                "并列第一" if tied else "的研发证据成熟度相对领先"
            ),
            "reason": f"综合得分 {best['total_score']}。参与评分的共同维度共 {len(shared)} 项。",
            "boundary": "评分采用各候选均有观测值的维度，缺失维度显示待评估。",
        },
    }


def _demo_matrix(profiles):
    labels = dict.fromkeys(metric["label"] for profile in profiles for metric in profile["properties"])
    return [{"label": label, "values": {
        profile["object"]["id"]: next((
            metric["raw"] for metric in profile["properties"] if metric["label"] == label
        ), "—") for profile in profiles
    }} for label in labels]
