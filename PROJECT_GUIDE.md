# CRO CRM 系统 — 项目指南

> 最后更新：2026-06-22 | 维护者：赛赋医药 CRO CRM 项目组 | 版本：V1.0

---

## 一、项目概述

赛赋医药（SAFE）CRO CRM 系统，覆盖临床前 CRO 的全量 BD 工作流：

- **客户管理**：申办方信息、联系人、决策链、分级（S/A/B/C/D）、公海池
- **BD 活动**：11种活动类型（拜访/电话/会议/方案/谈判/宴请等）
- **商机看板**：8 阶段 Pipeline 拖拽，健康度自动计算，概率动态调整
- **报价系统**：模板驱动（312行）→ 变量联动计算 → 阶梯定价 → Word 导出 → 版本克隆
- **合同回款**：合同管理、回款里程碑、OA 数据只读回流
- **BD 工作台**：商机看板 + 活动日历 + 任务管理，统一操作界面
- **数据看板**：商机漏斗/BD活跃度/获客分析/报价转化/回款率/业绩统计/细分领域
- **AI 智能体**：DeepSeek 驱动的客户简报/周报汇总/数据问询/AI 聊天

---

## 二、技术架构

| 层级 | 技术 | 说明 |
|------|------|------|
| 后端 | Django 6.0 + DRF | REST API + Admin |
| 管理界面 | django-unfold | 现代化 Admin 主题 |
| 前端 | 原生 JavaScript | 无框架，fetch() + DOM（ECharts/FullCalendar/SortableJS） |
| 数据库 | PostgreSQL 18（生产）/ SQLite（开发） | pg_trgm 模糊搜索 |
| AI | DeepSeek API | OpenAI 兼容接口 |
| 文档生成 | python-docx | 报价单 Word 导出 |
| API 文档 | drf-spectacular + Swagger | 代码自动生成，零维护 |
| ER 图 | Django Extensions + Graphviz | 一条命令自动生成 |
| 部署 | Docker + Gunicorn + Nginx | 生产环境 |
| 移动端 | 钉钉 H5 微应用 | P0 阶段 |

---

## 三、完整目录结构（按文件逐一说明）

### 3.1 项目配置 `config/`

| 文件 | 类型 | 行数 | 说明 | 修改频率 |
|------|------|------|------|----------|
| `config/settings.py` | 后端·配置 | ~210 | 数据库/DRF/Unfold/API文档/缓存/国际化 | 中 |
| `config/urls.py` | 后端·路由 | ~25 | 根路由（admin/、api/、dashboard/、Swagger） | 低 |
| `config/wsgi.py` | 后端·部署 | ~5 | WSGI 入口 | 不用改 |

### 3.2 核心业务 `crm/`

#### 数据模型 `crm/models/`（已拆分为 9 个文件）

| 文件 | 类型 | 行数 | 包含模型 | 对应业务模块 |
|------|------|------|----------|-------------|
| `models/__init__.py` | 后端·模型 | ~45 | 包入口，统一导出 | 所有模块 |
| `models/reference.py` | 后端·模型 | ~60 | Region, AnimalCategory, Species, SpeciesInventory, DrugTypeConfig | 配置数据（品系/区域/药物类型） |
| `models/account.py` | 后端·模型 | ~80 | Account, Contact, UserProfile | 客户管理 |
| `models/activity.py` | 后端·模型 | ~50 | BDActivity, Task | BD 活动 |
| `models/opportunity.py` | 后端·模型 | ~80 | Opportunity, CompetitorIntel, calculate_opportunity_health() | 商机管理 |
| `models/template.py` | 后端·模型 | ~80 | QuoteTemplate, Study, QuoteTemplateItem | 报价模板 |
| `models/pricing.py` | 后端·模型 | ~40 | PricingConfig, PricingTier | 定价配置 |
| `models/quotation.py` | 后端·模型 | ~200 | Quote, QuoteLineItem, CostBreakdownRow | 报价单（核心） |
| `models/contract.py` | 后端·模型 | ~40 | Contract, PaymentMilestone | 合同回款 |
| `models/messaging.py` | 后端·模型 | ~100 | EmailAccount, EmailMessage, WeeklyReport | 邮件/周报 |

#### Admin 管理界面 `crm/admin/`（已拆分为 10 个文件）

