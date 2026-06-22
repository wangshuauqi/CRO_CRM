#!/usr/bin/env python3
"""生成 项目文档编写指南"""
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

# ═══════════ 封面 ═══════════
doc.add_paragraph(); doc.add_paragraph(); doc.add_paragraph()
t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t1.add_run('CRM 项目文档编写指南'); r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = BLUE
r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
P(f'版本：V1.0    日期：{TS}    编制：李媛媛（PM）', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
P('用途：明确每份文档谁来写、什么时候写、写完放哪、给谁看', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
doc.add_page_break()

# ═══════════ 一、文档总览 ═══════════
H('一、全部文档清单（17份）', 1)
P('以下按文档类型分为四类，每份文档对应一个模板文件，存放在 项目文档模板/ 目录。', bold=True)
doc.add_paragraph()

T(['#', '文档名称', '类型', '模板文件', '编写人', '审核人', '完成时机', '存放位置'],
  [
   # ---- 需求类 ----
   ['1', '需求规格说明书 V2.0', '需求', '（已生成）', '李媛媛', '郝强+商务中心总经理', '已完成（持续修订）', '项目根目录'],
   ['2', '项目章程', '需求', '（已生成）', '李媛媛', '商务中心总经理', '已完成', '项目根目录'],

   # ---- 设计类 ----
   ['3', '系统设计说明书', '设计', '01_系统设计说明书模板', '开发(后端)', '吕浩成(技术审阅)', 'P0开发启动后1周内', '项目文档模板/'],
   ['4', 'API接口文档', '设计', '02_API接口文档模板', '开发(后端)', '李媛媛(接口完整性)', '开发过程中持续更新', '自动生成(Swagger)+模板补充'],
   ['5', '数据库设计文档', '设计', '03_数据库设计文档模板', '开发(后端)', '吕浩成(技术审阅)', '数据模型定稿后1周内', '项目文档模板/'],
   ['6', '数据字典', '设计', '11_数据字典模板', '开发(后端)', '李媛媛(业务含义)', '开发过程中持续补充', '项目文档模板/'],
   ['7', 'ER图(自动生成)', '设计', 'er_diagram.svg/.dot', '自动(Django命令)', '开发(后端)确认', '数据模型变更后重新生成', '项目文档模板/'],

   # ---- 管理类 ----
   ['8', '项目组成立公告', '管理', '00_项目组成立公告', '李媛媛', '商务中心总经理', '已完成（人事发布后更新）', '项目根目录'],
   ['9', '项目组工作分配表', '管理', '14_项目组工作分配表', '李媛媛', '—', '已完成（人员变动时更新）', '项目文档模板/'],
   ['10', '项目周报', '管理', '06_项目周报模板', '李媛媛', '商务中心总经理', '每周五', '项目文档模板/周报/'],
   ['11', '会议纪要', '管理', '05_会议纪要模板', '会议记录人', '李媛媛', '每次会议后1个工作日内', '项目文档模板/会议纪要/'],
   ['12', '需求变更申请表', '管理', '04_需求变更申请表模板', '变更申请人', '李媛媛(批准)', '变更发生时', '项目文档模板/变更记录/'],

   # ---- 测试&验收类 ----
   ['13', '测试用例', '测试', '12_测试用例模板.xlsx', '王娇', '李媛媛', 'P0测试开始前1周', '项目文档模板/'],
   ['14', 'Bug跟踪表', '测试', '13_Bug跟踪表模板.xlsx', '王娇', '李媛媛(优先级排序)', '测试过程中持续更新', '项目文档模板/'],
   ['15', '验收报告', '测试', '09_验收报告模板', '王娇+李媛媛', '郝强(业务)+吕浩成(技术)', '每个阶段验收时', '项目文档模板/'],
   ['16', '上线检查清单', '运维', '08_上线检查清单模板', '王帅琦+王娇', '李媛媛(批准上线)', '每次上线前', '项目文档模板/'],

   # ---- 运维类 ----
   ['17', '运维手册', '运维', '10_运维手册模板', '王帅琦', '吕浩成(技术审阅)', 'P0上线前1周', '项目文档模板/'],
   ['18', '用户手册', '培训', '07_用户手册模板', '王娇', '郝强(业务准确性)', 'P0试运行前', '项目文档模板/'],
  ])

# ═══════════ 二、编写顺序 ═══════════
doc.add_page_break()
H('二、编写优先级与时间线', 1)
P('不是17份文档一起写。按时间线分三批：', bold=True)
doc.add_paragraph()

H('第一批：开发启动前（2026年7月）', 2)
P('这几份必须在开发写第一行代码之前到位，否则开发方向会偏：')
T(['优先级', '文档', '编写人', '为什么必须先有'],
  [['1', '需求规格说明书 V2.0', '李媛媛（已完成）', '开发的唯一需求依据，没这个不知道做什么'],
   ['2', '系统设计说明书', '开发(后端)', '架构定了才能写代码，至少要把第2-4章填完'],
   ['3', '数据库设计文档', '开发(后端)', '建表之前必须定字段，不然后面改表成本极高'],
   ['4', '项目组工作分配表', '李媛媛（已完成）', '每个人知道自己负责什么模块']])

H('第二批：开发过程中（2026年Q3-Q4）', 2)
P('这些随着开发进度逐步填充，不用一次性完成：')
T(['文档', '编写人', '触发时机'],
  [['API接口文档', '开发(后端)', '每完成一个ViewSet就更新Swagger描述'],
   ['数据字典', '开发(后端)', '每完成一张表就填一行'],
   ['ER图', '自动', '数据模型有变动就跑一次命令'],
   ['项目周报', '李媛媛', '每周五'],
   ['会议纪要', '记录人', '每次会后'],
   ['需求变更申请表', '申请人', '变更发生时'],
   ['测试用例', '王娇', '开发完成一个模块就写对应的用例'],
   ['Bug跟踪表', '王娇', '测试中发现Bug即时录入']])

H('第三批：P0上线前（2026年11-12月）', 2)
P('上线前必须完成，不完成不上线：')
T(['文档', '编写人', '为什么上线前必须'],
  [['运维手册', '王帅琦', '系统上线了没人知道怎么重启/备份/恢复，出问题就是事故'],
   ['用户手册', '王娇', 'BD和报价组不会用，上线=没人用'],
   ['上线检查清单', '王帅琦+王娇', '上线前最后一道防线，逐项确认'],
   ['验收报告', '王娇+李媛媛', 'P0正式结束的标志，签字归档']])

# ═══════════ 三、每个人写什么 ═══════════
doc.add_page_break()
H('三、按人员分工的文档清单', 1)
P('以下是每个人需要编写或维护的文档，一目了然：', bold=True)
doc.add_paragraph()

H('李媛媛（PM）', 2)
P('• 需求规格说明书 V2.0 — 已完成，后续修订由PM统一管理')
P('• 项目章程 — 已完成')
P('• 项目组成立公告 — 草稿已有，待人事完善后发布')
P('• 项目组工作分配表 — 已完成，人员变动时更新')
P('• 项目周报 — 每周五填写')
P('• 验收报告 — 每阶段结束时与王娇共同完成')
P('• 所有变更申请的审批 — 不是编写，是审批')
P('• 不写：代码、API文档、数据库设计、运维手册', color=GRAY)

H('开发工程师（招聘中，后端为主）', 2)
P('• 系统设计说明书 — 到岗后第一周，把第2-4章填完（架构图用Draw.io画，ER图自动生成）')
P('• API接口文档 — Swagger自动生成，只需在ViewSet上加docstring描述')
P('• 数据库设计文档 — 对照V2.0第19章补充字段详情')
P('• 数据字典 — 每完成一张表就填一行，不需要一次性写完')
P('• ER图 — 不用手动画，模型改了跑命令自动更新')
P('• 不写：需求说明书、测试用例、用户手册、周报', color=GRAY)

H('开发工程师（招聘中，前端为主）', 2)
P('• 参与系统设计说明书的前端部分（展示层架构、组件选型）')
P('• 不单独负责某份文档，由后端开发统一整合', color=GRAY)

H('吕浩成（技术顾问）', 2)
P('• 审阅系统设计说明书（默认通过制：3天不回复=通过）')
P('• 审阅数据库设计文档')
P('• 不写任何文档的正文内容', color=GRAY)

H('郝强（业务负责人）', 2)
P('• 审核需求规格说明书中报价相关章节的业务准确性')
P('• 审核用户手册的业务准确性')
P('• 验收时确认报价功能符合业务要求')
P('• 不写技术类文档', color=GRAY)

H('王娇（前期测试）', 2)
P('• 测试用例 — P0测试开始前一周写完')
P('• Bug跟踪表 — 测试中实时更新')
P('• 用户手册 — P0试运行前完成（截图+操作说明）')
P('• 验收报告 — 与李媛媛共同完成')
P('• 上线检查清单（测试部分）')
P('• 不写代码、不写技术文档', color=GRAY)

H('杨雪（业务支持）', 2)
P('• 无独立的文档编写任务')
P('• 配合郝强做需求整理和基础数据录入')
P('• 参与用户手册的业务内容校对')

H('王帅琦（运维）', 2)
P('• 运维手册 — P0上线前一周完成')
P('• 上线检查清单（IT部分）')
P('• 不写业务代码', color=GRAY)

# ═══════════ 四、文档存放规范 ═══════════
doc.add_page_break()
H('四、文档存放规范', 1)

T(['目录', '存放内容', '示例'],
  [['项目根目录/', '面向全员的核心文档', '需求规格说明书V2.0、项目章程、项目组成立公告'],
   ['项目文档模板/', '模板文件（空白）+ 已完成的设计文档', '01_系统设计说明书模板.docx\n实际填好的设计说明书也放这'],
   ['项目文档模板/周报/', '每周的项目周报', '2026-W30_项目周报.docx'],
   ['项目文档模板/会议纪要/', '每次会议的纪要', '2026-07-15_周例会纪要.docx'],
   ['项目文档模板/变更记录/', '审批过的需求变更申请', 'CR-20260715-001.docx'],
   ['cro_crm/（代码仓库）', 'API文档由Swagger自动生成，不放Word', 'http://127.0.0.1:8080/api/docs/']])

doc.add_paragraph()
P('命名规范：日期在前，便于排序。如 2026-07-15_周例会纪要.docx', bold=True)

# ═══════════ 五、常见问题 ═══════════
H('五、常见问题', 1)

P('Q: 开发没到岗，设计文档没人写怎么办？', bold=True)
P('A: 不用等。系统设计说明书的前两章（架构分层、模块依赖）PM已经能填了。'
  'ER图已经自动生成。数据模型在V2.0第19章已有完整描述。开发到岗后拿着这些"半成品"加速填空即可。')

P('Q: Swagger自动生成API文档，还需要02_API接口文档模板吗？', bold=True)
P('A: Swagger管"接口长什么样"（请求/响应格式），模板管"接口为什么这么设计"'
  '（设计决策、权限说明、错误码含义）。Swagger+模板互补。模板填个框架就行，不用每个接口手写示例。')

P('Q: 吕浩成不写文档，系统设计说明书谁签字？', bold=True)
P('A: 不需要签字。PM审阅确认即可。吕浩成看与不看，默认通过制保障进度。')

P('Q: 文档模板是空的，谁往里填？', bold=True)
P('A: 每个模板里已标注了"【请填写】"的地方。编写人对照着填。'
  '第一批要填的只有系统设计说明书和数据库设计文档，其他的随进度逐步来。')

doc.add_paragraph(); doc.add_paragraph()
P(f'—— 编制：李媛媛（PM）  {TS} ——', align=WD_ALIGN_PARAGRAPH.CENTER, color=GRAY)

# 保存
outpath = os.path.join(OUT, '15_文档编写指南.docx')
doc.save(outpath)
print(f'Saved: {outpath}')
