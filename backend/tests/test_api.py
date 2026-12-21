from fastapi.testclient import TestClient

from app.main import app
from app import upload_service


client = TestClient(app)
demo_session = client.post("/auth/login", json={"username": "admin", "password": "admin123"}).json()
client.headers["Authorization"] = f"Bearer {demo_session['token']}"


def test_material_data_upload_is_stored_parsed_listed_downloaded_and_deleted(tmp_path, monkeypatch):
    monkeypatch.setattr(upload_service, "STORAGE_ROOT", tmp_path)
    content = (
        "frequency_hz,z_real_ohm,z_imag_ohm,temperature_c\n"
        "100000,12.4,-2.1,25\n"
        "10000,18.2,-8.6,25\n"
        "1000,31.8,-18.4,25\n"
        "100,57.1,-24.2,25\n"
    ).encode("utf-8")

    response = client.post(
        "/testing/data-uploads",
        files={"file": ("LLZO-S017-EIS.csv", content, "text/csv")},
        data={
            "material_object_id": "MAT-LLZO-042",
            "sample_id": "LLZO-S017",
            "instrument": "EIS-08",
            "data_type": "EIS阻抗",
        },
    )

    assert response.status_code == 201
    upload = response.json()["upload"]
    assert upload["status"] == "parsed"
    assert upload["row_count"] == 4
    assert upload["column_count"] == 4
    assert upload["sample_id"] == "LLZO-S017"
    assert upload["chart"]["type"] == "line"
    assert len(upload["chart"]["series"]) == 3
    assert len(upload["preview"]) == 4

    listing = client.get("/testing/data-uploads", params={"module_key": "data-import"})
    assert listing.status_code == 200
    assert any(item["upload_id"] == upload["upload_id"] for item in listing.json()["uploads"])

    download = client.get(f"/testing/data-uploads/{upload['upload_id']}/download")
    assert download.status_code == 200
    assert download.content == content

    deleted = client.delete(f"/testing/data-uploads/{upload['upload_id']}")
    assert deleted.status_code == 200
    assert client.get(f"/testing/data-uploads/{upload['upload_id']}/download").status_code == 404


def test_material_data_upload_rejects_unsupported_file_types(tmp_path, monkeypatch):
    monkeypatch.setattr(upload_service, "STORAGE_ROOT", tmp_path)

    response = client.post(
        "/testing/data-uploads",
        files={"file": ("unsafe.exe", b"not-a-dataset", "application/octet-stream")},
    )

    assert response.status_code == 422
    assert "CSV" in response.json()["detail"]


def test_auth_login_returns_session_for_material_platform_user():
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token"]
    assert body["user"]["username"] == "admin"
    assert body["user"]["department"] == "\u65b0\u6750\u6599\u7814\u53d1\u4e2d\u5fc3"
    assert body["expires_in"] > 0


