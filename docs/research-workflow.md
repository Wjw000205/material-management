# 研发业务整改与验收

## 仓库基线

审查基线为 `6b8a8cd1c8d7779a4bba0712b2cf1a12b4cc11e3`。实施时 `main` 位于 `d23f279`，该提交已经按业务场景重构接口路径。本次使用当前的 `/auth`、`/workspace`、`/research`、`/testing` 和 `/assistant` 路由。工作区原有申报文件、归档及删除状态沿用原状。

## 数据库迁移与恢复

正式模式要求预先创建 MySQL 库。配置应用账户后，在 `backend` 执行 `python -m app.manage migrate`。服务首次读取数据库时也会执行幂等初始化。MySQL 迁移使用数据库级互斥锁，首次历史归档在事务中写入 `rd_migrations`。已有业务索引和旧表在迁移中保留。

| 表 | 用途 |
| --- | --- |
| `rd_accounts`、`rd_sessions`、`rd_project_members` | PBKDF2 密码哈希、会话令牌摘要与有效期、项目成员角色。 |
| `rd_objects` | 项目及项目内业务实体。记录稳定 ID、父对象 ID、项目 ID、创建者、创建和更新时间、业务版本。配方版本通过关系链绑定到批次和样品。 |
| `rd_uploads`、`rd_test_observations` | 原文件和摘要、项目和归属、导入关联、行级观测。测试实体汇总统计与映射，原始观测通过 `GET /testing/results/{test_id}` 分页查询。 |
| `rd_drafts`、`rd_events` | 草稿生命周期、原应用结果、事务审计及分析历史。 |

历史 `operation_records`、`data_uploads`、`agent_runs`、`agent_drafts` 与 `page_data.agent_confirmed` 均有归档路径。已确认草稿与历史页面快照按草稿 ID 去重。旧数据未登记的项目和账户标为历史未知，归档仅管理员可见。旧页面已经裁剪且原库中没有记录的历史内容无法从迁移推导。既有业务录入如需转为正式研发实体，由管理员核对后从工作台重新登记关系，并保留旧记录作为历史依据。

旧上传下载按索引读取原文件。配置 `NEW_MATERIAL_UPLOAD_DIR` 后执行 `python -m app.manage recover-legacy-files`，把 SHA-256 与原索引一致的文件迁入数据库。缺失或摘要不一致会逐项报告，失败文件保留原索引。新上传和删除在一个事务中处理文件字节与索引。原文件与测试、表征、签署记录等已建立引用时禁止删除。

开发重置使用显式演示模式后重启进程，或创建新的专用测试库。部署前应备份目标数据库与旧上传目录。账户维护用 `python -m app.manage account`，重设账户密码或角色会撤销该账户现有会话。

## 规则和办理范围

- 画像按实际祖先与后代关系计算，相近名称作为建议关联显示。用户确认引用用途后，证据引用单独保存目的、来源和对象版本。阶段采用 `concept`、`formula`、`pilot`、`scaleup`，依次对应概念验证、配方验证、小试验证、工艺放大。
- 阶段评审分列字段完整度、证据有效性、目标读数、开放风险、审批和当前版本。当前目标以同指标、单位和条件的有效读数比对。小试和放大要求登记风险评估并明确技术目标。已通过且仍匹配版本的项目评审可用于推进阶段。
- 通用模板保留字段校验与历史查询。正式模式可用模板提交立项、项目下登记材料、按批次登记样品、绑定表征原文件。其他尚未映射的旧模板返回 409，对应正式办理从业务工作台提交结构化命令。演示页面的样例记录和模拟交互仅由显式演示模式加载。
- 任务使用实际账户、优先级、状态及期限。排程采用提交的人员和设备可用窗口、已有占用和任务依赖，输出 UTC 起止时间。调整负责人时需要重新排程。
- 实验计划按显式因子、水平、单位、结构化或文字约束生成组合及批次和样品。后续采集到的实测结果按组合汇总，同时保留测试 ID 和版本。
- 预算采用为版本化基线。冻结参数保存快照。QA 放行检查目标对象当前评审、有效证据和阶段条件。客户样品包保存样品与附件关系。电子实验记录允许修订并保留变更，签署绑定当前账户、内容版本和摘要。
- 仿真登记保存输入、状态及日志，允许人工附结果文件。服务端采用配置的 HTTP 引擎协议。报表调度生成带筛选范围的归档，记录执行和重试。外部邮件通知由启用配置与调度参数共同控制。
- 正式 AI 运行记录保存执行模式、模型、规则版本、输入对象、服务错误和结果。后端计算业务事实，模型输出受校验的解释和候选建议。草稿确认可创建任务、配方下的批次、评审、立项、更新项目或保存分析。跨项目比较可以查询，比较快照不写到其中单一项目的草稿里。

## 主要改动文件

