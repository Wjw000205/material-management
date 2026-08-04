from app.tools import autofill_project, compare_materials, route_material_intent


def test_autofill_project_extracts_material_research_fields():
    result = autofill_project(
        "帮我建立高镍三元正极材料项目，目标是提升循环寿命到1500圈，"
        "同时把钴含量降到5%以内，需要安排扣电测试和热稳定性测试。"
    )

    assert result["material_family"] == "高镍三元正极材料"
    assert "循环寿命" in result["target_properties"]
    assert "扣电测试" in result["recommended_experiments"]
    assert result["risk_flags"]


def test_compare_materials_scores_candidates_for_new_material_targets():
    result = compare_materials(
        [
            {"name": "NCM811-A", "energy_density": 275, "cycle_life": 950, "cost": 68, "carbon": 42},
            {"name": "磷酸铁锂-LFP", "energy_density": 180, "cycle_life": 2300, "cost": 31, "carbon": 25},
        ],
        {"energy_density": 0.35, "cycle_life": 0.35, "cost": 0.2, "carbon": 0.1},
    )

    assert result["best"]["name"] == "磷酸铁锂-LFP"
    assert result["matrix"][0]["score"] != result["matrix"][1]["score"]
    assert "cycle_life" in result["criteria"]


def test_route_material_intent_selects_tool_and_returns_structured_payload():
    response = route_material_intent(
        "请对比固态电解质LLZO和硫化物电解质，重点看离子电导率、空气稳定性和成本。"
    )

    assert response["tool"] == "compare_materials"
    assert response["tool_calls"][0]["name"] == "compare_materials"
    assert "材料对比" in response["answer"]


def test_autofill_project_identifies_graphene_thermal_composite():
    result = autofill_project("帮我填写一个石墨烯导热复合材料研发项目表单，目标导热系数大于8W/mK。")

    assert result["material_family"] == "石墨烯导热复合材料"
    assert "导热系数" in result["target_properties"]
    assert "导热系数测试" in result["recommended_experiments"]