| 文件 | 类型 | 行数 | 包含 Admin 类 | 对应业务模块 |
|------|------|------|---------------|-------------|
| `admin/__init__.py` | 后端·Admin | ~30 | 包入口，自动导入 + inlines 注入 | 所有模块 |
| `admin/inlines.py` | 后端·Admin | ~75 | ContactInline, BDActivityInline, CostBreakdownInline, QuoteLineItemInline, QuoteTemplateItemInline, PricingTierInline, PaymentMilestoneInline | 内联类（共用） |
| `admin/account.py` | 后端·Admin | ~65 | AccountAdmin, ContactAdmin | 客户管理 |
| `admin/activity.py` | 后端·Admin | ~55 | BDActivityAdmin | BD 活动 |
| `admin/opportunity.py` | 后端·Admin | ~55 | OpportunityAdmin | 商机管理 |
| `admin/reference.py` | 后端·Admin | ~70 | CompetitorIntelAdmin, RegionAdmin, UserProfileAdmin, SpeciesAdmin, AnimalCategoryAdmin, DrugTypeConfigAdmin | 配置数据 |
| `admin/template.py` | 后端·Admin | ~80 | QuoteTemplateAdmin, StudyAdmin, QuoteTemplateItemAdmin, PricingConfigAdmin | 报价模板 |
| `admin/quotation.py` | 后端·Admin | ~230 | QuoteAdmin（含 clone_quote/load_template/export_word 全部自定义逻辑） | 报价单（核心） |
| `admin/contract.py` | 后端·Admin | ~35 | ContractAdmin | 合同回款 |
| `admin/messaging.py` | 后端·Admin | ~95 | EmailAccountAdmin, EmailMessageAdmin, WeeklyReportAdmin, TaskAdmin | 邮件/周报/任务 |

#### API & 业务逻辑 `crm/`

| 文件 | 类型 | 行数 | 说明 | 对应业务模块 |
|------|------|------|------|-------------|
| `crm/views.py` | 后端·API | ~200 | 15个 DRF ViewSet（AccountViewSet/ContactViewSet/BDActivityViewSet/OpportunityViewSet/QuoteViewSet/TaskViewSet 等） | 所有模块 |
| `crm/serializers.py` | 后端·API | ~80 | 15个 DRF Serializer（含 account_name/activity_type_display 等附加字段） | 所有模块 |
| `crm/urls.py` | 后端·路由 | ~30 | DRF router 注册所有 API 路由 | 所有模块 |
| `crm/export.py` | 后端·业务 | ~150 | Word 报价单导出（python-docx，生成正式报价单文档） | 报价 |
| `crm/ai_service.py` | 后端·AI | ~120 | DeepSeek API 调用（客户简报/周报汇总/数据问询/AI聊天） | AI |
| `crm/ai_views.py` | 后端·API | ~50 | AI 智能体 HTTP 接口 | AI |

#### 数据库迁移 `crm/migrations/`

| 文件 | 类型 | 说明 |
|------|------|------|
| `migrations/0001_initial.py` | 后端·迁移 | 初始建表（30张表） |
| `migrations/0002-0009*.py` | 后端·迁移 | 增量变更（品系激活/单价/报价编号/Study结构/版本克隆/时间点/定价） |

### 3.3 数据看板 `dashboard/`

| 文件 | 类型 | 行数 | 说明 | 对应业务模块 |
|------|------|------|------|-------------|
| `dashboard/views.py` | 后端·API+页面 | ~300 | 10个数据API（漏斗/活跃度/获客/转化率/回款率）+ 6个页面视图 | 数据看板 |
| `dashboard/urls.py` | 后端·路由 | ~20 | 页面路由 + API 路由 | 数据看板 |

#### 前端页面 `dashboard/templates/dashboard/`

| 文件 | 类型 | 行数 | JS 量 | 说明 | 对应业务模块 |
|------|------|------|-------|------|-------------|
| `workspace.html` | **前端** | 681 | ★★★ 大 | **BD 工作台**：商机看板（SortableJS拖拽）+ 活动日历（FullCalendar）+ 任务列表。三个Tab切换，卡片hover快捷按钮，右侧抽屉面板。核心前端文件。 | 商机/BD活动/任务 |
| `index.html` | **前端** | 226 | ★★★ 大 | **数据看板**：ECharts 图表总览（概览卡片/漏斗/活跃度/获客饼图/转化率折线/回款率仪表盘），含 getChart() 实例管理。 | 数据看板 |
| `kanban.html` | **前端** | 108 | ★★ 中 | 商机看板（旧版独立页），6列拖拽，按区域/BD/热度筛选。 | 商机 |
| `ai.html` | **前端** | 125 | ★★ 中 | AI 智能体中心，4个Agent入口（客户洞察/周报汇总/数据问询/AI聊天浮动窗）。 | AI |
| `weekly.html` | **前端** | 102 | ★ 小 | BD 周报页面，AI生成+手动编辑，历史周报列表。 | BD活动 |
| `calendar.html` | **前端** | 49 | ★ 小 | FullCalendar 活动日历（月/周/日视图），与 workspace.html 中的日历Tab互补。 | BD活动 |

