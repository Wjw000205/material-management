# 新材料研发项目智能管理系统软件 V1.0

系统使用 FastAPI、SQLAlchemy、MySQL、Vue 3 和 Element Plus。正式工作台提供研发对象、数据导入、任务与评审、分析与草稿、项目管理与导出、办理历史。

## 本地运行

1. 在 MySQL 中创建独立数据库与应用账户，使用 `utf8mb4`。应用账户需要目标库的建表和读写权限。为支持 10 MiB 原文件及导入结果，请将 MySQL 的 `max_allowed_packet` 和反向代理上传上限配置为至少 32 MiB。
2. 将 `backend/.env.example` 复制为 `backend/.env`，填入实际数据库地址、数据库名和账户凭据。
3. 安装依赖、初始化版本表、创建账户并启动。

```powershell
python -m pip install -r backend\requirements.txt
Push-Location backend
python -m app.manage migrate
python -m app.manage account rd-admin --name "研发管理员" --role admin
Pop-Location
Push-Location frontend
npm ci
Pop-Location
.\start_system.ps1
```

访问 [本地工作台](http://127.0.0.1:5173)。`GET /system/health` 和 `GET /system/ready` 会实际查询存储，数据库失败时返回 HTTP 503。可用接口与请求结构可在 [本地 OpenAPI 文档](http://127.0.0.1:8000/docs) 查阅。生产部署可构建 `frontend/dist` 后由同源 HTTPS 反向代理提供页面，并将 `/system/`、`/auth/`、`/workspace/`、`/research/`、`/testing/` 和 `/assistant/` 转发给 FastAPI。

演示模式由 `NEW_MATERIAL_USE_MEMORY=1` 显式开启。该模式使用进程内 SQLite 和演示目录，提供 `admin / admin123` 和 `researcher / material123`。结束进程即可重置演示数据。正式实例请使用单独的应用账户和正式数据库，应用不会复用其他项目的数据库变量。

## 核心操作

| 页面 | 办理与验证 |
| --- | --- |
| 研发对象 | 创建项目、材料、配方版本、批次、样品。按项目、类型、名称或编号检索。接口 `GET /research/materials/search` 支持从 0 开始的 `offset` 和 1 至 50 的 `limit`，总数与分类计数覆盖全部匹配记录。在任务页切换项目后，返回研发对象页会按新范围检索，并清除旧项目的画像与比较选择。画像、谱系、比较和阶段评审共用同一来源。 |
| 数据导入 | 上传原文件后选择横轴和指标字段，确认单位、转换系数及稳定样品 ID，校验后正式导入。可在画像查看导入指标、来源和关联文件。 |
| 任务与评审 | 派发及办理任务，处理风险，提交和审批阶段评审。实验计划按结构化因子、水平、比较运算符和单位筛选组合。 |
| 分析与草稿 | 按对象版本查询事实和比较结果。任务、评审、立项或分析草稿可确认或放弃。确认结果绑定业务对象，重复确认返回原结果。 |
| 项目管理与导出 | 管理员管理项目成员并按已批准的评审推进阶段。支持附件、配方差异、任务排程、项目报表和下载。 |
| 办理历史 | 按项目、操作者、对象、事件或 UTC 日期筛选，按起日包含、止日不包含的区间分页查询审计记录。历史筛选独立于研发对象和任务页，翻页沿用已提交条件。 |

解析支持 UTF-8、GB18030、CSV、TSV 和有分隔符的 TXT。每文件最多 10 MiB，每表最多 32 列，每单元格最多 262144 字符，解析总行数上限为 100000 行。预览 12 行，图表最多 60 点，统计使用完整解析范围。正式导入上限为 5000 数据行，错误行阻止提交并返回行号及字段。导入按同一文件和映射幂等，使用 `转换值 = 原值 × 系数 + 偏移`。记录的汇总属性为有效实测值算术均值，阶段评审按同名、同单位、同测试条件的有效证据判断目标。保留逐行结果及映射。

谱系按持久化父对象 ID 计算，跨批次引用单独显示并记录用途。比较按相同单位及条件展示参数，按共同有效维度归一化评分，显示未评分维度和并列结果。已审批评审绑定业务版本和证据版本。项目风险、成员变更和任务状态有服务端前置条件。

## 配置与集成

| 配置 | 用途 |
| --- | --- |
| `NEW_MATERIAL_DB_HOST`、`NEW_MATERIAL_DB_PORT`、`NEW_MATERIAL_DB_NAME`、`NEW_MATERIAL_DB_USER`、`NEW_MATERIAL_DB_PASSWORD` | 指定已创建的 MySQL 数据库与应用账户。 |
| `NEW_MATERIAL_SESSION_TTL` | 会话有效期，1 至 86400 秒。默认 86400 秒。可执行 `python -m app.manage purge-expired-sessions` 清理过期记录。 |
| `NEW_MATERIAL_UPLOAD_DIR` | 旧上传文件目录，仅用于历史下载和恢复。新文件字节与索引在数据库中事务提交。 |
| `MATERIAL_AI_PROVIDER` | 选择 `openai` 或 `ruikon`。分别读取对应 `*_BASE_URL`、`*_API_KEY` 和 `*_MODEL`。未配置或调用失败时，页面返回确定性业务事实与执行状态。 |
| `NEW_MATERIAL_SIMULATION_URL`、`NEW_MATERIAL_SIMULATION_TOKEN` | HTTPS 引擎配置。适配器按 `POST /jobs` 提交，按 `GET /jobs/{id}` 查询，要求引擎支持 `Idempotency-Key`。可直接登记人工结果及附件。 |
| 报表调度 | 从 `backend` 目录执行 `python -m app.manage run-report-scheduler`。配置 Windows 任务计划程序或等效调度器周期调用。订阅收件范围使用项目账户，生成的附件供授权账户下载。 |

报表和导出使用 ZIP。水印进入报表及元数据，脱敏模式仅保留结构字段，加密模式输出 `.nmexp`，可执行 `python scripts\decrypt_material_export.py 源文件.nmexp 目标.zip` 解密。报表订阅默认在项目内生成文件。需要邮件通知时，配置 `NEW_MATERIAL_REPORT_EMAIL=1`、`NEW_MATERIAL_SMTP_*` 和 `NEW_MATERIAL_REPORT_PUBLIC_URL`，并给调度命令添加 `--send-email`。`NEW_MATERIAL_SMTP_RECIPIENTS` 使用账户名到邮箱的 JSON 映射。邮件只通知授权账户登录下载。发送中断或结果不确定时，记录状态留待运营复核。

## 迁移与验证

迁移、历史记录恢复、数据模型和验收明细见 [整改与验收说明](docs/research-workflow.md)。

```powershell
python -m pytest backend\tests -q
Push-Location frontend
npm test
npm run build
Pop-Location
```

### 工作台浏览器回归

安装后端依赖和前端依赖后，在 `frontend` 目录运行 `npx playwright install chromium`，再运行 `npm run test:workspace`。该命令构建前端，在本机随机端口启动 FastAPI，使用临时 SQLite 库和独立测试账户。退出后自动清理测试库。

脚本用 51 个项目、30 个任务和 31 个上传文件检查翻页失败重试、跨页比较选择、项目范围切换、上级对象选项、历史条件隔离、草稿筛选和上传末页。

## 软件说明书

使用已安装 `python-docx` 的文档环境生成新版使用说明书。

```powershell
python scripts\generate_soft_copyright_doc.py
```

正式页面截图可通过 `frontend` 目录的 `npm run screenshots` 采集。设置 `FRONTEND_URL`、`SCREENSHOT_USER` 和 `SCREENSHOT_PASSWORD` 指向授权的测试环境，再传入 `--screenshots artifacts/screenshots`。已有申报原件及著作权人、开发方式、日期等登记字段以原件为准。
