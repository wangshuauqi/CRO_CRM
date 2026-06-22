"""
报价单 Word 导出 — 匹配赛赋医药实际报价单格式

参考文件: V1.0-口服化药-大鼠+食蟹猴非临床药代安评研究试验方案报价.docx
"""
import io
from datetime import date

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Emu
from docx.oxml import OxmlElement


def _set_font(run, name='Times New Roman', east_asian='宋体', size=None, bold=None, color=None):
    """统一设置字体"""
    run.font.name = name
    run.element.rPr.rFonts.set(qn('w:eastAsia'), east_asian)
    if size:
        run.font.size = size
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = color


def _set_cell_shading(cell, color):
    """单元格底色"""
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_border(cell, top=None, bottom=None, left=None, right=None):
    """边框设置"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge, val in [('top',top),('bottom',bottom),('left',left),('right',right)]:
        if val:
            el = OxmlElement(f'w:{edge}')
            el.set(qn('w:val'), val.get('val','single'))
            el.set(qn('w:sz'), str(val.get('sz','4')))
            el.set(qn('w:color'), val.get('color','000000'))
            tcBorders.append(el)
    tcPr.append(tcBorders)


def _add_cell_text(cell, text, font_name='Times New Roman', ea_font='宋体',
                   size=Pt(8), bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, color=None):
    """在单元格中添加格式化文本"""
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    if text:
        run = p.add_run(str(text))
        _set_font(run, name=font_name, east_asian=ea_font, size=size, bold=bold, color=color)


def _add_paragraph(doc, text, font_name='Times New Roman', ea_font='宋体',
                   size=Pt(9), bold=False, align=WD_ALIGN_PARAGRAPH.LEFT,
                   space_before=0, space_after=0):
    """添加格式化段落"""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        run = p.add_run(text)
        _set_font(run, name=font_name, east_asian=ea_font, size=size, bold=bold)
    return p


def export_quote_to_word(quote):
    """导出报价单，匹配赛赋医药真实格式"""
    doc = Document()

    # ── 页面设置 ──
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.2)
    section.right_margin = Cm(3.2)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)

    # ── 全局默认字体 ──
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(9)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

    # ═══════════════════════════════════════
    # 标题
    # ═══════════════════════════════════════
    _add_paragraph(doc, '试验计划及报价', size=Pt(16), bold=True,
                   align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)

    # ═══════════════════════════════════════
    # 委托方信息表
    # ═══════════════════════════════════════
    info_data = [
        ['委托方：', quote.client_name or ''],
        ['联系人：', quote.client_contact or ''],
        ['联系电话：', quote.client_phone or ''],
        ['电子邮箱：', quote.client_email or ''],
        ['', ''],
        ['SAFE联系人：', quote.safe_contact or ''],
        ['SAFE联系电话：', quote.safe_phone or ''],
        ['SAFE电子邮箱：', quote.safe_email or ''],
        ['', ''],
        ['报价时间：', str(quote.quote_date) if quote.quote_date else str(date.today())],
        ['报价有效期：', str(quote.valid_until) if quote.valid_until else '报价后14天'],
    ]

    info_table = doc.add_table(rows=len(info_data), cols=2)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, (label, value) in enumerate(info_data):
        row = info_table.rows[i]
        _add_cell_text(row.cells[0], label, size=Pt(9), bold=True,
                       align=WD_ALIGN_PARAGRAPH.LEFT)
        _add_cell_text(row.cells[1], value, size=Pt(9),
                       align=WD_ALIGN_PARAGRAPH.LEFT)
        # 设置列宽
        row.cells[0].width = Cm(3)
        row.cells[1].width = Cm(12)

    # 去掉表格边框
    for row in info_table.rows:
        for cell in row.cells:
            _set_cell_border(cell,
                top={'val':'none','sz':'0'},
                bottom={'val':'none','sz':'0'},
                left={'val':'none','sz':'0'},
                right={'val':'none','sz':'0'})

    _add_paragraph(doc, '', size=Pt(6))

    # ═══════════════════════════════════════
    # 公司信息
    # ═══════════════════════════════════════
    for line in [
        '北京赛赋医药研究院有限公司（可根据实际使用主体修改）',
        '地址：北京市亦庄经济开发区科创六街2号院亦创高科产业园12号楼7-8层',
        '电话：86-010-67866119',
        '网址：www.safeglp.com',
    ]:
        is_title = '赛赋' in line
        _add_paragraph(doc, line, size=Pt(12) if is_title else Pt(9),
                       align=WD_ALIGN_PARAGRAPH.CENTER)

    _add_paragraph(doc, '', size=Pt(12))

    # ═══════════════════════════════════════
    # 报价表
    # ═══════════════════════════════════════
    items = list(quote.items.all().order_by('sort_order'))

    if items:
        # 按 section_title 分组
        sections = {}
        sec_order = []
        for item in items:
            sec = item.section_title or '试验计划列表'
            if sec not in sections:
                sections[sec] = []
                sec_order.append(sec)
            sections[sec].append(item)

        grand_total = 0
        sec_num = 0

        for sec_title in sec_order:
            sec_items = sections[sec_title]
            sec_num += 1
            chinese_num = ['一','二','三','四','五','六'][sec_num-1] if sec_num <= 6 else str(sec_num)

            # 节标题
            _add_paragraph(doc, f'{chinese_num}、{sec_title}：',
                           size=Pt(12), bold=True, space_before=12, space_after=6)

            # 表格
            col_widths = [Cm(1), Cm(3.5), Cm(7.5), Cm(1.5), Cm(1.5), Cm(2)]
            table = doc.add_table(rows=1 + len(sec_items), cols=6)
            table.style = 'Table Grid'
            table.alignment = WD_TABLE_ALIGNMENT.CENTER

            # 表头
            headers = ['序号', '项目', '主要内容', '经费\n（万）', '时间\n（月）', '说明']
            for j, h in enumerate(headers):
                cell = table.rows[0].cells[j]
                _add_cell_text(cell, h, size=Pt(9), bold=True,
                               align=WD_ALIGN_PARAGRAPH.CENTER)
                _set_cell_shading(cell, 'D9E6F2')

            # 数据行
            sec_total = 0
            for i, item in enumerate(sec_items):
                row = table.rows[i + 1]
                vals = [
                    str(item.seq_number),
                    item.name or '',
                    item.content or '',
                    str(float(item.price)) if item.price else '',
                    item.duration or '',
                    item.notes or '',
                ]

                for j, val in enumerate(vals):
                    cell = row.cells[j]
                    _add_cell_text(cell, val, size=Pt(8),
                                   align=WD_ALIGN_PARAGRAPH.CENTER if j in (0, 3, 4) else WD_ALIGN_PARAGRAPH.LEFT,
                                   color=RGBColor(192, 57, 43) if item.is_optional else None)

                if not item.is_optional:
                    sec_total += float(item.price or 0)

            # 设置列宽
            for j, w in enumerate(col_widths):
                for row in table.rows:
                    row.cells[j].width = w

            _add_paragraph(doc, '', size=Pt(6))

            # 节合计
            _add_paragraph(doc, f'{sec_title}合计：{sec_total:.1f}万',
                           size=Pt(11), bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
                           space_before=4, space_after=8)

            grand_total += sec_total

        # ═══════════════════════════════════════
        # 汇总
        # ═══════════════════════════════════════
        _add_paragraph(doc, '', size=Pt(6))

        if sec_num == 2:
            _add_paragraph(doc, f'药代安评试验合计：{grand_total:.1f}万',
                           size=Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
                           space_before=8)
        else:
            _add_paragraph(doc, f'试验合计：{grand_total:.1f}万',
                           size=Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
                           space_before=8)

        if quote.discount_rate and float(quote.discount_rate) > 0:
            _add_paragraph(doc, f'折扣：{quote.discount_rate}%',
                           size=Pt(11), align=WD_ALIGN_PARAGRAPH.RIGHT)
            _add_paragraph(doc, f'优惠后合计：{float(quote.final_amount):.1f}万',
                           size=Pt(12), bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
                           space_before=4)

        if float(quote.optional_amount or 0) > 0:
            _add_paragraph(doc, f'（选做项合计：{float(quote.optional_amount):.1f}万）',
                           size=Pt(9), color=RGBColor(192, 57, 43),
                           align=WD_ALIGN_PARAGRAPH.RIGHT)

    else:
        _add_paragraph(doc, '（暂无报价明细）', align=WD_ALIGN_PARAGRAPH.CENTER)

    # ═══════════════════════════════════════
    # 备注
    # ═══════════════════════════════════════
    _add_paragraph(doc, '', size=Pt(6))
    _add_paragraph(doc, '备注：', size=Pt(9), bold=True, space_before=8)

    notes_text = quote.terms_notes or _default_terms()
    for line in notes_text.strip().split('\n'):
        line = line.strip()
        if line:
            _add_paragraph(doc, line, font_name='仿宋', ea_font='仿宋',
                           size=Pt(9), space_before=1, space_after=1)

    # 返回
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def _default_terms():
    return """1. 本报价为暂估报价，若方案内容涉及使用猴子开展相关试验，实际动物费用以猴相关试验开展当月的猴市场价格及管理费（相关行政手续、动物运输、检疫、饲养费等）为准，动物费用不参与折扣。如涉及动物费用补充的，甲方需在猴相关试验开展前与乙方另行签署补充协议确定具体补充金额及支付方式。
2. 所提供的试验梗概仅作为报价依据，在试验开展中应以试验方案为最终依据。
3. 若试验开展过程中发生与所列梗概不同的地方或试验开展过程中所需动物价格上涨，由此带来的费用变更，双方将以"补充协议"的方式来确定。
4. 供试品、阳性对照品以及COA由客户提供。
5. 特殊溶媒、特殊基质及样本检测（TK、免疫原性、免疫毒性、biomarker等）相关试验的商品化试剂费或耗材（包括但不限于生物素标记/钌标记试剂、商品化试剂/试剂盒/内标、MSD/CBA、同位素等）由客户提供。如需赛赋代购将以实际采购费用结算并按实际的费用加收10%的人工管理费，以上费用均不参与折扣。
6. 如果涉及方法学转移，委托方需提供：①至少完整的一批精密度和准确度考察；②完整的选择性和特异性考察；③稀释线性考察。如果转移的方法不能在5个分析批证明可行，委托方需优化后再次转移，2次转移方法仍不可行，后续再转移的方法可行验证需酌情收费。
7. 上述报价有效期14天，逾期后价格可能会做调整。
8. 红色字体部分为选做内容，或根据具体情况选择是否开展。"""
