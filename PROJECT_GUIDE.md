# CRO CRM 系统 — 项目指南

## 项目概述

赛赋医药（SAFE）CRO CRM 系统，覆盖临床前 CRO 的全量 BD 工作流：

- **客户管理**：申办方信息、联系人、区域分组
- **BD 活动**：拜访/电话/会议/方案/谈判 全记录
- **商机看板**：6 阶段 Pipeline 拖拽，健康度自动计算
- **报价系统**：Word 模板导入 → 变量驱动 → 阶梯定价 → Word 导出，支持套餐/散行混合选择
- **合同回款**：合同管理、付款里程碑、回款追踪
- **BD 工作台**：商机看板 + 活动日历 + 任务管理 统一界面
- **数据看板**：商机漏斗/获客分析/BD 活跃度/报价转化/回款率
- **AI 智能体**：DeepSeek 驱动的客户简报/周报汇总/数据问询
- **钉钉集成**：消息推送、DING 提醒（预留）

---

## 技术架构

| 层级 | 技术选型 |
|------|----------|
| 后端框架 | Django 6.0 + Django REST Framework |
| 后台界面 | django-unfold（现代化 Admin 主题） |
| 前端 | Vanilla JavaScript（ECharts + FullCalendar + SortableJS，无框架依赖） |
| 数据库 | PostgreSQL 18（开发可用 SQLite，生产必须 PG） |
| AI | DeepSeek API（通过 openai Python SDK 调用） |
| 文档生成 | python-docx（Word 报价单导出） |
| 部署 | Django runserver（开发）/ Gunicorn + Nginx（生产） |

---

## 目录结构

```
cro_crm/
├── manage.py                          Django 命令行入口
│
├── config/                            项目配置
│   ├── settings.py                    全局设置（数据库/缓存/DRF/Unfold/国际化）
│   ├── urls.py                        根路由
│   └── wsgi.py                        WSGI 入口
│
├── crm/                               核心业务应用（CRM核心）
│   ├── models.py                      全部 30 张数据表（~1200行）★
│   ├── admin.py                       Admin 管理界面（~880行）★
│   ├── views.py                       15 个 DRF ViewSet API
│   ├── serializers.py                 15 个 DRF Serializer
│   ├── urls.py                        API 路由
│   ├── export.py                      Word 报价单导出（python-docx）
│   ├── ai_service.py                  AI 服务层（DeepSeek 调用）
│   ├── ai_views.py                    AI 接口入口
│   └── management/commands/           管理命令（数据导入/健康度重算）
│
├── dashboard/                         数据看板应用
│   ├── views.py                       10 个 API + 6 个页面视图
│   ├── urls.py                        页面 + API 路由
│   └── templates/dashboard/
│       ├── index.html                 数据看板（图表总览）
│       ├── workspace.html             BD 工作台（看板+日历+任务）
│       ├── kanban.html                商机看板
│       ├── calendar.html              BD 活动日历
│       ├── ai.html                    AI 智能体中心
│       └── weekly.html                BD 周报
│
├── integration/                       外部集成应用
│   ├── dingtalk.py                    钉钉 API 客户端 + CRM 通知器
│   ├── views.py                       钉钉回调接口
│   └── urls.py                        集成路由
│
├── templates/admin/                    Admin 自定义模板
│   ├── base.html                      全局 AI 聊天 + 帮助系统
│   ├── quote_load_template.html       报价模板选择页（品系筛选+套餐）
│   └── crm/
│       ├── account/change_form.html   客户详情页 AI 简报按钮
│       └── quote/change_form.html     报价编辑页快捷按钮 + 版本差异
│
├── import_templates.py               从 Word 导入报价模板（312行）
├── setup_pricing.py                  批量设置阶梯定价
├── migrate_data.py                   数据处理/迁移（品系改名/标签/Study）
├── fix_template_variables.py         模板变量修复
├── setup_demo.py / seed_workspace_data.py  演示数据/TEST数据
├── test_*.py（5个）                   测试脚本
└── analyze_*.py（3个）                诊断分析脚本
```

★ = 最核心文件，改动最频繁

---

## 核心业务模型关系

```
Account（申办方）
  ├── Contact（联系人）
  ├── BDActivity（BD活动）
  ├── Opportunity（商机）
  │     ├── BDActivity（关联活动）
  │     └── Quote（报价单）
  │           └── QuoteLineItem（报价行）
  │                 ├── 变量：dose_groups/animals_per_group/animal_count/timepoints/sample_count
  │                 └── 来源：QuoteTemplateItem（模板行）
  ├── Contract（合同）
  │     └── PaymentMilestone（付款里程碑）
  └── Task（待办任务）

QuoteTemplate（报价模板组）
  └── Study（研究方案）
        └── QuoteTemplateItem（模板行/Cell）
              └── PricingConfig（定价配置）
                    └── PricingTier（阶梯折扣）

Species（实验动物品系）← AnimalCategory（品类）
  └── SpeciesInventory（库存）
```

---

## 报价引擎核心逻辑

```
模板行 {dose_groups} × {animals_per_group} = {animal_count}     ← 自动计算
       {animal_count} × {timepoints} × 2(雌雄) = {sample_count} ← 自动计算
       {animal_count} × 品系单价 = {animal_total}                 ← 自动计算

价格 = 参考报价 × 阶梯折扣(按animal_count) + 动物费(不打折)
```

