from __future__ import annotations

import ast
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
MODULE_JS = ROOT / "frontend" / "src" / "data" / "modules.js"
SCREENSHOT_DIR = ROOT / "artifacts" / "screenshots"
OUTPUT_DIR = ROOT / "artifacts" / "docs"
OUTPUT_DOCX = OUTPUT_DIR / "新材料研发项目智能管理系统软件著作权申请说明书.docx"
LOGIN_SCREENSHOT = SCREENSHOT_DIR / "00-login.png"


def parse_modules() -> list[dict[str, str]]:
    rows = []
    row_pattern = re.compile(r"^\s*(\['.*'\]),?\s*$")
    for line in MODULE_JS.read_text(encoding="utf-8").splitlines():
        match = row_pattern.match(line)
        if not match:
            continue
        row = ast.literal_eval(match.group(1))
        rows.append(
            {
                "key": row[0],
                "title": row[1],
                "category": row[2],
                "focus": row[3],
                "metric_1": row[4],
                "metric_2": row[5],
                "metric_3": row[6],
                "index": len(rows) + 1,
            }
        )
    return rows


def set_run_font(run, size=11, bold=False, color="000000", font="Microsoft YaHei"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run._element.rPr.rFonts.set(qn("w:ascii"), font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font)


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def style_table(table, header_fill="E8EEF5", font_size=9.2):
    table.style = "Table Grid"
    table.autofit = False
    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0
                for run in paragraph.runs:
                    set_run_font(run, font_size, bold=row_index == 0)
            if row_index == 0:
                set_cell_shading(cell, header_fill)


def add_paragraph(doc, text: str, size=10.5, bold=False, color="000000", style=None):
    paragraph = doc.add_paragraph(style=style)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.line_spacing = 1.15
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)
    return paragraph


def add_heading(doc, text: str, level=1):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(8 if level == 1 else 4)
    paragraph.paragraph_format.space_after = Pt(5)
    run = paragraph.add_run(text)
    if level == 1:
        set_run_font(run, size=16, bold=True, color="1F4D78")
    elif level == 2:
        set_run_font(run, size=13, bold=True, color="2E74B5")
    else:
        set_run_font(run, size=11.5, bold=True, color="1F4D78")
    return paragraph


def add_footer(section):
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("新材料研发项目智能管理系统 V1.0  软件说明书")
    set_run_font(run, size=9, color="666666")


def setup_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)
    add_footer(section)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal.font.size = Pt(10.5)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.15
    return doc


def add_cover(doc: Document, module_count: int):
    doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("新材料研发项目智能管理系统\n软件著作权申请说明书")
    set_run_font(run, size=22, bold=True, color="0B2545")

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("版本号：V1.0    文档类型：用户操作手册 / 软件说明书")
    set_run_font(run, size=12, color="4B5563")

    doc.add_paragraph()
    table = doc.add_table(rows=6, cols=2)
    table.columns[0].width = Inches(1.7)
    table.columns[1].width = Inches(4.8)
    data = [
        ("软件名称", "新材料研发项目智能管理系统"),
        ("软件简称", "新材料研发智能管理系统"),
        ("技术架构", "Python FastAPI 后端 + Vue3 + Element Plus 前端 + AI 工具调用接口"),
        ("应用领域", "新材料研发项目、配方、实验、表征、测试、工艺放大与知识产权管理"),
        ("文档用途", "用于软件著作权申请文档鉴别材料和系统功能说明"),
        ("截图范围", f"登录页 + {module_count} 个新材料研发业务页面，覆盖 AI 表单填报、材料对比、配方优化等功能"),
    ]
    for row, pair in zip(table.rows, data):
        row.cells[0].text = pair[0]
        row.cells[1].text = pair[1]
    style_table(table)

    add_paragraph(
        doc,
        "本说明书围绕新材料研发业务编写，重点展示系统页面截图、业务功能说明、操作步骤和智能化工具调用方式。"
        "文档页面以截图和功能介绍为主体，覆盖从材料立项、配方筛选、实验批次、性能测试到成果归档的研发闭环。",
        size=11,
    )
    doc.add_page_break()


