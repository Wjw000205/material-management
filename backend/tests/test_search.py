from app.material_search import search_material_entities


def test_filtered_search_counts_other_types_and_matches_multiple_fields():
    items = [
        {"id": "p", "entity_type": "project", "title": "LLZO", "family": "陶瓷"},
        {"id": "b", "entity_type": "sample", "title": "LLZO", "family": "陶瓷"},
        {"id": "a", "entity_type": "sample", "title": "LLZO", "family": "陶瓷"},
    ]
    page = search_material_entities("ＬＬＺＯ 陶瓷", "sample", 1, entities=items)
    assert page["total"] == 2
    assert page["results"][0]["id"] == "a"
    assert page["results"][0]["matched_fields"] == ["名称", "材料体系"]
    counts = {facet["key"]: facet["count"] for facet in page["facets"]}
    assert (counts["all"], counts["project"], counts["sample"]) == (3, 1, 2)
    for key in ("results", "total", "facets"):
        assert search_material_entities("---", entities=items)[key] == search_material_entities(entities=items)[key]
