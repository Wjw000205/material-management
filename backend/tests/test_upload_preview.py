from app.upload_service import prepare_material_upload


def preview(rows):
    content = ("time,value\n" + "\n".join(rows)).encode()
    return prepare_material_upload("series.csv", "text/csv", content, {})


def test_missing_markers_preserve_numeric_series_and_raw_cells():
    result = preview(["1,NA", "2,0", "3, n/A ", "4,NULL", "5,4"])
    column = result["columns"][1]
    assert column["type"] == "number"
    assert column["non_empty"] == 5
    assert column["statistics"] == dict(count=2, missing_count=3, min=0, max=4, mean=2)
    assert result["chart"]["series"][0]["values"] == [None, 0, None, None, 4]
    assert result["preview"][2]["value"] == " n/A "


def test_all_missing_and_mostly_text_columns_stay_text():
    assert preview(["1,null", "2,", "3,NA"])["columns"][1]["type"] == "text"
    assert preview(["1,dry", "2,wet", "3,2", "4,NA"])["columns"][1]["type"] == "text"


def test_unsampled_missing_numeric_x_breaks_every_series():
    rows = [f"{i},{i},{i + 1}" for i in range(61)]
    rows[1] = ",1,2"
    content = ("time,x,y\n" + "\n".join(rows)).encode()
    chart = prepare_material_upload("run.csv", "text/csv", content, {})["chart"]
    assert chart["x_type"] == "number"
    assert chart["x_values"][:3] == [0, 2, 4]
    assert len(chart["series"]) == 2
    for series in chart["series"]:
        assert series["break_before"][:3] == [False, True, False]


def test_category_axis_preserves_continuity_when_labels_are_text():
    chart = preview([f"batch-{i},{i}" for i in range(61)])["chart"]
    assert chart["x_type"] == "category"
    assert not any(chart["series"][0]["break_before"])