def add_template_basis(doc: Document):
    add_heading(doc, "一、软著文档模板依据", 1)
    add_paragraph(
        doc,
        "本文件按软件著作权登记常用的用户操作手册/软件说明书形式组织。"
        "模板结构参考《计算机软件著作权登记办法》中关于软件文档鉴别材料的要求，以及软件著作权登记实务中对图形界面软件用户手册的整理方式。",
        size=11,
    )
    table = doc.add_table(rows=4, cols=3)
    headers = ["依据项", "整理要求", "本说明书对应处理"]
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
    rows = [
        ("文档页数", "软件文档通常以前后各连续30页作为鉴别材料，不足60页提交全部。", "本文档生成 60 页以上内容，页面以系统截图和功能说明为主。"),
        ("文档内容", "文档可为用户手册、操作说明书、设计说明书等。", "本文采用用户操作手册结构，包含界面截图、操作步骤和功能介绍。"),
        ("图形界面", "图形界面软件宜提供登录/主界面/功能页面截图及连续操作说明。", "本文每个核心功能页均配套页面截图、业务说明、操作步骤和AI能力说明。"),
    ]
    for row_index, values in enumerate(rows, start=1):
        for col_index, value in enumerate(values):
            table.rows[row_index].cells[col_index].text = value
    style_table(table)
    source_table = doc.add_table(rows=4, cols=2)
    source_table.rows[0].cells[0].text = "参考来源"
    source_table.rows[0].cells[1].text = "采用要点"
    source_rows = [
        (
            "https://www.edu.cn/rd/gai_kuang/zheng_ce_fa_gui/ban_quan_fa_gui/200603/t20060323_25391.shtml",
            "《计算机软件著作权登记办法》第十条关于程序和文档鉴别材料前后各连续30页的要求。",
        ),
        (
            "https://banshi.beijing.gov.cn/pubtask/task/1/110000000000/3e283672-76be-4c8c-98e8-0bebe9bd06bf.html",
            "政务服务材料说明中关于源程序和文档提交页数、页眉标注等要求。",
        ),
        (
            "https://www.ssia.org.cn/page75?article_id=52",
            "行业办理流程中关于用户操作手册需包含功能界面图、操作步骤截图及文字描述的要求。",
        ),
    ]
    for row_index, values in enumerate(source_rows, start=1):
        for col_index, value in enumerate(values):
            source_table.rows[row_index].cells[col_index].text = value
    style_table(source_table)
    add_paragraph(
        doc,
        "参考来源包括 WIPO Lex 收录的《计算机软件著作权登记办法》、地方政务服务软件著作权登记材料说明，以及软件著作权用户操作手册整理指引。"
        "本说明书不采用通用后台模板，而是围绕新材料研发项目管理系统的实际页面和功能撰写。",
        size=10.5,
    )
    doc.add_page_break()


def add_system_overview(doc: Document):
    add_heading(doc, "二、系统总体功能说明", 1)
    add_paragraph(
        doc,
        "系统面向新材料研发组织，覆盖材料立项、配方设计、实验执行、结构表征、性能测试、工艺放大、知识产权和成果归档。"
        "左侧为深色可折叠 Dashboard，右侧为功能操作区，研发人员可通过菜单进入各材料专题和业务模块。",
        size=11,
    )
    add_paragraph(
        doc,
        "系统的智能化能力通过后端 AI 工具调用实现。用户可以直接用自然语言发起表单填写、材料性能对比、配方优化和实验方案生成。"
        "后端根据意图调用本地材料工具，并可在配置 API 密钥后接入 OpenAI 兼容接口生成更完整的分析结论。",
        size=11,
    )
    table = doc.add_table(rows=5, cols=4)
    headers = ["层级", "主要技术", "职责", "新材料特色"]
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
    rows = [
        ("前端", "Vue3 + Element Plus", "提供可折叠 dashboard、操作表单、表格与AI对话区", "按材料研发流程组织63个页面"),
        ("后端", "FastAPI", "提供项目、材料、模块、AI对话接口", "内置材料配方、测试和表征工具函数"),
        ("AI工具", "OpenAI兼容接口 + 本地工具路由", "识别对话意图并调用工具", "支持表单填报、材料对比、配方优化"),
        ("文档", "截图 + 功能说明", "支撑软著说明书和用户手册", "每页围绕新材料业务场景展开"),
    ]
    for row_index, values in enumerate(rows, start=1):
        for col_index, value in enumerate(values):
            table.rows[row_index].cells[col_index].text = value
    style_table(table)
    doc.add_page_break()


