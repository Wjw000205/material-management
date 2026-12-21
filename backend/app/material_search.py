from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import Any

from .catalog import MATERIALS, PROJECTS


TYPE_LABELS = {
    "material": "材料体系",
    "formula": "配方版本",
    "project": "研发项目",
    "sample": "样品",
    "batch": "批次",
    "characterization": "结构表征",
    "test": "性能测试",
}

TYPE_ORDER = {key: index for index, key in enumerate(TYPE_LABELS)}

SCOPE_SUGGESTIONS = {
    "all": ["LLZO", "高镍正极", "石墨烯复合", "中试批次", "导热测试"],
    "project": ["高镍低钴", "石墨烯导热", "LLZO低温烧结"],
    "material": ["LLZO", "高镍正极", "氮化铝陶瓷", "聚合物电解质", "单原子催化剂"],
    "formula": ["3Li助烧", "NCM90包覆", "石墨烯/PI", "PEO-LiTFSI"],
    "sample": ["LLZO低温烧结样品", "NCM90包覆样品", "氮化铝粉体", "PEO复合电解质"],
    "batch": ["LLZO烧结批次", "NCM90包覆批次", "氮化铝中试", "温变批次"],
    "characterization": ["LLZO XRD", "NCM90 TEM", "石墨烯截面SEM", "AlN晶相"],
    "test": ["EIS阻抗", "DSC/TGA", "导热测试", "高温循环"],
}

PROPERTY_LABELS = {
    "energy_density": ("能量密度", "Wh/kg"),
    "cycle_life": ("循环寿命", "圈"),
    "cost": ("成本指数", ""),
    "carbon": ("碳排指数", ""),
    "ionic_conductivity": ("离子电导率", "mS/cm"),
    "air_stability": ("空气稳定性", "%"),
    "thermal_conductivity": ("导热系数", "W/mK"),
    "insulation": ("绝缘指数", "%"),
    "glass_transition": ("玻璃化温度", "C"),
    "tensile_strength": ("拉伸强度", "MPa"),
    "density": ("密度", "g/cm3"),
    "conversion": ("转化率", "%"),
    "selectivity": ("选择性", "%"),
    "cycle_stability": ("循环稳定性", "%"),
}

MATERIAL_META = {
    "NCM811-A": ("MAT-NCM-811-A", "小试验证", "循环优化", "battery-materials"),
    "磷酸铁锂-LFP": ("MAT-LFP-2300", "客户验证", "稳定", "battery-materials"),
    "LLZO固态电解质": ("MAT-LLZO-07", "工艺放大", "晶相复核", "material-library"),
    "硫化物固态电解质": ("MAT-LPS-52", "配方筛选", "安全关注", "material-library"),
    "石墨烯导热复合材料": ("MAT-GR-TC-86", "小试验证", "界面优化", "composite"),
    "LATP固态电解质": ("MAT-LATP-045", "配方筛选", "在研", "material-library"),
    "PEO-LiTFSI聚合物电解质": ("MAT-PEO-012", "概念验证", "低温验证", "polymer"),
    "氮化铝导热陶瓷": ("MAT-ALN-170", "中试放大", "批次验证", "ceramic"),
    "聚酰亚胺耐高温薄膜": ("MAT-PI-360", "小试验证", "性能达标", "polymer"),
    "纳米二氧化硅气凝胶": ("MAT-SIO2-018", "配方筛选", "密度优化", "nanomaterial"),
    "Co-N-C单原子催化剂": ("MAT-CONC-094", "循环验证", "活性复核", "catalyst"),
}

