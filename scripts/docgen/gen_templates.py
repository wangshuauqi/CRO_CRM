#!/usr/bin/env python3
"""一键生成 CRM 项目全部文件模板（13个）"""
import os, sys
from datetime import date
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

today = date.today()
TS = str(today)
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(BASE, '项目文档模板')
os.makedirs(OUT, exist_ok=True)

# ═══════════════════════════════════ 通用工具 ═══════════════════════════════════
BLUE = RGBColor(0x1A, 0x56, 0xDB)
GRAY = RGBColor(0x66, 0x66, 0x66)
RED  = RGBColor(0xC0, 0x39, 0x2B)

def new_doc():
    d = Document()
    s = d.styles['Normal']
    s.font.name = '微软雅黑'; s.font.size = Pt(10.5)
    s.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    for lv in range(1,4):
        hs = d.styles[f'Heading {lv}']
        hs.font.name = '微软雅黑'
        hs.font.color.rgb = BLUE
        hs.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return d

def P(doc, text, bold=False, color=None, size=None, align=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    if bold: r.font.bold = True
    if color: r.font.color.rgb = color
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    return p

def H(doc, text, level=1):
    doc.add_heading(text, level=level)

def T(doc, headers, rows, col_widths=None):
    t = doc.add_table(rows=1+len(rows), cols=len(headers), style='Light Grid Accent 1')
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(headers):
        t.rows[0].cells[i].text = hdr
        for r in t.rows[0].cells[i].paragraphs[0].runs:
            r.font.bold = True; r.font.size = Pt(9)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            t.rows[ri+1].cells[ci].text = str(val)
            for r in t.rows[ri+1].cells[ci].paragraphs[0].runs:
                r.font.size = Pt(9)
    return t

def cover(doc, title, subtitle='', author='赛赋医药 CRM 项目组'):
    doc.add_paragraph(); doc.add_paragraph(); doc.add_paragraph()
    t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t1.add_run(title); r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = BLUE
    r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    if subtitle:
        t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = t2.add_run(subtitle); r.font.size = Pt(14); r.font.color.rgb = GRAY
        r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    doc.add_paragraph()
    P(doc, f'文档版本：V1.0', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
    P(doc, f'编制日期：{TS}', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
    P(doc, f'编制人：{author}', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
    P(doc, '状态：草稿', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
    doc.add_page_break()

def save_doc(doc, name):
    p = os.path.join(OUT, name)
    doc.save(p)
    print(f'  [OK] {name}')

# ═══════════════════════════════════ 1. 系统设计说明书 ═══════════════════════════════════
def gen_sys_design():
    doc = new_doc()
    cover(doc, 'CRM 系统设计说明书', 'System Design Specification', '集团IT / 吕浩成')
    H(doc, '1. 文档概述', 1)
    P(doc, '本文档描述赛赋医药CRM系统的技术架构、模块设计和核心接口，供开发团队和架构评审使用。')
    H(doc, '2. 系统架构', 1)
    P(doc, '【请填写：系统整体架构图（推荐Draw.io或Excalidraw绘制后插入）、技术分层说明】')
    P(doc, '')
    P(doc, '架构分层：', bold=True)
    P(doc, '• 展示层(Client)：原生JS + ECharts + FullCalendar + SortableJS，钉钉H5微应用')
    P(doc, '• API层(Gateway)：Django REST Framework，RESTful JSON')
    P(doc, '• 业务层(Service)：Django Model + ViewSet + Serializer')
    P(doc, '• 数据层(Data)：PostgreSQL 18(生产) / SQLite(开发)')
    P(doc, '• 外部集成：DeepSeek API(AI)、致远OA(只读回流)、钉钉(免登)')
    H(doc, '3. 模块设计', 1)
    T(doc,
      ['模块', '核心功能', 'Model文件', '依赖'],
      [['客户管理', 'Account/Contact CRUD、分级、去重、公海池', 'models/account.py', 'Region、User'],
       ['BD活动', '11种活动CRUD、日历、提醒联动', 'models/activity.py', 'Account、Contact、Opportunity'],
       ['商机管理', '8阶段Pipeline、看板拖拽、健康度计算、概率', 'models/opportunity.py', 'Account、BDActivity'],
       ['报价模板', '5模板组、77Study、312行、变量渲染', 'models/template.py', 'Species、DrugTypeConfig'],
       ['定价配置', '阶梯折扣、参考价、PricingConfig', 'models/pricing.py', 'QuoteTemplateItem'],
       ['报价单', '变量计算、版本克隆、Word导出', 'models/quotation.py', '模板、定价、Account'],
       ['合同回款', 'OA回流展示、里程碑、发票', 'models/contract.py', 'Quote、Opportunity'],
       ['数据看板', '漏斗/排名/渠道/转化率/回款率/业绩/细分', 'dashboard/views.py', '全部'],
       ['AI智能体', '客户洞察/周报/数据分析/聊天(4个)', 'ai_agent模块', 'DeepSeek API']])
    H(doc, '4. 数据库ER图', 1)
    P(doc, '【请插入ER图，核心关系如下：】')
    P(doc, 'Account 1─N Contact / BDActivity / Opportunity')
    P(doc, 'Opportunity 1─N Quote')
    P(doc, 'Quote 1─N QuoteLineItem → QuoteTemplateItem → PricingConfig → PricingTier')
    P(doc, 'Quote 1─1 Contract 1─N PaymentMilestone / Invoice')
    P(doc, 'QuoteTemplate 1─N Study 1─N QuoteTemplateItem')
    H(doc, '5. 安全设计', 1)
    P(doc, '• 认证：Django Session + 钉钉免登(OAuth 2.0)')
    P(doc, '• 授权：RBAC（角色+区域双维度），BD只能看自己的数据')
    P(doc, '• 传输：HTTPS全站加密')
    P(doc, '• 审计：关键操作全量日志，不可删除')
    P(doc, '• 数据：内网部署，不出集团')
    H(doc, '6. 部署架构', 1)
    P(doc, '【请填写：Docker + Gunicorn + Nginx + PostgreSQL部署图和配置说明】')
    H(doc, '7. 变更记录', 1)
    T(doc, ['版本', '日期', '变更内容', '变更人'], [['V1.0', TS, '初版', '']])
    save_doc(doc, '01_系统设计说明书模板.docx')

# ═══════════════════════════════════ 2. API接口文档 ═══════════════════════════════════
def gen_api_doc():
    doc = new_doc()
    cover(doc, 'CRM API 接口文档', 'API Interface Specification', '集团IT')
    H(doc, '1. 概述', 1)
    P(doc, 'Base URL: https://crm.saifu.com/api/v1/')
    P(doc, '认证方式: Session Cookie (CSRF Token)')
    P(doc, '数据格式: JSON (Content-Type: application/json)')
    P(doc, '分页: ?page=1&page_size=20 (默认20条，最大100条)')
    H(doc, '2. 通用响应格式', 1)
    P(doc, '成功: {"status":"ok","data":{...}}')
    P(doc, '列表: {"status":"ok","data":[...],"total":100,"page":1,"page_size":20}')
    P(doc, '错误: {"status":"error","message":"错误描述","code":"ERROR_CODE"}')
    H(doc, '3. 接口列表', 1)
    H(doc, '3.1 客户管理', 2)
    T(doc,
      ['方法', 'URL', '说明', '权限'],
      [['GET', '/accounts/', '客户列表（分页+筛选）', '按区域+BD过滤'],
       ['GET', '/accounts/{id}/', '客户详情', '同上'],
       ['POST', '/accounts/', '创建客户', 'BD/管理员'],
       ['PATCH', '/accounts/{id}/', '更新客户字段', 'BD owner / 管理员'],
       ['GET', '/accounts/{id}/contacts/', '客户联系人列表', '同客户权限'],
       ['POST', '/accounts/{id}/contacts/', '添加联系人', 'BD owner'],
       ['GET', '/accounts/{id}/activities/', '客户活动时间线', '同客户权限'],
       ['GET', '/accounts/{id}/opportunities/', '客户关联商机', '同客户权限'],
       ['GET', '/accounts/{id}/quotes/', '客户历史报价', '同客户权限']])
    H(doc, '3.2 BD活动', 2)
    T(doc,
      ['方法', 'URL', '说明', '权限'],
      [['GET', '/activities/', '活动列表', '按区域+BD过滤'],
       ['POST', '/activities/', '记录活动', 'BD'],
       ['GET', '/activities/{id}/', '活动详情', '同活动可见性']])
    H(doc, '3.3 商机管理', 2)
    T(doc,
      ['方法', 'URL', '说明', '权限'],
      [['GET', '/opportunities/', '商机列表（看板数据）', '按区域+BD过滤'],
       ['POST', '/opportunities/', '创建商机', 'BD'],
       ['PATCH', '/opportunities/{id}/', '更新商机', 'BD owner'],
       ['PATCH', '/opportunities/{id}/stage/', '切换商机阶段', 'BD owner'],
       ['GET', '/opportunities/{id}/activities/', '商机关联活动', 'BD owner']])
    H(doc, '3.4 报价管理', 2)
    T(doc,
      ['方法', 'URL', '说明', '权限'],
      [['GET', '/quotes/', '报价单列表', '按区域+BD过滤'],
       ['POST', '/quotes/', '创建报价单(从模板)', 'BD/报价组'],
       ['POST', '/quotes/{id}/clone/', '克隆报价单(V→V+1)', 'BD/报价组'],
       ['GET', '/quotes/{id}/export-word/', '导出Word报价单', 'BD/报价组']])
    H(doc, '3.5 看板数据', 2)
    T(doc,
      ['方法', 'URL', '说明', '权限'],
      [['GET', '/dashboard/summary/?region=X', '看板概览数据', '按区域'],
       ['GET', '/dashboard/opportunity-funnel/?region=X', '商机漏斗', '按区域'],
       ['GET', '/dashboard/bd-activity-summary/?region=X', 'BD活跃度', '按区域'],
       ['GET', '/dashboard/workspace-data/', 'BD工作台全量数据', 'BD(仅自己)']])
    H(doc, '4. 请求/响应示例', 1)
    P(doc, '【请开发完成后补充各接口的Request Body和Response Body示例JSON】')
    H(doc, '5. 变更记录', 1)
    T(doc, ['版本', '日期', '变更内容', '变更人'], [['V1.0', TS, '初版框架', '']])
    save_doc(doc, '02_API接口文档模板.docx')

# ═══════════════════════════════════ 3. 数据库设计文档 ═══════════════════════════════════
def gen_db_design():
    doc = new_doc()
    cover(doc, 'CRM 数据库设计文档', 'Database Design Document', '集团IT')
    H(doc, '1. 数据库概览', 1)
    T(doc, ['项目', '值'], [['数据库引擎', 'PostgreSQL 18(生产) / SQLite(开发)'],['字符集', 'UTF-8'],['表总数', '30张'],['ORM框架', 'Django ORM'],['索引策略', '主键自动索引 + 外键索引 + 查询字段索引 + pg_trgm模糊搜索索引']])
    H(doc, '2. 表结构设计', 1)
    P(doc, '【以下为所有30张表的字段定义，开发人员请逐表填写。已填写的为CRM v0.9实际实现。】')
    H(doc, '2.1 配置数据模块（models/reference.py）', 2)
    T(doc, ['表名', '字段', '类型', '约束', '说明'],
      [['crm_region', 'id', 'AutoField', 'PK', '自增主键'],
       ['', 'name', 'CharField(50)', 'UNIQUE,NOT NULL', '区域名称（华东/华北/华南/华中/西南）'],
       ['crm_legalentity', 'id', 'AutoField', 'PK', '自增主键（V2.0新增）'],
       ['', 'name', 'CharField(100)', 'UNIQUE,NOT NULL', '法人实体名称'],
       ['', 'short_name', 'CharField(50)', '', '简称'],
       ['', 'credit_code', 'CharField(50)', '', '统一社会信用代码'],
       ['', 'address', 'TextField', '', '注册地址'],
       ['', 'is_active', 'BooleanField', 'DEFAULT True', '是否启用'],
       ['crm_animalcategory', 'id/name', '', '', '动物大类（犬/小动物/兔/猴/小型猪）'],
       ['crm_species', 'id/name/category(FK)/unit_price', '', '', '动物品系（17个），unit_price为DecimalField'],
       ['crm_drugtypeconfig', 'id/name', '', '', '药物类型（15个）']])
    H(doc, '2.2 客户管理模块（models/account.py）', 2)
    T(doc, ['表名', '字段', '类型', '约束', '说明'],
      [['crm_account', '【请填写完整字段列表】', '', '', '详见V2.0需求规格说明书第19章'],
       ['crm_contact', '【请填写】', '', '', ''],
       ['crm_userprofile', 'user(FK,unique)/region(FK)', '', '', '用户扩展信息']])
    P(doc, '【后续表结构请参照以上格式逐表填写。完整表结构见V2.0需求规格说明书第19章。】')
    H(doc, '3. 索引设计', 1)
    T(doc, ['表名', '索引名', '字段', '索引类型', '用途'],
      [['crm_account', 'idx_account_name', 'name', 'GIN(pg_trgm)', '客户名称模糊搜索'],
       ['crm_account', 'idx_account_bd_owner', 'bd_owner_id', 'B-tree', '按BD筛选客户'],
       ['crm_account', 'idx_account_region', 'region_id', 'B-tree', '按区域筛选客户'],
       ['crm_opportunity', 'idx_opp_stage', 'stage', 'B-tree', '看板按阶段分组'],
       ['crm_opportunity', 'idx_opp_bd_owner', 'bd_owner_id', 'B-tree', '按BD筛选商机'],
       ['crm_bdactivity', 'idx_act_account', 'account_id', 'B-tree', '客户活动时间线'],
       ['crm_bdactivity', 'idx_act_date', 'activity_date', 'B-tree', '按日期排序'],
       ['crm_quote', 'idx_quote_account', 'account_id', 'B-tree', '客户报价历史']])
    H(doc, '4. 变更记录', 1)
    T(doc, ['版本', '日期', '变更内容', '变更人'], [['V1.0', TS, '初版框架', '']])
    save_doc(doc, '03_数据库设计文档模板.docx')

# ═══════════════════════════════════ 4. 需求变更申请表 ═══════════════════════════════════
def gen_change_request():
    doc = new_doc()
    cover(doc, '需求变更申请表', 'Change Request', '申请人')
    H(doc, '变更申请信息', 1)
    T(doc, ['项目', '内容'],
      [['申请编号', 'CR-YYYYMMDD-NNN（由PM填写）'],
       ['申请日期', '____年____月____日'],
       ['申请人', '________（部门：________）'],
       ['变更类型', '□ 新增需求  □ 修改需求  □ 删除需求  □ 优先级调整'],
       ['关联模块', '□ 客户管理  □ BD活动  □ 商机  □ 报价  □ 合同  □ 看板  □ AI  □ 系统管理  □ 其他：____'],
       ['变更标题', '________'],
       ['变更详细描述', '________（附原需求内容、变更后内容、变更原因）'],
       ['影响评估', '□ 影响P0交付时间  □ 影响P1交付时间  □ 不影响交付时间\n预估工作量：____人天'],
       ['优先级', '□ P0-必须  □ P1-应该  □ P2-可以  □ 建议']])
    H(doc, '审批意见', 1)
    T(doc, ['角色', '签字', '日期', '意见'],
      [['PM（李媛媛）', '', '', '□ 同意  □ 驳回  □ 需讨论'],
       ['业务负责人（郝强）', '', '', '□ 同意  □ 驳回  □ 需讨论'],
       ['技术负责人（吕浩成）', '', '', '□ 同意  □ 驳回  □ 需讨论']])
    P(doc, '注：P0阶段变更需三方会签。变更通过后由PM更新需求说明书和项目计划。', color=RED)
    save_doc(doc, '04_需求变更申请表模板.docx')

# ═══════════════════════════════════ 5. 会议纪要模板 ═══════════════════════════════════
def gen_meeting_minutes():
    doc = new_doc()
    cover(doc, 'CRM 项目会议纪要', 'Meeting Minutes', '会议记录人')
    T(doc, ['项目', '内容'],
      [['会议主题', '________'],
       ['会议日期', '____年____月____日  ____:____ ~ ____:____'],
       ['会议地点', '□ 线下：________  □ 线上：腾讯会议/钉钉'],
       ['主持人', '________'],
       ['记录人', '________'],
       ['参会人员', '________（项目组）\n________（其他）'],
       ['缺席人员', '________']])
    H(doc, '一、会议议题', 1)
    P(doc, '1. ________')
    P(doc, '2. ________')
    P(doc, '3. ________')
    H(doc, '二、讨论内容与决议', 1)
    P(doc, '【逐议题记录讨论要点和最终决议。重大决策加粗标记。】')
    H(doc, '三、待办事项', 1)
    T(doc, ['#', '待办事项', '负责人', '截止日期', '状态'],
      [['1', '', '', '', '□ 待办  □ 完成'],
       ['2', '', '', '', '□ 待办  □ 完成'],
       ['3', '', '', '', '□ 待办  □ 完成'],
       ['4', '', '', '', '□ 待办  □ 完成']])
    H(doc, '四、下次会议', 1)
    P(doc, '时间：____年____月____日  ____:____')
    P(doc, '议题预告：________')
    P(doc, '')
    P(doc, '分发：项目组全员', color=GRAY)
    P(doc, f'日期：{TS}', color=GRAY)
    save_doc(doc, '05_会议纪要模板.docx')

# ═══════════════════════════════════ 6. 周报模板 ═══════════════════════════════════
def gen_weekly_report():
    doc = new_doc()
    cover(doc, 'CRM 项目周报', 'Weekly Progress Report', '李媛媛（PM）')
    T(doc, ['项目', '内容'],
      [['报告周期', '____年____月____日 ~ ____年____月____日'],
       ['报告人', '李媛媛（PM）'],
       ['本周整体状态', '□ 🟢 正常  □ 🟡 有风险  □ 🔴 严重阻碍'],
       ['风险说明', '________（如有）']])
    H(doc, '一、本周完成工作', 1)
    T(doc, ['#', '任务', '负责人', '计划', '实际', '交付物', '备注'],
      [['1', '', '', '', '', '', ''],
       ['2', '', '', '', '', '', ''],
       ['3', '', '', '', '', '', '']])
    H(doc, '二、下周工作计划', 1)
    T(doc, ['#', '任务', '负责人', '预计人天', '优先级', '依赖'],
      [['1', '', '', '', 'P0/P1/P2', ''],
       ['2', '', '', '', 'P0/P1/P2', ''],
       ['3', '', '', '', 'P0/P1/P2', '']])
    H(doc, '三、待解决问题', 1)
    T(doc, ['#', '问题描述', '影响', '提出人', '需要谁解决', '截止日期'],
      [['1', '', '', '', '', ''],
       ['2', '', '', '', '', '']])
    H(doc, '四、里程碑进度', 1)
    T(doc, ['里程碑', '计划日期', '当前进度', '状态'],
      [['P0-数据模型+权限', '2026年Q3', '', '□ 未开始 □ 进行中 □ 完成'],
       ['P0-报价核心流程', '2026年Q3-Q4', '', '□ 未开始 □ 进行中 □ 完成'],
       ['P0-客户/商机CRUD', '2026年Q4', '', '□ 未开始 □ 进行中 □ 完成'],
       ['P0-看板+工作台', '2026年Q4', '', '□ 未开始 □ 进行中 □ 完成'],
       ['P0-钉钉移动端', '2026年Q4', '', '□ 未开始 □ 进行中 □ 完成'],
       ['P0-测试+试运行', '2026年12月', '', '□ 未开始 □ 进行中 □ 完成']])
    save_doc(doc, '06_项目周报模板.docx')

# ═══════════════════════════════════ 7. 用户手册模板 ═══════════════════════════════════
def gen_user_manual():
    doc = new_doc()
    cover(doc, 'CRM 系统用户手册', 'User Manual', '王娇 / 商务支持')
    H(doc, '1. 快速入门', 1)
    P(doc, '系统地址：http://crm.saifu.com（内网） 或 钉钉工作台→CRM微应用')
    P(doc, '登录方式：① PC端：用户名+密码  ② 钉钉：自动免登')
    P(doc, '推荐浏览器：Chrome / Edge')
    H(doc, '2. BD工作台', 1)
    P(doc, '【请截图+文字说明：商机看板拖拽操作、卡片快捷按钮、右侧抽屉编辑、日历查看、任务列表】')
    H(doc, '3. 客户管理', 1)
    P(doc, '【请截图+文字说明：客户列表筛选、创建新客户、360视图导航、决策链维护、联系人添加】')
    H(doc, '4. 活动记录', 1)
    P(doc, '【请截图+文字说明：记录拜访/电话/会议等11种活动、填写要点、下次跟进日期】')
    H(doc, '5. 商机管理', 1)
    P(doc, '【请截图+文字说明：创建商机、看板拖拽推进、健康度查看、丢单记录】')
    H(doc, '6. 报价流程', 1)
    P(doc, '【请截图+文字说明：发起报价需求、总监审批、模板选择（品系/药物筛选）、套餐勾选、变量调整、版本克隆、Word导出】')
    H(doc, '7. 数据看板', 1)
    P(doc, '【请截图+文字说明：管理看板解读（漏斗/排名/渠道/转化率/回款率）、个人业绩看板】')
    H(doc, '8. 常见问题', 1)
    P(doc, 'Q1: 忘记密码怎么办？ → 联系王娇或管理员重置')
    P(doc, 'Q2: 客户信息填错了怎么办？ → 客户详情页直接编辑修改')
    P(doc, 'Q3: 商机卡片拖不动？ → 确认使用Chrome/Edge浏览器')
    P(doc, 'Q4: 报价单导出的Word格式不对？ → 联系报价组（徐慧/宋晓婷/曹攻宇/李雅楠）')
    P(doc, 'Q5: 系统很慢？ → 联系王帅琦（IT运维）检查服务器')
    P(doc, '')
    P(doc, '技术支持联系人：', bold=True)
    P(doc, '• 系统使用问题：王娇（商务支持）')
    P(doc, '• 报价业务问题：郝强（商务部）')
    P(doc, '• 技术故障：王帅琦（集团IT）')
    save_doc(doc, '07_用户手册模板.docx')

# ═══════════════════════════════════ 8. 上线检查清单 ═══════════════════════════════════
def gen_go_live_checklist():
    doc = new_doc()
    cover(doc, 'CRM 上线检查清单', 'Go-Live Checklist', '王帅琦 / 集团IT')
    H(doc, '上线信息', 1)
    T(doc, ['项目', '内容'],
      [['上线阶段', '□ P0  □ P1  □ P2'],
       ['计划上线日期', '____年____月____日'],
       ['上线版本号', 'V________'],
       ['回滚方案', '□ 已准备  □ 未准备（如未准备，说明：________）']])
    H(doc, '检查项目', 1)
    checks = [
      ['1. 数据库', '1.1 PostgreSQL服务正常运行', '□', '□', '□', ''],
      ['', '1.2 所有Migration已执行（python manage.py migrate）', '□', '□', '□', ''],
      ['', '1.3 最近一次备份成功（备份文件已验证）', '□', '□', '□', ''],
      ['2. 应用服务', '2.1 Gunicorn/Django服务正常运行', '□', '□', '□', ''],
      ['', '2.2 静态文件已收集（python manage.py collectstatic）', '□', '□', '□', ''],
      ['', '2.3 Nginx配置正确（/admin/和/api/可访问）', '□', '□', '□', ''],
      ['3. 功能验证', '3.1 登录/退出正常', '□', '□', '□', ''],
      ['', '3.2 权限隔离正确（BD只能看自己数据）', '□', '□', '□', ''],
      ['', '3.3 报价核心流程：模板选择→变量→定价→导出', '□', '□', '□', ''],
      ['', '3.4 商机看板拖拽正常', '□', '□', '□', ''],
      ['', '3.5 数据看板图表正常加载', '□', '□', '□', ''],
      ['', '3.6 钉钉H5微应用可访问', '□', '□', '□', ''],
      ['4. 安全', '4.1 HTTPS证书有效', '□', '□', '□', ''],
      ['', '4.2 DEBUG=False', '□', '□', '□', ''],
      ['', '4.3 SECRET_KEY已更换为生产密钥', '□', '□', '□', ''],
      ['', '4.4 数据库密码已更换为生产密码', '□', '□', '□', ''],
      ['5. 数据', '5.1 基础数据已录入（品系/药物类型/区域/法人实体）', '□', '□', '□', ''],
      ['', '5.2 模板数据已录入（5个模板组/312个模板行）', '□', '□', '□', ''],
      ['', '5.3 用户账号已创建并分配权限', '□', '□', '□', ''],
      ['5. 数据', '5.4 初始测试数据已验证', '□', '□', '□', ''],
      ['6. 备份恢复', '6.1 数据库每日备份任务已配置', '□', '□', '□', ''],
      ['', '6.2 备份恢复演练已执行（从备份恢复→验证数据完整性）', '□', '□', '□', '']]
    T(doc, ['类别', '检查项', '王帅琦(IT)', '王娇(测试)', '吕浩成(审批)', '备注'], checks)
    H(doc, '审批签字', 1)
    T(doc, ['角色', '姓名', '签字', '日期', '意见'],
      [['IT运维', '王帅琦', '', '', '□ 通过  □ 不通过'],
       ['前期测试', '王娇', '', '', '□ 通过  □ 不通过'],
       ['技术负责人', '吕浩成', '', '', '□ 批准上线  □ 延迟上线'],
       ['PM', '李媛媛', '', '', '□ 确认上线  □ 延迟上线']])
    save_doc(doc, '08_上线检查清单模板.docx')

# ═══════════════════════════════════ 9. 验收报告模板 ═══════════════════════════════════
def gen_acceptance_report():
    doc = new_doc()
    cover(doc, 'CRM 阶段验收报告', 'Acceptance Report', '王娇 / 李媛媛')
    T(doc, ['项目', '内容'],
      [['验收阶段', '□ P0  □ P1  □ P2'],
       ['验收日期', '____年____月____日 ~ ____年____月____日'],
       ['验收范围', '________'],
       ['验收依据', '《赛赋医药CRM需求规格说明书V2.0》附录C验收标准']])
    H(doc, '一、验收结果汇总', 1)
    T(doc, ['验收模块', '验收项数', '通过', '不通过', '通过率', '备注'],
      [['系统基础功能', '', '', '', '', ''],
       ['线索管理', '', '', '', '', ''],
       ['客户管理', '', '', '', '', ''],
       ['BD活动', '', '', '', '', ''],
       ['商机管理', '', '', '', '', ''],
       ['报价管理', '', '', '', '', ''],
       ['招投标管理', '', '', '', '', ''],
       ['竞争情报', '', '', '', '', ''],
       ['合同回款', '', '', '', '', ''],
       ['数据看板', '', '', '', '', ''],
       ['AI智能体', '', '', '', '', ''],
       ['通用要求(性能/安全/兼容)', '', '', '', '', ''],
       ['合计', '', '', '', '___%', '']])
    H(doc, '二、不通过项明细', 1)
    T(doc, ['#', '模块', '验收项', '问题描述', '严重程度', '责任人', '计划修复日期'],
      [['1', '', '', '', '□ 严重  □ 一般  □ 建议', '', ''],
       ['2', '', '', '', '□ 严重  □ 一般  □ 建议', '', '']])
    H(doc, '三、验收结论', 1)
    P(doc, '□ 验收通过，建议进入下一阶段')
    P(doc, '□ 验收有条件通过，需在____个工作日内修复____个不通过项后重新验收')
    P(doc, '□ 验收不通过，需重新安排验收')
    H(doc, '四、签字', 1)
    T(doc, ['角色', '姓名', '签字', '日期'],
      [['测试负责人', '王娇', '', ''],
       ['PM', '李媛媛', '', ''],
       ['业务负责人', '郝强', '', ''],
       ['技术负责人', '吕浩成', '', '']])
    save_doc(doc, '09_验收报告模板.docx')

# ═══════════════════════════════════ 10. 运维手册 ═══════════════════════════════════
def gen_ops_manual():
    doc = new_doc()
    cover(doc, 'CRM 系统运维手册', 'Operations Manual', '王帅琦 / 集团IT')
    H(doc, '1. 服务器信息', 1)
    T(doc, ['项目', '内容'],
      [['服务器IP', '________'],
       ['操作系统', '________（Linux发行版/版本）'],
       ['Django版本', '6.0'],
       ['Python版本', '3.13'],
       ['PostgreSQL版本', '18'],
       ['Nginx版本', '________'],
       ['部署方式', 'Docker + Gunicorn']])
    H(doc, '2. 常用运维命令', 1)
    P(doc, '【请王帅琦根据实际部署环境填写】', color=RED)
    P(doc, '# 重启应用', bold=True)
    P(doc, 'docker-compose restart  （Docker部署）')
    P(doc, 'systemctl restart gunicorn  （裸机部署）')
    P(doc, '')
    P(doc, '# 查看日志', bold=True)
    P(doc, 'docker-compose logs -f --tail=100')
    P(doc, 'tail -f /var/log/gunicorn/access.log')
    P(doc, '')
    P(doc, '# 数据库备份', bold=True)
    P(doc, 'pg_dump -U crm_user -h localhost crm_db > backup_$(date +%Y%m%d).sql')
    P(doc, '')
    P(doc, '# 数据库恢复', bold=True)
    P(doc, 'psql -U crm_user -h localhost crm_db < backup_YYYYMMDD.sql')
    H(doc, '3. 备份策略', 1)
    T(doc, ['备份类型', '频率', '保留周期', '存储位置', '责任人'],
      [['增量备份', '每日凌晨2:00', '30天', '/backup/daily/', '王帅琦'],
       ['全量备份', '每周日凌晨3:00', '12周', '/backup/weekly/', '王帅琦'],
       ['应用日志', '实时', '90天', '/var/log/', '自动']])
    H(doc, '4. 监控告警', 1)
    P(doc, '【请填写监控方案（如Prometheus/Grafana/Zabbix）和告警规则】')
    P(doc, '• 磁盘使用率 > 80% → 钉钉通知王帅琦')
    P(doc, '• 服务不可用（HTTP 5xx）→ 钉钉+电话通知')
    P(doc, '• 数据库连接失败 → 钉钉+电话通知')
    P(doc, '• 备份失败 → 钉钉通知')
    H(doc, '5. 故障处理', 1)
    T(doc, ['故障现象', '可能原因', '排查步骤', '解决方案', '预计恢复时间'],
      [['网站无法访问', 'Gunicorn进程挂了/Docker容器停止', '1.检查容器状态 2.检查日志', '重启容器/重启Gunicorn', '5分钟'],
       ['页面加载很慢', '数据库连接池耗尽/慢查询', '1.查看pg_stat_activity 2.查看慢查询日志', '重启数据库连接/优化SQL', '30分钟'],
       ['数据丢失', '人为误删/磁盘故障', '1.确认丢失范围 2.从备份恢复', '从最近备份恢复数据', '1-2小时']])
    H(doc, '6. 应急联系人', 1)
    T(doc, ['角色', '姓名', '手机', '钉钉', '职责'],
      [['IT运维', '王帅琦', '________', '________', '服务器/数据库/网络故障'],
       ['技术负责人', '吕浩成', '________', '________', '重大技术决策'],
       ['PM', '李媛媛', '________', '________', '业务影响评估和通知']])
    save_doc(doc, '10_运维手册模板.docx')

# ═══════════════════════════════════ 11. 数据字典 ═══════════════════════════════════
def gen_data_dict():
    doc = new_doc()
    cover(doc, 'CRM 系统数据字典', 'Data Dictionary', '集团IT / 王帅琦')
    H(doc, '使用说明', 1)
    P(doc, '本文档为CRM系统所有数据库表的字段级说明。供开发人员、运维人员和新接手IT人员参考。')
    P(doc, '数据字典与数据库设计文档的区别：数据库设计文档侧重表结构和关系，数据字典侧重每个字段的业务含义和取值规则。')
    H(doc, '1. crm_account（客户表）', 1)
    T(doc, ['字段名', '中文名', '类型', '必填', '说明/取值规则', '示例'],
      [['id', '客户ID', 'AutoField', '是', '系统自动生成', '1'],
       ['name', '客户名称', 'CharField(200)', '是', '公司全称，不可重复', '恒瑞医药'],
       ['short_name', '简称', 'CharField(100)', '否', '常用简称，方便搜索', '恒瑞'],
       ['grade', '客户分级', 'CharField(1)', '是', 'S=战略级/A=重点级/B=成长级/C=新开发级/D=休眠级', 'A'],
       ['status', '合作状态', 'CharField(20)', '是', 'active=合作中/negotiating=在谈/dormant=休眠/lost=流失', 'active'],
       ['legal_person', '法人代表', 'CharField(100)', '否', 'V2.0新增', '孙飘扬'],
       ['tax_id', '纳税人识别号', 'CharField(50)', '否', 'V2.0新增，统一社会信用代码', '91320000...'],
       ['registered_address', '注册地址', 'TextField', '否', 'V2.0新增', '江苏省连云港市...'],
       ['registered_phone', '注册电话', 'CharField(30)', '否', 'V2.0新增', '0518-...'],
       ['company_intro', '公司介绍', 'TextField', '否', 'AI可辅助生成', '恒瑞医药成立于...'],
       ['related_companies', '关联公司', 'TextField', '否', 'V2.0新增，JSON格式存储母子/兄弟公司关系', '{"parent":"...","subsidiary":["..."]}'],
       ['referrer', '推介人', 'CharField(100)', '否', 'V2.0新增，转介绍来源', '张三/某展会'],
       ['close_tag', '关停标签', 'CharField(50)', '否', 'V2.0新增，silenced=沉默/bankrupt=倒闭/other=其他', 'silenced'],
       ['acquisition_channel', '获客渠道', 'CharField(50)', '是', 'exhibition=展会/referral=转介绍/cold_call=电话开发/online=线上/other=其他', 'exhibition'],
       ['region', '所属区域', 'FK(Region)', '是', '华北/华东/华南/华中/西南', '华东'],
       ['bd_owner', 'BD负责人', 'FK(User)', '是', '负责该客户的BD，离职后由总监重新分配', 'bd_huadong'],
       ['decision_chain', '决策链', 'JSONField', '否', '[{"name":"张总","role":"最终决策者","contact_id":123},...]', ''],
       ['invoice_info', '开票信息', 'TextField', '否', '公司开票所需的完整信息', ''],
       ['bank_account', '银行账户', 'TextField', '否', '公司银行账户信息', ''],
       ['created_at', '创建时间', 'DateTimeField', '是', '自动生成', '2026-06-22 10:00'],
       ['updated_at', '更新时间', 'DateTimeField', '是', '自动更新', '2026-06-22 15:00']])
    P(doc, '')
    P(doc, '【其余29张表请参照以上格式逐表填写。关键表：crm_opportunity, crm_quote, crm_quotelineitem, crm_contract, crm_paymentmilestone, crm_bdactivity】', color=RED)
    save_doc(doc, '11_数据字典模板.docx')

# ═══════════════════════════════════ 12 & 13: Excel 模板 ═══════════════════════════════════
def gen_excel_templates():
    # --- 测试用例模板 ---
    wb = Workbook()
    ws = wb.active; ws.title = '测试用例'
    hdr_font = Font(name='微软雅黑', bold=True, size=10, color='FFFFFF')
    hdr_fill = PatternFill(start_color='1A56DB', end_color='1A56DB', fill_type='solid')
    cell_font = Font(name='微软雅黑', size=10)
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin'))
    headers = ['用例编号', '模块', '测试项', '前置条件', '测试步骤', '预期结果', '实际结果', '测试人', '测试日期', '状态']
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.font = hdr_font; c.fill = hdr_fill; c.alignment = Alignment(horizontal='center', wrap_text=True)
        c.border = thin_border
    for ri in range(2, 52):
        ws.cell(row=ri, column=1, value=f'TC-{ri-1:03d}').font = cell_font
        for ci in range(2, 11):
            ws.cell(row=ri, column=ci, value='').font = cell_font
        for ci in range(1, 11):
            ws.cell(row=ri, column=ci).border = thin_border
    ws.column_dimensions['A'].width = 12; ws.column_dimensions['B'].width = 10
    ws.column_dimensions['C'].width = 25; ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 30; ws.column_dimensions['F'].width = 30
    ws.column_dimensions['G'].width = 20; ws.column_dimensions['H'].width = 8
    ws.column_dimensions['I'].width = 12; ws.column_dimensions['J'].width = 10
    # 示例数据
    examples = [
      ['TC-001', '报价', '变量联动：修改dose_groups后animal_count自动更新', '已创建报价单Q1', '1.打开Q1 2.修改dose_groups=5 3.保存', 'animal_count=5×10=50', '', '', '', '待测试'],
      ['TC-002', '报价', '阶梯定价：animal_count=25时折扣95%', '报价单存在行', '设置animal_count=25，查看price', 'price=参考价×0.95+animal_total', '', '', '', '待测试'],
      ['TC-003', '商机', '看板拖拽切换阶段', '看板中有商机卡片', '1.拖拽卡片从"初步接触"到"需求评估" 2.刷新页面', '卡片留在"需求评估"列，stage字段更新', '', '', '', '待测试'],
      ['TC-004', '权限', 'BD只能看到自己的客户', '登录BD华东账号', '访问客户列表页', '只显示bd_owner=自己的客户', '', '', '', '待测试'],
      ['TC-005', '客户', '超期提醒：T+14天未跟进→进入公海池', '客户最后活动日期=T+14天前', '每日早8点检查公海池', '该客户出现在公海池中', '', '', '', '待测试'],
    ]
    for ri, row in enumerate(examples, 2):
        for ci, val in enumerate(row, 1):
            ws.cell(row=ri, column=ci, value=val).font = cell_font
            ws.cell(row=ri, column=ci).border = thin_border
    wb.save(os.path.join(OUT, '12_测试用例模板.xlsx'))
    print(f'  [OK] 12_测试用例模板.xlsx')

    # --- Bug跟踪表 ---
    wb2 = Workbook()
    ws2 = wb2.active; ws2.title = 'Bug跟踪'
    sev_fill = {'严重': PatternFill(start_color='FFCCCC', end_color='FFCCCC', fill_type='solid'),
                '一般': PatternFill(start_color='FFFFCC', end_color='FFFFCC', fill_type='solid'),
                '建议': PatternFill(start_color='CCFFCC', end_color='CCFFCC', fill_type='solid')}
    bug_headers = ['Bug编号', '标题', '模块', '严重程度', '发现人', '发现日期', '指派给', '状态', '修复日期', '验证人', '验证结果', '备注']
    for ci, h in enumerate(bug_headers, 1):
        c = ws2.cell(row=1, column=ci, value=h)
        c.font = hdr_font; c.fill = hdr_fill; c.alignment = Alignment(horizontal='center', wrap_text=True)
        c.border = thin_border
    for ri in range(2, 52):
        ws2.cell(row=ri, column=1, value=f'BUG-{ri-1:03d}').font = cell_font
        for ci in range(2, 13):
            ws2.cell(row=ri, column=ci, value='').font = cell_font
        for ci in range(1, 13):
            ws2.cell(row=ri, column=ci).border = thin_border
    for c in ['A','B','C','D','E','F','G','H','I','J','K','L']:
        ws2.column_dimensions[c].width = 12
    ws2.column_dimensions['B'].width = 30; ws2.column_dimensions['L'].width = 20
    # 示例数据
    bug_examples = [
      ['BUG-001', '商机看板拖拽后刷新页面卡片回到原位', '商机看板', '严重', '王娇', TS, '（待分配）', '待修复', '', '', '', ''],
      ['BUG-002', '客户列表页面加载超过5秒', '客户管理', '一般', '王娇', TS, '（待分配）', '待修复', '', '', '', '超过50条记录时变慢'],
    ]
    for ri, row in enumerate(bug_examples, 2):
        for ci, val in enumerate(row, 1):
            ws2.cell(row=ri, column=ci, value=val).font = cell_font
            ws2.cell(row=ri, column=ci).border = thin_border
    wb2.save(os.path.join(OUT, '13_Bug跟踪表模板.xlsx'))
    print(f'  [OK] 13_Bug跟踪表模板.xlsx')

# ═══════════════════════════════════ 执行 ═══════════════════════════════════
if __name__ == '__main__':
    print(f'\n{"="*60}')
    print(f'  CRM 项目文档模板生成器')
    print(f'  输出目录: {OUT}')
    print(f'{"="*60}\n')
    gen_sys_design()
    gen_api_doc()
    gen_db_design()
    gen_change_request()
    gen_meeting_minutes()
    gen_weekly_report()
    gen_user_manual()
    gen_go_live_checklist()
    gen_acceptance_report()
    gen_ops_manual()
    gen_data_dict()
    gen_excel_templates()
    print(f'\n{"="*60}')
    print(f'  共生成 11个Word模板 + 2个Excel模板')
    print(f'  输出目录: {OUT}')
    print(f'{"="*60}')