def add_ai_overview(doc: Document):
    add_heading(doc, "三、AI智能管理功能说明", 1)
    add_paragraph(
        doc,
        "系统将人为可执行的研发管理操作抽象为工具函数，用户通过对话即可触发表单自动填报、材料候选方案对比、DOE配方优化和实验步骤生成。"
        "该设计使研发人员不必在多个表单之间重复录入目标性能、样品编码、实验路线和风险约束。",
        size=11,
    )
    table = doc.add_table(rows=5, cols=4)
    headers = ["AI能力", "触发方式", "输出内容", "材料研发价值"]
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
    rows = [
        ("表单智能填报", "输入材料体系与研发目标", "项目名称、目标性能、实验建议、风险提示", "减少立项和实验登记重复录入"),
        ("材料性能对比", "输入候选材料和评价维度", "综合评分、最优材料、短板指标", "支持材料选型和竞品对标"),
        ("配方智能优化", "输入目标性能和约束", "DOE因子、水平、下一批实验建议", "提升配方筛选效率"),
        ("实验方案生成", "输入测试目标", "实验步骤、质量门禁、样品编码规则", "保证实验记录可复现"),
    ]
    for row_index, values in enumerate(rows, start=1):
        for col_index, value in enumerate(values):
            table.rows[row_index].cells[col_index].text = value
    style_table(table)
    add_paragraph(
        doc,
        "API 配置采用环境变量方式读取，密钥不写入前端代码。系统默认支持本地工具路由，在配置 RUIKON_API_KEY 或 OPENAI_API_KEY 后启用远程 AI 生成能力。",
        size=10.5,
    )
    doc.add_page_break()


def add_login_feature_page(doc: Document):
    add_heading(doc, "四.0 系统登录与会话管理", 1)
    add_paragraph(
        doc,
        "系统新增独立登录页，用户进入平台前需通过账号、密码完成后端认证。登录页采用新材料晶格、材料体系标签和研发指标展示，"
        "用于区分本系统的新材料研发业务属性，而不是通用后台登录模板。",
        size=10.5,
    )
    if LOGIN_SCREENSHOT.exists():
        pic_paragraph = doc.add_paragraph()
        pic_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic_paragraph.paragraph_format.space_after = Pt(2)
        run = pic_paragraph.add_run()
        run.add_picture(str(LOGIN_SCREENSHOT), width=Inches(5.45))
    else:
        add_paragraph(doc, f"截图文件未找到：{LOGIN_SCREENSHOT.name}", color="9B1C1C")

    add_paragraph(
        doc,
        "登录成功后，前端保存会话令牌并调用后端会话校验接口进入研发驾驶舱。业务页面右上角和左侧 Dashboard 均提供注销入口，"
        "注销后清除本地会话并返回登录页，避免未授权用户继续访问项目、实验室和材料数据。",
        size=8.8,
    )
    add_compact_table(
        doc,
        ["环节", "用户操作", "系统处理结果"],
        [
            ("登录认证", "输入平台账号和密码，点击“登录系统”。", "调用 POST /auth/login 校验用户，返回 token、角色、部门和权限信息。"),
            ("会话恢复", "刷新页面或重新打开系统。", "读取本地 token 并调用 GET /auth/session 校验，校验通过后加载业务页面。"),
            ("进入主页", "登录后进入研发驾驶舱或用户指定页面。", "继续加载 /workspace/navigation、页面数据和业务填写模板。"),
            ("注销退出", "点击主页右上角“注销”或左侧 Dashboard 退出按钮。", "清除 token、页面缓存和当前会话状态，并回到登录页。"),
        ],
        widths=[1.0, 3.1, 3.0],
        font_size=8.0,
    )
    add_paragraph(doc, "操作要点：", size=8.8, bold=True)
    for point in [
        "在浏览器打开系统地址后，先展示新材料风格登录页，未登录时不直接进入项目数据界面。",
        "使用系统账号完成认证后，进入总览工作台、研发驾驶舱和各材料专题页面。",
        "在任意普通业务页面右上角可点击“注销”，系统立即清除登录态并返回登录页。",
        "登录和注销均由前端状态与后端认证接口共同完成，方便后续接入真实用户、角色和权限体系。",
    ]:
        add_paragraph(doc, point, size=8.2, style="List Bullet")
    doc.add_page_break()


