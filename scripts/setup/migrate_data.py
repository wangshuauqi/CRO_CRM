#!/usr/bin/env python3
"""数据迁移：1.品系改名 2.自动打动物标签 3.自动提取cell_label 4.创建Study"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from collections import defaultdict

# ============================================================
# Step 1: 品系改名 (ID不变，只改name + price_per_animal)
# ============================================================
species_rename = {
    '犬': ('Beagle犬', 0.40),
    '猴': ('食蟹猴', 12.00),
    '大鼠': ('SD大鼠', 0.05),
    '兔': ('新西兰兔', 0.22),
    '小型猪': ('巴马小型猪', 0.40),
}
for old_name, (new_name, new_price) in species_rename.items():
    sp = Species.objects.filter(name=old_name).first()
    if sp:
        sp.name = new_name
        sp.price_per_animal = new_price
        sp.save(update_fields=['name', 'price_per_animal'])
        print(f'  Renamed: {old_name} -> {new_name} (¥{new_price}/只)')

# 小鼠保持"小鼠"作为通用名，但加更多具体品系
mouse = Species.objects.filter(name='小鼠').first()
if mouse:
    mouse.price_per_animal = 0.012
    mouse.save(update_fields=['price_per_animal'])

# 添加模板中常见的具体品系（如果不存在）
# 先确保有分类
small_animal_cat = AnimalCategory.objects.filter(name='小动物').first()
monkey_cat = AnimalCategory.objects.filter(name='猴').first()
dog_cat = AnimalCategory.objects.filter(name='犬').first()
pig_cat = AnimalCategory.objects.filter(name='小型猪').first()
rabbit_cat = AnimalCategory.objects.filter(name='兔').first()

cat_map = {
    'Wistar大鼠': small_animal_cat,
    'ICR小鼠': small_animal_cat,
    'KM小鼠': small_animal_cat,
    'BALB/c小鼠': small_animal_cat,
    'C57小鼠': small_animal_cat,
    'RASH2小鼠': small_animal_cat,
    '恒河猴': monkey_cat,
}
additional_species = {
    'Wistar大鼠': 0.04,
    'ICR小鼠': 0.010,
    'KM小鼠': 0.010,
    'BALB/c小鼠': 0.015,
    'C57小鼠': 0.015,
    'RASH2小鼠': 0.080,
    '恒河猴': 8.00,
}
for name, price in additional_species.items():
    sp_cat = cat_map.get(name)
    if not sp_cat:
        sp_cat = AnimalCategory.objects.first()
    sp, created = Species.objects.get_or_create(
        name=name,
        defaults={
            'category': sp_cat,
            'price_per_animal': price,
            'is_active': True,
        }
    )
    if created:
        print(f'  Created new species: {name}')
    elif not sp.category:
        sp.category = sp_cat
        sp.save(update_fields=['category'])
        print(f'  Fixed category for: {name}')

print(f'\nTotal species: {Species.objects.count()}')

# ============================================================
# Step 2: 自动识别模板行的动物类型，打标签到 applicable_species
# ============================================================
species_patterns = [
    # (keyword patterns, species name in system)
    (['SD大鼠', 'SD 大鼠', 'Sprague.Dawley', 'Sprague Dawley'], 'SD大鼠'),
    (['Wistar'], 'Wistar大鼠'),
    (['大鼠', 'rat', 'Rat'], 'SD大鼠'),  # generic rat -> SD大鼠
    (['ICR'], 'ICR小鼠'),
    (['KM小鼠', 'KM 小鼠'], 'KM小鼠'),
    (['BALB', 'BALB/c'], 'BALB/c小鼠'),
    (['C57'], 'C57小鼠'),
    (['RASH2', 'rasH2', 'Tg.ras', 'transgenic'], 'RASH2小鼠'),
    (['食蟹猴', 'Cynomolgus', 'cyno', 'Cyno'], '食蟹猴'),
    (['恒河猴', 'Rhesus'], '恒河猴'),
    (['猴', 'monkey', 'NHP'], '食蟹猴'),  # generic monkey -> 食蟹猴
    (['Beagle', '比格'], 'Beagle犬'),
    (['犬', 'dog', 'Dog'], 'Beagle犬'),  # generic dog -> Beagle犬
    (['小型猪', '巴马', '哥廷根', 'mini.pig'], '巴马小型猪'),
    (['新西兰兔', 'New.Zealand'], '新西兰兔'),
    (['豚鼠', 'Hartley'], '豚鼠'),
    (['仓鼠', 'CHO'], '仓鼠'),
]

tagged = 0
untagged_items = []
for item in QuoteTemplateItem.objects.all():
    ct = ((item.content_template or '') + ' ' + item.name).lower()
    matched_species = set()
    for patterns, sp_name in species_patterns:
        if any(p.lower() in ct for p in patterns):
            sp = Species.objects.filter(name=sp_name, is_active=True).first()
            if sp:
                matched_species.add(sp)
    if matched_species:
        item.applicable_species.set(matched_species)
        tagged += 1
    else:
        # 无动物类型 = 通用（清空M2M，表示所有品系适用）
        item.applicable_species.clear()
        untagged_items.append(item)

print(f'\nAuto-tagged: {tagged} items with species')
print(f'Universal (no species): {len(untagged_items)} items')
for item in untagged_items[:5]:
    print(f'  [{item.id}] {item.name[:60]}')

# ============================================================
# Step 3: 自动提取 cell_label 从【】段落标记
# ============================================================
cell_labeled = 0
for item in QuoteTemplateItem.objects.all():
    ct = item.content_template or ''
    # 提取第一个【】作为 cell_label
    match = re.search(r'【(.+?)】', ct)
    if match:
        item.cell_label = match.group(1)
        item.save(update_fields=['cell_label'])
        cell_labeled += 1
print(f'\nCell labels extracted: {cell_labeled} items')

# ============================================================
# Step 4: 把同名+同模板的项目归入 Study
# ============================================================
# 分组：同一模板下，名称相同(去掉cell_label差异)的视为同一Study
from itertools import groupby

# 先按 (template, name) 分组
items_by_name = defaultdict(list)
for item in QuoteTemplateItem.objects.all().order_by('template', 'name'):
    items_by_name[(item.template_id, item.name)].append(item)

studies_created = 0
cells_linked = 0
for (tpl_id, name), items in items_by_name.items():
    if len(items) == 1 and not items[0].cell_label:
        # 单个项目，无cell_label，暂不创建Study
        continue

    tpl = QuoteTemplate.objects.get(pk=tpl_id)
    # 确定研究类型
    study_type = 'other'
    cat = tpl.category
    if '一般毒理' in cat or 'IND' in tpl.name or 'NDA' in tpl.name:
        study_type = 'tox_repeat' if '重复' in name else 'tox_single'
    elif 'DMPK' in cat or '药代' in cat:
        study_type = 'dmpk'
    elif '生殖' in cat:
        study_type = 'repro_tox'
    elif '致癌' in name:
        study_type = 'carcino'
    elif '生物分析' in cat:
        study_type = 'bioanalysis'
    elif '遗传毒' in name or '致突变' in name:
        study_type = 'genotox'
    elif '安全药理' in name:
        study_type = 'safety_pharm'

    # 创建Study
    study = Study.objects.create(
        name=name,
        study_type=study_type,
        drug_modality=tpl.drug_modality,
        typical_duration=items[0].typical_duration or '',
        sort_order=items[0].sort_order,
    )
    studies_created += 1

    # 把items关联到Study
    for item in items:
        item.study = study
        # 标记为套餐入口（第一个cell）
        if item == items[0]:
            item.is_package = True
        item.save(update_fields=['study', 'is_package'])
        cells_linked += 1

print(f'\nStudies created: {studies_created}')
print(f'Cells linked to studies: {cells_linked}')

# ============================================================
# Step 5: 标记"合计"行为系统行
# ============================================================
system_count = QuoteTemplateItem.objects.filter(name='合计').update(is_system_row=True)
print(f'\nSystem rows marked: {system_count}')

print('\n=== Data migration complete! ===')
