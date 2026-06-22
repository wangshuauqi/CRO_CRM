#!/usr/bin/env python3
"""生成 CRM 项目组成立公告 .docx（V2：权力线明确版）"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

doc = Document()

style = doc.styles['Normal']
style.font.name = '微软雅黑'
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

BLUE = RGBColor(0x1A, 0x56, 0xDB)
RED  = RGBColor(0xC0, 0x39, 0x2B)
GRAY = RGBColor(0x66, 0x66, 0x66)

def P(text, bold=False, color=None, size=None, align=None):
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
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
        for run in t.rows[0].cells[i].paragraphs[0].runs:
            run.font.bold = True; run.font.size = Pt(10)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            t.rows[ri+1].cells[ci].text = str(val)
            for run in t.rows[ri+1].cells[ci].paragraphs[0].runs:
                run.font.size = Pt(10)
    return t

# ═══════════════ 标题 ═══════════════
doc.add_paragraph(); doc.add_paragraph()
t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t1.add_run('赛赋医药集团'); r.font.size = Pt(16); r.font.color.rgb = GRAY
r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t2.add_run('关于成立 CRM 系统建设项目组的通知'); r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = BLUE
r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

doc.add_paragraph()
P('签发：商务中心', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
P('日期：2026年6月22日', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
P('文号：赛赋通字〔2026〕第XXX号', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)

doc.add_page_break()

# ═══════════════ 正文 ═══════════════
H('一、项目背景', 1)
P('随着集团临床前CRO业务规模持续增长，商务部在日常运营中面临以下挑战：')
P('1. 客户信息分散存储在个人微信、邮件和OA系统中，缺乏统一管理平台，人员离职即面临客户资产流失风险；')
P('2. 报价依赖手工Excel操作，变量计算、版本管理和审批流转均需人工处理，效率低且易出错；')
P('3. 缺乏销售过程管理工具，管理层无法实时掌握商机Pipeline、团队活跃度和业务转化率。')
doc.add_paragraph()
P('为解决上述问题，经商务中心与集团IT共同研究，决定启动自研CRM系统建设项目，'
  '通过线上化手段提升商务部销售管理效率和客户资产安全性。')

H('二、项目目标', 1)
P('建设临床前CRO业务全流程CRM系统，覆盖客户管理、商机跟踪、报价方案、合同回款、数据看板和AI辅助分析，'
  '分三个阶段于2027年底前完成全部建设。')
doc.add_paragraph()
P('第一阶段（P0·地基）：2026年底前上线，实现报价核心流程线上化、客户和商机基础管理、数据看板，'
  '让市场端人员普遍使用系统。')

H('三、项目权力结构', 1)
P('项目实行"PM负总责、业务与技术双线支撑"的管理模式。', bold=True)
doc.add_paragraph()
P('项目总负责人（PM）：李媛媛', bold=True)
P('对项目进度、质量、成本负总责，拥有项目内一切决策的最终裁定权。'
  '所有需求变更、方案选择、进度调整、资源调配须经PM批准。'
  'PM向商务中心总经理汇报。')
doc.add_paragraph()
P('业务负责人（报价）：郝强', bold=True)
P('在PM统筹下，负责报价模块的业务规则、模板维护、定价审核和业务验收。')
doc.add_paragraph()
P('技术顾问（集团IT负责人）：吕浩成', bold=True)
P('作为集团信息化负责人，为项目提供技术路线指导，协调IT团队人力资源（王帅琦+待招开发人员），'
  '代表项目向集团管理层做技术汇报。技术方案的最终决策由PM在综合技术顾问意见后做出。')
doc.add_paragraph()
P('决策原则：', bold=True)
P('• 项目内一切决策以PM裁定为准')
P('• 技术方案由PM组织评审，技术顾问提供专业建议，无否决权')
P('• 跨部门协调由PM统一对外，项目组成员不对接项目外人员')

H('四、项目组组织架构', 1)

T(['角色', '姓名', '部门/职务', '职责'],
  [['项目总负责人（PM）', '李媛媛', '商务中心',
    '项目进度/质量/成本总负责、需求最终定义、方案最终决策、验收最终裁定、对外统一接口'],
   ['技术顾问', '吕浩成', '集团IT / 信息化总监',
    '技术路线指导、IT人力资源协调、代项目做集团管理层技术汇报、参与技术方案评审并出具建议'],
   ['开发工程师', '（招聘中）', '集团IT',
    'Python(Django)后端开发、原生JS前端开发、API接口开发、系统功能实现、向PM汇报工作进展'],
   ['开发工程师', '（招聘中）', '集团IT',
    '前端开发（ECharts/FullCalendar/看板）、钉钉H5移动端适配、向PM汇报工作进展'],
   ['运维/部署', '王帅琦', '集团IT',
    '服务器部署、PostgreSQL数据库管理、安全配置、系统运维、向PM汇报工作进展'],
   ['业务负责人（报价）', '郝强', '商务中心 / 商务部',
    '报价模板维护、定价规则审核、报价流程优化、业务验收'],
   ['业务支持', '杨雪', '商务中心',
    '需求整理与确认、基础数据录入与审核、业务流程验证'],
   ['业务支持 / 前期测试', '王娇', '商务中心',
    '功能验证与Bug跟踪、测试用例编写、回归测试、试运行协调']])

doc.add_paragraph()

H('五、分工说明', 1)
P('业务线（李媛媛统筹、郝强/杨雪/王娇执行）：', bold=True)
P('业务需求梳理、报价模板库维护、业务规则定义、基础数据准备、功能测试与业务验收。'
  '业务线人员不承担代码开发工作。')
doc.add_paragraph()
P('技术线（吕浩成指导、王帅琦+待招开发执行）：', bold=True)
P('在PM统一管理下完成架构设计、代码开发、数据库管理、服务器部署和安全运维。'
  '开发人员直接向PM汇报工作进度，技术顾问提供方向指导。')
doc.add_paragraph()
P('协作机制：', bold=True)
P('• PM是项目唯一对外接口，所有跨部门协调、需求确认、方案审批统一由PM对接')
P('• 技术方案审阅默认通过制：送技术顾问审阅的方案，3个工作日内未反馈意见则视为同意，按原方案推进')
P('• 需求变更均须PM批准，非PM确认的需求变更不纳入开发计划')
P('• 开发人员的日常工作由PM直接管理，不经过中间层')

doc.add_paragraph()

H('六、待补充岗位', 1)
P('以下岗位正在招聘中，请人事部门协助尽快发布：')

T(['岗位', '人数', '技能要求', '紧急程度', '预计到岗'],
  [['全栈开发工程师', '1人',
    'Python(Django)+原生JavaScript，3年以上Web开发经验，熟悉PostgreSQL',
    '急招', '2026年7月'],
   ['前端开发工程师', '1人',
    '原生JavaScript、ECharts、FullCalendar，有数据看板和拖拽交互经验',
    '次急', '2026年7-8月']])

doc.add_paragraph()
P('如上述开发人员未及时到岗，P0阶段交付时间（2026年底）存在延期风险。'
  '建议尽快启动招聘流程，争取7月底前至少1名开发到岗。', bold=True, color=RED)

doc.add_paragraph()

H('七、项目时间规划', 1)

T(['阶段', '时间', '核心交付', '业务测试'],
  [['P0 地基', '2026年Q3-Q4（年底前）',
    '数据模型、权限体系、报价核心流程（模板→变量→定价→导出→版本克隆）、'
    '客户/商机CRUD、商机看板+BD工作台、数据看板、钉钉移动端',
    '前期测试（2周）：王娇\n试运行（2周）：报价组+BD组'],
   ['P1 流程', '2027年H1（1-6月）',
    '审批流、公海池机制、OA数据只读回流、合同状态展示、'
    '回款里程碑+发票核销、离职交接、通知系统',
    'UAT测试（2周）：业务部门'],
   ['P2 智能', '2027年H2（7-12月）',
    'AI智能体优化与新增（报价辅助/商机评分/客户流失预警）、管理报表、'
    '自定义字段、OA审批节点查看',
    'UAT测试（1周）：业务部门']])

doc.add_paragraph()

H('八、沟通机制', 1)
P('• 周例会：每周一上午10:00，项目组全员参加，PM主持，汇报本周进展和下周计划')
P('• 需求评审：关键需求变更由PM组织评审，综合业务和技术意见后做最终裁定')
P('• 技术方案审阅：默认通过制（送审3个工作日内无反馈=同意），急事当天确认')
P('• 验收评审：每个阶段上线前由PM组织业务验收，王娇执行测试，业务部门参与')
P('• 月度汇报：每月最后一个工作日，PM向商务中心总经理汇报项目进展')

doc.add_paragraph()

H('九、附则', 1)
P('1. 本公告自发布之日起生效，项目组成员按公告职责分工开展工作。')
P('2. 项目组人员变动须经PM确认并报商务中心总经理审批。')
P('3. 招聘岗位的要求以人事部门最终发布的JD为准。')
P('4. 项目相关文档（需求说明书、技术方案、测试报告）由PM统一管理归档。')
P('5. 本公告中关于项目权力结构的约定，作为项目运行期间的基本管理规则，'
  '如遇矛盾以本公告为准。')

doc.add_paragraph(); doc.add_paragraph()
P('签发人：_______________', align=WD_ALIGN_PARAGRAPH.RIGHT)
doc.add_paragraph()
P('赛赋医药 商务中心', align=WD_ALIGN_PARAGRAPH.RIGHT)
P('2026年6月22日', align=WD_ALIGN_PARAGRAPH.RIGHT)

# 保存
output = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'CRM项目组成立公告.docx')
doc.save(output)
print(f'Saved: {output}')