def infer_material_context(module: dict[str, str]) -> str:
    text = f"{module['title']} {module['category']} {module['focus']}"
    if "电池" in text or "电化学" in text or "电解质" in text:
        return "电池材料、正负极材料、固态电解质及电化学测试数据"
    if "半导体" in text:
        return "半导体关键材料、光刻胶、靶材、封装胶和高纯前驱体数据"
    if "高分子" in text:
        return "高分子材料、聚合工艺、流变性能和改性配方数据"
    if "合金" in text:
        return "合金成分、热处理窗口、组织演变和力学性能数据"
    if "陶瓷" in text or "烧结" in text:
        return "陶瓷粉体、烧结工艺、晶相结构和介电性能数据"
    if "纳米" in text:
        return "纳米材料粒径、形貌、分散性、表面修饰和安全风险数据"
    if "复合" in text or "导热" in text:
        return "复合材料基体、增强体、界面改性、导热和可靠性数据"
    return "新材料项目、配方、样品、实验、表征、性能和成果数据"


def infer_ai_capability(module: dict[str, str]) -> str:
    key = module["key"]
    title = module["title"]
    if key == "ai-form-fill":
        return "通过自然语言自动抽取材料体系、目标性能、实验路线、样品编码和风险约束，并回填项目表单。"
    if key == "material-comparison" or "对比" in title:
        return "调用材料对比工具，按性能、成本、碳足迹和成熟度计算候选材料综合评分。"
    if "优化" in title or "DOE" in title:
        return "调用配方优化和DOE建议工具，给出下一轮实验因子、水平和关键验证指标。"
    if "实验" in title or "测试" in title:
        return "调用实验方案生成工具，生成测试步骤、质量门禁、复测条件和异常处理建议。"
    if "风险" in title or "安全" in title:
        return "调用风险识别工具，提示性能不达标、供应波动、危险试剂和设备占用风险。"
    return "调用新材料研发助手，对当前页面数据进行摘要、追问、表单补全和下一步研发建议生成。"


def infer_tool_name(module: dict[str, str]) -> str:
    text = f"{module['key']} {module['title']} {module['category']} {module['focus']}"
    if "form-fill" in text or "填报" in text:
        return "表单字段抽取与自动回填工具"
    if "comparison" in text or "对比" in text or "竞品" in text:
        return "材料多维对比评分工具"
    if "optimization" in text or "优化" in text or "DOE" in text:
        return "配方优化与DOE建议工具"
    if "experiment" in text or "实验" in text or "测试" in text:
        return "实验方案与复测规则生成工具"
    if "风险" in text or "安全" in text:
        return "研发风险识别与预警工具"
    if "图谱" in text or "表征" in text or "XRD" in text or "SEM" in text:
        return "表征数据解析与异常识别工具"
    if "成本" in text or "供应" in text or "碳" in text:
        return "成本、供应链与碳足迹评估工具"
    return "新材料研发助手工具"