FORMULA_ENTITIES = [
    {
        "id": "FRM-LLZO-3LI-V4",
        "title": "LLZO-3Li助烧配方V4",
        "family": "氧化物固态电解质",
        "stage": "配方冻结",
        "status": "版本已冻结",
        "description": "LLZO基体采用3Li助烧体系，绑定低温烧结批次B04和样品17。",
        "metrics": ["Li:La:Zr=7:3:2", "助烧剂3Li", "固含量68%"],
        "module_key": "material-library",
        "keywords": ["LLZO", "3Li", "助烧", "配方V4", "低温烧结"],
    },
    {
        "id": "FRM-NCM90-BZR-V3",
        "title": "NCM90硼锆梯度包覆配方V3",
        "family": "高镍正极",
        "stage": "包覆配方验证",
        "status": "小试验证",
        "description": "NCM90基体采用硼锆复合梯度包覆，绑定批次C11和高温循环样品31。",
        "metrics": ["Ni:Co:Mn=90:5:5", "B/Zr复合包覆", "包覆量1.2wt%"],
        "module_key": "material-library",
        "keywords": ["NCM90", "高镍正极", "硼锆", "梯度包覆", "配方V3"],
    },
    {
        "id": "FRM-GRPI-TC-V6",
        "title": "石墨烯/PI绝缘导热配方V6",
        "family": "导热复合材料",
        "stage": "配方定版",
        "status": "性能达标",
        "description": "石墨烯填料与PI基体协同设计，绑定三辊分散批次A08。",
        "metrics": ["石墨烯12wt%", "PI基体", "分散剂0.8wt%"],
        "module_key": "material-library",
        "keywords": ["石墨烯", "PI", "绝缘导热", "分散", "配方V6"],
    },
    {
        "id": "FRM-ALN-LOWO2-F2",
        "title": "AlN低氧烧结配方F2",
        "family": "功能陶瓷",
        "stage": "中试配方冻结",
        "status": "批次验证",
        "description": "低氧AlN粉体与复合烧结助剂体系，绑定中试批次P03。",
        "metrics": ["AlN 96wt%", "Y2O3 3wt%", "CaO 1wt%"],
        "module_key": "material-library",
        "keywords": ["AlN", "氮化铝", "低氧", "烧结助剂", "配方F2"],
    },
    {
        "id": "FRM-PEO-LITFSI-N8",
        "title": "PEO-LiTFSI纳米增强配方N8",
        "family": "聚合物电解质",
        "stage": "温变配方验证",
        "status": "低温关注",
        "description": "PEO-LiTFSI体系加入纳米填料，绑定温变批次T06。",
        "metrics": ["EO:Li=16:1", "纳米填料8wt%", "LiTFSI"],
        "module_key": "material-library",
        "keywords": ["PEO", "LiTFSI", "纳米填料", "聚合物电解质", "配方N8"],
    },
    {
        "id": "FRM-CONC-SA-V2",
        "title": "Co-N-C单原子位点配方V2",
        "family": "催化材料",
        "stage": "活性配方复核",
        "status": "循环验证",
        "description": "Co单原子与氮配位碳载体体系，绑定活性复测样品04。",
        "metrics": ["Co 0.8wt%", "N配位", "碳载体"],
        "module_key": "material-library",
        "keywords": ["Co-N-C", "单原子", "氮配位", "碳载体", "配方V2"],
    },
]

