# CRO CRM 系统

医药行业 CRO 客户关系管理系统，参考行业 CRM 样例搭建。

## 功能模块

| 模块 | 功能 |
|------|------|
| 客户管理 | 药企客户信息、联系人、客户分级、标签 |
| 商务线索 | 线索录入、跟进、转化漏斗 |
| 报价管理 | CRO服务报价单、报价明细、折扣 |
| 合同管理 | 合同签署、回款节点、到期预警 |
| 竞标管理 | 招标信息、竞对分析、中标率 |
| 数据看板 | 线索漏斗、合同趋势、回款进度、竞价分析 |

## 快速启动

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 复制配置文件
cp .env.example .env
# 编辑 .env 填入实际配置
```

### 2. 启动数据库（Docker）

```bash
docker-compose up -d db redis
```

### 3. 初始化数据

```bash
python manage.py makemigrations crm dashboard integration
python manage.py migrate
python manage.py createsuperuser
```

### 4. 启动服务

```bash
python manage.py runserver
```

访问 http://localhost:8000/admin/

### 5. 生产部署

```bash
docker-compose up -d
```

## 钉钉集成配置

1. 登录钉钉开放平台：https://open.dingtalk.com
2. 创建企业内部应用，获取 AppKey / AppSecret / AgentID
3. 配置 `.env` 中的钉钉参数
4. 在钉钉后台配置回调 URL：`https://你的域名/api/integration/dingtalk/callback/`

## 技术栈

- **后端**：Django 4.2 + Django REST Framework
- **UI**：django-unfold（现代化 Admin 界面）
- **数据库**：PostgreSQL 15
- **缓存**：Redis 7
- **任务队列**：Celery
- **部署**：Docker + Gunicorn + Nginx

## 项目结构

```
cro_crm/
├── config/             # Django 项目配置
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── crm/                # 核心业务模块
│   ├── models.py       # 数据模型（客户/线索/报价/合同/竞标）
│   ├── admin.py        # Admin 界面配置
│   ├── views.py        # REST API
│   └── serializers.py  # 序列化器
├── dashboard/          # 数据看板
│   └── views.py        # 统计图表 API
├── integration/        # 集成模块
│   ├── dingtalk.py     # 钉钉 SDK 封装
│   └── views.py        # 回调处理
├── docker-compose.yml
├── Dockerfile
├── manage.py
└── requirements.txt
```