def infer_data_inputs(module: dict[str, str]) -> str:
    category = module["category"]
    focus = module["focus"]
    if category == "研发驾驶舱":
        return f"汇总{focus}，同时接入项目阶段、负责人、风险等级和AI处理记录。"
    if category == "智能管理":
        return f"接收自然语言需求、材料体系、目标性能和约束条件，用于{focus}。"
    if category == "项目管理":
        return f"维护{focus}相关的立项依据、阶段门、责任人、计划日期和风险项。"
    if category == "材料数据":
        return f"录入{focus}涉及的配方版本、样品编号、批次条件、测试文件和复核状态。"
    if category == "实验与工艺":
        return f"维护{focus}所需的实验因子、设备参数、工艺窗口、批次结果和偏差记录。"
    if category == "测试分析":
        return f"采集{focus}对应的测试条件、原始结果、判定标准、异常原因和复测结论。"
    if category == "材料专题":
        return f"围绕{focus}沉淀专题材料体系、专用指标、实验路线和应用场景。"
    if category == "知识产权":
        return f"整理{focus}相关的文献、专利、标准、成果附件和证据链记录。"
    if category == "产业化协同":
        return f"管理{focus}所需的客户规格、竞品指标、成本边界、供应状态和反馈闭环。"
    if category == "实验室管理":
        return f"维护{focus}涉及的资源预约、库存台账、安全要求、使用记录和异常处置。"
    if category == "系统治理":
        return f"配置{focus}对应的流程、权限、审计事件、订阅规则和业务报表口径。"
    return f"维护{focus}相关的业务数据、责任记录和复核状态。"


def infer_output(module: dict[str, str]) -> str:
    category = module["category"]
    focus = module["focus"]
    if category == "研发驾驶舱":
        return "形成项目组合视图、风险热力、关键指标趋势和AI待办摘要。"
    if category == "智能管理":
        return "形成结构化表单、候选材料评分、DOE建议或实验方案草案。"
    if category == "项目管理":
        return "形成可追踪的项目节点、阶段评审结论、资源计划和风险处置清单。"
    if category == "材料数据":
        return "形成配方、样品、批次、测试和质量校验结果之间的可追溯链路。"
    if category == "实验与工艺":
        return "形成实验矩阵、工艺窗口、放大验证记录和下一轮参数建议。"
    if category == "测试分析":
        return "形成性能判定、异常解释、复测建议和可进入评审的测试结论。"
    if category == "材料专题":
        return f"形成{focus}的专题研发台账、指标对比和应用验证结论。"
    if category == "知识产权":
        return "形成文献摘要、专利风险、标准映射、知识图谱和成果归档记录。"
    if category == "产业化协同":
        return "形成客户反馈、竞品差距、成本机会、供应风险和产业化改进任务。"
    if category == "实验室管理":
        return "形成设备、试剂、安全培训和使用冲突的可审计管理记录。"
    if category == "系统治理":
        return "形成审批状态、权限控制、审计日志和研发报表订阅结果。"
    return "形成当前模块的业务记录、AI建议和复核结论。"


def infer_acceptance(module: dict[str, str]) -> str:
    category = module["category"]
    metric_text = f"{module['metric_1']}、{module['metric_2']}、{module['metric_3']}"
    if category in {"材料数据", "测试分析", "实验与工艺"}:
        return f"以{metric_text}作为实验复核依据，要求样品、批次、测试条件和结论可追溯。"
    if category in {"材料专题", "产业化协同"}:
        return f"以{metric_text}衡量专题推进或产业化协同效果，并关联应用场景反馈。"
    if category == "知识产权":
        return f"以{metric_text}核对资料完整性、风险等级和成果转化价值。"
    if category == "系统治理":
        return f"以{metric_text}核对流程效率、权限边界、审计留痕和报表可用性。"
    return f"以{metric_text}跟踪当前页面状态，作为项目例会和阶段评审依据。"


def infer_archive_target(module: dict[str, str]) -> str:
    category = module["category"]
    if category in {"材料数据", "实验与工艺", "测试分析"}:
        return "样品批次、实验记录、测试报告和阶段结论"
    if category == "项目管理":
        return "项目计划、阶段门材料、风险清单和资源记录"
    if category == "材料专题":
        return "专题材料体系、配方路线、性能对比和应用验证资料"
    if category == "知识产权":
        return "文献摘要、专利检索、标准映射和成果证据"
    if category == "产业化协同":
        return "客户反馈、竞品对标、BOM成本和供应链记录"
    if category == "实验室管理":
        return "设备预约、试剂台账、安全培训和异常处置记录"
    if category == "系统治理":
        return "审批流、角色权限、审计日志和报表订阅配置"
    return "项目、材料、测试和成果归档记录"


