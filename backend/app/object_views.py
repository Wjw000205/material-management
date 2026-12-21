from collections import defaultdict
from difflib import SequenceMatcher

from .business import SCAN_KINDS, list_objects, object_for, project_of, related_objects, stage_assessment
from .business_models import STAGES
from .material_profile import LINEAGE_STAGES
from .material_search import TYPE_LABELS, _normalize

KINDS = {key: (label, module) for key, label, module in LINEAGE_STAGES}


def search_entities(conn, user, project_id):
    records = list_objects(conn, user, project_id=project_id, kinds=SCAN_KINDS)
    projects = {item["id"]: item for item in records if item["kind"] == "project"}
    return [search_item(item, projects[project_of(item)]) for item in records]


def search_item(row, project):
    data = row["data"]
    _, module = KINDS[row["kind"]]
    return {
        "id": row["id"], "entity_type": row["kind"], "title": row["name"],
        "type_label": TYPE_LABELS[row["kind"]], "family": data.get("family") or project["data"]["family"],
        "stage": STAGES[project["data"]["stage"]], "status": data.get("status", "已登记"),
        "description": data.get("description", ""), "metrics": [
            f"{metric['name']} {metric['value']:g} {metric['unit']}" for metric in data.get("metrics", [])
        ],
        "module_key": module, "project_id": project["id"], "version": row["version"],
    }


def business_profile(conn, user, object_id):
    selected = object_for(conn, user, object_id, kinds=SCAN_KINDS)
    records = related_objects(conn, user, selected)
    project = next(item for item in records if item["kind"] == "project")
    result = search_item(selected, project)
    assessment = stage_assessment(conn, user, selected, project["data"]["stage"])
    complete = assessment["field_completeness"]
    completeness = round(100 * complete["present"] / complete["required"])
    lineage = []
    for kind, label, module in sorted(LINEAGE_STAGES, key=lambda stage: [
        "project", "material", "formula", "batch", "sample", "characterization", "test",
    ].index(stage[0])):
        items = [search_item(item, project) for item in records if item["kind"] == kind]
        lineage.append({"key": kind, "label": label, "module_key": module,
                        "status": "已登记" if items else "待登记", "items": items})

    authorities = set(assessment["valid_evidence_ids"])
    properties = []
    evidence = []
    for row in records:
        if row["kind"] not in {"test", "characterization"}:
            continue
        source = search_item(row, project)
        valid = row["id"] in authorities
        evidence.append({
            **source, "source_file_id": row["data"].get("source_file_id"),
            "category": source["type_label"], "evidence_level": "A" if valid else "D",
            "status": "有效" if valid else "待补原始文件", "summary": source["description"],
        })
        for index, metric in enumerate(row["data"].get("metrics", [])):
            target = next((goal for goal in assessment["targets"] if
                           (goal["name"], goal["unit"], goal["condition"]) ==
                           (metric["name"], metric["unit"], metric.get("condition", ""))), None)
            properties.append({
                **metric, "key": f"{row['id']}_{index}", "label": metric["name"],
                "raw": f"{metric['value']:g} {metric['unit']}", "source_id": row["id"],
                "source_title": row["name"], "source_version": row["version"],
                "module_key": source["module_key"], "status": "有效" if valid else "待补原始文件",
                "progress": 100 if valid else 0, "target": target,
            })

    approved = any(item["status"] == "approved" and item["current"] for item in assessment["approvals"])
    verdict = "已审批" if approved else "待审批" if assessment["technically_ready"] else "待补齐"
    criteria = []
    for key, label, passed in (
        ("fields", "字段完整", completeness == 100),
        ("evidence", "有效原始证据", assessment["evidence_complete"]),
        ("targets", "技术指标", bool(assessment["targets"]) and all(goal["met"] for goal in assessment["targets"])),
        ("risks", "风险处理", assessment["risk_status"] == "已处理"),
        ("approval", "审批", approved),
    ):
        criteria.append({"key": key, "label": label, "passed": passed, "coverage": 100 if passed else 0,
                         "threshold": 100, "status": "满足" if passed else "待确认",
                         "evidence_ids": assessment["valid_evidence_ids"] if key == "evidence" else []})
    passed_count = sum(item["passed"] for item in criteria)
    gate = {
        **assessment, "gate": f"{assessment['stage_label']}评审", "stage_code": assessment["stage"],
        "stage": assessment["stage_label"], "next_stage": STAGES.get(assessment["next_stage"], "—"),
        "score": passed_count * 20, "verdict": verdict, "passed_count": passed_count, "criteria_count": len(criteria),
        "criteria": criteria, "blocking_items": assessment["pending"], "evidence_refs": assessment["valid_evidence_ids"],
        "risk_count": len(assessment["open_risk_ids"]), "project_id": project["id"],
        "project_title": project["name"], "module_key": "stage-review",
        "next_action": assessment["pending"][0] if assessment["pending"] else "查询审批状态",
    }
    links = [item for item in records if item["kind"] == "evidence_link"]
    return {
        "object": result, "summary": {"related_count": sum(len(item["items"]) for item in lineage) - 1,
                                    "evidence_count": len(evidence), "valid_evidence_count": len(authorities),
                                    "risk_count": gate["risk_count"], "risk_status": assessment["risk_status"],
                                    "completeness": completeness, "gate_score": gate["score"], "gate_verdict": verdict},
        "lineage": lineage, "properties": properties, "evidence": evidence,
        "relationships": [], "evidence_links": links,
        "composition": {
            item["id"]: item["data"]["composition"] for item in records if item["kind"] == "formula"
        },
        "gate_readiness": gate, "routes": [], "decision": {"headline": gate["gate"], "next_action": gate["next_action"]},
        "actions": [],
    }


