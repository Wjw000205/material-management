from __future__ import annotations

from typing import Any

from .material_profile import material_object_profile


DIMENSIONS = [
    ("property_coverage", "性能证据", 0.25),
    ("lineage_coverage", "谱系完整", 0.20),
    ("evidence_maturity", "证据成熟", 0.20),
    ("risk_control", "风险可控", 0.20),
    ("data_completeness", "数据完整", 0.15),
]

EVIDENCE_LEVEL_SCORES = {"A": 100, "B": 82, "C": 64, "D": 42}


def compare_material_objects(object_ids: list[str]) -> dict[str, Any] | None:
    unique_ids = list(dict.fromkeys(object_ids))
    if len(unique_ids) != len(object_ids) or not 2 <= len(unique_ids) <= 4:
        raise ValueError("Material comparison requires 2 to 4 unique object ids")

    profiles = []
    for object_id in unique_ids:
        profile = material_object_profile(object_id)
        if profile is None:
            return None
        profiles.append(profile)

    compared = []
    for profile in profiles:
        scores = _dimension_scores(profile)
        total = round(sum(scores[key] * weight for key, _, weight in DIMENSIONS), 1)
        compared.append(
            {
                "object": profile["object"],
                "summary": profile["summary"],
                "scores": scores,
                "total_score": total,
            }
        )

    ranked = sorted(compared, key=lambda item: (-item["total_score"], item["object"]["title"]))
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
        item["strength"] = _dimension_extreme(item["scores"], highest=True)
        item["gap"] = _dimension_extreme(item["scores"], highest=False)

    best = ranked[0]
    return {
        "object_ids": unique_ids,
        "dimensions": [
            {"key": key, "label": label, "weight": round(weight * 100)}
            for key, label, weight in DIMENSIONS
        ],
        "objects": ranked,
        "property_matrix": _property_matrix(profiles),
        "recommendation": {
            "best_object_id": best["object"]["id"],
            "headline": f"{best['object']['title']}的研发证据成熟度相对领先",
            "reason": (
                f"综合得分{best['total_score']}，优势集中在{best['strength']['label']}；"
                f"仍需重点补齐{best['gap']['label']}。"
            ),
            "boundary": "该推荐仅比较研发证据、谱系和风险成熟度，不替代性能放行与专家评审。",
        },
    }


def _dimension_scores(profile: dict[str, Any]) -> dict[str, int]:
    properties = profile.get("properties", [])
    lineage = profile.get("lineage", [])
    evidence = profile.get("evidence", [])
    summary = profile.get("summary", {})
    evidence_scores = [
        EVIDENCE_LEVEL_SCORES.get(str(item.get("evidence_level", "D"))[:1], 42)
        for item in evidence
    ]
    evidence_maturity = round(sum(evidence_scores) / len(evidence_scores)) if evidence_scores else 28
    risk_count = int(summary.get("risk_count", 0))
    return {
        "property_coverage": min(100, 34 + len(properties) * 7),
        "lineage_coverage": round(sum(1 for stage in lineage if stage.get("items")) / max(len(lineage), 1) * 100),
        "evidence_maturity": evidence_maturity,
        "risk_control": max(18, 100 - risk_count * 18),
        "data_completeness": int(summary.get("completeness", 0)),
    }


def _property_matrix(profiles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    labels: list[str] = []
    property_maps: dict[str, dict[str, str]] = {}
    for profile in profiles:
        object_id = profile["object"]["id"]
        property_map: dict[str, str] = {}
        for metric in profile.get("properties", []):
            label = str(metric.get("label") or "材料指标")
            if label not in labels:
                labels.append(label)
            property_map.setdefault(label, str(metric.get("raw") or "—"))
        property_maps[object_id] = property_map

    rows = []
    for label in labels[:10]:
        rows.append(
            {
                "label": label,
                "values": {
                    profile["object"]["id"]: property_maps[profile["object"]["id"]].get(label, "—")
                    for profile in profiles
                },
            }
        )
    return rows


def _dimension_extreme(scores: dict[str, int], *, highest: bool) -> dict[str, Any]:
    key = max(scores, key=scores.get) if highest else min(scores, key=scores.get)
    label = next(label for dimension_key, label, _ in DIMENSIONS if dimension_key == key)
    return {"key": key, "label": label, "score": scores[key]}