SAMPLE_ENTITIES = [
    {
        "id": "SMP-LLZO-2607-017",
        "title": "LLZO低温烧结样品17",
        "family": "氧化物固态电解质",
        "stage": "离子电导率复测",
        "status": "待复核",
        "description": "3Li助烧体系，关联低温烧结路线与晶界阻抗测试。",
        "metrics": ["0.72mS/cm", "相对密度96.4%", "批次B04"],
        "module_key": "sample-tracking",
        "keywords": ["LLZO", "固态电解质", "烧结", "EIS", "陶瓷"],
    },
    {
        "id": "SMP-NCM90-2607-031",
        "title": "NCM90梯度包覆正极样品31",
        "family": "高镍正极",
        "stage": "扣电循环",
        "status": "测试中",
        "description": "硼锆复合包覆，高温循环与气体析出联合验证。",
        "metrics": ["首效91.6%", "容量221mAh/g", "45C循环"],
        "module_key": "sample-tracking",
        "keywords": ["NCM", "高镍", "正极", "包覆", "扣电"],
    },
    {
        "id": "SMP-GRPI-2607-008",
        "title": "石墨烯/PI导热膜样品08",
        "family": "导热复合材料",
        "stage": "界面验证",
        "status": "性能达标",
        "description": "绝缘导热薄膜，关联分散工艺与界面改性方案。",
        "metrics": ["8.9W/mK", "绝缘强度92%", "膜厚48um"],
        "module_key": "sample-tracking",
        "keywords": ["石墨烯", "PI", "复合材料", "导热", "薄膜"],
    },
    {
        "id": "SMP-ALN-2607-012",
        "title": "氮化铝低氧粉体样品12",
        "family": "功能陶瓷",
        "stage": "烧结验证",
        "status": "晶相达标",
        "description": "低氧含量粉体，关联流延成型和无压烧结窗口。",
        "metrics": ["氧含量0.72%", "导热168W/mK", "孔隙率1.8%"],
        "module_key": "sample-tracking",
        "keywords": ["AlN", "氮化铝", "陶瓷", "粉体", "烧结"],
    },
    {
        "id": "SMP-PEO-2607-006",
        "title": "PEO-LiTFSI复合电解质样品06",
        "family": "聚合物电解质",
        "stage": "温变测试",
        "status": "低温关注",
        "description": "纳米填料增强聚合物电解质，跟踪室温电导率和界面稳定性。",
        "metrics": ["0.14mS/cm", "拉伸18MPa", "窗口-10~80C"],
        "module_key": "sample-tracking",
        "keywords": ["PEO", "LiTFSI", "聚合物", "电解质", "温变"],
    },
    {
        "id": "SMP-CONC-2607-004",
        "title": "Co-N-C单原子催化剂样品04",
        "family": "催化材料",
        "stage": "活性复测",
        "status": "循环验证",
        "description": "氮配位单原子位点，关联活性、选择性和循环稳定测试。",
        "metrics": ["转化率94%", "选择性89%", "循环20次"],
        "module_key": "sample-tracking",
        "keywords": ["Co-N-C", "催化剂", "单原子", "活性", "选择性"],
    },
]

BATCH_ENTITIES = [
    {
        "id": "BAT-LLZO-2607-B04",
        "title": "LLZO低温烧结批次B04",
        "family": "氧化物固态电解质",
        "stage": "工艺放大",
        "status": "晶相复核",
        "description": "1150C保温4h，跟踪锂挥发、相对密度和晶界阻抗。",
        "metrics": ["12个样品", "良率83%", "偏差2项"],
        "module_key": "batch-records",
        "keywords": ["LLZO", "烧结", "批次", "工艺放大", "B04"],
    },
    {
        "id": "BAT-NCM90-2607-C11",
        "title": "NCM90复合包覆批次C11",
        "family": "高镍正极",
        "stage": "小试验证",
        "status": "循环测试中",
        "description": "湿法包覆与二次烧结批次，关联气体析出异常。",
        "metrics": ["24个样品", "首效91.2%", "风险1项"],
        "module_key": "batch-records",
        "keywords": ["NCM90", "高镍", "包覆", "正极", "C11"],
    },
    {
        "id": "BAT-GRPI-2607-A08",
        "title": "石墨烯/PI分散批次A08",
        "family": "导热复合材料",
        "stage": "配方筛选",
        "status": "数据完整",
        "description": "三辊分散工艺批次，记录粘度、团聚和膜厚均匀性。",
        "metrics": ["分散指数0.18", "膜厚CV2.6%", "良率91%"],
        "module_key": "batch-records",
        "keywords": ["石墨烯", "PI", "分散", "批次", "A08"],
    },
    {
        "id": "PILOT-ALN-2606-P03",
        "title": "氮化铝基板中试批次P03",
        "family": "功能陶瓷",
        "stage": "中试放大",
        "status": "待客户验证",
        "description": "公斤级粉体与流延基板中试，跟踪翘曲和导热一致性。",
        "metrics": ["批量18kg", "良率79%", "交付7月18日"],
        "module_key": "pilot-batches",
        "keywords": ["氮化铝", "AlN", "中试", "基板", "P03"],
    },
    {
        "id": "BAT-PEO-2607-T06",
        "title": "PEO复合电解质温变批次T06",
        "family": "聚合物电解质",
        "stage": "可靠性验证",
        "status": "待复测",
        "description": "温变循环后的离子电导与力学保持率复测批次。",
        "metrics": ["8个样品", "保持率86%", "复测2项"],
        "module_key": "batch-records",
        "keywords": ["PEO", "聚合物电解质", "温变", "可靠性", "T06"],
    },
]