def metric_matrix(profiles):
    cells = defaultdict(lambda: defaultdict(list))
    for profile in profiles:
        object_id = profile["object"]["id"]
        for metric in profile["properties"]:
            key = (metric["label"], metric.get("unit"), metric.get("condition", ""))
            cells[key][object_id].append({field: metric[field] for field in
                                         ("source_id", "source_version", "raw", "value", "status")})
    return [{
        "label": " · ".join(filter(None, key)), "metric": key[0], "unit": key[1], "condition": key[2],
        "values": {profile["object"]["id"]: " / ".join(
            item["raw"] for item in by_id.get(profile["object"]["id"], [])
        ) or "—" for profile in profiles},
        "sources": dict(by_id),
    } for key, by_id in cells.items()]


def suggest_evidence(conn, user, object_id):
    selected = object_for(conn, user, object_id, kinds=SCAN_KINDS - {"test", "characterization"})
    project_id = project_of(selected)
    rows = list_objects(conn, user, project_id=project_id)
    actual = related_objects(conn, user, selected)
    excluded = {item["id"] for item in actual}
    excluded.update(item["data"]["target_id"] for item in actual if item["kind"] == "evidence_link")
    project = next(item for item in rows if item["id"] == project_id)
    by_id = {item["id"]: item for item in rows}
    name = _normalize(selected["name"])
    suggestions = []
    for row in rows:
        if row["id"] in excluded or row["kind"] not in {"test", "characterization"}:
            continue
        sample = by_id[row["parent_id"]]
        batch = by_id[sample["parent_id"]]
        similarity = max(SequenceMatcher(None, name, _normalize(candidate["name"])).ratio()
                         for candidate in (row, sample, batch))
        if similarity >= 0.55:
            suggestions.append((similarity, {
                **search_item(row, project), "sample_id": sample["id"], "batch_id": batch["id"],
                "reason": "同项目的测试、样品或批次名称相近",
            }))
    suggestions.sort(key=lambda entry: (-entry[0], entry[1]["id"]))
    return [entry for _, entry in suggestions[:10]]
