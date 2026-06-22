#!/usr/bin/env python3
"""生成 项目组工作分配表 + 把公告复制到位"""
import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from datetime import date

today = date.today()
TS = str(today)
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(BASE, '项目文档模板')

doc = Document()
style = doc.styles['Normal']
style.font.name = '微软雅黑'; style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
for lv in range(1,4):
    hs = doc.styles[f'Heading {lv}']
    hs.font.name = '微软雅黑'
    hs.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
    hs.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

BLUE = RGBColor(0x1A, 0x56, 0xDB)
RED  = RGBColor(0xC0, 0x39, 0x2B)
GRAY = RGBColor(0x66, 0x66, 0x66)
GREEN= RGBColor(0x27, 0xAE, 0x60)

def P(text, bold=False, color=None, size=None, align=None):
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = '微软雅黑'; run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    if bold: run.font.bold = True
    if color: run.font.color.rgb = color
    if size: run.font.size = Pt(size)
    if align: para.alignment = align
    return para

def H(text, level=1):
    doc.add_heading(text, level=level)

def T(headers, rows):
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

# ═══════════════ 封面 ═══════════════
doc.add_paragraph(); doc.add_paragraph(); doc.add_paragraph()
t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t1.add_run('CRM 项目组工作分配表'); r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = BLUE
r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
P(f'编制日期：{TS}    编制人：李媛媛（PM）    版本：V1.0', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
doc.add_page_break()

# ═══════════════ 一、角色定位 ═══════════════
H('一、项目权力结构', 1)
P('项目实行"PM负总责、业务与技术双线支撑"模式。PM对项目一切决策拥有最终裁定权。', bold=True)
doc.add_paragraph()
T(['层级', '角色', '姓名', '定位', '一句话'],
  [['决策层', '项目总负责人（PM）', '李媛媛', '项目最高决策者', '对进度/质量/成本负总责，所有决策最终裁定'],
   ['支撑层', '业务负责人', '郝强', '报价业务支撑', '报价模板/定价/验收，向PM提供业务建议'],
   ['支撑层', '技术顾问', '吕浩成', '技术方向指导', '技术路线建议、IT资源协调、集团汇报，无否决权'],
   ['执行层', '全栈开发', '（招聘中）', '后端开发主力', 'Django+JS开发，向PM汇报，向技术顾问请教'],
   ['执行层', '前端开发', '（招聘中）', '前端开发主力', '看板/图表/移动端，向PM汇报，向技术顾问请教'],
   ['执行层', '运维/部署', '王帅琦', 'IT基础设施', '服务器/数据库/安全，向PM汇报'],
   ['执行层', '前期测试', '王娇', '质量保障', '测试用例/Bug跟踪/试运行协调，向PM汇报'],
   ['执行层', '业务支持', '杨雪', '数据保障', '需求整理/数据录入/流程验证，向PM汇报']])

# ═══════════════ 二、模块分工 ═══════════════
doc.add_page_break()
H('二、模块分工表', 1)
P('以下按CRM系统功能模块分配主责人和协作人。主责人对该模块的交付质量和进度向PM负责。', bold=True)
doc.add_paragraph()

T(['模块', '子任务', '主责人', '协作人', '交付物', 'P0截止', '状态'],
  [
   # 客户管理
   ['客户管理', '数据模型(Account/Contact)', '开发(后端)', '李媛媛(需求)', 'models/account.py + Migration', '2026 Q3', '待启动'],
   ['', '客户CRUD API', '开发(后端)', '', 'REST API + Serializer', '2026 Q3', '待启动'],
   ['', '客户360视图页面', '开发(前端)', '李媛媛(原型)', '详情页HTML+JS', '2026 Q4', '待启动'],
   ['', '客户去重+关停标签', '开发(后端)', '杨雪(数据)', '去重逻辑+UI', '2026 Q4', '待启动'],
   ['', '超期提醒+公海池(P1)', '开发(后端)', '郝强(规则)', '定时任务+分配逻辑', '2027 H1', '待启动'],

   # BD活动
   ['BD活动', '11种活动CRUD', '开发(后端)', '李媛媛(需求)', 'Activity API+页面', '2026 Q3', '已实现基础版'],
   ['', '日历(FullCalendar)', '开发(前端)', '', '日历Tab页', '2026 Q4', '已实现基础版'],
   ['', '下次跟进提醒+通知', '开发(后端)', '王娇(测试)', '定时任务+钉钉推送', '2026 Q4', '待启动'],

   # 商机管理
   ['商机管理', '8阶段Pipeline模型', '开发(后端)', '李媛媛(需求)', 'Opportunity模型+API', '2026 Q3', '已实现基础版'],
   ['', '看板拖拽(SortableJS)', '开发(前端)', '', '看板HTML+JS', '2026 Q4', '已实现基础版'],
   ['', '健康度自动计算', '开发(后端)', '郝强(规则)', '健康度算法', '2026 Q4', '已实现'],
   ['', '概率动态调整', '开发(后端)', '', '配置页面', '2027 H1', '待启动'],

   # 报价管理（核心）
   ['报价管理', '模板库维护(312行)', '郝强', '李媛媛', '模板数据完整性', '2026 Q3', '已完成'],
   ['', '模板选择页面(品系/药物筛选)', '开发(前端)', '李媛媛', '选择页面', '2026 Q3', '已实现'],
   ['', '变量联动计算(3源→4衍生)', '开发(后端)', '李媛媛(公式)', 'recalc逻辑', '2026 Q3', '已实现'],
   ['', '阶梯定价(4档)', '开发(后端)', '郝强(折扣率)', 'PricingTier逻辑', '2026 Q3', '已实现'],
   ['', '版本克隆(V1→V2→V3)', '开发(后端)', '', 'clone_quote逻辑', '2026 Q3', '已实现'],
   ['', 'Word导出', '开发(后端)', '郝强(格式)', 'python-docx模板', '2026 Q4', '已实现'],
   ['', '法人实体关联', '开发(后端)', '李媛媛', 'LegalEntity模型+FK', '2026 Q4', '待启动'],
   ['', '报价审批流(P1)', '开发(后端)', '郝强(流程)', '审批状态机', '2027 H1', '待启动'],

   # 合同回款
   ['合同回款', 'Contract模型+CRUD', '开发(后端)', '李媛媛(需求)', 'models/contract.py', '2026 Q4', '待启动'],
   ['', 'OA数据只读回流', '开发(后端)+王帅琦', '郝强(OA对接)', '数据同步脚本', '2027 H1', '待启动'],
   ['', '回款里程碑+提醒', '开发(后端)', '', 'PaymentMilestone', '2027 H1', '待启动'],
   ['', '离职交接(多选分配)', '开发(后端)', '李媛媛(需求)', '交接UI+逻辑', '2027 H1', '待启动'],

   # 数据看板
   ['数据看板', '管理看板(6组件)', '开发(前端)', '李媛媛(指标)', 'ECharts图表', '2026 Q4', '已实现基础版'],
   ['', 'BD工作台(3Tab)', '开发(前端)', '', 'workspace.html', '2026 Q4', '已实现基础版'],
   ['', '个人/团队业绩', '开发(前端)', '郝强(指标)', '业绩页面', '2026 Q4', '待启动'],
   ['', '细分领域统计', '开发(前端)', '', '饼图/柱状图', '2026 Q4', '待启动'],

   # AI
   ['AI智能体', '4个已实现Agent维护', '开发(后端)', '李媛媛', 'AI接口', '2026 Q4', '已实现基础版'],
   ['', '5个新Agent(P2)', '开发(后端)', '李媛媛(需求)', 'AI Agent代码', '2027 H2', '待启动'],

   # 系统+移动端
   ['系统管理', '权限(角色+区域双维度)', '开发(后端)', '李媛媛(规则)', 'filter逻辑', '2026 Q3', '已实现基础版'],
   ['', '基础数据配置页面', '开发(后端)', '杨雪(数据)', 'Admin配置', '2026 Q3', '已实现'],
   ['', '钉钉H5微应用', '开发(前端)', '王帅琦(部署)', '钉钉免登+响应式', '2026 Q4', '待启动'],

   # 运维
   ['运维', 'PostgreSQL管理+备份', '王帅琦', '开发(后端)', '数据库稳定运行', '2026 Q3', '已部署'],
   ['', '服务器部署+安全', '王帅琦', '', 'Docker+Gunicorn+Nginx', '2026 Q4', '待部署'],
   ['', 'CI/CD(可选)', '王帅琦', '开发(后端)', '自动化部署脚本', '2027 H1', '待评估'],
  ])

# ═══════════════ 三、不做什么 ═══════════════
doc.add_page_break()
H('三、界限明确：谁不做什么', 1)
P('以下事项不属于项目组成员的职责范围，避免边界模糊导致内耗。', bold=True)
doc.add_paragraph()
T(['角色', '不做什么', '原因'],
  [['李媛媛（PM）', '不写生产代码（原型/Demo除外）', 'PM写代码=没人管项目进度和质量'],
   ['', '不绕过PM直接接受非项目组的需求', '所有需求统一由PM过滤，防需求蔓延'],
   ['吕浩成（技术顾问）', '不写代码、不配置环境、不管服务器', '技术顾问=指导方向，执行由开发+运维完成'],
   ['', '不对技术方案行使否决权', '技术方案最终决策由PM在综合建议后做出'],
   ['', '不直接给开发人员派活', '所有任务由PM统一分配，避免多头指挥'],
   ['郝强（业务负责人）', '不写代码', '业务专家=定规则+验收，开发由IT团队完成'],
   ['', '不随意答应BD的需求变更', '所有变更走PM→需求变更流程'],
   ['王娇（测试）', '不写代码', '测试=找问题，修复是开发的事'],
   ['', '不跳过PM直接让开发修Bug', 'Bug优先级由PM统一排序'],
   ['杨雪（业务支持）', '不写代码', '业务支持=数据+流程，不做技术工作'],
   ['王帅琦（运维）', '不写业务代码', '运维=服务器+数据库+部署，不参与功能开发'],
   ['开发（招聘中）', '不直接对接业务部门需求', '所有需求通过PM传达，避免信息失真'],
   ['', '不向PM以外的任何人汇报工作', '汇报线唯一：开发→PM→商务中心总经理']])

# ═══════════════════ 四、协作规则 ═══════════════════
doc.add_page_break()
H('四、协作规则', 1)

H('4.1 审批流', 2)
P('• 需求变更：申请人→PM（唯一审批人）→纳入开发计划')
P('• 技术方案：开发拟稿→PM组织评审→技术顾问出具建议→PM最终裁定')
P('• 上线发布：开发提测→王娇测试通过→PM验收批准→王帅琦部署')

H('4.2 默认通过制', 2)
P('送技术顾问审阅的技术方案，3个工作日内未反馈意见则视为同意，按原方案推进。', bold=True)
P('此机制确保技术把关不成为项目瓶颈。紧急事项当天确认。')

H('4.3 沟通渠道', 2)
P('• 日常工作：钉钉项目群（PM主持，全员在群）')
P('• 正式决策：邮件确认（PM→相关人员→抄送商务中心总经理）')
P('• 代码协作：Git仓库（PM+开发+王帅琦有权限）')
P('• 文档归档：PM统一管理，存放在项目文档目录')

H('4.4 冲突解决', 2)
P('项目内一切争议，PM拥有最终裁定权。对裁定有异议的，可向商务中心总经理申诉，'
  '但PM裁定在申诉结果出来前继续执行。', bold=True)

# ═══════════════ 五、里程碑 ═══════════════
H('五、P0里程碑进度表', 1)
T(['#', '里程碑', '计划日期', '负责人', '交付物', '状态'],
  [['M1', '开发环境就绪', '2026年7月', '王帅琦+开发', 'Django项目可运行+PostgreSQL可用+Git仓库就绪', '待启动'],
   ['M2', '数据模型+权限完成', '2026年Q3', '开发(后端)', '30张表Migration+角色区域双维度权限', '部分完成'],
   ['M3', '报价核心流程闭环', '2026年Q3-Q4', '开发(全栈)', '模板选择→变量计算→定价→导出→版本克隆', '基础版完成'],
   ['M4', '客户+商机CRUD', '2026年Q4', '开发(全栈)', '客户360视图+商机看板+BD活动日历', '部分完成'],
   ['M5', '数据看板上线', '2026年Q4', '开发(前端)', '6组件+BD工作台+个人/团队业绩', '部分完成'],
   ['M6', '钉钉H5集成', '2026年Q4', '开发(前端)+王帅琦', '钉钉微应用可访问+免登', '待启动'],
   ['M7', '前期测试', '2026年11月', '王娇', '测试用例全部执行+Bug清单', '待启动'],
   ['M8', '业务试运行', '2026年12月', '王娇+郝强', '报价组+BD组在真实业务中试用', '待启动'],
   ['M9', 'P0验收上线', '2026年12月', '李媛媛', '验收报告签署+系统正式上线', '待启动']])

doc.add_paragraph()
P('编制人：李媛媛（PM）', bold=True)
P(f'编制日期：{TS}')
P('下次更新：每次里程碑完成或人员变动时更新')

# 保存
outpath = os.path.join(OUT, '14_项目组工作分配表.docx')
doc.save(outpath)
print(f'Saved: {outpath}')

# 同时复制公告到 项目文档模板 和 根目录
import shutil
ann = os.path.join(BASE, 'CRM项目组成立公告.docx')
for dst in [os.path.join(OUT, '00_项目组成立公告.docx'),
            os.path.join(os.path.dirname(BASE), 'CRM项目组成立公告.docx')]:
    shutil.copy(ann, dst)
    print(f'Copied: {dst}')
