from app.operations import ai_fill_operation_values, build_operation_template
from app.material_profile import material_object_profile
from app.material_search import build_material_search_index
from app.repository import repository


def test_every_module_exposes_four_distinct_material_operation_flows():
    modules = repository.list_modules()
    template_ids: set[str] = set()

    for module in modules:
        template = build_operation_template(module)
        template_ids.add(template["template_id"])
        operations = template["operations"]
        field_signatures = []

        assert len(operations) == 4, module["key"]
        assert len({operation["key"] for operation in operations}) == 4, module["key"]
        assert len({operation["label"] for operation in operations}) == 4, module["key"]

        for operation in operations:
            fields = operation.get("fields") or template["fields"]
            field_signatures.append(tuple(field["key"] for field in fields))
            assert operation["description"], (module["key"], operation["key"])
            assert operation["ai_action_label"], (module["key"], operation["key"])
            assert operation["submit_label"], (module["key"], operation["key"])
            assert len(operation["ai_hints"]) == 3, (module["key"], operation["key"])
            assert len(fields) >= 6, (module["key"], operation["key"])

        assert len(field_signatures) == len(set(field_signatures)), module["key"]

    assert len(modules) == 63
    assert len(template_ids) >= 16


def test_project_management_pages_expose_page_specific_material_workflows():
    expected_labels = {
        "project-portfolio": ["组合入池", "价值评分", "资源调配", "退出复盘"],
        "project-initiation": ["需求立项", "路线评估", "专家评审", "立项决策"],
        "milestone-gantt": ["排程基线", "依赖调整", "延期纠偏", "基线发布"],
        "stage-review": ["评审包提交", "门禁评分", "整改闭环", "放行签审"],
        "task-kanban": ["任务创建", "依赖编排", "进度回填", "任务验收"],
        "risk-alert": ["风险登记", "预警规则", "处置计划", "风险关闭"],
        "budget": ["预算编制", "费用申请", "预算调整", "成本复核"],
    }
    signatures: set[tuple[str, ...]] = set()

    for module_key, labels in expected_labels.items():
        module = repository.get_module(module_key)
        assert module is not None
        template = build_operation_template(module)
        actual_labels = [operation["label"] for operation in template["operations"]]
        signatures.add(tuple(actual_labels))

        assert actual_labels == labels
        assert template["template_id"] == f"{module_key}-entry"

    assert len(signatures) == len(expected_labels)

    initiation = build_operation_template(repository.get_module("project-initiation"))
    route_fields = {
        field["key"]
        for operation in initiation["operations"]
        if operation["key"] == "route_assessment"
        for field in operation["fields"]
    }
    assert {"candidate_materials", "comparison_dimensions", "threshold_conditions"} <= route_fields

    budget = build_operation_template(repository.get_module("budget"))
    plan_fields = {
        field["key"]
        for operation in budget["operations"]
        if operation["key"] == "budget_plan"
        for field in operation["fields"]
    }
    assert {"budget_total", "material_cost", "equipment_cost", "external_test_cost"} <= plan_fields


def test_performance_test_management_exposes_result_retest_and_report_workflows():
    module = repository.get_module("property-tests")
    assert module is not None

    template = build_operation_template(module)
    operations = {operation["key"]: operation for operation in template["operations"]}

    assert template["template_id"] == "test-analysis-entry"
    assert list(operations) == ["test_submit", "result_import", "retest_request", "report_summary"]
    assert {field["key"] for field in operations["retest_request"]["fields"]} >= {
        "sample_code",
        "test_type",
        "original_result",
        "retest_reason",
        "retest_scope",
        "due_date",
    }


def test_knowledge_and_industry_pages_use_domain_specific_workflows():
    expected_labels = {
        "literature": ["文献检索", "证据提取", "假设关联", "引用归档"],
        "patent-risk": ["专利检索", "权利要求对比", "FTO评估", "规避路线"],
        "standards": ["标准入库", "条款映射", "符合性校验", "变更提醒"],
        "knowledge-graph": ["实体抽取", "关系校验", "图谱发布", "冲突治理"],
        "achievement": ["成果登记", "证据组卷", "价值评审", "归档发布"],
        "customer-samples": ["需求登记", "样品方案", "交付跟踪", "客户反馈"],
        "competitor": ["竞品建档", "样品对标", "差距分析", "路线建议"],
        "cost-supply": ["BOM核算", "供应评估", "替代料验证", "降本决策"],
        "carbon-footprint": ["边界设定", "因子录入", "足迹核算", "减排方案"],
    }
    signatures: set[tuple[str, ...]] = set()

    for module_key, labels in expected_labels.items():
        module = repository.get_module(module_key)
        assert module is not None
        template = build_operation_template(module)
        actual_labels = [operation["label"] for operation in template["operations"]]
        signatures.add(tuple(actual_labels))

        assert actual_labels == labels
        assert template["template_id"] == f"{module_key}-entry"

    assert len(signatures) == len(expected_labels)

    patent = build_operation_template(repository.get_module("patent-risk"))
    claim_fields = {
        field["key"]
        for operation in patent["operations"]
        if operation["key"] == "claim_compare"
        for field in operation["fields"]
    }
    assert {"patent_number", "claim_scope", "competing_route", "comparison_dimensions"} <= claim_fields

    carbon = build_operation_template(repository.get_module("carbon-footprint"))
    factor_fields = {
        field["key"]
        for operation in carbon["operations"]
        if operation["key"] == "factor_entry"
        for field in operation["fields"]
    }
    assert {"emission_factor", "energy_mix", "data_source", "evidence_refs"} <= factor_fields


def test_ai_fill_matches_selected_operation_schema_across_every_module():
    for module in repository.list_modules():
        template = build_operation_template(module)

        for operation in template["operations"]:
            fields = operation.get("fields") or template["fields"]
            field_keys = {field["key"] for field in fields}
            values = ai_fill_operation_values(
                module,
                template,
                operation["key"],
                "根据当前研发对象和页面指标智能填写",
                {},
                {},
            )

            assert set(values) == field_keys, (module["key"], operation["key"])
            for field in fields:
                value = values[field["key"]]
                if field.get("required"):
                    assert str(value or "").strip(), (module["key"], operation["key"], field["key"])
                if field.get("type") == "select" and value:
                    assert value in field.get("options", []), (
                        module["key"],
                        operation["key"],
                        field["key"],
                        value,
                    )


def test_every_material_object_action_targets_a_valid_operation_flow():
    for entity in build_material_search_index():
        profile = material_object_profile(entity["id"])
        assert profile is not None
        assert len(profile["actions"]) == 4

        for action in profile["actions"]:
            module = repository.get_module(action["module_key"])
            assert module is not None, (entity["id"], action)
            template = build_operation_template(module)
            operation_keys = {item["key"] for item in template["operations"]}
            assert action["operation_key"] in operation_keys, (entity["id"], action)
            assert action["label"] and entity["title"] in action["instruction"]
