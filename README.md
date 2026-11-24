# 新材料研发项目智能管理系统

本项目是可运行的新材料研发项目智能管理系统，包含 Python FastAPI 后端、Vue3 + Element Plus 前端、AI 工具调用接口、页面截图生成脚本和软著申请说明书生成脚本。

## 运行方式

1. 安装后端依赖：

```powershell
python -m pip install -r backend\requirements.txt
```

2. 安装前端依赖：

```powershell
cd frontend
npm install --registry=https://registry.npmmirror.com
cd ..
```

3. 启动系统：

```powershell
.\start_system.ps1
```

4. 访问系统：

```text
http://127.0.0.1:5173
```

后端健康检查：

```text
http://127.0.0.1:8000/system/health
```

停止系统：

```powershell
.\stop_system.ps1
```

## 业务接口

| 场景 | 接口示例 |
| --- | --- |
| 系统状态 | `GET /system/health` |
| 登录与会话 | `POST /auth/login`、`GET /auth/session` |
| 工作台导航与模块 | `GET /workspace/navigation`、`GET /workspace/modules/{module_key}/page-data` |
| 研发材料与对象 | `GET /research/materials/search`、`POST /research/material-objects/compare` |
| 测试数据导入 | `GET /testing/data-uploads`、`POST /testing/data-uploads` |
| AI 助手 | `POST /assistant/runs`、`POST /assistant/tools/run` |

后端启动后，可在 [接口文档](http://127.0.0.1:8000/docs) 查看完整路径和请求参数。

## AI 配置

AI 密钥只通过本地环境变量或 `backend\.env` 读取，不写入前端或源码。可参考 `backend\.env.example`：

```text
RUIKON_BASE_URL=https://api.ruikon.com/v1
RUIKON_API_KEY=
MATERIAL_AI_MODEL=gpt-5.4-mini
```

不配置密钥时，系统仍可运行，并使用内置的新材料工具路由完成表单填报、材料对比、配方优化和实验方案生成。

## MySQL 数据库

后端启动时会连接本机 MySQL，自动创建并初始化 `new_material` 数据库。默认读取以下变量：

```text
NEW_MATERIAL_DB_HOST=127.0.0.1
NEW_MATERIAL_DB_PORT=3306
NEW_MATERIAL_DB_NAME=new_material
NEW_MATERIAL_DB_USER=root
NEW_MATERIAL_DB_PASSWORD=
```

如果本机已存在 `SHOP_AGENT_DB_USERNAME` 和 `SHOP_AGENT_DB_PASSWORD`，系统会自动复用。页面菜单和每页渲染数据都写入 MySQL 的 `modules`、`page_data` 和 `system_meta` 表，前端通过后端接口获取。

## 验证命令

```powershell
python -m pytest backend\tests -q
cd frontend
npm test
npm run build
```

## 软著文档生成

先启动系统并生成截图：

```powershell
cd frontend
npm run screenshots
cd ..
```

生成 DOCX：

```powershell
python scripts\generate_soft_copyright_doc.py
```

输出路径：

```text
artifacts\docs\新材料研发项目智能管理系统软件著作权申请说明书.docx
```
