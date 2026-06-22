#!/usr/bin/env python3
"""生成项目章程 Word 文档"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from datetime import date

doc = Document()

# ===== 样式设置 =====
style = doc.styles['Normal']
font = style.font
font.name = '微软雅黑'
font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

for level in range(1, 4):
    heading_style = doc.styles[f'Heading {level}']
    heading_style.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    heading_style.font.name = '微软雅黑'
    heading_style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers), style='Light Grid Accent 1')
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(9)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = str(val)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
    return table

# ============================================================
# 封面
# ============================================================
doc.add_paragraph()
doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('CRO CRM 系统')
run.font.size = Pt(28)
run.font.bold = True
run.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('项目章程与团队指南')
run.font.size = Pt(16)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run(f'版本：V1.0\n').font.size = Pt(11)
info.add_run(f'日期：{date.today()}\n').font.size = Pt(11)
info.add_run('项目归属：赛赋医药 · 商务部').font.size = Pt(11)

doc.add_page_break()

# ============================================================
# 1. 项目概述
# ============================================================
doc.add_heading('一、项目概述', level=1)
doc.add_paragraph(
    'CRO CRM 系统是赛赋医药商务部门的数字化工作平台，覆盖临床前 CRO 的全量 BD 工作流：'
    '客户管理、BD 活动记录、商机 Pipeline 看板、报价方案生成（含 Word 导出）、合同回款追踪、'
    'BD 数据看板，以及 AI 辅助分析。系统采用 B/S 架构，PC 端通过浏览器访问，后续接入钉钉移动端。'
)

doc.add_heading('1.1 业务范围', level=2)
add_table(doc, ['模块', '说明', '核心用户'], [
    ['客户管理', '申办方信息、联系人、区域分组', 'BD 团队'],
    ['BD 活动', '拜访/电话/会议/方案提交/商务谈判全记录', 'BD 团队'],
    ['商机看板', '6 阶段 Pipeline 拖拽，健康度自动计算', 'BD 团队'],
    ['报价系统', 'Word 模板导入→变量驱动→阶梯定价→Word 导出', '报价组'],
    ['合同回款', '合同管理、付款里程碑、回款追踪', 'BD + 报价组'],
    ['BD 工作台', '商机看板 + 活动日历 + 任务管理 统一操作界面', 'BD 团队'],
    ['数据看板', '商机漏斗/获客分析/BD 活跃度/报价转化/回款率', '管理层'],
    ['AI 智能体', '客户简报/周报汇总/数据问询', 'BD + 管理层'],
    ['钉钉集成', '消息推送、DING 提醒（预留）', '全员'],
])

doc.add_heading('1.2 技术架构', level=2)
add_table(doc, ['层级', '技术选型', '说明'], [
    ['后端框架', 'Django 6.0 + Django REST Framework', 'Python 生态，ORM 成熟'],
    ['后台界面', 'django-unfold', '现代化 Admin，无需额外前端框架'],
    ['前端', 'Vanilla JS + ECharts + FullCalendar', '无框架依赖，轻量'],
    ['数据库', 'PostgreSQL 18', '企业级，支持并发，免费'],
    ['AI', 'DeepSeek API（OpenAI 兼容）', '国产模型，成本低'],
    ['文档导出', 'python-docx', 'Word 报价单生成'],
    ['部署', 'Gunicorn + Nginx（生产）', 'Linux 服务器'],
])

doc.add_page_break()

# ============================================================
# 2. 团队组织
# ============================================================
doc.add_heading('二、团队组织', level=1)

doc.add_paragraph(
    '根据赛赋医药现有人员配置，项目团队由业务部门和 IT 部门共同组成：'
    '业务部门分为报价组和 BD 组，IT 部门包括 1 名开发 + 1 名运维。'
)

doc.add_heading('2.1 团队架构', level=2)

add_table(doc, ['角色', '姓名', '部门', '投入比例', '职责概要'], [
    ['项目负责人', '（待定）', '商务部', '50%', '需求定义、业务规则、验收标准、跨部门协调'],
    ['业务负责人（报价）', '（待定）', '报价组', '30%', '报价模板维护、定价规则、导出格式确认'],
    ['业务负责人（BD）', '（待定）', 'BD 组', '30%', 'BD 流程优化、看板规则、活动类型定义'],
    ['软件开发', '（待定）', 'IT 部', '100%', '全部代码开发、技术方案、AI 接口对接'],
    ['运维/集成', '（待定）', 'IT 部', '50%', '服务器部署、数据库管理、钉钉对接、安全合规'],
])

doc.add_heading('2.2 业务线与技术线协作关系', level=2)

doc.add_paragraph(
    '业务线和 IT 线是两个独立的汇报线，在项目中形成「需求→开发→验收」的协作闭环：'
)

add_table(doc, ['环节', '负责方', '输出物'],
[
    ['需求提出', '业务负责人（报价/BD）', '需求描述 + 业务规则 + 样例数据'],
    ['技术方案', '软件开发', '设计文档 + 原型截图'],
    ['需求确认', '项目负责人', '签字确认'],
    ['开发实现', '软件开发', '代码 + 测试脚本'],
    ['部署上线', '运维/集成', '服务器可访问链接'],
    ['功能验收', '业务负责人 + 项目负责人', '验收通过 / 修改意见'],
    ['用户培训', '业务负责人', '操作手册 + 培训会'],
])

doc.add_page_break()

# ============================================================
# 3. 模块分工
# ============================================================
doc.add_heading('三、模块分工（以 2 人 IT 团队为基础）', level=1)

doc.add_paragraph(
    'IT 团队仅有 2 人（1 开发 + 1 运维），因此不按模块拆分开发人员。'
    '开发人员负责全部代码，运维人员负责平台和环境。以下按开发优先级排列：'
)

doc.add_heading('3.1 开发优先级', level=2)

add_table(doc, ['优先级', '模块', '核心功能', '业务对口人'],
[
    ['P0', '报价引擎', '模板管理、变量驱动、阶梯定价、Word 导出、版本克隆', '报价组'],
    ['P0', '报价 Admin 界面', '模板选择页（品系筛选/套餐）、报价编辑页、定价配置页', '报价组'],
    ['P1', 'BD 工作台', '商机看板（拖拽）、活动日历、任务管理', 'BD 组'],
    ['P1', '客户与商机', '客户管理、商机 Pipeline、BD 活动记录', 'BD 组'],
    ['P1', '数据看板', '商机漏斗、BD 活跃度、报价分析、回款率', '管理层'],
    ['P2', '合同回款', '合同管理、付款里程碑、回款追踪', '报价组'],
    ['P2', 'AI 智能体', '客户简报、周报汇总、AI 对话', 'BD + 管理层'],
    ['P3', '钉钉集成', '消息推送、DING 提醒、移动端访问', '全员'],
])

doc.add_heading('3.2 报价线（核心）', level=2)
doc.add_paragraph(
    '报价是 CRM 系统的核心功能，也是最复杂的模块。报价组需要深度参与：'
)
add_table(doc, ['任务', '业务方（报价组）', 'IT 方（开发）'],
[
    ['模板整理', '从历史报价单中整理出标准模板行（Word 单元格级）', '编写 import_templates.py 导入'],
    ['变量定义', '确认哪些数字是变量（动物数/剂量组/时间点等）', '实现自动计算逻辑'],
    ['定价规则', '确定每个服务的参考价格和阶梯折扣规则', '编写 setup_pricing.py 配置'],
    ['导出格式', '提供 Word 模板样例，确认表格结构', '实现 export.py 导出'],
    ['验收测试', '创建真实报价单，逐行核对内容和价格', '修复 Bug'],
    ['日常维护', '后续新增/修改模板行和定价', '提供 Admin 管理界面'],
])

doc.add_heading('3.3 BD 线', level=2)
add_table(doc, ['任务', '业务方（BD 组）', 'IT 方（开发）'],
[
    ['客户体系', '确认客户分类、区域划分规则', '实现 Account/Region/Contact 模型'],
    ['BD 活动类型', '定义活动分类（拜访/电话/会议等）', '实现 BDActivity 模型 + Admin'],
    ['商机阶段', '确认 Pipeline 阶段（6个阶段已定）', '实现看板 + 拖拽切换'],
    ['工作台设计', '确认工作台布局（看板+日历+任务）', '实现 workspace.html'],
    ['数据看板', '确认想看哪些指标', '实现 dashboard API + 图表'],
])

doc.add_page_break()

# ============================================================
# 4. IT 运维分工
# ============================================================
doc.add_heading('四、IT 人员分工细则', level=1)

doc.add_heading('4.1 软件开发（1 人，全职）', level=2)
add_table(doc, ['大类', '具体内容'],
[
    ['后端开发', 'Django Model 设计、DRF API 开发、Admin 界面定制、Word 导出'],
    ['前端开发', '工作台/看板/日历/数据看板/AI 对话 页面开发（Vanilla JS + ECharts）'],
    ['业务逻辑', '变量自动计算、阶梯折扣、健康度计算、版本克隆'],
    ['AI 对接', 'DeepSeek API 调用、提示词工程、A/C 端对话'],
    ['数据导入', 'Word/Excel 模板导入脚本、历史数据迁移'],
    ['代码质量', '代码审查、测试脚本、技术文档'],
])

doc.add_heading('4.2 运维/集成（1 人，半职）', level=2)
add_table(doc, ['大类', '具体内容'],
[
    ['服务器管理', '采购/配置服务器、安装 PostgreSQL、Nginx 部署、SSL 证书'],
    ['数据库运维', 'PostgreSQL 备份策略、性能监控、数据迁移'],
    ['环境管理', '开发/测试/生产 环境隔离、CI/CD 流水线（可选）'],
    ['钉钉集成', '钉钉应用注册、API 权限申请、回调接口部署、消息推送测试'],
    ['安全合规', '用户权限审计、数据备份恢复、GDPR/数据安全法合规'],
    ['用户支持', '账号管理、权限分配、日常故障排查、操作培训'],
])

doc.add_page_break()

# ============================================================
# 5. 代码文件速查
# ============================================================
doc.add_heading('五、核心代码文件速查', level=1)
doc.add_paragraph('以下为日常开发和维护中最常涉及的文件（按修改频率排序）：')

add_table(doc, ['文件', '行数', '作用', '修改场景'],
[
    ['crm/models.py', '~1200', '全部 30 张数据表', '新增/修改字段、添加模型'],
    ['crm/admin.py', '~880', 'Admin 界面全部配置', '调整表单、字段集、列表显示'],
    ['dashboard/views.py', '~460', '看板 API + 工作台页面', '新增图表指标、修改 API'],
    ['crm/views.py', '~200', '15 个 ViewSet 全部 API', '新增/修改接口'],
    ['dashboard/workspace.html', '~680', 'BD 工作台页面', '调整看板布局、任务列表'],
    ['dashboard/index.html', '~230', '数据看板页面', '新增/调整图表'],
    ['crm/export.py', '~290', 'Word 报价单导出', '修改导出格式'],
    ['crm/ai_service.py', '~140', 'AI 接口调用', '优化提示词、切换模型'],
    ['templates/admin/quote_load_template.html', '~180', '模板选择页', '调整筛选条件、显示字段'],
    ['integration/dingtalk.py', '~160', '钉钉客户端', '新增消息类型、通知模板'],
])

doc.add_page_break()

# ============================================================
# 6. 开发环境
# ============================================================
doc.add_heading('六、开发环境', level=1)

doc.add_heading('6.1 快速启动', level=2)
doc.add_paragraph(
    '# 1. 安装依赖\n'
    'pip install -r requirements.txt\n\n'
    '# 2. 配置数据库（settings.py 中 DATABASES）\n\n'
    '# 3. 初始化\n'
    'python manage.py migrate\n'
    'python manage.py createsuperuser\n\n'
    '# 4. 导入业务数据\n'
    'python import_templates.py      # 报价模板（312行）\n'
    'python setup_pricing.py         # 定价配置\n'
    'python migrate_data.py          # 数据迁移\n'
    'python seed_workspace_data.py   # 测试数据\n\n'
    '# 5. 启动\n'
    'python manage.py runserver 8080\n\n'
    '# 访问 http://127.0.0.1:8080/dashboard/workspace/\n'
    '# 默认账号 admin / admin123'
)

doc.add_heading('6.2 数据库', level=2)
add_table(doc, ['环境', '数据库', '说明'],
[
    ['开发本机', 'SQLite（db.sqlite3）', '单机开发，无需安装'],
    ['测试服务器', 'PostgreSQL 18', '多人测试，需运维部署'],
    ['生产服务器', 'PostgreSQL 18', '正式环境，需备份策略'],
])

doc.add_page_break()

# ============================================================
# 7. 报价引擎公式
# ============================================================
doc.add_heading('七、报价引擎核心公式', level=1)

doc.add_paragraph(
    'BD 只需填写 3 个变量，其他全部自动计算：'
)

add_table(doc, ['变量', 'BD 填写', '自动计算', '公式'],
[
    ['剂量组数 (dose_groups)', '✓', '', '对照组+低+中+高 = 4-5组'],
    ['每组动物数 (animals_per_group)', '✓', '', '含雌雄合计，如 10'],
    ['采血时间点数 (timepoints)', '✓', '', '如 8 个时间点'],
    ['动物总数 (animal_count)', '', '✓', 'dose_groups × animals_per_group'],
    ['样本总数 (sample_count)', '', '✓', 'animal_count × timepoints × 2(雌雄)'],
    ['动物费 (animal_total)', '', '✓', 'animal_count × 品系单价'],
    ['最终价格 (price)', '', '✓', '参考价 × 阶梯折扣 + 动物费'],
])

doc.add_paragraph(
    '阶梯折扣规则（按 animal_count）：\n'
    '  0-20只 → 100%、21-50只 → 95%、51-100只 → 90%、101+只 → 85%\n'
    '动物费不参与折扣。'
)

doc.add_page_break()

# ============================================================
# 8. 下一步计划
# ============================================================
doc.add_heading('八、下一步计划', level=1)

add_table(doc, ['阶段', '内容', '参与人', '预计周期'],
[
    ['当前', '内部测试，修 Bug，完善报价流程', '项目负责人 + 开发', '1-2 周'],
    ['阶段 1', '部署测试服务器，BD 和报价组开始试用', '运维 + 业务', '1 周'],
    ['阶段 2', '根据反馈修复、补充功能', '开发 + 业务', '2-4 周'],
    ['阶段 3', '生产环境上线，全员切换', '运维 + 全员', '1 周'],
    ['阶段 4', '钉钉集成、AI 功能增强', '运维 + 开发', '4-8 周'],
])

doc.add_paragraph()
doc.add_paragraph(
    f'—— 文档生成日期：{date.today()} ——\n'
    '维护者：赛赋医药 CRO CRM 项目组'
).alignment = WD_ALIGN_PARAGRAPH.CENTER

# ===== 保存 =====
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CRO_CRM_项目章程.docx')
doc.save(output_path)
print(f'Document saved: {output_path}')