### 3.4 Admin 自定义模板 `templates/admin/`

| 文件 | 类型 | 行数 | JS 量 | 说明 | 对应业务模块 |
|------|------|------|-------|------|-------------|
| `templates/admin/base.html` | **前端** | 232 | ★★ 中 | Admin 全局基模板覆盖：侧边栏 AI 聊天悬浮窗 + 帮助系统。所有 Admin 页面继承。 | 全局 |
| `templates/admin/quote_load_template.html` | **前端** | 206 | ★★ 中 | **报价模板选择页**：品系筛选下拉 + 药物类型筛选 + 模板列表(显示内容摘要) + 套餐勾选。核心前端文件。 | 报价 |
| `templates/admin/crm/account/change_form.html` | **前端** | 33 | ★ 小 | 客户详情页 AI 简报按钮。 | 客户 |
| `templates/admin/crm/quote/change_form.html` | **前端** | 11 | ★ 小 | 报价单编辑页顶部快捷按钮容器（由 QuoteAdmin.changeform_view 注入 HTML）。 | 报价 |

### 3.5 外部集成 `integration/`

| 文件 | 类型 | 说明 | 模块 |
|------|------|------|------|
| `integration/dingtalk.py` | 后端·集成 | 钉钉 API 客户端 + CRM 通知器（消息推送/DING提醒） | 钉钉 |
| `integration/views.py` | 后端·API | 钉钉回调接口 | 钉钉 |
| `integration/urls.py` | 后端·路由 | 集成路由 | 钉钉 |

### 3.6 脚本 `scripts/`

| 目录/文件 | 类型 | 说明 | 模块 |
|-----------|------|------|------|
| `scripts/setup/import_templates.py` | 工具 | 从 Word 导入报价模板（312行） | 报价 |
| `scripts/setup/setup_pricing.py` | 工具 | 批量设置阶梯定价 | 报价·定价 |
| `scripts/setup/migrate_data.py` | 工具 | 数据处理/迁移（品系改名/标签/Study） | 配置 |
| `scripts/setup/fix_template_variables.py` | 工具 | 模板变量修复 | 报价 |
| `scripts/setup/seed_workspace_data.py` | 工具 | 演示数据/TEST数据生成 | 测试 |
| `scripts/setup/setup_org_accounts.py` | 工具 | 创建12个组织架构账号 | 系统 |
| `scripts/test/test_auto_calc.py` | 测试 | 验证变量联动计算逻辑 | 报价 |
| `scripts/test/test_version_clone.py` | 测试 | 验证版本克隆功能 | 报价 |
| `scripts/test/test_full_flow.py` | 测试 | 端到端全流程测试 | 报价 |
| `scripts/test/test_5_quotes.py` | 测试 | 批量生成5种类型报价单 | 报价 |
| `scripts/analyze/analyze_variables.py` | 分析 | 模板变量使用情况分析 | 报价 |
| `scripts/analyze/analyze_sample_count.py` | 分析 | 样本数计算逻辑诊断 | 报价 |
| `scripts/analyze/analyze_half_sex.py` | 分析 | 半性别模型处理 | 报价 |
| `scripts/docgen/generate_v2.py` | 文档 | 生成需求规格说明书 V2.0 | 文档 |
| `scripts/docgen/gen_announcement.py` | 文档 | 生成项目组成立公告 | 文档 |
| `scripts/docgen/gen_templates.py` | 文档 | 生成13个项目文件模板 | 文档 |
| `scripts/docgen/gen_work_allocation.py` | 文档 | 生成项目组工作分配表 | 文档 |
| `scripts/docgen/gen_doc_guide.py` | 文档 | 生成文档编写指南 | 文档 |
| `scripts/docgen/gen_weekly_todo.py` | 文档 | 生成本周待办 | 文档 |

### 3.7 根目录文件