def test_auth_session_validates_bearer_token():
    login = client.post(
        "/auth/login",
        json={"username": "researcher", "password": "material123"},
    ).json()

    response = client.get(
        "/auth/session",
        headers={"Authorization": f"Bearer {login['token']}"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["authenticated"] is True
    assert body["user"]["username"] == "researcher"


def test_auth_login_rejects_invalid_password():
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_modules_are_new_material_specific_and_cover_soft_copyright_pages():
    response = client.get("/workspace/modules")

    assert response.status_code == 200
    modules = response.json()
    assert len(modules) >= 60
    assert any("材料" in item["title"] for item in modules)
    assert any(item["key"] == "ai-form-fill" for item in modules)
    assert any(item["key"] == "material-comparison" for item in modules)


def test_modules_do_not_include_soft_copyright_export_as_product_feature():
    response = client.get("/workspace/modules")

    assert response.status_code == 200
    modules = response.json()
    assert all(item["key"] != "copyright-export" for item in modules)
    assert all("软著" not in item["title"] for item in modules)


def test_material_search_returns_cross_entity_research_results_and_facets():
    response = client.get("/research/materials/search", params={"q": "LLZO", "scope": "all"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 7
    result_types = {item["entity_type"] for item in body["results"]}
    assert {
        "material",
        "formula",
        "sample",
        "batch",
        "characterization",
        "test",
    }.issubset(result_types)
    assert body["results"][0]["title"] == "LLZO固态电解质"
    assert all(item["module_key"] for item in body["results"])
    assert any(item["key"] == "sample" and item["count"] >= 1 for item in body["facets"])
    assert any(item["key"] == "formula" and item["count"] >= 1 for item in body["facets"])
    assert any(item["key"] == "characterization" and item["count"] >= 1 for item in body["facets"])


def test_material_search_scope_switches_the_same_query_to_test_data():
    response = client.get("/research/materials/search", params={"q": "导热", "scope": "test"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 1
    assert all(item["entity_type"] == "test" for item in body["results"])
    assert any(item["module_key"] == "thermal" for item in body["results"])


def test_material_search_suggestions_follow_the_current_research_object_scope():
    project_response = client.get("/research/materials/search", params={"scope": "project"})
    test_response = client.get("/research/materials/search", params={"scope": "test"})

    assert project_response.status_code == 200
    assert test_response.status_code == 200
    project_body = project_response.json()
    test_body = test_response.json()
    assert all(item["entity_type"] == "project" for item in project_body["results"])
    assert all(item["entity_type"] == "test" for item in test_body["results"])
    assert "LLZO低温烧结" in project_body["suggestions"]
    assert "EIS阻抗" in test_body["suggestions"]
    assert project_body["suggestions"] != test_body["suggestions"]


def test_material_project_index_covers_multiple_material_routes():
    response = client.get("/research/materials/search", params={"scope": "project"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 7
    project_ids = {item["id"] for item in body["results"]}
    assert {
        "MAT-P-2026-022",
        "MAT-P-2026-031",
        "MAT-P-2026-035",
        "MAT-P-2026-041",
        "MAT-P-2026-044",
    }.issubset(project_ids)
    assert all(item["entity_type"] == "project" for item in body["results"])


def test_material_search_exposes_formula_and_characterization_scopes():
    formula_response = client.get("/research/materials/search", params={"q": "LLZO", "scope": "formula"})
    characterization_response = client.get(
        "/research/materials/search",
        params={"q": "LLZO", "scope": "characterization"},
    )

    assert formula_response.status_code == 200
    assert characterization_response.status_code == 200
    formula_body = formula_response.json()
    characterization_body = characterization_response.json()
    assert [item["id"] for item in formula_body["results"]] == ["FRM-LLZO-3LI-V4"]
    assert [item["id"] for item in characterization_body["results"]] == ["CHR-XRD-LLZO-034"]
    assert "3Li助烧" in formula_body["suggestions"]
    assert "LLZO XRD" in characterization_body["suggestions"]


def test_material_search_rejects_unknown_scope():
    response = client.get("/research/materials/search", params={"scope": "unknown"})

    assert response.status_code == 422


def test_material_object_profile_links_lineage_properties_and_evidence():
    response = client.get("/research/material-objects/SMP-LLZO-2607-017/profile")

    assert response.status_code == 200
    body = response.json()
    assert body["object"]["id"] == "SMP-LLZO-2607-017"
    assert [stage["key"] for stage in body["lineage"]] == [
        "material",
        "formula",
        "project",
        "sample",
        "batch",
        "characterization",
        "test",
    ]
    assert all("status" in stage and "items" in stage for stage in body["lineage"])
    evidence_ids = {item["id"] for item in body["evidence"]}
    assert "FRM-LLZO-3LI-V4" in evidence_ids
    assert "BAT-LLZO-2607-B04" in evidence_ids
    assert "CHR-XRD-LLZO-034" in evidence_ids
    assert "TST-EIS-2607-118" in evidence_ids
    assert len(body["properties"]) >= 6
    assert any(item["label"] == "离子电导率" for item in body["properties"])
    assert body["summary"]["completeness"] >= 75
    assert body["summary"]["relationship_completeness"] >= 75
    assert body["summary"]["weakest_dimension"]
    assert [item["key"] for item in body["relationships"]] == [
        "composition",
        "process",
        "structure",
        "performance",
        "application",
    ]
    assert all(
        item["summary"]
        and item["relation"]
        and item["status"]
        and item["coverage"] > 0
        and item["source_id"]
        for item in body["relationships"]
    )
    assert "LLZO-3Li助烧配方V4" in body["relationships"][0]["value"]
    assert body["relationships"][1]["value"] == "1150C保温4h"
    assert body["relationships"][0]["source_id"] == "FRM-LLZO-3LI-V4"
    assert body["relationships"][2]["source_id"] == "CHR-XRD-LLZO-034"
    assert body["decision"]["headline"]
    assert {action["operation_key"] for action in body["actions"]} == {
        "review_package",
        "retest_request",
        "task_dispatch",
        "report_request",
    }
    assert body["gate_readiness"]["gate"] == "中试准入门"
    assert body["gate_readiness"]["score"] == 86
    assert body["gate_readiness"]["verdict"] == "有条件通过"
    assert body["gate_readiness"]["passed_count"] == 5
    assert {item["key"] for item in body["gate_readiness"]["criteria"]} == {
        "composition",
        "process",
        "structure",
        "performance",
        "application",
    }
    assert "CHR-XRD-LLZO-034" in body["gate_readiness"]["evidence_refs"]


def test_material_project_profile_links_high_nickel_evidence_chain():
    response = client.get("/research/material-objects/MAT-P-2026-001/profile")

    assert response.status_code == 200
    body = response.json()
    assert body["object"]["entity_type"] == "project"
    assert body["summary"]["related_count"] >= 4
    assert body["summary"]["evidence_count"] >= 3
    lineage_ids = {
        item["id"]
        for stage in body["lineage"]
        for item in stage["items"]
    }
    assert "MAT-NCM-811-A" in lineage_ids
    assert "FRM-NCM90-BZR-V3" in lineage_ids
    assert "SMP-NCM90-2607-031" in lineage_ids
    assert "TST-CYCLE-2607-203" in lineage_ids


def test_material_object_profile_returns_404_for_unknown_object():
    response = client.get("/research/material-objects/NOT-A-MATERIAL/profile")

    assert response.status_code == 404


def test_material_object_comparison_returns_ranked_scores_and_raw_property_matrix():
    response = client.post(
        "/research/material-objects/compare",
        json={
            "object_ids": [
                "SMP-LLZO-2607-017",
                "SMP-NCM90-2607-031",
                "SMP-ALN-2607-012",
            ]
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body["objects"]) == 3
    assert [item["rank"] for item in body["objects"]] == [1, 2, 2]
    assert len(body["recommendation"]["best_object_ids"]) == 1
    assert all(len(item["scores"]) == 5 for item in body["objects"])
    assert {dimension["key"] for dimension in body["dimensions"]} == {
        "property_coverage",
        "lineage_coverage",
        "evidence_maturity",
        "risk_control",
        "data_completeness",
    }
    assert body["property_matrix"]
    assert round(sum(item["weight"] for item in body["dimensions"])) == 100


def test_material_object_comparison_rejects_duplicates_and_unknown_ids():
    duplicate = client.post(
        "/research/material-objects/compare",
        json={"object_ids": ["SMP-LLZO-2607-017", "SMP-LLZO-2607-017"]},
    )
    unknown = client.post(
        "/research/material-objects/compare",
        json={"object_ids": ["SMP-LLZO-2607-017", "NOT-A-MATERIAL"]},
    )

    assert duplicate.status_code == 400
    assert unknown.status_code == 404


def test_bootstrap_returns_sidebar_groups_from_backend():
    response = client.get("/workspace/navigation")

    assert response.status_code == 200
    body = response.json()
    assert len(body["modules"]) >= 60
    assert len(body["groups"]) >= 8
    assert body["initial_key"] == body["modules"][0]["key"]
    assert any(item["key"] == "overview-workbench" for item in body["modules"])


def test_module_page_data_contains_render_models():
    response = client.get("/workspace/modules/overview-workbench/page-data")

    assert response.status_code == 200
    body = response.json()
    assert body["module"]["key"] == "overview-workbench"
    assert body["visual_model"]["type"] == "workbench"
    assert body["workbench"]["overviewOps"]["lanes"]
    assert body["trace_steps"]
    assert body["ai_prompt"]
    assert body["ai_preview"]["tool"] == "local-overview-workbench"


def test_dashboard_page_data_contains_hover_detail_evidence():
    response = client.get("/workspace/modules/overview/page-data")

    assert response.status_code == 200
    visual = response.json()["visual_model"]
    assert all(panel.get("unit") and panel.get("detail") for panel in visual["trendPanels"])
    assert all(item.get("detail") for item in visual["kpis"])
    assert all(chart.get("detail") for chart in visual["charts"])
    assert all(item.get("detail") for chart in visual["charts"] if chart["kind"] != "line" for item in chart["series"])
    assert visual["hero"]["moduleKey"] == "project-portfolio"
    assert [item["key"] for item in visual["perspectives"]] == ["portfolio", "milestone", "risk", "ai"]
    assert visual["perspectives"][3]["hero"]["title"] == "AI协同任务"
    assert all(item.get("moduleKey") and item.get("moduleLabel") for item in visual["orbitCards"])
    assert all(panel.get("moduleKey") and panel.get("actionLabel") for panel in visual["trendPanels"])
    assert all(item.get("moduleKey") and item.get("actionLabel") for item in visual["kpis"])
    assert all(item.get("moduleKey") and item.get("moduleLabel") for item in visual["commandCenter"]["focus"])
    assert all(item.get("text") and item.get("moduleKey") and item.get("actionLabel") for item in visual["commandCenter"]["alerts"])
    assert all(chart.get("moduleKey") and chart.get("moduleLabel") for chart in visual["charts"])


def test_material_topic_pages_expose_selectable_domain_evidence():
    expected_counts = {
        "battery-materials": 5,
        "semiconductor": 9,
        "polymer": 8,
        "alloy": 3,
        "ceramic": 4,
        "nanomaterial": 9,
        "composite": 4,
        "biomaterial": 4,
        "catalyst": 4,
    }

    for module_key, expected_count in expected_counts.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["topicExplorer"]
        assert len(explorer["items"]) == expected_count
        assert all(item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert "高镍三元 / 石墨烯 / LLZO" not in " ".join(record["material"] for record in visual["records"])


def test_test_analysis_pages_expose_domain_specific_reading_nodes():
    expected_counts = {
        "particle-size": 9,
        "electrochemical": 6,
        "mechanical": 5,
        "thermal": 5,
        "optical": 9,
        "reliability": 9,
        "failure-analysis": 4,
    }

    for module_key, expected_count in expected_counts.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["analysisExplorer"]
        assert len(explorer["items"]) == expected_count
        assert all(item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert all("高镍三元 / 石墨烯 / LLZO" not in record["material"] for record in visual["records"])


def test_material_data_pages_expose_selectable_material_evidence():
    expected_counts = {
        "material-library": 6,
        "sample-tracking": 6,
        "batch-records": 5,
        "property-tests": 6,
        "characterization": 9,
        "process-parameters": 6,
        "lab-notebook": 5,
        "data-quality": 9,
        "data-import": 5,
        "data-export": 5,
    }

    for module_key, expected_count in expected_counts.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["dataExplorer"]
        assert len(explorer["items"]) == expected_count
        assert all(item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert all("高镍三元 / 石墨烯 / LLZO" not in record["material"] for record in visual["records"])

    formula = client.get("/workspace/modules/material-library/page-data").json()["visual_model"]
    assert any("Ta₂O₅" in item["label"] for item in formula["dataExplorer"]["items"])


def test_knowledge_pages_expose_page_specific_material_evidence():
    expected_counts = {
        "literature": 7,
        "patent-risk": 9,
        "standards": 6,
        "achievement": 6,
    }

    for module_key, expected_count in expected_counts.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        explorer = response.json()["visual_model"]["knowledgeExplorer"]
        assert len(explorer["items"]) == expected_count
        assert all(item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])

    literature = client.get("/workspace/modules/literature/page-data").json()["visual_model"]
    assert any("Ta-LLZO" in item["label"] for item in literature["knowledgeExplorer"]["items"])


def test_laboratory_pages_expose_material_specific_operations():
    for module_key in ("equipment-booking", "reagent-safety"):
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["labExplorer"]
        assert len(explorer["items"]) == 7
        assert all(item.get("code") and item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert all("PEEK复合试样" not in record["material"] for record in visual["records"])

    equipment = client.get("/workspace/modules/equipment-booking/page-data").json()["visual_model"]
    assert any(item["code"] == "SEM-03" and item["conflict"] for item in equipment["labExplorer"]["items"])
    safety = client.get("/workspace/modules/reagent-safety/page-data").json()["visual_model"]
    assert any("Li₆PS₅Cl" in item["label"] and item["alert"] for item in safety["labExplorer"]["items"])


def test_governance_pages_expose_material_specific_control_evidence():
    expected_counts = {
        "approval-flow": 6,
        "roles": 6,
        "system-log": 7,
        "report-center": 6,
    }

    for module_key, expected_count in expected_counts.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["governanceExplorer"]
        assert len(explorer["items"]) == expected_count
        assert all(item.get("code") and item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert all("LLZO中试项目记录" not in record["material"] for record in visual["records"])

    approvals = client.get("/workspace/modules/approval-flow/page-data").json()["visual_model"]
    assert any(item.get("returned") and "Li₆PS₅Cl" in item["label"] for item in approvals["governanceExplorer"]["items"])
    audit = client.get("/workspace/modules/system-log/page-data").json()["visual_model"]
    assert sum(1 for item in audit["governanceExplorer"]["items"] if item.get("anomalous")) == 2


def test_commercial_pages_expose_customer_and_competitor_material_evidence():
    for module_key in ("customer-samples", "competitor"):
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["commercialExplorer"]
        assert len(explorer["items"]) == 6
        assert all(item.get("code") and item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert all("PPS/CF复合粒料" not in record["material"] for record in visual["records"])

    samples = client.get("/workspace/modules/customer-samples/page-data").json()["visual_model"]
    assert any("Ta-LLZO" in item["label"] and item["score"] == 80 for item in samples["commercialExplorer"]["items"])
    competitors = client.get("/workspace/modules/competitor/page-data").json()["visual_model"]
    assert any("LLZO" in item["label"] and "FTO" in item["evidence"] for item in competitors["commercialExplorer"]["items"])


def test_project_management_pages_expose_material_decision_nodes():
    expected_counts = {
        "project-portfolio": 6,
        "project-initiation": 4,
        "stage-review": 4,
        "task-kanban": 8,
        "risk-alert": 6,
        "budget": 6,
    }

    for module_key, expected_count in expected_counts.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        visual = response.json()["visual_model"]
        explorer = visual["projectExplorer"]
        assert len(explorer["items"]) == expected_count
        assert all(item.get("value") and item.get("status") and item.get("detail") and item.get("evidence") for item in explorer["items"])
        assert all("高镍三元 / 石墨烯 / LLZO" not in record["material"] for record in visual["records"])

    portfolio = client.get("/workspace/modules/project-portfolio/page-data").json()["visual_model"]
    budget = client.get("/workspace/modules/budget/page-data").json()["visual_model"]
    assert any("LLZO" in item["label"] for item in portfolio["projectExplorer"]["items"])
    assert sum(item["planned"] for item in budget["projectExplorer"]["items"]) == 680


def test_industry_pages_keep_domain_specific_traces_and_material_dimensions():
    expected_traces = {
        "customer-samples": ["客户规格冻结", "送样批次交付", "反馈问题关闭", "改进版本确认"],
        "competitor": ["竞品基线建档", "同条件样品对标", "性能成本差距", "技术路线决策"],
        "cost-supply": ["材料BOM核算", "关键供应评估", "替代料验证", "降本方案固化"],
        "carbon-footprint": ["核算边界设定", "活动数据归集", "材料碳足迹核算", "减排方案验证"],
    }

    for module_key, expected in expected_traces.items():
        response = client.get(f"/workspace/modules/{module_key}/page-data")
        assert response.status_code == 200
        assert [step["title"] for step in response.json()["trace_steps"]] == expected

    carbon = client.get("/workspace/modules/carbon-footprint/page-data").json()
    assert [item["label"] for item in carbon["visual_model"]["matrix"]] == [
        "锂镍钴原料",
        "前驱体合成",
        "高温烧结",
        "表面包覆",
        "实验能耗",
        "厂内公辅",
        "包装运输",
        "单位碳强度",
        "减排潜力",
    ]

    supply = client.get("/workspace/modules/cost-supply/page-data").json()
    assert [item["label"] for item in supply["visual_model"]["matrix"]] == [
        "锂盐成本",
        "镍钴前驱体",
        "LLZO粉体",
        "导电与包覆",
        "能源与气氛",
        "采购交期",
        "单一来源风险",
        "替代料成熟度",
        "单位材料成本",
    ]

    experiment_plan = client.get("/workspace/modules/experiment-plan/page-data").json()
    assert [item["label"] for item in experiment_plan["visual_model"]["matrix"]] == [
        "材料体系",
        "实验目标",
        "DOE模型",
        "关键因子",
        "因子水平",
        "响应指标",
        "设备排程",
        "样品编码",
        "方案状态",
    ]

    screening = client.get("/workspace/modules/high-throughput/page-data").json()
    assert [item["label"] for item in screening["visual_model"]["matrix"]] == [
        "配方空间",
        "掺杂梯度",
        "工艺窗口",
        "目标性能",
        "相纯度",
        "致密度",
        "稳定窗口",
        "命中置信度",
        "放大优先级",
    ]

    simulation = client.get("/workspace/modules/simulation-tasks/page-data").json()
    assert [item["label"] for item in simulation["visual_model"]["matrix"]] == [
        "计算方法",
        "材料体系",
        "结构模型",
        "边界条件",
        "势函数/泛函",
        "收敛标准",
        "计算进度",
        "结果置信度",
        "实验映射",
    ]

    scale_up = client.get("/workspace/modules/scale-up/page-data").json()
    assert [item["label"] for item in scale_up["visual_model"]["matrix"]] == [
        "材料路线",
        "放大倍数",
        "物料衡算",
        "关键设定值",
        "设备能力",
        "工艺窗口",
        "预测收率",
        "批间一致性",
        "中试就绪度",
    ]

    pilot_batches = client.get("/workspace/modules/pilot-batches/page-data").json()
    assert [item["label"] for item in pilot_batches["visual_model"]["matrix"]] == [
        "材料体系",
        "中试批次",
        "批次谱系",
        "原料批号",
        "工艺版本",
        "关键质量属性",
        "偏差闭环",
        "QA放行",
        "客户样包",
    ]

    thermal_window = client.get("/workspace/modules/thermal-window/page-data").json()
    assert [item["label"] for item in thermal_window["visual_model"]["matrix"]] == [
        "材料体系",
        "热处理路线",
        "峰值温度",
        "保温时间",
        "处理气氛",
        "设备装载率",
        "目标晶相/组织",
        "预测性能",
        "窗口置信度",
    ]

    coating_process = client.get("/workspace/modules/coating-process/page-data").json()
    assert [item["label"] for item in coating_process["visual_model"]["matrix"]] == [
        "材料体系",
        "涂层路线",
        "关键工艺参数",
        "界面结构",
        "涂层厚度",
        "覆盖率/面密度",
        "空间均匀性",
        "缺陷风险",
        "性能预测",
    ]

    printing_parameters = client.get("/workspace/modules/printing-parameters/page-data").json()
    assert [item["label"] for item in printing_parameters["visual_model"]["matrix"]] == [
        "材料体系",
        "成形路线",
        "关键工艺参数",
        "能量输入",
        "熔池/固化层",
        "预测致密度",
        "缺陷风险",
        "性能预测",
        "构建任务",
    ]


def test_module_records_endpoint_returns_page_specific_mock_records():
    response = client.get("/workspace/modules/nanomaterial/records")

    assert response.status_code == 200
    records = response.json()
    assert len(records) >= 3
    assert records[0]["record_id"].startswith("mock_nanomaterial_")
    assert records[0]["module_key"] == "nanomaterial"
    assert records[0]["name"] == "纳米材料专题主记录"
    assert records[0]["source"] == "database-seed"


def test_page_data_merges_database_mock_records_into_workbench():
    response = client.get("/workspace/modules/nanomaterial/page-data")

    assert response.status_code == 200
    body = response.json()
    records = body["workbench"]["records"]
    assert len(records) >= 3
    assert records[0]["record_id"].startswith("mock_nanomaterial_")
    assert records[0]["module_key"] == "nanomaterial"
    assert body["database_records"] == records


def test_unknown_module_page_data_returns_404():
    response = client.get("/workspace/modules/not-a-module/page-data")

    assert response.status_code == 404


def test_operation_template_exposes_module_specific_business_entry():
    response = client.get("/workspace/modules/project-initiation/operation-template")

    assert response.status_code == 200
    body = response.json()
    assert body["module_key"] == "project-initiation"
    assert body["template_id"].startswith("project-")
    assert len(body["operations"]) >= 3
    assert any(operation["key"] == "project_declare" for operation in body["operations"])
    assert any(field["key"] == "project_name" for field in body["fields"])
    assert any(field["key"] == "material_family" for field in body["fields"])
    assert body["ai_hints"]


def test_material_data_operation_cards_use_page_specific_titles():
    material = client.get("/workspace/modules/material-library/operation-template").json()
    sample = client.get("/workspace/modules/sample-tracking/operation-template").json()
    characterization = client.get("/workspace/modules/characterization/operation-template").json()

    titles = [material["title"], sample["title"], characterization["title"]]
    assert material["title"] == "材料配方库信息导入"
    assert sample["title"] == "样品流转追踪登记"
    assert characterization["title"] == "结构表征数据绑定"
    assert len(set(titles)) == len(titles)
    assert "新材料信息导入" not in titles


def test_governance_operations_expose_distinct_interactive_forms():
    response = client.get("/workspace/modules/report-center/operation-template")

    assert response.status_code == 200
    body = response.json()
    operations = {item["key"]: item for item in body["operations"]}
    assert set(operations) == {"approval_request", "role_grant", "audit_note", "report_request"}
    assert {field["key"] for field in operations["role_grant"]["fields"]} >= {
        "subject_user",
        "target_role",
        "permission_action",
        "expiry_date",
    }
    assert {field["key"] for field in operations["audit_note"]["fields"]} >= {
        "audit_type",
        "audit_object",
        "audit_result",
        "evidence_refs",
    }
    assert {field["key"] for field in operations["report_request"]["fields"]} >= {
        "report_type",
        "report_period",
        "metric_scope",
        "output_format",
        "recipient",
    }
    assert len({operation["submit_label"] for operation in operations.values()}) == 4
    assert all(operation["description"] and operation["ai_hints"] for operation in operations.values())


def test_operation_ai_fill_returns_structured_values_for_current_module():
    response = client.post(
        "/workspace/modules/experiment-plan/operations/ai-fill",
        json={
            "operation_type": "experiment_plan",
            "instruction": "为LLZO固态电解质生成实验方案，目标离子电导率1e-3 S/cm",
            "current_values": {"owner": "张工"},
            "context": {"page": "AI实验方案生成"},
        },
    )

    assert response.status_code == 200
    body = response.json()
    values = body["values"]
    assert body["module_key"] == "experiment-plan"
    assert body["operation_type"] == "experiment_plan"
    assert values["owner"] == "张工"
    assert values["material_family"] == "LLZO"
    assert values["experiment_goal"]
    assert values["process_window"]
    assert body["message"]


def test_operation_ai_fill_uses_selected_material_research_context():
    response = client.post(
        "/workspace/modules/material-library/operations/ai-fill",
        json={
            "operation_type": "material_import",
            "instruction": "生成后续实验方案",
            "current_values": {},
            "context": {
                "research_object": {
                    "id": "SMP-LLZO-2607-017",
                    "entity_type": "sample",
                    "title": "LLZO低温烧结样品17",
                    "family": "氧化物固态电解质",
                }
            },
        },
    )

    assert response.status_code == 200
    values = response.json()["values"]
    assert values["material_family"] == "氧化物固态电解质"
    assert values["material_name"] == "LLZO低温烧结样品17"
    assert values["sample_code"] == "SMP-LLZO-2607-017"


def test_operation_ai_fill_returns_fields_for_selected_governance_flow():
    response = client.post(
        "/workspace/modules/report-center/operations/ai-fill",
        json={
            "operation_type": "report_request",
            "instruction": "为当前LLZO样品生成研发周报订阅",
            "current_values": {},
            "context": {
                "research_object": {
                    "id": "SMP-LLZO-2607-017",
                    "entity_type": "sample",
                    "title": "LLZO低温烧结样品17",
                    "family": "氧化物固态电解质",
                }
            },
        },
    )

    assert response.status_code == 200
    values = response.json()["values"]
    assert values["request_name"] == "LLZO低温烧结样品17研发综合周报"
    assert values["report_type"] == "综合周报"
    assert values["report_period"] == "本周"
    assert values["metric_scope"]
    assert values["recipient"]
    assert "subject_user" not in values


def test_operation_ai_fill_uses_object_properties_and_evidence_summary():
    response = client.post(
        "/workspace/modules/ai-assistant/operations/ai-fill",
        json={
            "operation_type": "ai_form_fill",
            "instruction": "根据当前LLZO样品补齐材料主数据",
            "current_values": {},
            "context": {
                "research_object": {
                    "id": "SMP-LLZO-2607-017",
                    "entity_type": "sample",
                    "title": "LLZO低温烧结样品17",
                    "family": "氧化物固态电解质",
                },
                "research_profile": {
                    "properties": [{"raw": "0.72mS/cm"}, {"raw": "相对密度96.4%"}],
                    "evidence": [{"id": "TST-EIS-2607-118"}, {"id": "BAT-LLZO-2607-B04"}],
                },
            },
        },
    )

    assert response.status_code == 200
    source_data = response.json()["values"]["source_data"]
    assert "0.72mS/cm" in source_data
    assert "TST-EIS-2607-118" in source_data


def test_operation_submit_persists_record_and_page_data_returns_recent_records():
    save_response = client.post(
        "/workspace/modules/material-library/operations",
        json={
            "operation_type": "material_import",
            "values": {
                "material_name": "高镍正极样品A",
                "material_family": "高镍正极",
                "material_grade": "NCM811-V2",
                "composition": "Ni90 Co5 Mn5",
                "sample_code": "NM-SAMPLE-01",
                "data_source": "实验室导入",
                "source_data": "实验记录EXP-NCM-2607-01",
            },
            "ai_generated": False,
            "context": {
                "research_object": {
                    "id": "MAT-NCM-811-A",
                    "entity_type": "material",
                    "title": "NCM811-A",
                    "family": "高镍正极",
                }
            },
        },
    )

    assert save_response.status_code == 200
    record = save_response.json()["record"]
    assert record["record_id"]
    assert record["module_key"] == "material-library"
    assert record["operation_type"] == "material_import"
    assert record["actor"] == "admin"

    page_response = client.get("/workspace/modules/material-library/page-data")
    assert page_response.status_code == 200
    records = page_response.json().get("operation_records", [])
    saved = next(item for item in records if item["record_id"] == record["record_id"])
    assert saved["actor"] == "admin"


def test_operation_endpoints_reject_unknown_flow_and_missing_required_fields():
    unknown = client.post(
        "/workspace/modules/material-library/operations/ai-fill",
        json={
            "operation_type": "not_a_material_flow",
            "instruction": "生成材料记录",
            "current_values": {},
        },
    )
    missing = client.post(
        "/workspace/modules/material-library/operations",
        json={
            "operation_type": "sample_register",
            "values": {"sample_code": "SMP-ONLY-CODE"},
            "ai_generated": False,
        },
    )

    assert unknown.status_code == 400
    assert missing.status_code == 422
    assert any(item["loc"] == ["values", "material_name"] for item in missing.json()["detail"])


def test_ai_tools_are_registered_for_database_backed_chart_generation():
    response = client.get("/assistant/tools")

    assert response.status_code == 200
    body = response.json()
    tool_names = {tool["name"] for tool in body["tools"]}
    assert "query_material_database" in tool_names
    assert "generate_comparison_chart" in tool_names
    assert "generate_project_trend" in tool_names
    assert "generate_progress_chart" in tool_names
    assert "generate_risk_distribution" in tool_names


def test_ai_tool_run_reads_database_and_returns_comparison_chart_spec():
    response = client.post(
        "/assistant/tools/run",
        json={
            "module_key": "material-library",
            "instruction": "读取数据库，生成LLZO和高镍正极材料的对比图",
            "context": {"page": "材料配方库"},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"][0]["name"] == "query_material_database"
    assert body["tool_calls"][1]["name"] == "generate_comparison_chart"
    assert body["chart_spec"]["chart_type"] == "grouped_bar"
    assert body["chart_spec"]["series"]
    assert body["chart_spec"]["x_axis"]["categories"]
    assert body["chart_spec"]["source"]["database"] == "new_material"


def test_ai_tool_run_generates_project_progress_chart_from_page_data():
    response = client.post(
        "/assistant/tools/run",
        json={
            "module_key": "milestone-gantt",
            "instruction": "根据数据库生成项目进度图和里程碑完成情况",
            "context": {"page": "新材料里程碑甘特"},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["selected_tool"] == "generate_progress_chart"
    assert body["chart_spec"]["chart_type"] == "progress"
    assert len(body["chart_spec"]["items"]) >= 4
    assert all("progress" in item for item in body["chart_spec"]["items"])


def test_ai_tool_run_scopes_chart_to_current_research_object():
    research_object = {
        "id": "SMP-LLZO-2607-017",
        "entity_type": "sample",
        "type_label": "样品",
        "title": "LLZO低温烧结样品17",
        "family": "氧化物固态电解质",
        "stage": "离子电导率复测",
        "status": "待复核",
        "module_key": "sample-tracking",
    }
    response = client.post(
        "/assistant/tools/run",
        json={
            "module_key": "material-library",
            "instruction": "读取数据库并生成当前对象的项目走势图",
            "context": {
                "page": "材料配方库",
                "research_object": research_object,
                "research_profile": {
                    "summary": {"evidence_count": 3, "completeness": 96},
                    "properties": [{"raw": "0.72mS/cm"}, {"raw": "相对密度96.4%"}],
                    "evidence": [{"id": "TST-EIS-2607-118"}],
                    "decision": {"headline": "LLZO样品存在1项待复核关注"},
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["research_object"]["id"] == research_object["id"]
    assert research_object["title"] in body["answer"]
    assert research_object["title"] in body["chart_spec"]["title"]
    assert body["chart_spec"]["research_context"]["stage"] == research_object["stage"]
    assert body["chart_spec"]["source"]["research_object_id"] == research_object["id"]


def test_ai_chat_uses_tool_router_without_requiring_live_secret():
    response = client.post(
        "/assistant/chat",
        json={
            "message": "帮我填写一个石墨烯导热复合材料研发项目表单，目标导热系数大于8W/mK。"
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["tool_calls"]
    assert body["tool_calls"][0]["name"] == "autofill_project"
    assert "石墨烯" in body["answer"]


def test_agent_run_generates_confirmable_form_fill_draft():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "ai-form-fill",
            "instruction": "帮我填写LLZO固态电解质立项表，目标离子电导率1e-3 S/cm。",
            "context": {"page": "AI项目表单填报"},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["confirm_required"] is True
    assert body["run_id"]
    assert body["intent"] == "form_fill"
    assert body["tool_calls"][0]["name"] == "autofill_project"
    assert body["drafts"][0]["type"] == "form_fill"
    assert body["drafts"][0]["status"] == "pending"
    assert body["drafts"][0]["payload"]["fields"]["material_family"] == "LLZO"


def test_agent_run_generates_material_metric_deviation_draft():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "electrochemical",
            "instruction": (
                "请对电化学性能的“循环寿命”进行新材料性能偏差分析。"
                "当前值1500，目标规格循环寿命 ≥ 1500圈，判定为临界达标，位于判定门槛。"
                "证据来源：曲线图谱及原始数据。"
                "请从成分、结构、制备工艺和测试条件四个维度分析原因。"
            ),
            "context": {"page": "电化学性能"},
        },
    )

    assert response.status_code == 200
    body = response.json()
    draft = body["drafts"][0]
    assessment = draft["payload"]["metric_assessment"]

    assert body["intent"] == "metric_deviation"
    assert body["tool_calls"][0]["name"] == "analyze_metric_deviation"
    assert assessment == {
        "metric": "循环寿命",
        "actual": "1500",
        "target": "循环寿命 ≥ 1500圈",
        "verdict": "临界达标",
        "delta": "位于判定门槛",
        "evidence": "曲线图谱及原始数据",
    }
    assert "尚不足以作为稳定放行证据" in body["answer"]
    assert any("成分候选原因" in item for item in draft["payload"]["findings"])
    assert any("跨设备对照" in item for item in draft["payload"]["next_actions"])


def test_agent_run_generates_material_five_dimension_relationship_draft():
    profile = client.get("/research/material-objects/SMP-LLZO-2607-017/profile").json()
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "sample-tracking",
            "instruction": (
                "请对LLZO低温烧结样品17的“结构状态”执行材料五元关联研判。"
                "请给出上游约束、下游影响、证据缺口和可执行验证动作。"
            ),
            "context": {
                "page": "样品流转追踪",
                "research_object": profile["object"],
                "research_profile": {
                    "summary": profile["summary"],
                    "relationships": profile["relationships"],
                    "decision": profile["decision"],
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    draft = body["drafts"][0]
    assessment = draft["payload"]["relationship_assessment"]

    assert body["intent"] == "material_relationship"
    assert body["tool_calls"][0]["name"] == "analyze_material_relationship"
    assert assessment["dimension"] == "结构状态"
    assert assessment["source_id"] == "CHR-XRD-LLZO-034"
    assert assessment["evidence_ids"]
    assert "上下游影响" in body["answer"]
    assert any("上游制备工艺" in item for item in draft["payload"]["findings"])
    assert any("下游性能响应" in item for item in draft["payload"]["findings"])
    assert any("项目阶段门" in item for item in draft["payload"]["next_actions"])


def test_agent_summary_uses_material_stage_and_five_dimension_gap():
    profile = client.get("/research/material-objects/SMP-LLZO-2607-017/profile").json()
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "sample-tracking",
            "instruction": "请总结当前样品页的下一步研发建议。",
            "context": {
                "page": "样品流转追踪",
                "focus": "追踪样品制备、封装、测试、留样和报废全过程",
                "metrics": ["流转样品 1260", "待测试样 86", "异常样品 12"],
                "research_object": profile["object"],
                "research_profile": {
                    "summary": profile["summary"],
                    "relationships": profile["relationships"],
                    "decision": profile["decision"],
                },
                "intelligent_workflow": {
                    "label": "材料数据证据链",
                    "active_stage": {
                        "phase": "样品批次",
                        "label": "样品谱系",
                        "key": "sample-tracking",
                    },
                    "stages": [
                        {"phase": "配方定义", "label": "配方版本", "key": "material-library"},
                        {"phase": "样品批次", "label": "样品谱系", "key": "sample-tracking"},
                        {"phase": "结构工艺", "label": "表征证据", "key": "characterization"},
                    ],
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    draft = body["drafts"][0]
    payload = draft["payload"]

    assert body["intent"] == "summary"
    assert body["tool_calls"][0]["name"] == "analyze_material_stage"
    assert payload["workflow_assessment"] == {
        "workflow": "材料数据证据链",
        "active_phase": "样品批次",
        "active_label": "样品谱系",
        "next_phase": "结构工艺",
        "object_bound": True,
    }
    assert payload["material_relationship_gap"]["key"] == "process"
    assert any("五元关联完整度" in item for item in payload["findings"])
    assert any("制备工艺" in item for item in payload["next_actions"])
    assert any("结构工艺" in item for item in payload["next_actions"])


def test_agent_run_generates_material_stage_gate_readiness_draft():
    profile = client.get("/research/material-objects/FRM-LLZO-3LI-V4/profile").json()
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "material-library",
            "instruction": (
                "请对LLZO-3Li助烧配方V4执行材料阶段门准入研判。"
                "请核验是否可以进入中试批次验证并输出附带条件。"
            ),
            "context": {
                "page": "材料配方库",
                "research_object": profile["object"],
                "research_profile": {
                    "summary": profile["summary"],
                    "relationships": profile["relationships"],
                    "gate_readiness": profile["gate_readiness"],
                    "decision": profile["decision"],
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    payload = body["drafts"][0]["payload"]
    assessment = payload["gate_assessment"]

    assert body["intent"] == "stage_gate_readiness"
    assert body["tool_calls"][0]["name"] == "analyze_stage_gate"
    assert assessment["gate"] == "中试准入门"
    assert assessment["score"] == 86
    assert assessment["verdict"] == "有条件通过"
    assert assessment["next_stage"] == "中试批次验证"
    assert len(payload["criteria"]) == 5
    assert any("结构状态" in item for item in payload["risks"])
    assert any("CHR-XRD-LLZO-034" in item for item in payload["next_actions"])


def test_agent_run_generates_material_project_portfolio_decision():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "project-portfolio",
            "instruction": "请对Ta-LLZO薄片电解质执行材料项目组合研判。",
            "context": {
                "page": "新材料项目组合",
                "project_decision": {
                    "object_id": "MAT-P-2026-022",
                    "title": "Ta-LLZO薄片电解质",
                    "family": "固态电池",
                    "status": "中试准备",
                    "trl": 5,
                    "mrl": 4,
                    "commercial": 88,
                    "evidence_readiness": 84,
                    "gate_score": 82,
                    "next_gate": "中试准入",
                    "risk": 42,
                    "resource": 28,
                    "confidence": 94,
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "project_portfolio_decision"
    assert body["tool_calls"][0]["name"] == "analyze_project_portfolio"
    assert "加速推进" in body["answer"]
    draft = body["drafts"][0]
    assessment = draft["payload"]["project_assessment"]
    assert assessment["object_id"] == "MAT-P-2026-022"
    assert assessment["maturity_gap"] == 1
    assert assessment["decision"] == "加速推进"
    assert draft["payload"]["writeback_target"] == "project-portfolio"
    assert any("TRL/MRL" in item for item in draft["payload"]["next_actions"])


def test_agent_run_generates_material_milestone_deviation_decision():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "milestone-gantt",
            "instruction": "请对LLZO项目的EIS性能验证执行材料里程碑偏差研判。",
            "context": {
                "page": "新材料里程碑甘特",
                "milestone_decision": {
                    "project_id": "MAT-P-2026-022",
                    "project_title": "LLZO低温烧结路线",
                    "family": "固态电池 / 氧化物电解质",
                    "target": "离子电导率大于0.6mS/cm",
                    "next_gate": "中试准入",
                    "phase": "EIS性能验证",
                    "code": "M4",
                    "owner": "性能测试组",
                    "start": 34,
                    "end": 52,
                    "progress": 58,
                    "slack": 1,
                    "risk": "待复测",
                    "deliverable": "室温晶界阻抗测试报告",
                    "acceptance": "25℃离子电导率≥0.6 mS/cm",
                    "actual": "首测0.72 mS/cm，等待平行样复测",
                    "evidence_status": "待补证",
                    "evidence_id": "TST-EIS-2607-118",
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "material_milestone_deviation"
    assert body["tool_calls"][0]["name"] == "analyze_material_milestone"
    assert "阻塞纠偏" in body["answer"]
    draft = body["drafts"][0]
    assessment = draft["payload"]["milestone_assessment"]
    assert assessment["project_id"] == "MAT-P-2026-022"
    assert assessment["phase"] == "EIS性能验证"
    assert assessment["evidence_id"] == "TST-EIS-2607-118"
    assert assessment["decision"] == "阻塞纠偏"
    assert draft["payload"]["writeback_target"] == "milestone-gantt"
    assert any("关键路径" in item for item in draft["payload"]["risks"])


def test_agent_run_generates_material_risk_closure_decision():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "risk-alert",
            "instruction": "请对NCM90残碱超限执行材料研发风险关闭研判。",
            "context": {
                "page": "材料研发风险预警",
                "risk_decision": {
                    "risk_id": "RSK-NCM-2607-11",
                    "title": "NCM90残碱超限",
                    "risk_type": "质量与性能",
                    "status": "橙色风险",
                    "probability": 3,
                    "impact": 4,
                    "score": 82,
                    "closure_progress": 52,
                    "project_id": "MAT-P-2026-001",
                    "project_title": "高镍低钴三元正极材料循环寿命提升",
                    "material_id": "MAT-NCM-811-A",
                    "material_title": "NCM811-A",
                    "family": "高比能电池 / 高镍正极",
                    "stage": "客户验证",
                    "next_gate": "客户验证放行",
                    "owner": "周博士 / 质量组",
                    "due": "07-16",
                    "signal_label": "表面残碱",
                    "signal_actual": 0.21,
                    "signal_threshold": 0.20,
                    "signal_unit": "wt%",
                    "signal_direction": "max",
                    "cause": "前驱体洗涤终点波动与二次烧结吸湿叠加。",
                    "closure_criteria": "连续2批残碱≤0.18 wt%，45℃产气不高于基线5%。",
                    "evidence_id": "BAT-NCM90-2607-C11",
                    "evidence_status": "待复核",
                    "controls": [
                        {"label": "锁定洗涤电导终点", "owner": "工艺组", "due": "07-13", "status": "已完成", "completed": True},
                        {"label": "C12/C13连续批次复验", "owner": "质量组", "due": "07-16", "status": "执行中", "completed": False, "evidence": "残碱原始数据"},
                        {"label": "45℃产气对照验证", "owner": "电芯组", "due": "07-18", "status": "待执行", "completed": False, "evidence": "软包产气报告"},
                    ],
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "material_risk_closure"
    assert body["tool_calls"][0]["name"] == "analyze_material_risk"
    assert "继续阻塞" in body["answer"]
    draft = body["drafts"][0]
    assessment = draft["payload"]["risk_assessment"]
    assert assessment["risk_id"] == "RSK-NCM-2607-11"
    assert assessment["signal_closed"] is False
    assert assessment["decision"] == "继续阻塞"
    assert draft["payload"]["writeback_target"] == "risk-alert"
    assert any("表面残碱" in item for item in draft["payload"]["risks"])
    assert any("C12/C13连续批次复验" in item for item in draft["payload"]["next_actions"])


def test_agent_run_generates_material_project_initiation_decision():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "project-initiation",
            "instruction": "请对硫化物电解质干法成膜执行新材料立项智能研判。",
            "context": {
                "page": "新材料立项评审",
                "initiation_decision": {
                    "proposal_id": "INI-SSE-2607-12",
                    "title": "硫化物电解质干法成膜",
                    "family": "固态电池 / 硫化物电解质",
                    "application": "高功率全固态电池",
                    "sponsor": "固态电池联合实验室",
                    "material_id": "MAT-LPS-52",
                    "material_title": "硫化物固态电解质",
                    "owner": "赵工",
                    "due": "07-22",
                    "score": 72,
                    "confidence": 91,
                    "target_gate": "安全可行性门",
                    "cycle": "20个月",
                    "budget": 166,
                    "evidence_id": "MAT-LPS-52",
                    "evidence_status": "待补证",
                    "evidence": "安全联锁和连续露点证据缺失。",
                    "selected_route": {
                        "label": "干法辊压成膜",
                        "score": 78,
                        "risk": "边缘针孔",
                    },
                    "requirements": [
                        {"label": "室温离子电导率", "current": 3.8, "target": 5.0, "unit": "mS/cm", "direction": "min"},
                        {"label": "膜面针孔率", "current": 1.6, "target": 0.5, "unit": "%", "direction": "max"},
                    ],
                    "criteria": [
                        {"label": "客户与应用牵引", "score": 92, "status": "通过", "evidence": "规格已确认"},
                        {"label": "知识产权与安全", "score": 52, "status": "阻塞", "evidence": "H₂S联锁复验未完成"},
                    ],
                    "conditions": ["完成H₂S联锁双通道复验", "针孔率降至0.5%以下"],
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "material_project_initiation"
    assert body["tool_calls"][0]["name"] == "analyze_material_initiation"
    assert "暂缓补证" in body["answer"]
    draft = body["drafts"][0]
    assessment = draft["payload"]["initiation_assessment"]
    assert assessment["proposal_id"] == "INI-SSE-2607-12"
    assert assessment["selected_route"] == "干法辊压成膜"
    assert assessment["unmet_requirement_count"] == 2
    assert assessment["blocking_criterion_count"] == 1
    assert assessment["decision"] == "暂缓补证"
    assert draft["payload"]["writeback_target"] == "project-initiation"
    assert any("膜面针孔率" in item for item in draft["payload"]["risks"])


def test_agent_run_generates_material_comparison_draft():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "material-comparison",
            "instruction": "对比LLZO、LATP和PEO三种固态电解质，按电导率、空气稳定性和成本给出推荐。",
            "context": {"page": "材料性能对比"},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "comparison"
    assert body["drafts"][0]["type"] == "comparison"
    assert len(body["drafts"][0]["payload"]["matrix"]) >= 2
    assert body["drafts"][0]["payload"]["recommendation"]


def test_agent_run_uses_structured_multi_object_comparison_context():
    comparison = client.post(
        "/research/material-objects/compare",
        json={"object_ids": ["SMP-LLZO-2607-017", "SMP-NCM90-2607-031"]},
    ).json()
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "material-comparison",
            "instruction": "分析当前多对象对比结果并给出验证建议。",
            "context": {
                "material_comparison": {
                    "dimensions": comparison["dimensions"],
                    "objects": comparison["objects"],
                    "property_matrix": comparison["property_matrix"],
                    "recommendation": comparison["recommendation"],
                }
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "comparison"
    assert "2个研发对象" in body["answer"]
    assert body["material_comparison"]["object_count"] == 2
    assert body["drafts"][0]["payload"]["material_comparison"]["object_count"] == 2


def test_agent_run_generates_material_task_dispatch_decision():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "task-kanban",
            "instruction": "请对LLZO界面阻抗EIS复测执行材料研发任务调度研判。",
            "context": {
                "page": "材料研发任务看板",
                "task_dispatch": {
                    "task_id": "TSK-LLZO-2607-088",
                    "title": "LLZO界面阻抗EIS复测",
                    "phase": "性能验证",
                    "family": "固态电池 / 氧化物电解质",
                    "project_id": "MAT-P-2026-022",
                    "project_title": "固态电解质LLZO低温烧结路线",
                    "material_id": "MAT-LLZO-07",
                    "material_title": "LLZO固态电解质",
                    "owner": "测试中心",
                    "team": "电化学测试组",
                    "due": "07-15 18:00",
                    "lane": "testing",
                    "progress": 76,
                    "priority": "P0",
                    "dependencies": [{"label": "LLZO平行样6片", "status": "已入库"}],
                    "downstream": [{"label": "中试准入评审包", "status": "等待EIS"}],
                    "resource": {"code": "EIS-03", "label": "电化学工作站EIS-03", "slot": "07-14 14:00", "load": 92, "wait": "1.8天"},
                    "deliverable": "6片平行样EIS与拟合报告",
                    "acceptance": "25℃离子电导率≥0.6 mS/cm，CV≤5%",
                    "actual": "首测0.72 mS/cm，平行样等待设备",
                    "evidence_id": "TST-EIS-2607-118",
                    "evidence_status": "待补证",
                    "handoff": {"status": "排队"},
                    "blocked": True,
                    "blocker_progress": 33,
                    "blocker": {
                        "type": "设备排队",
                        "reason": "EIS-03负载92%，客户异常复测占用原时隙。",
                        "impact": "中试准入证据延迟1.8天",
                        "actions": [
                            {"label": "核对EIS-02跨设备偏差", "owner": "测试平台主管", "due": "07-13 16:00", "status": "执行中", "completed": True},
                            {"label": "确认夜间加急时隙", "owner": "设备管理员", "due": "07-13 17:00", "status": "待执行", "completed": False},
                            {"label": "更新里程碑关键路径", "owner": "项目经理", "due": "07-13 18:00", "status": "待执行", "completed": False},
                        ],
                    },
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "material_task_dispatch"
    assert body["tool_calls"][0]["name"] == "analyze_material_task"
    assert "阻塞重排" in body["answer"]
    draft = body["drafts"][0]
    assessment = draft["payload"]["task_assessment"]
    assert assessment["task_id"] == "TSK-LLZO-2607-088"
    assert assessment["resource_load"] == 92
    assert assessment["blocked"] is True
    assert assessment["decision"] == "阻塞重排"
    assert draft["payload"]["writeback_target"] == "task-kanban"
    assert any("确认夜间加急时隙" in item for item in draft["payload"]["next_actions"])


def test_agent_run_generates_material_budget_decision_from_forecast_gate_and_saving():
    budget_decision = {
        "budget_id": "BGT-LLZO-2026",
        "project_id": "MAT-P-2026-022",
        "project_title": "固态电解质LLZO低温烧结路线",
        "title": "LLZO低温烧结与薄片中试",
        "family": "固态电池 / 氧化物电解质",
        "material_id": "MAT-LLZO-07",
        "material_title": "LLZO固态电解质",
        "stage": "工艺放大",
        "next_gate": "中试准入",
        "owner": "郭博士 / 财务BP",
        "due": "07-16",
        "planned": 142,
        "spent": 82,
        "committed": 18,
        "occupied": 100,
        "forecast": 150,
        "effective_forecast": 150,
        "execution": 70,
        "confidence": 96,
        "evidence_readiness": 84,
        "evidence_id": "TST-EIS-2607-118",
        "evidence_status": "待补证",
        "gate_ready": False,
        "gate_requested": False,
        "gate": {
            "label": "中试准入",
            "tranche": 18,
            "readiness": 84,
            "threshold": 88,
            "requirements": [
                {"label": "薄片连续三批良率", "status": "已复核", "met": True},
                {"label": "EIS平行样CV≤5%", "status": "待补证", "met": False},
            ],
        },
        "drivers": [{"label": "高温炉外协追加", "impact": 8, "action": "验证备用炉温场"}],
        "selected_saving": {"label": "切换经验证备用炉", "amount": 6, "confidence": 82, "risk": "低"},
        "saving_adopted": False,
    }
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "budget",
            "instruction": "请对LLZO项目执行材料研发资金智能研判。",
            "context": {"page": "材料研发预算管理", "budget_decision": budget_decision},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "material_budget_decision"
    assert body["tool_calls"][0]["name"] == "analyze_material_budget"
    assert "冻结并纠偏" in body["answer"]
    assessment = body["drafts"][0]["payload"]["budget_assessment"]
    assert assessment["budget_id"] == "BGT-LLZO-2026"
    assert assessment["decision"] == "冻结并纠偏"
    assert body["drafts"][0]["payload"]["writeback_target"] == "budget"

    budget_decision["saving_adopted"] = True
    budget_decision["effective_forecast"] = 144
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "budget",
            "instruction": "请对LLZO项目执行材料研发资金智能研判。",
            "context": {"budget_decision": budget_decision},
        },
    )
    assert response.status_code == 200
    assert "执行降本方案" in response.json()["answer"]


def test_agent_run_generates_material_ai_workspace_decision_with_evidence_writeback():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "ai-assistant",
            "instruction": "请对Ta-LLZO V3.2薄片执行材料研发协同研判。",
            "context": {
                "material_ai_workspace": {
                    "object_code": "MAT-LLZO-042",
                    "title": "Ta-LLZO V3.2薄片",
                    "project_id": "BGT-LLZO-2026",
                    "family": "固态电解质",
                    "stage": "中试准入",
                    "owner": "周工",
                    "target": "离子电导率≥0.90 mS/cm / 厚度50μm",
                    "readiness": 84,
                    "evidence_id": "EVI-LLZO-118",
                    "evidence_status": "待复测",
                    "signals": [
                        {"label": "离子电导率", "value": "0.82 mS/cm", "limit": "≥0.90", "status": "偏离"},
                        {"label": "相对密度", "value": "97.6%", "limit": "≥97%", "status": "达标"},
                    ],
                    "intent_key": "gate",
                    "intent_label": "阶段门判定",
                    "tools": ["读取项目门禁", "核验证据成熟度", "生成放行草稿"],
                    "direct_decision": {
                        "verdict": "条件放行",
                        "confidence": 89,
                        "summary": "致密度已满足中试基线，但离子电导率仍需复测确认。",
                        "finding": "电导偏差集中在薄片界面。",
                        "risk": "直接放行会把界面阻抗风险传入中试装配。",
                        "action": "复测3片并补齐EIS温度扫描。",
                    },
                    "writeback_target": "stage-review",
                    "writeback_label": "材料阶段门评审",
                    "writeback_drafted": True,
                }
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "material_ai_workspace"
    assert "条件放行" in body["answer"]
    assert len(body["tool_calls"]) == 3
    draft = body["drafts"][0]["payload"]
    assert draft["workspace_assessment"]["object_code"] == "MAT-LLZO-042"
    assert draft["workspace_assessment"]["confidence"] == 89
    assert draft["writeback_target"] == "stage-review"
    assert draft["writeback_drafted"] is True
    assert any("离子电导率" in item for item in draft["findings"])
    assert any("待复测" in item for item in draft["risks"])


def test_agent_run_generates_report_draft_from_chat():
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "overview-workbench",
            "instruction": "根据当前总览工作台生成一份业务周报，包含高风险材料、AI处理和下周行动。",
            "context": {"page": "总览工作台", "metrics": ["在研材料 36", "高风险批次 5", "AI处理 128"]},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "report"
    assert body["drafts"][0]["type"] == "report"
    assert len(body["drafts"][0]["payload"]["sections"]) >= 3
    assert body["drafts"][0]["payload"]["chart_data"]


def test_agent_run_binds_answer_and_draft_to_current_research_object():
    research_object = {
        "id": "SMP-LLZO-2607-017",
        "entity_type": "sample",
        "type_label": "样品",
        "title": "LLZO低温烧结样品17",
        "family": "氧化物固态电解质",
        "stage": "离子电导率复测",
        "status": "待复核",
        "module_key": "sample-tracking",
    }
    response = client.post(
        "/assistant/runs",
        json={
            "module_key": "material-library",
            "instruction": "总结当前研发对象并给出下一步复核建议。",
            "context": {
                "page": "材料配方库",
                "research_object": research_object,
                "research_profile": {
                    "summary": {"evidence_count": 3, "completeness": 96},
                    "properties": [{"raw": "0.72mS/cm"}, {"raw": "相对密度96.4%"}],
                    "evidence": [{"id": "TST-EIS-2607-118"}],
                    "decision": {"headline": "LLZO样品存在1项待复核关注"},
                },
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    draft = body["drafts"][0]
    assert body["research_object"]["id"] == research_object["id"]
    assert research_object["title"] in body["answer"]
    assert "3条关联证据" in body["answer"]
    assert research_object["title"] in draft["title"]
    assert draft["payload"]["research_context"]["stage"] == research_object["stage"]
    assert draft["payload"]["research_profile_summary"]["completeness"] == 96
    assert body["recommended_links"][0]["module_key"] == research_object["module_key"]


def test_agent_draft_confirm_writes_confirmed_result_to_page_data():
    run_response = client.post(
        "/assistant/runs",
        json={
            "module_key": "task-kanban",
            "instruction": "根据当前项目生成下周研发排程，优先处理高风险批次。",
            "context": {"page": "材料研发任务看板"},
        },
    )
    draft_id = run_response.json()["drafts"][0]["draft_id"]

    confirm_response = client.post(f"/assistant/drafts/{draft_id}/confirm")

    assert confirm_response.status_code == 200
    body = confirm_response.json()
    assert body["status"] == "confirmed"
    assert body["draft"]["status"] == "confirmed"

    page_response = client.get("/workspace/modules/task-kanban/page-data")
    page = page_response.json()
    confirmed = page.get("agent_confirmed", [])
    assert any(item["draft_id"] == draft_id and item["type"] == "schedule" for item in confirmed)


def test_agent_draft_discard_keeps_page_data_unchanged():
    run_response = client.post(
        "/assistant/runs",
        json={
            "module_key": "overview-workbench",
            "instruction": "总结当前总览工作台的项目风险，但先不要写入。",
            "context": {"page": "总览工作台"},
        },
    )
    draft_id = run_response.json()["drafts"][0]["draft_id"]

    discard_response = client.post(f"/assistant/drafts/{draft_id}/discard")

    assert discard_response.status_code == 200
    body = discard_response.json()
    assert body["status"] == "discarded"
    assert body["draft"]["status"] == "discarded"

def test_search_page_keeps_facets_and_suggestions():
    path = "/research/materials/search"
    full = client.get(path, params={"q": "LLZO"}).json()
    assert full["total"] > 1
    for offset in (1, full["total"]):
        page = client.get(path, params={"q": "LLZO", "limit": 1, "offset": offset}).json()
        assert page == {**full, "results": full["results"][offset:offset + 1]}
    assert client.get(path, params={"offset": -1}).status_code == 422
