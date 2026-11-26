from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SOFTWARE_NAME = "新材料研发项目智能管理系统软件 V1.0"
DEFAULT_OUTPUT = ROOT / "artifacts" / "docs" / "新材料研发项目智能管理系统软件著作权申请说明书.docx"

FLOWS = (
    ("研发对象", "objects", (
        "创建项目并填写材料体系、阶段和结构化技术目标，再从项目下登记材料。从材料下登记不可变配方版本，随后创建批次和样品。",
        "使用名称或稳定编号检索对象。谱系按父子关系区分项目、材料、配方、批次、样品及证据。跨批次引用须登记为证据引用。",
        "勾选二至四个对象进行比较。原始属性矩阵按指标名、单位和测试条件分组，并可追溯到来源版本。缺失维度标记为待评估。"
    ), "POST /research/objects · POST /research/material-objects/compare"),
    ("正式数据导入", "data-import", (
        "上传带表头的 CSV、TSV 或 TXT 文件。曲线最多展示 60 个点，数值横轴按实测值定位。统计涵盖完整解析范围。",
        "选择稳定样品 ID、测试名称、横轴和指标列，确认原单位、目标单位和转换规则。先检查有效行及错误行，再确认导入。",
        "正式导入生成测试记录，保存原文件摘要、映射、转换规则、样品、操作者和导入时间。已用于证据的原文件可下载。"
    ), "POST /testing/data-uploads · POST /testing/data-uploads/{upload_id}/imports"),
    ("任务评审和实验计划", "workflow", (
        "新建任务时选择项目和真实账户作为负责人。任务记录保存优先级、状态、截止日期和版本。",
        "登记风险、处理措施和复核记录。阶段评审分别读取字段完整度、有效证据、目标达成、风险处理和审批状态。",
        "实验计划按因子、水平和单位约束筛选组合。每组生成批次和样品。其他入口支持预算审批、工艺参数冻结、QA 放行、客户样品包、电子实验记录签署和仿真登记。"
    ), "PATCH /research/tasks/{object_id} · GET /research/stage-assessments/{object_id}"),
    ("分析与草稿", "assistant", (
        "分析服务按已选对象、比较对象和版本读取业务事实。后端先计算画像、比较或统计，并将同一组事实交给已配置的模型生成解释。",
        "办理草稿可查询、确认或放弃。确认后保留办理结果，重试同一草稿会返回原结果。运行记录包括执行模式、输入对象版本和模型错误。"
    ), "POST /assistant/runs · GET /assistant/drafts · POST /assistant/drafts/{draft_id}/confirm"),
    ("项目管理与导出", "project-admin", (
        "在项目管理入口登记附件、比较配方版本、生成资源排程，或查询和下载报表。管理员可调整项目成员权限并推进已通过评审的阶段。",
        "导出时可指定对象、水印、脱敏和加密。归档包包含选择范围和版本清单。订阅调度按周期生成项目文件并记录执行结果。"
    ), "POST /research/reports · POST /research/schedules · PUT /research/projects/{project_id}/members"),
    ("办理历史", "history", (
        "使用项目、操作者、对象编号、事件类型或日期筛选办理记录。点击记录查看变更和依据，使用上下页查询完整历史。",
        "上传、业务创建、导入、审批和草稿确认均通过数据库事务提交。操作者来自当前会话。"
    ), "GET /research/history"),
)


def heading(doc, text, level=1):
    paragraph = doc.add_heading(text, level=level)
    for run in paragraph.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)


def make_document(screenshots: Path | None):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = section.bottom_margin = Inches(0.8)
    section.left_margin = section.right_margin = Inches(0.85)
    style = doc.styles["Normal"]
    style.font.name = "Microsoft YaHei"
    style.font.size = Pt(10.5)
    style._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.2
    for name in ("Title", "Heading 1", "Heading 2"):
        st = doc.styles[name]
        st.font.name = "Microsoft YaHei"
        st.font.color.rgb = RGBColor(0, 0, 0)
        st._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    doc.add_paragraph("新材料研发项目智能管理系统使用说明书", style="Title")
    doc.add_paragraph(SOFTWARE_NAME)
    doc.add_paragraph("本文供研发工程师和管理员使用，说明正式环境中从立项、研发对象登记到测试导入、阶段评审和历史查询的操作。")
    heading(doc, "运行与登录")
    doc.add_paragraph("后端使用 FastAPI、SQLAlchemy 和 MySQL。前端使用 Vue 3 和 Element Plus。"
                      "配置数据库后运行 python -m app.manage migrate，并用账户维护命令创建账户。"
                      "本地执行 start_system.ps1，访问 http://127.0.0.1:5173。")
    doc.add_paragraph("以分配的账户登录。项目成员决定可见和可编辑范围，管理员负责成员授权和阶段审批。"
                      "退出登录会撤销当前服务端会话。通过 GET /system/ready 检查数据库就绪状态。")
    for index, (title, key, paragraphs, endpoint) in enumerate(FLOWS, start=1):
        heading(doc, title)
        for paragraph in paragraphs:
            doc.add_paragraph(paragraph)
        doc.add_paragraph(endpoint)
        if screenshots:
            image = screenshots / f"{index:02d}-{key}.png"
            if image.is_file():
                doc.add_picture(str(image), width=Inches(6))
    heading(doc, "数据模型与部署条件")
    doc.add_paragraph("rd_objects 保存对象和版本，rd_project_members 保存项目授权，rd_uploads 保存文件和摘要，"
                      "rd_events 保存审计，rd_drafts 保存草稿和应用结果。"
                      "迁移保留旧表并归档历史确认条目。原始文件缺失时，可按历史上传索引和摘要核对恢复。")
    doc.add_paragraph("未配置模型时，系统提供确定性业务结果。仿真可登记任务和人工结果。"
                      "实际模型、仿真引擎和报表调度配置见项目部署说明。")
    return doc


def main():
    parser = ArgumentParser(description=f"{SOFTWARE_NAME} 说明书")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, type=Path)
    parser.add_argument("--screenshots", type=Path, help="正式业务页面的可选截图目录")
    args = parser.parse_args()
    doc = make_document(args.screenshots)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