| 文件 | 类型 | 说明 |
|------|------|------|
| `manage.py` | 后端·入口 | Django 命令行入口 |
| `requirements.txt` | 配置 | Python 依赖清单（drf-spectacular/django-extensions 等） |
| `Dockerfile` | 部署 | Docker 容器构建文件 |
| `docker-compose.yml` | 部署 | Docker 编排 |
| `.env` | 配置 | 环境变量（SECRET_KEY/数据库密码等，不提交Git） |
| `.gitignore` | 配置 | Git 忽略规则 |
| `fixtures/seed_data.json` | 数据 | 29,760行种子数据（30张表完整数据） |
| `fixtures/README.md` | 文档 | 种子数据使用说明 |
| `PROJECT_GUIDE.md` | 文档 | 本文档 |
| `DESIGN.md` | 文档 | 设计决策记录 |

---

## 四、前端/后端 分类总览

### 后端文件（Python）：共 45 个

```
config/settings.py, urls.py, wsgi.py                              ← 配置
crm/models/*.py（9个文件）                                        ← 数据模型
crm/admin/*.py（10个文件）                                        ← Admin 后台
crm/views.py, serializers.py, urls.py                             ← REST API
crm/export.py, ai_service.py, ai_views.py                         ← 业务逻辑
crm/migrations/*.py（10个文件）                                   ← 数据库迁移
dashboard/views.py, urls.py                                       ← 看板后端
integration/dingtalk.py, views.py, urls.py                        ← 钉钉集成
scripts/（24个.py文件）                                           ← 工具/测试/文档
manage.py                                                         ← 入口
```

### 前端文件（HTML/CSS/JS）：共 10 个

```
dashboard/templates/dashboard/workspace.html    ← ★ 681行，BD工作台(最复杂)
dashboard/templates/dashboard/index.html        ← ★ 226行，数据看板
dashboard/templates/dashboard/kanban.html        ← 108行，商机看板
dashboard/templates/dashboard/ai.html            ← 125行，AI智能体
dashboard/templates/dashboard/weekly.html        ← 102行，周报
dashboard/templates/dashboard/calendar.html      ←  49行，活动日历
templates/admin/base.html                        ← 232行，全局AI聊天+帮助
templates/admin/quote_load_template.html         ← ★ 206行，报价模板选择
templates/admin/crm/account/change_form.html     ←  33行，客户AI简报
templates/admin/crm/quote/change_form.html       ←  11行，报价快捷按钮
```

### 前端工作量评级

| 文件 | JS量 | 复杂原因 |
|------|------|---------|
| `workspace.html` | ★★★ | SortableJS拖拽 + FullCalendar + 抽屉面板 + 任务管理 + 三Tab交互 |
| `index.html` | ★★★ | ECharts 多实例管理 + 6种图表 + 区域筛选联动 |
| `quote_load_template.html` | ★★ | 多选筛选联动 + 套餐展开 + 批量提交 |
| `ai.html` | ★★ | 浮动窗 + SSE 流式响应 |
| `base.html` | ★★ | 全局注入 + WebSocket |
| 其余5个 | ★ | 基础列表/表单/日历 |

---

## 五、按业务模块映射

### 报价模块（核心·最大）

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/quotation.py`, `crm/models/template.py`, `crm/models/pricing.py` |
| Admin | `crm/admin/quotation.py`, `crm/admin/template.py`, `crm/admin/inlines.py`（QuoteLineItemInline） |
| API | `crm/views.py`（QuoteViewSet）, `crm/serializers.py`（QuoteSerializer） |
| 前端 | `templates/admin/quote_load_template.html`, `templates/admin/crm/quote/change_form.html` |
| 业务逻辑 | `crm/export.py`（Word导出） |
| 工具 | `scripts/setup/import_templates.py`, `scripts/setup/setup_pricing.py` |
| 测试 | `scripts/test/test_auto_calc.py`, `test_version_clone.py`, `test_full_flow.py`, `test_5_quotes.py` |

### 客户管理

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/account.py` |
| Admin | `crm/admin/account.py`, `crm/admin/inlines.py`（ContactInline, BDActivityInline） |
| 前端 | `templates/admin/crm/account/change_form.html` |