BD 只需修改 `剂量组数`、`每组动物数`、`采血时间点`，其他全部自动计算。

---

## 版本管理

报价单编号格式：`QT-20260622-001-V2`

```
QT  = QuoTation
日期 = 创建日期
序号 = 当天第几份
V2  = 版本号（新建=V1，每次克隆+1）
```

克隆后 V2 页面顶部显示与 V1 的价格差异，V1 页面提示"已有新版本"。

---

## 权限体系

| 级别 | 说明 |
|------|------|
| `is_superuser` | 看全部数据，跨区域 |
| 普通 BD | 只看自己的客户/商机/活动/任务 |
| 数据看板 | 按区域筛选（华东/华北/华南等） |

---

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DEBUG` | `False` | 开发模式 |
| `SECRET_KEY` | 内置默认 | 生产环境务必更换 |
| `DATABASE_URL` | PostgreSQL 直连 | `postgres://user:pass@host:port/db` |
| `REDIS_URL` | — | Celery 任务队列（预留） |
| `DEEPSEEK_API_KEY` | — | AI 功能需要 |

---

## 团队角色与分工

### 4 人最小配置

| 角色 | 人 | 负责模块 |
|------|:--:|----------|
| **项目负责人** | 1 | 需求定义、业务规则、跨部门协调、验收 |
| **后端开发** | 1 | `crm/` 全部、定价引擎、Word 导出、AI 对接 |
| **前端开发** | 1 | `dashboard/` 6页面 + `templates/admin/` 定制 |
| **测试/运维** | 1 | 功能测试、数据验证、服务器部署、钉钉对接 |

### 6 人推荐配置

| 角色 | 人 | 负责模块 |
|------|:--:|----------|
| 项目负责人 | 1 | 业务架构、需求、验收标准 |
| 后端（报价线） | 1 | `crm/models.py` 报价部分、`export.py`、定价引擎、模板系统 |
| 后端（BD 线） | 1 | `crm/models.py` BD部分、`crm/views.py`、`dashboard/views.py` |
| 前端 | 1 | `dashboard/templates/` 全部、`templates/admin/` 定制 |
| 系统/集成 | 1 | `integration/`、PostgreSQL、服务器部署、CI/CD |
| 测试 | 1 | 测试脚本、用户手册、培训 |

### 工作模块划分

```
模块A：报价引擎（报价线后端）
  ├── crm/models.py（Quote/QuoteLineItem/QuoteTemplate/Study/PricingConfig）
  ├── crm/admin.py（报价相关 Admin）
  ├── crm/export.py（Word 导出）
  ├── import_templates.py / setup_pricing.py（模板与定价导入）
  └── 变量自动计算、阶梯折扣、版本克隆

模块B：BD 业务（BD 线后端）
  ├── crm/models.py（Account/Contact/BDActivity/Opportunity/Task/Contract）
  ├── crm/views.py（全部 ViewSet）
  ├── dashboard/views.py（看板 API + 工作台 API）
  └── 权限过滤、区域筛选、健康度计算

模块C：前端界面
  ├── dashboard/templates/dashboard/workspace.html（工作台）
  ├── dashboard/templates/dashboard/index.html（数据看板）
  ├── dashboard/templates/dashboard/kanban.html（商机看板）
  ├── dashboard/templates/dashboard/calendar.html（日历）
  ├── dashboard/templates/dashboard/ai.html（AI对话）
  ├── templates/admin/quote_load_template.html（模板选择页）
  └── templates/admin/base.html（AI聊天 + 帮助）

模块D：平台集成
  ├── integration/dingtalk.py（钉钉消息推送）
  ├── PostgreSQL 部署/备份
  ├── 服务器部署（Gunicorn + Nginx）
  └── 环境配置/CI/CD

模块E：AI 智能体
  ├── crm/ai_service.py（DeepSeek 调用）
  ├── crm/ai_views.py（API 接口）
  └── 提示词优化/上下文增强
```

---

## 开发流程

1. **需求** → 项目负责人确认，记录在 `PROJECT_GUIDE.md`
2. **开发** → 在对应模块开发，保持模型/视图/模板分工清晰
3. **自测** → `python test_*.py` 验证核心流程
4. **Code Review** → 至少一人审查后合并
5. **部署测试环境** → 项目负责人验收

---

## 开发环境启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置数据库（settings.py 中修改 DATABASES）

# 3. 初始化
python manage.py migrate
python manage.py createsuperuser

# 4. 导入数据（按顺序）
python import_templates.py      # 报价模板
python setup_pricing.py         # 定价配置
python migrate_data.py          # 数据迁移
python seed_workspace_data.py   # 测试数据

# 5. 启动
python manage.py runserver 8080
```

访问 http://127.0.0.1:8080/dashboard/workspace/

---

## 当前版本状态

- **版本号**：V0.9（内部测试版）
- **数据库**：PostgreSQL 18
- **用户**：admin / admin123
- **模板行**：312 个（5 个模板组）
- **研究方案**：77 个
- **品系**：17 个

---

> 最后更新：2026-06-22
> 维护者：赛赋医药 CRO CRM 项目组