def infer_operation_points(module: dict[str, str]) -> list[str]:
    tool_name = infer_tool_name(module)
    return [
        f"进入“{module['title']}”后，按{module['category']}、材料体系或{module['metric_1']}筛选待处理记录。",
        f"围绕{module['focus']}补齐关键字段，重点核对{module['metric_2']}和{module['metric_3']}是否与研发目标一致。",
        f"向AI提出页面内的填报、对比、优化或实验方案需求，系统调用{tool_name}返回结构化结果。",
        f"确认后将结果关联到{infer_archive_target(module)}，供后续复核、追踪和成果沉淀使用。",
    ]


def add_compact_table(
    doc: Document,
    headers: list[str],
    rows: list[tuple[str, ...]],
    widths: list[float] | None = None,
    font_size: float = 8.6,
):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            table.rows[row_index].cells[col_index].text = value
    style_table(table, header_fill="F2F4F7", font_size=font_size)
    return table


def add_feature_page(doc: Document, module: dict[str, str]):
    screenshot = SCREENSHOT_DIR / f"{module['index']:02d}-{module['key']}.png"
    add_heading(doc, f"四.{module['index']} {module['title']}", 1)
    add_paragraph(
        doc,
        f"功能分类：{module['category']}。本页面用于{module['focus']}，是新材料研发项目智能管理系统中的专用业务界面。",
        size=10.5,
    )
    if screenshot.exists():
        pic_paragraph = doc.add_paragraph()
        pic_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic_paragraph.paragraph_format.space_after = Pt(2)
        run = pic_paragraph.add_run()
        run.add_picture(str(screenshot), width=Inches(5.45))
    else:
        add_paragraph(doc, f"截图文件未找到：{screenshot.name}", color="9B1C1C")

    add_paragraph(
        doc,
        f"页面关键指标包括 {module['metric_1']}、{module['metric_2']}、{module['metric_3']}。"
        f"本页围绕{module['focus']}组织数据、操作和AI工具调用，避免将新材料研发活动拆散到通用管理表单中。",
        size=8.8,
    )
    add_compact_table(
        doc,
        ["维度", "本页专用说明", "AI/系统产出"],
        [
            ("业务对象", infer_material_context(module), infer_output(module)),
            ("输入数据", infer_data_inputs(module), f"指标面板同步展示{module['metric_1']}、{module['metric_2']}、{module['metric_3']}。"),
            ("智能处理", infer_ai_capability(module), f"调用{infer_tool_name(module)}，输出可回写的建议或结论。"),
            ("验收追踪", infer_acceptance(module), f"归档到{infer_archive_target(module)}。"),
        ],
        widths=[0.95, 3.45, 2.7],
        font_size=8.0,
    )
    add_paragraph(doc, "操作要点：", size=8.8, bold=True)
    for point in infer_operation_points(module):
        add_paragraph(doc, point, size=8.2, style="List Bullet")