CHARACTERIZATION_ENTITIES = [
    {
        "id": "CHR-XRD-LLZO-034",
        "title": "LLZO低温烧结XRD/Rietveld表征034",
        "family": "氧化物固态电解质",
        "stage": "晶相与致密度复核",
        "status": "待复核",
        "description": "关联配方V4、样品17与批次B04，核对主相、相对密度和晶粒状态。",
        "metrics": ["主相96.1%", "相对密度96.4%", "晶粒4.8um"],
        "module_key": "characterization",
        "keywords": ["LLZO", "XRD", "Rietveld", "晶相", "致密度", "晶粒"],
    },
    {
        "id": "CHR-TEM-NCM90-061",
        "title": "NCM90梯度包覆TEM表征061",
        "family": "高镍正极",
        "stage": "包覆界面判读",
        "status": "风险关注",
        "description": "关联硼锆包覆配方V3、样品31与批次C11，检查包覆连续性和微裂纹。",
        "metrics": ["包覆层8nm", "覆盖率94%", "微裂纹2处"],
        "module_key": "characterization",
        "keywords": ["NCM90", "TEM", "包覆层", "微裂纹", "界面"],
    },
    {
        "id": "CHR-SEM-GRPI-028",
        "title": "石墨烯/PI截面SEM表征028",
        "family": "导热复合材料",
        "stage": "界面与分散判读",
        "status": "已完成",
        "description": "关联导热配方V6和分散批次A08，检查填料团聚、膜厚与界面孔隙。",
        "metrics": ["膜厚48um", "团聚面积1.6%", "界面孔隙0.9%"],
        "module_key": "characterization",
        "keywords": ["石墨烯", "PI", "SEM", "团聚", "界面孔隙", "膜厚"],
    },
    {
        "id": "CHR-XRD-ALN-052",
        "title": "AlN低氧粉体XRD/SEM表征052",
        "family": "功能陶瓷",
        "stage": "晶相与孔隙判读",
        "status": "晶相达标",
        "description": "关联低氧配方F2、粉体样品12与中试批次P03。",
        "metrics": ["主相AlN 98.8%", "孔隙率1.8%", "晶粒4.2um"],
        "module_key": "characterization",
        "keywords": ["AlN", "氮化铝", "XRD", "SEM", "晶相", "孔隙率"],
    },
    {
        "id": "CHR-DSC-PEO-019",
        "title": "PEO-LiTFSI结晶与界面表征019",
        "family": "聚合物电解质",
        "stage": "温变结构复核",
        "status": "待复测",
        "description": "关联纳米增强配方N8和温变批次T06，跟踪结晶度与界面均匀性。",
        "metrics": ["结晶度31%", "Tm58C", "界面均匀性89%"],
        "module_key": "characterization",
        "keywords": ["PEO", "LiTFSI", "DSC", "结晶度", "界面", "温变"],
    },
    {
        "id": "CHR-STEM-CONC-014",
        "title": "Co-N-C原子分散HAADF-STEM表征014",
        "family": "催化材料",
        "stage": "活性位点复核",
        "status": "循环验证",
        "description": "关联单原子配方V2和活性样品04，检查Co位点分散与氮配位环境。",
        "metrics": ["单原子分散93%", "Co-N4占比88%", "团簇2处"],
        "module_key": "characterization",
        "keywords": ["Co-N-C", "HAADF-STEM", "单原子", "Co-N4", "分散"],
    },
]

