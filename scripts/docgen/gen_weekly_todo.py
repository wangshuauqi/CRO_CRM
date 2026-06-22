#!/usr/bin/env python3
"""生成本周待办（2026年6月22日-6月27日）"""
import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from datetime import date

doc = Document()
style = doc.styles['Normal']
style.font.name = '微软雅黑'; style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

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
            r.font.bold = True; r.font.size = Pt(10)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            t.rows[ri+1].cells[ci].text = str(val)
            for r in t.rows[ri+1].cells[ci].paragraphs[0].runs:
                r.font.size = Pt(10)
    return t

# ═══════════ 标题 ═══════════
doc.add_paragraph(); doc.add_paragraph()
t1 = doc.add_paragraph(); t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t1.add_run('CRM 项目组本周待办'); r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = BLUE
r.font.name = '微软雅黑'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
P('周期：2026年6月22日（周一）~ 6月27日（周六）', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)
P('编制：李媛媛（PM）    版本：V1', align=WD_ALIGN_PARAGRAPH.CENTER, size=10, color=GRAY)

doc.add_page_break()

# ═══════════ 一、本周核心目标 ═══════════
H('一、本周核心目标', 1)
P('让郝强（报价）和杨雪（商务支持）登录系统完成首次功能验证，'
  '确认报价模块现有功能在真实业务场景下是否可用，收集反馈形成需求清单。', bold=True)

# ═══════════ 二、系统当前状态 ═══════════
H('二、系统当前状态（测试前确认）', 1)

T(['项目', '状态', '说明'],
  [['服务器', '运行中', 'http://127.0.0.1:8080'],
   ['数据库', 'PostgreSQL 18（端口5433）', '30张表，含测试数据'],
   ['用户账号', '12个已创建', '见下表'],
   ['API文档', '可用', 'http://127.0.0.1:8080/api/docs/（Swagger自动生成）'],
   ['Git仓库', '已初始化', '代码已提交，含种子数据fixture']])

doc.add_paragraph()
P('测试账号（密码统一：saife123）：', bold=True)
T(['用户名', '姓名', '角色', '用途'],
  [['admin', '管理员', '开发管理员（密码admin123）', '后台管理'],
   ['haoqiang', '郝强', '商务副总经理（superuser）', '本周测试用'],
   ['wangjiao', '王姣', '商务助理（superuser）', '本周测试用'],
   ['xuhui / songxiaoting / caogongyu / liyanan', '徐/宋/曹/李', '报价组（superuser）', '后续测试用'],
   ['bd_huabei / bd_huadong / bd_huazhong / bd_xinan', '区域BD', 'BD（仅看自己区域）', '后续测试用'],
   ['yangxue', '杨雪', '（待创建）', '商务支持']])

doc.add_paragraph()
P('如果127.0.0.1只能本机访问，需王帅琦配置局域网访问或部署到内网服务器。', color=RED)

# ═══════════ 三、本周待办 ═══════════
doc.add_page_break()
H('三、本周待办事项', 1)

H('3.1 李媛媛（PM+开发）', 2)
T(['#', '任务', '优先级', '预计耗时', '产出'],
  [['1', '创建杨雪账号（yangxue，superuser权限）', 'P0', '5分钟', '杨雪可登录测试'],
   ['2', '解决127.0.0.1外部访问问题（如郝强/杨雪不在本机）', 'P0', '1-4小时', '他人可访问系统'],
   ['3', '准备报价测试场景：准备5-10个真实或模拟的报价需求（品系/药物类型/动物数等参数），供郝强测试', 'P0', '2小时', '测试场景列表'],
   ['4', '核对312模板行数据完整性：配合郝强确认5个模板组的内容和定价', 'P1', '按需', '数据问题清单'],
   ['5', '法人实体关联开发：报价单增加legal_entity字段', 'P0', '1-2天', '报价可关联法人实体'],
   ['6', '周二下班前收集郝强/杨雪反馈，形成Bug+需求清单', 'P0', '1小时', '反馈汇总文档']])

H('3.2 郝强（报价业务负责人）', 2)
T(['#', '任务', '优先级', '预计耗时', '产出'],
  [['1', '登录系统：http://127.0.0.1:8080/admin/，账号haoqiang/saife123', 'P0', '10分钟', '确认可登录'],
   ['2', '走通报价全流程（至少3个不同场景）：\n'
     '① 选择品系+药物类型 → 加载模板 → 选Study/套餐\n'
     '② 调整变量（剂量组数/每组动物数/时间点数）→ 确认自动计算是否正确\n'
     '③ 生成报价单 → 导出Word → 检查文档格式',
    'P0', '2-3小时', '体验记录+问题清单'],
   ['3', '核对312模板行：\n'
     '① 每个模板行的内容描述对不对（content_template）\n'
     '② 参考价格是否合理\n'
     '③ 变量占位符（{dose_groups}等）是否正确替换',
    'P0', '3-4小时', '模板数据问题清单'],
   ['4', '整理剩余45+模板需求：\n'
     '① 确认一共有多少种报价场景（按品系×药物类型×研究类型的组合）\n'
     '② 哪些场景的模板Word原件还没提供\n'
     '③ 对接访客/杨雪收集缺失的模板原件',
    'P0', '按需', '模板缺口清单'],
   ['5', '确认定价规则：\n'
     '① 每个模板行的参考价格来源（历史数据/经验/市场对标）\n'
     '② 阶梯折扣率（0-20:100%/21-50:95%/51-100:90%/101+:85%）是否适用全部类型',
    'P1', '1小时', '定价规则确认'],
   ['6', '周三前将测试反馈汇总发给李媛媛', 'P0', '30分钟', '测试反馈']])