def add_runtime_delivery_notes(doc: Document):
    add_heading(doc, "五、系统运行与交付说明", 1)
    add_paragraph(
        doc,
        "本系统交付内容为可实际运行的新材料研发项目智能管理系统。前端提供深色可折叠 Dashboard 和右侧业务操作区，后端提供项目、材料、模块和 AI 对话工具接口。"
        "软著申请说明书由外部脚本生成，不作为系统内部功能菜单，系统本身不提供软著资料导出入口。",
        size=10,
    )
    add_compact_table(
        doc,
        ["交付项", "运行或访问方式", "说明"],
        [
            ("启动脚本", "start_system.ps1", "启动 FastAPI 后端与 Vue3 前端，便于本地演示和验收。"),
            ("前端入口", "http://127.0.0.1:5173", "进入新材料研发项目智能管理系统的业务界面。"),
            ("后端健康检查", "http://127.0.0.1:8000/system/health", "用于确认后端服务和接口路由处于可用状态。"),
            ("AI 对话接口", "POST /assistant/chat", "通过自然语言触发表单填报、材料对比、配方优化和实验方案生成。"),
        ],
    )
    add_compact_table(
        doc,
        ["配置项", "建议配置", "业务作用"],
        [
            ("AI API 地址", "https://api.ruikon.com/v1", "接入 OpenAI 兼容模型服务，生成更完整的新材料研发分析。"),
            ("API Key", "通过 RUIKON_API_KEY 或 OPENAI_API_KEY 环境变量配置", "避免将密钥写入源码，便于不同部署环境独立管理。"),
            ("本地工具回退", "未配置密钥时启用内置材料工具", "保证表单填报、材料对比、配方建议等核心演示能力仍可运行。"),
        ],
    )
    add_compact_table(
        doc,
        ["后端接口", "数据来源", "页面使用方式"],
        [
            ("GET /workspace/modules", "MySQL new_material.modules 与模拟种子数据", "前端加载 63 个新材料研发页面、分类、指标和专题配置。"),
            ("GET /workspace/modules/{key}/page-data", "projects、materials、tasks、experiments 聚合结果", "页面进入后按模块获取指标、图表、表单字段和本地预览记录。"),
            ("POST /workspace/modules/{key}/operations", "项目、材料、实验室和测试记录表", "用于项目填写、材料导入、实验室信息维护、任务分发等业务录入。"),
            ("POST /assistant/runs", "注册工具与数据库查询结果", "AI 根据用户指令调用材料对比、进度图、走势图、报表生成等工具。"),
        ],
        font_size=8.0,
    )
    add_compact_table(
        doc,
        ["业务填写入口", "对应模块", "沉淀数据"],
        [
            ("项目填写/申报/导入", "项目管理、立项评审、里程碑甘特、阶段门评审", "项目目标、负责人、阶段计划、申报资料、复核结论。"),
            ("新材料信息导入", "配方库、样品流转、批次记录、专题材料页", "材料体系、配方版本、样品编号、工艺窗口、性能目标。"),
            ("实验室信息维护", "设备预约、试剂安全、DOE 实验设计、电子实验记录", "设备排期、试剂库存、实验步骤、签名确认和异常记录。"),
            ("AI 智能处理", "AI 助手、表单填报、材料对比、报表中心", "自动填字段、对比图、项目趋势、进度图和周报草稿。"),
        ],
        font_size=8.0,
    )
    add_paragraph(
        doc,
        "交付验收时可按登录、主页注销、Dashboard 折叠、左右区域独立滚动、后端数据加载、MySQL 初始化、AI 工具注册、表单写入和报表生成九个环节逐项核验。"
        "上述能力共同证明系统不是单纯数据看板，而是面向新材料研发项目全流程的可录入、可调度、可分析、可追溯平台。",
        size=9.2,
    )
    add_paragraph(
        doc,
        "验收重点包括：后端账号登录、主页注销、Dashboard 折叠、导航区与内容区独立滚动、new_material 数据库初始化、项目/材料/实验室记录写入、"
        "Agent 读取数据库生成对比图和报表草稿，以及系统菜单不包含软著资料导出入口。",
        size=8.8,
    )


def main():
    modules = parse_modules()
    if len(modules) < 60:
        raise RuntimeError(f"Expected at least 60 modules, found {len(modules)}")
    missing = [
        f"{module['index']:02d}-{module['key']}.png"
        for module in modules
        if not (SCREENSHOT_DIR / f"{module['index']:02d}-{module['key']}.png").exists()
    ]
    if missing:
        raise RuntimeError(f"Missing screenshots: {missing[:5]}")
    if not LOGIN_SCREENSHOT.exists():
        raise RuntimeError(f"Missing login screenshot: {LOGIN_SCREENSHOT.name}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = setup_document()
    add_cover(doc, len(modules))
    add_template_basis(doc)
    add_system_overview(doc)
    add_ai_overview(doc)
    add_login_feature_page(doc)
    for index, module in enumerate(modules):
        if index > 0:
            doc.add_page_break()
        add_feature_page(doc, module)
    doc.add_page_break()
    add_runtime_delivery_notes(doc)
    doc.save(OUTPUT_DOCX)
    print(OUTPUT_DOCX)


if __name__ == "__main__":
    main()