### 商机管理

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/opportunity.py`（含健康度自动计算算法） |
| Admin | `crm/admin/opportunity.py` |
| 前端 | `dashboard/templates/dashboard/workspace.html`（商机看板Tab）, `dashboard/templates/dashboard/kanban.html` |

### BD 活动

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/activity.py` |
| Admin | `crm/admin/activity.py` |
| 前端 | `dashboard/templates/dashboard/workspace.html`（日历Tab + 任务Tab）, `dashboard/templates/dashboard/calendar.html`, `weekly.html` |

### 合同回款

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/contract.py` |
| Admin | `crm/admin/contract.py`, `crm/admin/inlines.py`（PaymentMilestoneInline） |

### 数据看板

| 层次 | 文件 |
|------|------|
| 后端 | `dashboard/views.py`, `dashboard/urls.py` |
| 前端 | `dashboard/templates/dashboard/index.html` |

### AI 智能体

| 层次 | 文件 |
|------|------|
| 后端 | `crm/ai_service.py`（DeepSeek API）, `crm/ai_views.py`（HTTP接口） |
| 前端 | `dashboard/templates/dashboard/ai.html`, `templates/admin/base.html`（AI聊天悬浮窗） |

### 配置管理

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/reference.py` |
| Admin | `crm/admin/reference.py` |

### 钉钉集成

| 层次 | 文件 |
|------|------|
| 后端 | `integration/dingtalk.py`, `integration/views.py`, `integration/urls.py` |

### 邮件/周报

| 层次 | 文件 |
|------|------|
| 数据模型 | `crm/models/messaging.py` |
| Admin | `crm/admin/messaging.py` |
| 前端 | `dashboard/templates/dashboard/weekly.html` |

---

## 六、权限体系

| 级别 | 系统角色 | 数据范围 |
|------|---------|---------|
| superuser | 李秀秀/郝强/王姣/报价组4人/admin | 全部数据 |
| staff + region filter | 大区总监 | 管辖区域内 |
| staff + bd_owner filter | BD经理/专员 | 仅自己的客户/商机/活动 |

---

## 七、多人开发防冲突指南

### 不会冲突的场景（不同文件）

| 场景 | 后端A 改 | 前端 改 | 冲突？ |
|------|---------|---------|--------|
| 完善报价模板Admin | `crm/admin/template.py` | `templates/admin/quote_load_template.html` | ✅ 不冲突 |
| 增加客户字段 | `crm/models/account.py` + `crm/admin/account.py` | `templates/admin/crm/account/change_form.html` | ✅ 不冲突 |
| 优化看板 | `dashboard/views.py` | `dashboard/templates/dashboard/workspace.html` | ✅ 不冲突 |

### 会冲突的场景（同一个文件）

| 场景 | 风险 | 解决 |
|------|------|------|
| 两个后端同时改 views.py | ⚠️ 冲突 | views.py 后续拆分 |
| 两个前端同时改 workspace.html | ⚠️ 冲突 | JS 抽成独立文件后解决 |

---

## 八、开发环境启动

```bash
# 1. 克隆代码
git clone <仓库地址>
cd cro_crm

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库
python manage.py migrate

# 4. 加载种子数据（30张表完整测试数据）
python manage.py loaddata fixtures/seed_data.json

# 5. 创建管理员（如种子数据未含）
python manage.py createsuperuser

# 6. 启动
python manage.py runserver 0.0.0.0:8080
```

访问：
- Admin 后台：http://127.0.0.1:8080/admin/ （admin / admin123）
- BD 工作台：http://127.0.0.1:8080/dashboard/workspace/
- API 文档：http://127.0.0.1:8080/api/docs/
- OpenAPI Schema：http://127.0.0.1:8080/api/schema/

### 开发工具

```bash
# 更新 ER 图
python manage.py graph_models crm --all-applications -o 项目文档模板/er_diagram.svg

# 导出种子数据（数据有变动后）
PYTHONIOENCODING=utf-8 python manage.py dumpdata crm --indent 2 > fixtures/seed_data.json
```

---

## 九、当前版本状态

| 项目 | 值 |
|------|-----|
| 版本号 | V0.9（内部测试版） |
| 数据库 | PostgreSQL 18（端口 5433） |
| 数据模型 | 30 张表 |
| 模板行 | 312 个（5 个模板组，缺 45+ 待补） |
| 研究方案 | 77 个 |
| 品系 | 17 个 |
| 用户账号 | 12 个 |
| 后端文件 | 45 个 .py |
| 前端文件 | 10 个 .html（JS 内嵌） |
| 后端总行数 | ~6,000 行 |
| 前端总行数 | ~1,800 行 |
| Git 提交 | 3 次 |
