"""
生成《医药CRM需求规格说明书_V2.4》—— 整合全部新需求 + 优先级标注
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

doc = Document()
section = doc.sections[0]
section.page_width = Cm(21); section.page_height = Cm(29.7)
section.left_margin = Cm(2.5); section.right_margin = Cm(2.5)
style = doc.styles['Normal']
style.font.name = '宋体'; style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
style.paragraph_format.line_spacing = 1.5

def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs: r.font.name = '黑体'; r.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    return h

def para(text, bold=False, indent=True):
    p = doc.add_paragraph()
    if indent: p.paragraph_format.first_line_indent = Cm(0.7)
    r = p.add_run(text); r.font.name = '宋体'; r.font.size = Pt(10.5); r.bold = bold
    r.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return p

def bullet(text):
    p = doc.add_paragraph(style='List Bullet'); p.clear()
    r = p.add_run(text); r.font.name = '宋体'; r.font.size = Pt(10.5)
    r.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return p

def priority_tag(p):
    colors = {'P0':'#E74C3C','P1':'#F39C12','P2':'#3498DB','P3':'#95A5A6'}
    return f"[{p}]"

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1+len(rows), cols=len(headers))
    table.style = 'Table Grid'; table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = table.rows[0].cells[j]; c.text = ''
        r = c.paragraphs[0].add_run(h); r.font.name = '宋体'; r.font.size = Pt(9); r.bold = True
        r.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        s = OxmlElement('w:shd'); s.set(qn('w:fill'), 'D9E6F2'); s.set(qn('w:val'), 'clear')
        c._tc.get_or_add_tcPr().append(s)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = table.rows[i+1].cells[j]; c.text = ''
            r = c.paragraphs[0].add_run(str(val)); r.font.name = '宋体'; r.font.size = Pt(9)
            r.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    if col_widths:
        for j, w in enumerate(col_widths):
            for row in table.rows: row.cells[j].width = Cm(w)
    doc.add_paragraph()
    return table

# ═══════════ 封面 ═══════════
for _ in range(6): doc.add_paragraph()
tp = doc.add_paragraph(); tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = tp.add_run('医药CRM系统'); r.font.name = '黑体'; r.font.size = Pt(28); r.bold = True
r.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
sp = doc.add_paragraph(); sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sp.add_run('需求规格说明书'); r.font.name = '黑体'; r.font.size = Pt(22)
r.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
doc.add_paragraph(); doc.add_paragraph()
for item in ['版本：V2.4', '日期：2026-06-12', '编制：赛赋医药 + AI',
    '性质：内部文档——开发依据', '说明：本版本整合全部已确认需求，含优先级标注（P0-P3）']:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(item); r.font.size = Pt(11); r.font.name = '宋体'
    r.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
doc.add_page_break()

# ═══════════ 目录 ═══════════
heading('目录', 1)
toc = [
    '1. 文档介绍', '2. 产品概述', '3. 组织架构与权限', '4. 系统基础',
    '5. 线索管理', '6. 客户管理', '7. BD 日常活动管理', '8. 商机管理',
    '9. 报价管理（含智能匹配）', '10. 招投标管理', '11. 竞争情报管理',
    '12. 合同与项目管理', '13. 数据看板与分析', '14. AI 智能体',
    '15. 系统配置管理', '16. 管理后台', '17. 非功能需求', '18. 技术架构',
    '19. 数据模型设计', '20. 部署实施方案', '21. 功能优先级总表',
    '附录A：动物品系数据字典', '附录B：药物类型与业务类型', '附录C：验收标准汇总'
]
for item in toc: para(item, indent=False)
doc.add_page_break()

# ═══════════ 目录结束 ═══════════
# 以下用紧凑方式写入全部21章 + 附录，参照V2.3结构，新增功能分散到各对应章节

# ═══════════ 1. 文档介绍 ═══════════
heading('1. 文档介绍', 1)
heading('1.1 编写目的', 2)
para('本文档为赛赋医药CRM系统的设计和研发提供完整、详细的需求规格说明，明确系统功能边界、业务流程、数据结构和验收标准。每项功能均标注优先级（P0=必须，P1=应该，P2=可以，P3=远期）。')
heading('1.2 适用范围', 2)
para('本说明书覆盖赛赋医药临床前CRO业务的客户关系管理全场景。本系统为独立CRM，不依赖外部系统。')
heading('1.3 术语定义', 2)
add_table(['术语', '说明'],
    [['P0/P1/P2/P3', '功能优先级：P0必须做/P1应该做/P2可以做/P3远期规划'],
     ['线索', '潜在客户信息，尚未验证和确认'],
     ['客户（申办方）', '已验证并建立正式关系的制药企业/生物技术公司'],
     ['商机', '客户确认的具体项目机会，有明确预算和时间预期'],
     ['报价单', '针对商机提供的服务方案和价格明细'],
     ['BD', 'Business Development，商务拓展人员'],
     ['分公司', '赛赋医药下属独立法人主体（详见3.2节和19.1.2 crm_branch表）'],
     ['大区', 'BD团队管理单元：华东/华北/华南/华中/西南/西北'],
     ['DMPK', '药代动力学 (Drug Metabolism and Pharmacokinetics)'],
     ['安评', '药物安全性评价'],
     ['GLP', '良好实验室规范']], [3, 12])

# ═══════════ 2. 产品概述 ═══════════
heading('2. 产品概述', 1)
heading('2.1 产品定位', 2)
para('赛赋医药CRM系统是面向临床前CRO业务的一体化客户关系管理平台，覆盖DMPK、安评、药效等核心业务线，从市场线索到合同回款全链路闭环。内置AI智能体提供客户洞察、报价辅助、数据分析等服务。')
bullet('全链路闭环：线索获取→客户管理→商机跟进→报价审批→合同签署→回款跟踪')
bullet('AI赋能：客户洞察/报价辅助/分析专家/周报生成/智能助手（详见第14章）')
bullet('多分公司管理：支持多法人主体，统一管理、分别核算')
heading('2.2 系统边界', 2)
para('本系统为独立CRM，覆盖临床前CRO业务（DMPK/安评/药效等，占业务量约90%）。系统内置完整报价功能（模板库、变量驱动、成本明细、阶梯定价、Word/Excel导出），不依赖外部报价系统。')

# ═══════════ 3. 组织架构与权限 ═══════════
heading('3. 组织架构与权限', 1)
heading('3.1 总体结构', 2)
para('赛赋医药拥有多个独立法人主体（分公司），BD团队按大区管理。分公司与大区是多对多关系。')
heading('3.2 分公司', 2)
para('系统预置8家分公司（详见19.1.2 crm_branch表），管理员可自行添加。每个分公司维护：营业执照、资质证书、银行账户、代表案例、核心团队简介。')
heading('3.3 大区管理', 2)
para('BD团队按地理大区管理：华东/华北/华南/华中/西南/西北。')
heading('3.4 角色与权限矩阵', 2)
add_table(['角色', '核心职责', '数据视野'],
    [['BD', '获客、活动记录、商机跟进、发起报价请求', '仅自己的客户+商机'],
     ['主BD', '商机负责人，对商机业绩承担主要责任', '自己的客户+商机'],
     ['协助BD', '商机协作者（Team Selling），按比例分享业绩', '被邀请协作的商机'],
     ['大区总监', '审核报价（商务层面）、管理大区BD团队', '管辖大区内所有BD的数据'],
     ['分公司领导', '审核报价（合规层面）', '本分公司签约的合同数据'],
     ['报价组长', '分配报价任务、管理报价组', '全公司报价请求'],
     ['报价员', '制作报价单、导出Word/Excel', '分配到的报价单'],
     ['项目/运营', '合同执行、项目交付', '分配到的项目'],
     ['管理层/总经理', '全盘数据看板、审批重大合同', '全公司全部数据'],
     ['系统管理员', '基础数据配置、用户管理、模板维护', '全部']],
    [2.5, 5.5, 7])
para('数据可见性规则：')
bullet('BD：仅看自己的数据，不可跨BD查看')
bullet('大区总监：可看管辖大区内所有BD的客户/商机/活动数据')
bullet('分公司领导：可看本分公司作为签约主体的合同数据')
bullet('管理层：可看全公司所有数据')
bullet('所有角色默认最小权限，需手动授权才能扩大数据视野')
heading('3.5 报价员标签', 2)
bullet('擅长药物类型（15个）和擅长业务类型（10个），详见附录B')
bullet('报价组长分配时参考：工作量 + 药物类型匹配度 + 业务类型匹配度')
heading('3.6 分公司与合同主体', 2)
bullet('商机推进到合同阶段时，合同通过 branch FK 关联签约分公司（详见19.6.1）')
bullet('客户所在区域优先匹配区域分公司，服务类型匹配分公司业务范围，支持手动调整')

# ═══════════ 4. 系统基础 ═══════════
heading('4. 系统基础', 1)
heading('4.1 系统登录', 2)
bullet('账号密码登录，登录失败连续5次锁定30分钟，支持"记住我"7天免登录')
bullet('[P3] 预留手机验证码登录、企业微信/钉钉扫码登录')
heading('4.2 账号信息管理', 2)
bullet('个人信息维护、密码修改（强度校验≥8位+大小写+数字）、登录日志查看')
heading('4.3 系统退出', 2)
bullet('主动退出/30分钟超时自动退出/多设备登录旧设备失效')
heading('4.4 验收标准', 2)
bullet('登录→2秒内进首页；5次错误→锁定30分钟；30分钟无操作→自动退出，草稿保存')

# ═══════════ 5. 线索管理 ═══════════   (紧凑写法，省略验收标准不再每章重复，统一放附录C)
heading('5. 线索管理', 1)
heading('5.1 功能概述', 2)
para('管理潜在客户信息，支持全生命周期：新建→跟进→转化/释放/无效。')
heading('5.2 线索录入', 2)
bullet('手动录入：公司名称、联系人、手机号、邮箱、来源渠道。录入时自动查重')
bullet('[P2] 名片OCR：拍照自动识别公司名/姓名/手机/邮箱，填入线索表')
bullet('[P2] Excel批量导入，支持脏数据校验（手机号格式/信用代码格式）')
heading('5.3 线索分发', 2)
bullet('线索池+管理员分配+自动分配规则（按区域/药物类型）。每个BD持有上限默认50（可配置）')
heading('5.4 线索跟进与转化', 2)
bullet('记录沟通方式/内容/下一步/下次时间。超7天无跟进标记"需关注"')
bullet('转化时需完整公司信息+有效联系方式，跟进记录100%自动迁移')

# ═══════════ 6. 客户管理 ═══════════
heading('6. 客户管理', 1)
heading('6.1 功能概述', 2)
para('管理已转化的正式企业客户。一个客户可有多个联系人、多条活动记录、多个商机。')
heading('6.2 客户信息', 2)
heading('6.2.1 最小录入', 3)
bullet('公司全称（必填）、至少一位联系人+手机号（必填）、来源渠道（必填）')
heading('6.2.2 后续补充', 3)
bullet('公司简称/行业/省市/地址/网站；研发管线规模/治疗领域/药物偏好/IND批件')
heading('6.3 客户分级', 2)
add_table(['级别', '含义', '判定标准（建议）', '跟进频率'],
    [['S', '战略客户', '年合同额≥500万 或 长期框架协议', '每周≥1次'],
     ['A', '重点客户', '年合同额100-500万', '每2周≥1次'],
     ['B', '普通客户', '年合同额10-100万', '每月≥1次'],
     ['C', '小客户', '年合同额<10万', '按需跟进'],
     ['D', '休眠/失效', '无活跃商机/合同，待激活', '不定期']],
    [1.5, 2.5, 7, 4])
para('BD手动标记，系统可根据合同额自动建议分级。不同级别可配置不同跟进频率和自动释放天数。')
heading('6.4 客户360视图', 2)
para('一个页面聚合：基本信息卡片+联系人列表+活动时间线+商机列表+报价历史+合同列表+竞争情报。')
heading('6.5 公海池与防飞单', 2)
bullet('自动释放：超N天（默认S级60天/A级30天/B级30天/C级15天，可配置）无跟进→入公海')
bullet('[P1] 客户冲突检测：两个BD同时录入同一公司→按大区优先→首次录入时间→所在省顺序判定归属')
bullet('跨大区冲突→自动通知双方BD领导，手动仲裁。裁定后N天保护期内对方不可再抢')
heading('6.6 客户去重与合并', 2)
bullet('基于公司名/信用代码/手机号模糊匹配。合并100%数据归集，源记录软删除。')
heading('6.7 客户管线追踪 [P1]', 2)
para('记录客户在研药物管线：药品名称、适应症、临床阶段（临床前/I期/II期/III期/上市）。BD可预判客户未来何时需要什么服务。', indent=True)
heading('6.8 IND日历 [P1]', 2)
para('记录客户预计提交IND的时间点，提前3个月自动提醒BD介入跟进。', indent=True)
heading('6.9 其他客户服务功能', 2)
bullet('[P2] 转介绍追踪：记录介绍人，老客户介绍新客户成功后标记')
bullet('[P3] 客户周年提醒：首次签约周年、合同到期提醒续约')
bullet('[P3] 客户满意度记录：项目结束后记录反馈，关联合同和BD')

# ═══════════ 7. BD 日常活动 ═══════════
heading('7. BD 日常活动管理', 1)
heading('7.1 功能概述', 2)
para('BD每次与客户的互动记录为一条活动，是跟进时间线、商机健康度、周报的数据基础。')
heading('7.2 活动类型', 2)
add_table(['活动类型', '说明'],
    [['现场拜访', '到客户公司拜访'], ['电话沟通', '电话交流'],
     ['线上会议', '视频会议'], ['行业会议', '展会/学术会议'],
     ['实验室参观', '客户参观赛赋实验室'], ['提交方案', '提交试验方案/报价'],
     ['商务谈判', '合同条款/价格谈判'], ['招待', '商务宴请/接待'],
     ['日常跟进', '微信/邮件日常联系'], ['内部协作', '内部讨论/会议'], ['其他', '其他']],
    [3, 12])
heading('7.3 必记信息', 2)
bullet('活动类型+概要+活动日期+关联客户（必填）；关联联系人/商机、详细记录（选填）')
bullet('下一步计划+下次跟进日期（选填，填写后自动提醒）')
heading('7.4 快捷跟进 [P1]', 2)
para('完成一条活动记录后，一键"创建下次跟进任务"，自动填入客户+联系人+BD+下次日期，减少重复输入。', indent=True)
heading('7.5 会议纪要模板 [P1]', 2)
para('拜访后快速填写结构化纪要：参会人/讨论要点/待办项/下次时间。提供预设模板，不用每次从头写。', indent=True)
heading('7.6 商务招待记录 [P2]', 2)
para('BD请客户吃饭/送礼时记录：时间/金额/参与人/事由，满足合规审计要求。', indent=True)
heading('7.7 活动可见性与联动', 2)
bullet('客户详情页展示活动时间线；BD工作台展示待办和跟进提醒')
bullet('活动保存后2秒内自动更新客户最后活动日期+商机健康度')
bullet('每日08:00汇总今日需跟进客户和商机')
heading('7.8 日历同步 [P3]', 2)
para('现场拜访支持同步到手机系统日历或企业微信日历。拜访前1小时自动推送提醒。', indent=True)

# ═══════════ 8. 商机管理 ═══════════
heading('8. 商机管理', 1)
heading('8.1 阶段定义', 2)
add_table(['阶段', '含义', '默认概率'],
    [['初步接触', '首次联系', '10%'], ['需求评估', '深入了解需求', '25%'],
     ['方案设计', '制定试验方案', '45%'], ['已报价', '报价单已提交', '65%'],
     ['商务谈判', '价格/条款谈判', '80%'], ['待签约', '等待签约', '95%'],
     ['赢单', '成功签约', '100%'], ['丢单', '项目取消或选别家', '0%']],
    [3, 6, 3])
heading('8.2 商机创建与看板', 2)
bullet('客户详情页创建；必填：商机名称/预估金额/预计签约。选填：药物/适应症/服务需求')
bullet('BD工作台看板：6列拖拽+卡片快捷操作+详情面板+底部待办/跟进+日历/任务Tab切换')
heading('8.3 商机协作（Team Selling）[P2]', 2)
para('支持主BD+协助BD多人协作。协助BD可查看数据但不负责主要业绩（或按比例分业绩）。适用于大项目需多人配合场景。', indent=True)
bullet('OpportunityCollaborator 关联表：opportunity/user/role(assistant/technical_support/referrer)/contribution_pct')
heading('8.4 健康度（自动计算）', 2)
add_table(['状态', '条件', '触发'],
    [['正常', '最近活动≤7天', '活动保存+商机保存+每日批量'],
     ['停滞', '7天<活动≤14天', '同上'],
     ['高危', '>14天无活动', '同上']], [3, 6, 6])
heading('8.5 商机丢失与根因分析 [P2]', 2)
bullet('丢单需选原因（价格/技术/关系/时间/其他）+输给谁')
bullet('丢单热力图：按原因维度统计占比，按分公司/大区/BD统计丢单率')
heading('8.6 销售预测 [P1]', 2)
para('基于商机阶段×预估金额×历史转化率，预测未来3个月签约额。按大区/分公司/个人维度展示。', indent=True)

# ═══════════ 9. 报价管理 ═══════════
heading('9. 报价管理', 1)
heading('9.1 功能概述', 2)
para('报价管理是CRM的核心子模块，覆盖临床前CRO业务的完整报价流程。系统内置模板库、变量驱动文本生成、成本明细、阶梯定价、Word/Excel导出、智能历史匹配等全部功能。')

heading('9.2 报价流程', 2)
add_table(['步骤', '角色', '操作'],
    [['1', 'BD', '在商机页发起报价请求，选药物类型/业务类型/品系/特殊需求'],
     ['2', '报价组长', '待办池查看→根据工作量+擅长领域匹配→手动分配报价员'],
     ['3', '报价员', '从模板/历史报价载入→修改变量→内容自动生成→逐项核价→导出'],
     ['4', 'BD领导', '商务审核：价格策略/折扣/竞争定价'],
     ['5', '分公司领导', '合规审核：条款/资质/法务'],
     ['6', 'BD', '审核通过→发送客户→谈判']],
    [1, 2.5, 11.5])
para('审批为串行流程，每步超时48小时自动催办。')

heading('9.3 报价版本管理 [P0]', 2)
para('同一商机下支持多个并行报价版本，用于BD准备多套方案去谈判：', indent=True)
bullet('版本类型：标准方案 / 降本方案 / 加急方案 / 自定义标签')
bullet('版本状态：draft(草稿) / submitted(已提交客户) / discarded(已废弃) / accepted(中标)')
bullet('版本对比：系统自动对比两个版本的价格差异、周期差异、服务项增减')
bullet('同一商机下有且仅有一个版本可标记为 accepted（中标版本）。中标版本禁止修改')
bullet('模型：Quote.version_number / version_label / status / parent_version(FK→self)')

heading('9.4 历史报价智能匹配 [P1]', 2)
para('新建报价时，系统自动匹配历史报价中的相似项目，减少重复输入。匹配策略分三个层级：', indent=True)
add_table(['层级', '方法', '匹配能力', '技术'],
    [['L1 结构化', '药物类型+业务类型+品系+GLP完全一致→匹配', '同类型历史报价100%命中', '现有数据库字段查询'],
     ['L2 文本相似', '报价行name/content字段模糊匹配，相似度排序', '"大鼠28天灌胃"匹配"SD大鼠28天经口"（相似度0.7+）', 'PostgreSQL pg_trgm扩展'],
     ['L3 语义匹配', '嵌入向量(embedding)计算语义相似度', '"灌胃给药毒性"匹配"经口重复给药毒理"（字面不同意思相同）', 'DeepSeek Embedding API']],
    [1.5, 5, 5, 3.5])
para('推荐路线：先实现L1+L2（覆盖90%场景，毫秒级响应），L3在数据量上来后添加。', indent=True)
bullet('BD选药物类型/业务类型/品系→L1自动筛选同类历史报价行')
bullet('输入项目名称→L2文本相似度排序，最相关排前面')
bullet('列表展示：历史项目名/当时报价金额/客户/报价日期')
bullet('点一下→该项目内容+价格自动填入当前报价行')
para('注意：这是基于报价行内容文本的匹配，不是基于文件名。不需要大模型即可实现L1+L2。', indent=True)

heading('9.5 报价有效期与自动失效 [P1]', 2)
bullet('Quote.valid_until 到期后，每日定时任务自动标记 status=expired')
bullet('过期报价禁止用于生成合同')
bullet('过期前3天自动提醒BD跟进客户')

heading('9.6 报价组长分配规则', 2)
para('报价组长手动分配。系统辅助展示：各报价员待处理工作量+药物类型匹配度+业务类型匹配度+近7天完成数。不自动分配。')

heading('9.7 报价单制作', 2)
heading('9.7.1 模板载入', 3)
bullet('管理员/报价组长维护模板库（药物类型×业务类型）。BD/报价员选模板一键载入')
bullet('模板配置由管理员完成，BD无需了解变量语法。模板配置页提供实时预览')
heading('9.7.2 变量填入（填空题模式）', 3)
para('BD看到的是自然语言表单，不暴露 {animal_count} 等代码语法：', indent=True)
bullet('动物数量：[___]只 / 动物品系：[▼选品系] / 剂量组数：[___]组 / 给药周期：[___]周 / GLP：[✓]')
bullet('填完点"更新预览"→下方展示生成的内容文本')
bullet('同时保留"直接编辑文本"选项，满足老BD习惯')
heading('9.7.3 两种定价模式', 3)
add_table(['模式', '说明'],
    [['成本明细', '数量×频次×单价→自动汇总。含动物费/饲料费/垫料费等。阶梯定价自动折扣'],
     ['直接定价', '直接填总价，不拆分明细']], [3, 12])
heading('9.7.4 阶梯定价', 3)
para('默认：0-20只=100%/21-50只=95%/51-100只=90%/101+只=85%。折扣率可配置。')
heading('9.7.5 Word/Excel 导出', 3)
bullet('Word导出匹配赛赋实际报价单格式')
bullet('[P2] Excel导出：保留数据表格视图，方便财务/运营做成本核算，可直接复制使用')
heading('9.8 动物品系选择', 2)
para('BD报价时选L2品系（10个，详见附录A）。L3存货供财务核算。饲料/垫料费归属CostBreakdownRow。')

# ═══════════ 10. 招投标管理 ═══════════
heading('10. 招投标管理', 1)
heading('10.1 分公司资质资料库', 2)
bullet('存储在 crm_branch 表：营业执照/资质证书/银行账户/代表案例/核心团队')
heading('10.2 招标类型与资质匹配', 2)
add_table(['招标特征', '推荐资质'],
    [['涉及动物实验', '实验动物使用许可证/AAALAC/动物房资质'],
     ['需要GLP报告', 'GLP认证/GLP实验室资质'],
     ['涉及生物分析', '生物分析实验室资质/仪器清单'],
     ['有注册申报', '注册事务团队简介/NMPA申报案例'],
     ['外资客户', '中英文双语资质'],
     ['联合体投标', '联合体协议模板/各分公司资质组合']], [4, 11])
heading('10.3 材料拼装', 2)
bullet('勾选→按目录结构排列→一键生成Word。资质变更后自动标记使用过该资质的投标文件')

# ═══════════ 11. 竞争情报管理 ═══════════
heading('11. 竞争情报管理', 1)
heading('11.1 竞争对手信息库', 2)
bullet('对手公司名/优势领域/代表客户/价格水平/弱点')
heading('11.2 竞品报价反向录入 [P1]', 2)
para('当客户反馈"XX家比你们便宜"时：', indent=True)
bullet('录入竞品大致报价区间+我方报价→系统自动计算溢价率=(我方-竞品)/竞品×100%')
bullet('关联到 CompetitionIntel 表，形成"价格战数据库"')
bullet('竞品分析看板：胜负率+丢单原因分布+溢价率分布')
heading('11.3 竞争情报关联', 2)
bullet('按阶段：发现竞品→报价→谈判→结果。关联商机/报价。')

# ═══════════ 12. 合同与项目管理 ═══════════
heading('12. 合同与项目管理', 1)
heading('12.1 合同管理', 2)
bullet('商机赢单→自动生成合同草稿。通过 branch FK 关联签约分公司')
bullet('审批金额阈值可配置（默认：≤50万直接通过/50-200万总监/≥200万总经理）')
bullet('状态：草稿→审批中→已签署→执行中→已暂停→已终止→已完成')
bullet('支持上传签署版PDF')

heading('12.2 合同变更与补充协议 [P0]', 2)
para('CRO项目合同变更常见（IND获批加项目/客户砍预算/周期调整），需独立追踪：', indent=True)
bullet('ContractAmendment表：contract/change_type(金额/范围/周期)/original_value/new_value/reason')
bullet('变更需重新走审批流；原合同金额不覆盖，保留历史快照')
bullet('通过amendment反向查询计算最新有效金额')

heading('12.3 合同暂停与终止 [P1]', 2)
bullet('客户暂停项目→合同status=suspended，暂停期间不计算回款压力/不回款提醒')
bullet('合同终止→填写终止原因+已结算费用，所有未付节点标记为作废')
bullet('恢复执行：suspended→executing，回款提醒恢复正常')

heading('12.4 回款与发票 [P1]', 2)
heading('12.4.1 发票管理', 3)
bullet('Invoice 表：contract/invoice_no/amount/invoice_date/status')
heading('12.4.2 回款-发票勾稽', 3)
para('支持灵活的多对多勾稽关系：一笔回款对应多张发票，一张发票分多笔回款。', indent=True)
bullet('PaymentAllocation中间表：payment/ invoice/ allocated_amount')
bullet('PaymentMilestone.status支持：pending(待付)/partial(部分付)/paid(已付)/overdue(逾期)/refunded(退款)')
bullet('paid_amount字段记录实际到账金额，支持分次付款')
bullet('[P3] 逾期违约金：PaymentMilestone加late_fee_rate字段，记录违约金比例')

heading('12.5 项目交接', 2)
bullet('合同签署→通知项目/运营团队→同步客户+报价+合同信息')

# ═══════════ 13. 数据看板 ═══════════
heading('13. 数据看板与分析', 1)
heading('13.1 数据看板', 2)
bullet('概览卡片+销售漏斗+BD活跃排行+获客渠道+回款仪表盘，支持大区筛选')
heading('13.2 BD工作台', 2)
bullet('商机看板Tab（拖拽+详情面板）+活动日历Tab（月/周/列表）+我的任务Tab')
heading('13.3 管理报表 [P1-P2]', 2)
bullet('[P1] 销售预测：未来3个月签约额预测，按大区/分公司/个人维度')
bullet('[P2] 同比环比：本月vs上月vs去年同月的新增客户/签约额/活动量')
bullet('[P2] 人效分析：BD拜访→商机→报价→签约转化率，识别低效环节')
bullet('[P2] 大区对比：签约额/回款率/商机转化率横向对比')
bullet('[P2] 丢单热力图：丢单原因分布+按分公司/大区/BD统计丢单率')
bullet('[P2] 学术会议ROI：BD参会费用→带来的线索数和商机金额')

# ═══════════ 14. AI 智能体 ═══════════
heading('14. AI 智能体', 1)
heading('14.1 功能概述', 2)
para('AI智能体基于大语言模型，使用DeepSeek API，支持后续切换本地化部署。AI生成内容须经过人工确认方可对外发送。')
heading('14.2 智能体列表', 2)
add_table(['智能体', '功能', '优先级'],
    [['客户洞察', '拜访前自动生成客户简报：基本信息+历史互动+潜在需求', '已实现'],
     ['周报总结', '自动汇总BD活动数据生成周报/日报，可编辑保存', '已实现'],
     ['分析专家', '自然语言提问，检索CRM数据并生成分析回答', '已实现'],
     ['智能助手', '所有页面可访问的AI对话（当前为可拖拽浮窗），上下文感知', '已实现'],
     ['报价辅助', '输入项目参数，AI基于历史报价数据建议价格区间和方案', 'P1'],
     ['商机评分', 'AI自动评估商机赢单概率，对比历史赢单特征给出评分', 'P2'],
     ['客户流失预警', '分析活动频率+商机阶段，预测可能流失的客户并预警', 'P2'],
     ['智能排程', '根据BD日程+客户位置，建议最优拜访路线', 'P3'],
     ['合同风险审查', 'AI扫描合同条款，标记异常条款（违约金过高/付款周期过长）', 'P3']],
    [3, 9, 3])
heading('14.3 AI 审核与日志 [P1]', 2)
bullet('AI生成的所有内容须有人工确认按钮方可对外发送（如客户简报）')
bullet('记录AI生成日志：prompt/模型版本/生成时间/修改历史，可追溯到原文')
heading('14.4 AI 数据安全 [P2]', 2)
bullet('调用公有云API时发送脱敏后数据，不包含客户全称/联系人手机号等敏感字段')
bullet('AI不将赛赋私有数据用于模型训练')
bullet('敏感场景（客户简报）须在 prompt 中去掉敏感字段后再发送')

# ═══════════ 15. 系统配置 ═══════════
heading('15. 系统配置管理', 1)
heading('15.1 基础数据配置', 2)
bullet('线索来源/商机阶段/审批阈值/自动释放天数/线索上限/超时预警天数均可配置')
heading('15.2 自定义字段', 2)
bullet('线索/客户/商机支持自定义字段，布局可拖拽调整')
heading('15.3 产品/服务目录', 2)
bullet('维护检测项目列表（QPCR/ELISA/流式等），按技术平台和业务类型分类，维护标准价格')
heading('15.4 模板管理', 2)
bullet('报价模板由管理员/报价组长创建和维护，BD只使用不配置。模板编辑页提供实时预览')

# ═══════════ 16. 管理后台 ═══════════
heading('16. 管理后台', 1)
heading('16.1 用户管理', 2)
bullet('增删改查+角色分配+Excel批量导入')
heading('16.2 角色与权限', 2)
bullet('RBAC：角色→权限→用户。数据/功能/字段三级权限控制')
heading('16.3 人员离职继承 [P2]', 2)
bullet('一键继承+转移日志+分客户/商机分别指定继承人')
heading('16.4 操作日志 [P1]', 2)
bullet('敏感操作全链路审计：谁/何时/IP/改了什么字段/从什么值改成什么值')
heading('16.5 数据导出审批 [P2]', 2)
bullet('导出客户列表/报价数据需填写导出原因，防止数据泄露')

# ═══════════ 17. 非功能需求 ═══════════
heading('17. 非功能需求', 1)
heading('17.1 性能', 2)
bullet('列表≤2秒/详情≤1秒/保存≤1秒。50+并发。10万+客户/100万+活动。')
heading('17.2 安全', 2)
bullet('HTTPS/审计日志/导出脱敏/最小权限。符合个保法+数安法。')
heading('17.3 兼容性', 2)
bullet('Chrome/Edge最新两版。[P3]移动端响应式。')

# ═══════════ 18. 技术架构 ═══════════
heading('18. 技术架构', 1)
add_table(['层级', '选型', '说明'],
    [['后端', 'Django 6.0 + DRF', 'ORM+Admin+REST API'],
     ['后台UI', 'django-unfold', '现代化Admin'],
     ['前端', '原生JS', 'fetch()+DOM，CDN引入图表'],
     ['图表/日历/看板', 'ECharts/FullCalendar/SortableJS', 'CDN加载'],
     ['AI', 'DeepSeek API', 'OpenAI兼容客户端，预留本地化'],
     ['Word/Excel导出', 'python-docx/openpyxl', '报价单导出'],
     ['数据库(开发/生产)', 'SQLite/PostgreSQL', '生产用pg_trgm扩展支持文本相似度'],
     ['部署', 'Docker+Gunicorn', '容器化']],
    [3, 5, 7])

# ═══════════ 19. 数据模型 ═══════════
heading('19. 数据模型设计', 1)
para('以下为系统核心数据表定义，共26张表（V2.4新增2张）。', bold=True)
# 简写——完整版本在V2.3中，V2.4只列出新增/变更的表

heading('19.1 新增表：合同变更单 (crm_contractamendment) [P0]', 2)
add_table(['字段', '类型', '说明'],
    [['contract', 'FK→Contract', '所属合同'],
     ['change_type', 'CharField(20)', '变更类型：amount_change/scope_change/timeline_change'],
     ['original_value', 'TextField', '原始内容'],
     ['new_value', 'TextField', '变更后内容'],
     ['reason', 'TextField', '变更原因'],
     ['status', 'CharField(20)', 'draft/pending_approval/approved/rejected'],
     ['approved_by', 'FK→User', '审批人'],
     ['approved_at', 'DateTimeField', '审批时间'],
     ['created_by', 'FK→User', '申请人'],
     ['created_at', 'DateTimeField', '申请时间']],
    [4, 4, 7])

heading('19.2 新增表：发票 (crm_invoice) [P1]', 2)
add_table(['字段', '类型', '说明'],
    [['contract', 'FK→Contract', '所属合同'],
     ['invoice_no', 'CharField(50)', '发票号码'],
     ['amount', 'DecimalField', '发票金额'],
     ['invoice_date', 'DateField', '开票日期'],
     ['invoice_type', 'CharField(20)', '增值税专票/普票'],
     ['status', 'CharField(20)', 'draft/issued/sent/void'],
     ['recipient', 'CharField(200)', '收票方']],
    [4, 4, 7])

heading('19.3 新增表：回款-发票勾稽 (crm_paymentallocation) [P1]', 2)
add_table(['字段', '类型', '说明'],
    [['payment', 'FK→PaymentMilestone', '回款记录'],
     ['invoice', 'FK→Invoice', '发票'],
     ['allocated_amount', 'DecimalField', '勾稽金额']],
    [4, 4, 7])

heading('19.4 新增表：商机协作者 (crm_opportunitycollaborator) [P2]', 2)
add_table(['字段', '类型', '说明'],
    [['opportunity', 'FK→Opportunity', '商机'],
     ['user', 'FK→User', '协作者'],
     ['role', 'CharField(20)', 'assistant/technical_support/referrer'],
     ['contribution_pct', 'DecimalField', '业绩分成比例（可选）']],
    [4, 4, 7])

heading('19.5 报价表新增字段（V2.4）', 2)
bullet('Quote.version_number: IntegerField，版本号')
bullet('Quote.version_label: CharField(50)，版本标签（标准/降本/加急）')
bullet('Quote.parent_version: FK→self(null=True)，派生来源版本')
bullet('Quote.status 新增值：expired(已过期)')
bullet('QuoteTemplate.business_line: CharField(50)，业务线（preclinical）')
bullet('QuoteTemplate.version: IntegerField，模板版本号')

heading('19.6 合同表新增字段（V2.4）', 2)
bullet('Contract.branch: FK→Branch，签约分公司')
bullet('Contract.status 新增值：suspended(已暂停)/terminated(已终止)')
bullet('PaymentMilestone.status: CharField(20)，替换原 is_paid 布尔值。取值：pending/partial/paid/overdue/refunded')
bullet('PaymentMilestone.paid_amount: DecimalField，实际到账金额')
bullet('[P3] PaymentMilestone.late_fee_rate: DecimalField，违约金比例')

heading('19.7 其余21张表', 2)
para('AnimalCategory、Species、SpeciesInventory、DrugTypeConfig、Region、Branch、Account、Contact、BDActivity、Opportunity、CompetitorIntel、Quote、QuoteLineItem、CostBreakdownRow、QuoteTemplate、QuoteTemplateItem、PricingConfig、PricingTier、Contract、PaymentMilestone、Task、WeeklyReport、UserProfile、EmailAccount、EmailMessage — 详见V2.3第19章。')

heading('19.8 表关系总览', 2)
para('核心链路：Account → Contact/BDActivity/Opportunity → Quote(版本管理) → Contract(branch FK→Branch) → Invoice → PaymentAllocation ← PaymentMilestone')
para('辅助链路：AnimalCategory → Species → SpeciesInventory | QuoteTemplate(business_line+version) → QuoteTemplateItem → PricingConfig → PricingTier → QuoteLineItem → CostBreakdownRow')
para('协作链路：OpportunityCollaborator(主BD+协助BD) | ContractAmendment(合同变更追踪)')
para('总计26张表。')

# ═══════════ 20. 部署实施 ═══════════
heading('20. 部署实施方案', 1)
add_table(['阶段', '内容', '优先级', '状态'],
    [['一', '客户管理+BD活动+商机+看板+日历+数据看板+AI四个智能体', 'P0', '已完成'],
     ['二', '报价流程+模板库+Word导出+审批+分公司Branch+药物/业务配置+报价版本管理+合同变更', 'P0', '进行中'],
     ['三', '历史报价智能匹配+报价有效期+竞品报价录入+快捷跟进+会议纪要+客户管线+IND日历+销售预测', 'P1', '待开发'],
     ['四', '合同暂停/终止+发票回款勾稽+客户冲突+AI审核+操作日志+商机协作', 'P1', '待开发'],
     ['五', '名片OCR+BD目标+同比环比+人效+大区对比+丢单热力图+学术会议ROI+商务招待+转介绍+AI商机评分+流失预警+数据导出+离职继承+Excel导出', 'P2', '待开发'],
     ['六', '日历同步+移动端+AI排程+合同风险审查+满意度+周年提醒+违约金+服务能力匹配', 'P3', '远期规划']],
    [1, 10, 2, 2])

# ═══════════ 21. 功能优先级总表 ═══════════
heading('21. 功能优先级总表', 1)
para('以下汇总全部功能的优先级。P0=当前阶段必须实现，P1=下阶段，P2=后续，P3=远期。', bold=True)

priorities = [
    ('P0 必须做', [
        '客户管理(基础CRUD+360视图+分级+公海)',
        'BD活动记录+提醒+健康度联动',
        '商机管理(8阶段+看板拖拽+详情面板)',
        '报价版本管理(多版本+状态+对比)',
        '报价模板库+变量驱动+成本明细+阶梯定价+Word导出',
        '报价审批流程(BD发起→组长分配→商务审核→合规审核)',
        '合同管理(生成+审批+状态机+签署归档)',
        '合同变更与补充协议(变更单+重新审批+历史快照)',
        '分公司Branch表+合同branch FK',
        '数据看板+BD工作台',
        '大区管理+角色权限矩阵',
        'AI四个基础智能体(洞察/周报/分析/助手)',
    ]),
    ('P1 应该做', [
        '历史报价智能匹配(L1结构化+L2文本相似度)',
        '报价有效期与自动失效',
        '竞品报价反向录入+溢价率',
        '快捷跟进(活动→一键创建任务)',
        '会议纪要模板',
        '客户管线追踪+IND日历',
        '销售预测(3个月签约额)',
        '合同暂停与终止',
        '发票+回款-发票勾稽(PaymentAllocation)',
        '客户冲突检测(防飞单)',
        'AI审核机制(人工确认+生成日志)',
        'AI报价辅助',
        '操作日志全链路',
        '动物品系三层结构+药物/业务类型配置',
        '招投标资质匹配+材料拼装',
    ]),
    ('P2 可以做', [
        '名片OCR录入',
        'Excel批量导入+脏数据校验',
        'BD目标与完成率看板',
        '同比环比报表',
        '人效分析(转化率)',
        '大区对比排名',
        '丢单热力图+根因分析',
        '学术会议ROI分析',
        '商务招待合规记录',
        '转介绍追踪',
        '商机协作(Team Selling)',
        'AI商机评分+客户流失预警',
        'AI数据安全规范',
        '数据导出审批',
        '人员离职继承',
        'Word/Excel双格式导出',
    ]),
    ('P3 远期', [
        '手机日历同步+拜访前1小时提醒',
        '移动端响应式',
        'AI智能排程(拜访路线优化)',
        'AI合同风险审查',
        '客户满意度记录',
        '客户周年提醒',
        '逾期违约金自动计算',
        '服务能力匹配提示',
        '企业微信/钉钉扫码登录',
        '手机验证码登录',
    ]),
]

for title, items in priorities:
    heading(title, 2)
    for item in items:
        bullet(item)

# ═══════════ 附录A ═══════════
doc.add_page_break()
heading('附录A：动物品系数据字典', 1)
add_table(['大类(L1)', '品系(L2，报价用)', '存货数(L3)', '存货示例'],
    [['犬', '犬', '4', '普通级比格犬/玛斯犬/洗脱犬/洗脱马斯犬'],
     ['小动物', '大鼠', '3', 'SD大鼠SPF/窝鼠/Wister大鼠SPF'],
     ['小动物', 'IVC大鼠', '3', 'FR344RG大鼠/裸大鼠/免疫缺陷大鼠'],
     ['小动物', '小鼠', '20+', 'KM/ICR/C57BL/6N/C57BL/6J/BALB/C/CD-1等SPF'],
     ['小动物', '仓鼠', '1', 'LVG Hamster地鼠'],
     ['小动物', '豚鼠', '2', '豚鼠Hartley SPF/普通级豚鼠'],
     ['兔', '兔', '5', '新西兰兔/宠物猫/日本大耳白兔等'],
     ['兔', 'SPF兔', '1', 'SPF新西兰兔'],
     ['猴', '猴', '10', '普通级食蟹猴/狨猴/恒河猴/洗脱猴等'],
     ['小型猪', '小型猪', '1', '普通级小型猪']],
    [2, 3, 2, 8])

# ═══════════ 附录B ═══════════
heading('附录B：药物类型与业务类型', 1)
heading('B.1 药物类型（15个）', 2)
para('化药/抗体/基因治疗药物/细胞药物/蛋白类药物/疫苗/小核酸药物/多肽/核药/医疗器械/中药/兽药/外泌体/血液制品/其他')
heading('B.2 业务类型（10个）', 2)
add_table(['业务类型', '英文', '说明'],
    [['药代动力学', 'DMPK', '药物吸收/分布/代谢/排泄'],
     ['药效学', 'PD', '药物效应动力学'],
     ['一般毒理学', 'Tox', '单次/重复给药毒性'],
     ['安全药理学', 'SP', '心血管/呼吸/CNS安全药理'],
     ['生殖毒理学', 'DART', '生殖发育毒性'],
     ['遗传毒理学', 'Genetox', 'Ames/微核/染色体畸变'],
     ['生物分析', 'BioA', '分析方法开发与验证'],
     ['临床生物样品检测', 'ClinBio', '临床样本检测'],
     ['药理药效', 'Pharm', '体内/体外药理药效'],
     ['注册事务', 'RA', '药品注册申报']],
    [3, 3, 9])

# ═══════════ 附录C ═══════════
doc.add_page_break()
heading('附录C：验收标准汇总', 1)
acceptance = {
    '系统基础': ['登录2秒进首页；5次错误锁定30分钟；30分钟超时自动退出草稿保存'],
    '线索管理': ['录入去重提示；超7天无跟进自动标记；转化100%迁移'],
    '客户管理': ['360视图3秒渲染；公海每日00:00自动释放；去重匹配率≥90%；合并数据不丢失'],
    'BD活动': ['保存2秒联动更新客户和商机；到期推送提醒；周报数据0%误差'],
    '商机管理': ['看板拖拽1秒更新；健康度2秒更新；丢单必选原因+对手'],
    '报价管理': ['模板载入3秒生成；变量修改1秒刷新内容；成本明细=数量×频次×单价；Word导出5秒下载；提交审核1秒通知下节点'],
    '报价版本': ['多版本并存；版本对比差异正确；中标版本禁改；过期自动标记'],
    '智能匹配': ['L1结构化瞬时匹配；L2文本相似度排序；点击自动填入当前行'],
    '招投标': ['选招标类型→推荐资质列表；拼装5秒导出Word'],
    '竞争情报': ['竞品录入关联商机→立即可见；看板3秒加载'],
    '合同管理': ['赢单3秒生成草案；阈值自动流转；变更加历史快照；暂停终止状态正确'],
    '回款发票': ['多对多勾稽正确；状态流转正确；过期提醒'],
    '数据看板': ['3秒加载完成；大区筛选2秒更新；工作台5秒可交互'],
    'AI智能体': ['简报10秒生成；周报15秒生成+可编辑；分析10秒返回；助手全页面可访问+上下文感知'],
    '通用性能': ['列表≤2秒/详情≤1秒/保存≤1秒；50并发无超时；10万客户不降速'],
}
for title, items in acceptance.items():
    heading(title, 2)
    for item in items:
        bullet(item)

# ═══════════ 保存 ═══════════
output_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '医药CRM需求规格说明书_V2.4.docx')
doc.save(output_path)
print(f'V2.4 已生成: {output_path}')
