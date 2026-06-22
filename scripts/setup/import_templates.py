"""
从5个Word模版创建报价模板库
"""
import os, sys, re
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
import django; django.setup()
import docx
from crm.models import QuoteTemplate, QuoteTemplateItem, Species, DrugTypeConfig

TEMPLATE_DIR = r'd:/05-软件与工具/报价系统/现有模版'

# 模版定义: (文件名, 模板名, 药物类型, 试验类型, 业务线)
TEMPLATES = [
    ('【小分子】【安评】-试验方案报价单模板.docx',
     '【小分子】【安评】IND-单次给药毒性', '化药', 'general_tox', '安评标准周期'),
    ('【小分子】【安评】长周期-试验方案报价单模板(1).docx',
     '【小分子】【安评】NDA-重复给药毒性', '化药', 'general_tox', '安评长周期'),
    ('【小分子】【药代】试验（含多肽小核酸）(1).docx',
     '【小分子】【药代】DMPK', '化药', 'dmpk', '药代'),
    ('【各类药物】【方法学】试验方案报价单模板(1).docx',
     '【各类药物】【方法学】生物分析', '通用', 'bioanalysis', '方法学'),
    ('【各类药物】【生殖致癌】试验方案报价单模板(1).docx',
     '【各类药物】【生殖致癌】生殖毒理', '通用', 'repro_tox', '生殖致癌'),
]

# 品系映射: 项目中出现的品系关键词 → Species.name
SPECIES_MAP = {
    '小鼠': '小鼠', '大鼠': '大鼠', 'Beagle犬': '犬', '犬': '犬',
    '猴': '猴', '食蟹猴': '猴', '豚鼠': '豚鼠', '兔': '兔',
    '仓鼠': '仓鼠', '小型猪': '小型猪',
}

def parse_template(filepath, template_name, drug_modality, category, business_line):
    """解析一个Word模版，返回items列表"""
    doc = docx.Document(filepath)

    # 找报价表（第一个表头含"项目"或"序号"的表格）
    items_table = None
    for table in doc.tables:
        header = [cell.text.strip() for cell in table.rows[0].cells]
        if any('项目' in h or '序号' in h for h in header):
            items_table = table
            break

    if not items_table:
        print(f'  WARNING: 找不到报价表格')
        return []

    items = []
    for row in items_table.rows[1:]:
        cells = [cell.text.strip() for cell in row.cells]
        if len(cells) < 3:
            continue

        seq = cells[0] if len(cells) > 0 else ''
        name = cells[1] if len(cells) > 1 else ''
        content = cells[2] if len(cells) > 2 else ''
        duration = cells[4] if len(cells) > 4 else ''
        notes = cells[5] if len(cells) > 5 else ''

        if not name or name in ['项目', '名称', '']:
            continue

        # 从项目名称推断适用品系
        matched_species = []
        for keyword, sp_name in SPECIES_MAP.items():
            if keyword in name or keyword in content:
                matched_species.append(sp_name)

        items.append({
            'name': name[:300],
            'content': content[:500] if content else f'{name}',
            'duration': duration,
            'notes': notes,
            'species_keywords': list(set(matched_species)),
        })

    return items


def import_all():
    QuoteTemplateItem.objects.all().delete()
    QuoteTemplate.objects.all().delete()

    total_items = 0

    for fname, tpl_name, drug_mod, cat, biz_line in TEMPLATES:
        filepath = os.path.join(TEMPLATE_DIR, fname)
        if not os.path.exists(filepath):
            print(f'SKIP: {fname} 不存在')
            continue

        # 创建模板
        template = QuoteTemplate.objects.create(
            name=tpl_name,
            drug_modality=drug_mod,
            category=cat,
            description=f'从Word模版导入: {fname}',
            source_file=fname,
            is_active=True,
            sort_order=len(TEMPLATES),
        )

        # 解析项目
        items = parse_template(filepath, tpl_name, drug_mod, cat, biz_line)

        # 创建模板行
        for i, item in enumerate(items):
            tpli = QuoteTemplateItem.objects.create(
                template=template,
                section_title=biz_line,
                name=item['name'],
                content_template=item['content'],
                typical_duration=item['duration'],
                compliance_note=item['notes'],
                is_optional=False,
                sort_order=i,
            )

            # 关联适用品系
            species_objs = Species.objects.filter(name__in=item['species_keywords'])
            if species_objs.exists():
                tpli.applicable_species.set(species_objs)

            total_items += 1

        print(f'  {tpl_name}: {len(items)}个项目')

    print(f'\n总计: {len(TEMPLATES)}个模板, {total_items}个模板行')


if __name__ == '__main__':
    import_all()