TEST_ENTITIES = [
    {
        "id": "TST-EIS-2607-118",
        "title": "LLZO晶界阻抗EIS测试118",
        "family": "氧化物固态电解质",
        "stage": "复测队列",
        "status": "待判读",
        "description": "关联样品SMP-LLZO-2607-017与烧结批次B04。",
        "metrics": ["0.72mS/cm", "25C", "证据等级B"],
        "module_key": "electrochemical",
        "keywords": ["LLZO", "EIS", "阻抗", "电导率", "复测"],
    },
    {
        "id": "TST-DSC-2607-042",
        "title": "聚酰亚胺薄膜DSC/TGA测试42",
        "family": "高分子薄膜",
        "stage": "热学判读",
        "status": "已完成",
        "description": "玻璃化转变、热分解温度与高温残重联合判读。",
        "metrics": ["Tg360C", "Td5% 528C", "残重62%"],
        "module_key": "thermal",
        "keywords": ["PI", "聚酰亚胺", "DSC", "TGA", "热学"],
    },
    {
        "id": "TST-LFA-2607-027",
        "title": "氮化铝基板激光导热测试27",
        "family": "功能陶瓷",
        "stage": "批间对比",
        "status": "性能达标",
        "description": "中试批次P03导热率与离散度测试。",
        "metrics": ["168W/mK", "批间差3.1%", "样品12片"],
        "module_key": "thermal",
        "keywords": ["AlN", "氮化铝", "导热", "LFA", "中试"],
    },
    {
        "id": "TST-CYCLE-2607-203",
        "title": "NCM90高温循环测试203",
        "family": "高镍正极",
        "stage": "循环验证",
        "status": "风险关注",
        "description": "45C循环与气体析出同步跟踪，关联包覆批次C11。",
        "metrics": ["300圈保持88%", "首效91.2%", "气体风险1项"],
        "module_key": "electrochemical",
        "keywords": ["NCM90", "高镍", "循环", "45C", "气体析出"],
    },
]