H('3.3 杨雪（商务支持）', 2)
T(['#', '任务', '优先级', '预计耗时', '产出'],
  [['1', '登录系统（账号创建后）', 'P0', '5分钟', '确认可登录'],
   ['2', '基础数据审核：\n'
     '① 检查17个动物品系名称/单价是否正确\n'
     '② 检查15个药物类型是否完整\n'
     '③ 检查8个法人实体名称/简称是否正确',
    'P0', '1-2小时', '基础数据问题清单'],
   ['3', '客户创建体验测试：\n'
     '① 用真实或模拟客户信息创建一个客户\n'
     '② 添加联系人\n'
     '③ 字段是否够用、哪些字段缺失',
    'P0', '1小时', '客户模块反馈'],
   ['4', '从业务角度体验报价流程（与郝强不重复）：\n'
     '① 模板选择页面是否容易理解\n'
     '② 操作流程是否顺畅\n'
     '③ 有没有看不懂的地方',
    'P1', '1小时', '用户体验反馈'],
   ['5', '周三前将测试反馈发给李媛媛', 'P0', '30分钟', '测试反馈']])

H('3.4 王帅琦（运维）', 2)
T(['#', '任务', '优先级', '预计耗时', '产出'],
  [['1', '解决外部访问：确认郝强/杨雪能否从自己的电脑访问系统（非本机）', 'P0', '按需', '他人可访问'],
   ['2', '开始编写开发环境搭建指南（README_DEV.md）', 'P1', '2小时', '文档草稿']])

H('3.5 王娇（测试）', 2)
T(['#', '任务', '优先级', '预计耗时', '产出'],
  [['1', '参与本轮测试，按测试用例模板格式记录发现的问题', 'P1', '按需', 'Bug记录'],
   ['2', '开始编写P0测试用例（优先报价模块）', 'P1', '2小时', '测试用例草稿']])

# ═══════════ 四、访问说明 ═══════════
doc.add_page_break()
H('四、系统访问指南', 1)

P('1. 确保电脑能连通服务器（当前为本机127.0.0.1:8080，如无法访问请联系王帅琦）')
P('2. 推荐使用Chrome或Edge浏览器')
P('3. 访问 http://127.0.0.1:8080/admin/ → 使用分配的账号密码登录')
P('4. 登录后左侧菜单可见：报价单、报价模板、客户管理、商机管理、BD活动等')
P('5. 报价测试路径：侧边栏 → 报价单 → 右上角"加载模板"按钮 → 选择品系和药物类型 → 勾选Study/套餐 → 确认加载')

doc.add_paragraph()
P('如果发现Bug或不懂怎么操作：', bold=True)
P('• 先记录具体操作步骤和截图（微信发给李媛媛）')
P('• 不要尝试自己修数据（走错一步可能影响后续测试）')
P('• 李媛媛每周二、周四集中看反馈')

# ═══════════ 五、反馈模板 ═══════════
H('五、反馈格式', 1)
P('为便于整理，请按以下格式提交反馈（微信消息即可）：')

T(['类型', '模板', '示例'],
  [['Bug', '【Bug】操作了什么→预期什么→实际发生了什么', '【Bug】修改dose_groups=5后保存，预期animal_count=50，实际显示25'],
   ['数据问题', '【数据】哪个模板行→什么字段→当前值→应该是多少', '【数据】IND-单次给药-临床观察行，参考价格5000，应该是8000'],
   ['体验问题', '【体验】哪个页面→什么问题→建议怎么改', '【体验】模板选择页，品系筛选框太小，建议加大'],
   ['缺失功能', '【缺失】需要什么功能→为什么需要', '【缺失】报价单需要显示法人实体，因为签约主体可能不同']])

# ═══════════ 六、本周五复盘 ═══════════
doc.add_page_break()
H('六、本周五复盘计划', 1)
P('时间：周五（6月27日）下午16:00')
P('形式：微信群内文字或15分钟快速语音')
P('议题：')
P('1. 郝强/杨雪本周测试反馈汇总：发现了哪些问题？')
P('2. 模板数据缺口：一共缺多少模板？能否开始录入？')
P('3. 下周计划：优先修Bug还是优先补模板数据？')
P('4. 法人实体关联功能是否可用')

doc.add_paragraph(); doc.add_paragraph()
P(f'—— 编制：李媛媛（PM）  2026年6月22日 ——', align=WD_ALIGN_PARAGRAPH.CENTER, color=GRAY)

# 保存
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
outpath = os.path.join(BASE, '项目文档模板', '16_本周待办_20260622.docx')
doc.save(outpath)
print(f'Saved: {outpath}')

# 同时复制到根目录
import shutil
shutil.copy(outpath, os.path.join(os.path.dirname(BASE), '本周待办_20260622.docx'))
print('Copied to root')