| 文件 | 职责 |
| --- | --- |
| `backend/app/repository.py`、`auth.py`、`manage.py` | 数据库模式、迁移、账户会话与维护命令。 |
| `backend/app/main.py`、`business_models.py`、`business.py`、`business_operations.py` | 受保护的接口、正式实体和模板办理、事务及审计。 |
| `backend/app/upload_service.py`、`testing_data.py` | 解析、全量统计、原文件和正式导入。 |
| `backend/app/object_views.py`、`material_search.py`、`material_comparison.py`、`tools.py` | 检索、画像、谱系、计算和比较。 |
| `backend/app/assistant_records.py`、`ai_client.py` | 分析执行、模型协议、草稿写回、版本检查和幂等。 |
| `backend/app/workflow_services.py`、`workflow_models.py`、`simulation.py`、`report_scheduler.py`、`report_mail.py` | 扩展办理、排程、仿真适配、报表导出与订阅。 |
| `frontend/src/components/ResearchBusinessWorkspace.vue`、`DataImportWorkspace.vue`、`DataImportMapping.vue` | 正式业务工作台、文件可视化和导入确认。 |
| `frontend/src/services/researchApi.js`、`uploadGeometry.js` | API 服务、数值轴和缺失点处理。 |
| `scripts/generate_soft_copyright_doc.py`、`scripts/decrypt_material_export.py` | 正式页面说明书生成、加密导出包解密。 |

## 验证命令

- `python -m pytest backend/tests -q --tb=short`。后端旧演示用例显式使用演示模式，正式流程回归默认使用持久化 SQLite 测试文件。
- 设置 `MATERIAL_TEST_MYSQL_URL` 后重新运行同一命令，正式流程回归会为每个测试创建并清理独立 MySQL 测试库。指定的服务器账号需具备创建和清理这些测试库的权限。验证包括相似批次隔离，重连后数据、会话和历史恢复，重复导入，草稿重复及并发确认，撤销会话，写入失败回滚，解析边界、配方约束、排程、电子签署和报表。模型与邮件使用替身验证协议和状态。
- 在 `frontend` 运行 `npm test` 和 `npm run build`。图表回归验证缺失点断线、数值横轴不等距和类别位置。
- 在已启动的独立正式测试环境中设置 `FRONTEND_URL`、`WORKFLOW_USER`、`WORKFLOW_OTHER_USER` 和 `WORKFLOW_TEST_PASSWORD`，执行 `node scripts/check-research-workflow.mjs`。该浏览器验收会在测试库创建项目、材料、配方、批次、样品并导入测试文件，验证画像、比较、历史刷新和账户切换。
- `git diff --check` 用于检查变更中的空白错误。

## 本次运行结果

| 检查 | 实际结果 |
| --- | --- |
| 后端回归 | 常规测试运行 83 项通过。设置 `MATERIAL_TEST_MYSQL_URL` 并使用本机 MySQL 8.0.42 的独立测试库重跑，83 项通过。 |
| 前端回归 | `npm test`，139 项通过。 |
| 前端构建 | `npm run build` 通过。Vite 报告依赖注释及单个 JavaScript 包体积告警。 |
| 浏览器核心流程 | Playwright 在临时正式实例中通过项目、材料、配方、批次、样品、导入、画像、比较、历史查询、刷新及切换账号。 |
| 实际进程重启 | 停止并重新启动临时 Uvicorn 进程，使用同一 MySQL 测试库和会话重新读取项目、上传索引及历史。重启前后结果一致。 |
| 文档 | 说明书生成脚本输出可重新打开的 DOCX。文档渲染工具因运行时缺少可用的 bundled LibreOffice 未能生成页面预览。 |
| 变更检查 | `git diff --check` 通过。 |

## 现有数据副本验收

使用现有 MySQL 库的逻辑备份和上传目录的副本执行了迁移。87 条办理记录、867 条 Agent 运行记录、867 条草稿、95 条已确认归档、1 条上传索引及其原文件均完成核对。原文件的索引、备份、数据库内容和下载返回值的 SHA-256 一致。两次执行迁移与文件恢复得到相同数据摘要。来源数据库的八张表和原上传目录前后摘要一致。

副本验收确认两项兼容限制。87 条办理记录的原时间保存在事件内容中，但历史接口使用归档时间筛选，按原 UTC 日期查询命中 0/87。867 条草稿的创建和更新时间保留在旧表，新草稿记录中缺少这两个字段。数据库备份、原文件和逐条对账清单保留在本地的验收目录。

## 部署环境验证

真实模型、仿真引擎、SMTP 服务、调度器和反向代理需在目标环境配置并联调。迁移和文件恢复应先用目标数据库和旧文件的备份副本核对数量、摘要与权限。软件说明书脚本输出新版 DOCX。正式截图和提交版式须在配置文档渲染运行时后复核。