def _normalize(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    return re.sub(r"[\s\-_/,.，。:：;；()（）]+", "", text)


def _material_metrics(material: dict[str, Any]) -> list[str]:
    metrics: list[str] = []
    for key, value in material.items():
        if key in {"name", "family"} or key not in PROPERTY_LABELS:
            continue
        label, unit = PROPERTY_LABELS[key]
        metrics.append(f"{label}{value}{unit}")
    return metrics


def _material_entities() -> list[dict[str, Any]]:
    entities: list[dict[str, Any]] = []
    for index, material in enumerate(MATERIALS):
        entity_id, stage, status, module_key = MATERIAL_META.get(
            material["name"],
            (f"MAT-{index + 1:03d}", "配方筛选", "在研", "material-library"),
        )
        metrics = _material_metrics(material)
        entities.append(
            {
                "id": entity_id,
                "entity_type": "material",
                "type_label": TYPE_LABELS["material"],
                "title": material["name"],
                "family": material["family"],
                "stage": stage,
                "status": status,
                "description": f"{material['family']}研发体系，关联配方、样品、工艺与性能证据。",
                "metrics": metrics,
                "module_key": module_key,
                "keywords": [material["family"], *metrics],
                "priority": 125 - index,
            }
        )
    return entities


def _project_entities() -> list[dict[str, Any]]:
    return [
        {
            "id": project["id"],
            "entity_type": "project",
            "type_label": TYPE_LABELS["project"],
            "title": project["name"],
            "family": project["family"],
            "stage": project["stage"],
            "status": f"进度{project['progress']}%",
            "description": project["target"],
            "metrics": [f"负责人{project['owner']}", f"进度{project['progress']}%", project["risk"]],
            "module_key": "project-portfolio",
            "keywords": [project["target"], project["risk"], project["owner"]],
            "priority": 90 - index,
        }
        for index, project in enumerate(PROJECTS)
    ]


def _typed_entities(items: list[dict[str, Any]], entity_type: str, priority: int) -> list[dict[str, Any]]:
    return [
        {
            **item,
            "entity_type": entity_type,
            "type_label": TYPE_LABELS[entity_type],
            "priority": priority - index,
        }
        for index, item in enumerate(items)
    ]


def build_material_search_index() -> list[dict[str, Any]]:
    return [
        *_material_entities(),
        *_typed_entities(FORMULA_ENTITIES, "formula", 95),
        *_project_entities(),
        *_typed_entities(SAMPLE_ENTITIES, "sample", 80),
        *_typed_entities(BATCH_ENTITIES, "batch", 70),
        *_typed_entities(CHARACTERIZATION_ENTITIES, "characterization", 65),
        *_typed_entities(TEST_ENTITIES, "test", 60),
    ]


def _entity_fields(entity: dict[str, Any]) -> dict[str, str]:
    return {
        "编号": str(entity.get("id", "")),
        "名称": str(entity.get("title", "")),
        "材料体系": str(entity.get("family", "")),
        "研发阶段": str(entity.get("stage", "")),
        "状态": str(entity.get("status", "")),
        "说明": str(entity.get("description", "")),
        "指标": " ".join(str(item) for item in entity.get("metrics", [])),
        "关键词": " ".join(str(item) for item in entity.get("keywords", [])),
    }


def _match_entity(entity: dict[str, Any], query: str) -> tuple[int, list[str]] | None:
    if not query:
        return int(entity.get("priority", 0)), []

    fields = _entity_fields(entity)
    normalized_query = _normalize(query)
    tokens = [_normalize(token) for token in re.split(r"\s+", query.strip()) if _normalize(token)]
    if not tokens:
        tokens = [normalized_query]

    normalized_fields = {label: _normalize(value) for label, value in fields.items()}
    haystack = "".join(normalized_fields.values())
    if any(token not in haystack for token in tokens):
        return None

    matched_fields = [
        label for label, value in normalized_fields.items() if any(token in value for token in tokens)
    ]
    score = int(entity.get("priority", 0))
    title = normalized_fields["名称"]
    entity_id = normalized_fields["编号"]
    family = normalized_fields["材料体系"]
    if normalized_query == title:
        score += 180
    elif title.startswith(normalized_query):
        score += 120
    elif normalized_query in title:
        score += 90
    if normalized_query == entity_id:
        score += 160
    elif normalized_query in entity_id:
        score += 80
    if normalized_query in family:
        score += 65
    score += len(matched_fields) * 8
    return score, matched_fields


def search_material_entities(query="", scope="all", limit=24, *, offset=0, entities=None, demo=True):
    if scope != "all" and scope not in TYPE_LABELS:
        raise ValueError(f"Unsupported material search scope: {scope}")

    matched: list[dict[str, Any]] = []
    for entity in (build_material_search_index() if entities is None else entities):
        match = _match_entity(entity, query)
        if match is None:
            continue
        score, matched_fields = match
        matched.append({**entity, "score": score, "matched_fields": matched_fields})

    facets = Counter(item["entity_type"] for item in matched)
    scoped = matched if scope == "all" else [item for item in matched if item["entity_type"] == scope]
    scoped.sort(key=lambda item: (-item["score"], TYPE_ORDER[item["entity_type"]], item["title"], item["id"]))

    results = []
    for item in scoped[offset:offset + limit]:
        results.append({key: value for key, value in item.items() if key not in {"keywords", "priority"}})

    facet_items = [
        {"key": "all", "label": "全部", "count": len(matched)},
        *[
            {"key": key, "label": label, "count": facets.get(key, 0)}
            for key, label in TYPE_LABELS.items()
        ],
    ]

    suggestions = SCOPE_SUGGESTIONS.get(scope, SCOPE_SUGGESTIONS["all"]) if demo else []
    if query and scoped:
        suggestions = list(dict.fromkeys([scoped[0]["family"], scoped[0]["title"], *suggestions]))[:5]

    return {
        "query": query,
        "scope": scope,
        "total": len(scoped),
        "facets": facet_items,
        "results": results,
        "suggestions": suggestions,
    }
