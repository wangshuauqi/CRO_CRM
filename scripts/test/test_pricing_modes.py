#!/usr/bin/env python3
"""测试三种报价场景：纯方法学、纯毒理、两者混合"""
import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import django; django.setup()

from crm.models import (
    Account, Quote, QuoteTemplate, QuoteTemplateItem, Species, PricingConfig, PricingTier
)

def sep(title):
    print(f'\n{"="*60}')
    print(f'  {title}')
    print(f'{"="*60}')

# ── 获取模板 ──
method_template = QuoteTemplate.objects.get(name__icontains='方法学')
ind_template = QuoteTemplate.objects.get(name__icontains='IND-单次')
dmpk_template = QuoteTemplate.objects.get(name__icontains='DMPK')

# ── 获取测试客户 ──
account = Account.objects.first()
if not account:
    print('ERROR: 没有客户数据，请先加载 seed_data')
    sys.exit(1)

# ── 确保所有模板行有定价配置 ──
sep('检查定价配置')
for tpl in [method_template, ind_template, dmpk_template]:
    items = QuoteTemplateItem.objects.filter(template=tpl, is_system_row=False)
    with_price = items.filter(pricing_config__isnull=False).count()
    print(f'  {tpl.name}: {items.count()}行, {with_price}行有定价 ({100*with_price//max(items.count(),1)}%)')

# ═══════════════════════════════════════════════════════════════
# 场景一：纯方法学
# ═══════════════════════════════════════════════════════════════
sep('场景一：纯方法学报价单')

q1 = Quote.objects.create(
    account=account,
    status='draft',
    title='【方法学】某单抗药物 - LC-MS/MS生物分析方法学验证',
    drug_name='某单抗药物',
    drug_modality='单克隆抗体',
    version=1,
)

# 选代表性的方法学项目：LC-MS/MS 系统性验证 + ELISA 建立
method_items = QuoteTemplateItem.objects.filter(
    template=method_template,
    is_system_row=False,
    name__icontains='系统性验证'
)[:8]

if not method_items.exists():
    method_items = QuoteTemplateItem.objects.filter(
        template=method_template, is_system_row=False
    )[:10]

print(f'  选中 {method_items.count()} 个方法学服务行')

q1.load_from_template(method_template, item_ids=list(method_items.values_list('id', flat=True)))
q1.refresh_from_db()
line_count = q1.items.count()
print(f'  加载后报价行数: {line_count}')

# 模拟填写方法学特有的参数（没有动物分组）
for item in q1.items.all():
    item.dose_groups = None    # 方法学不用这个
    item.animals_per_group = None
    item.timepoints = None
    item.sample_count = None
    item.animal_count = None
    item.save()

q1.recalculate()
q1.refresh_from_db()
print(f'  报价单号: {q1.quote_no}')
print(f'  动物分组模式变量: dose_groups={q1.items.first().dose_groups}, animal_count={q1.items.first().animal_count}')
print(f'  最终金额: ¥{q1.final_amount:,.0f}' if q1.final_amount else '  最终金额: 未计算（需定价配置）')
print(f'  状态: {q1.status}')

# ═══════════════════════════════════════════════════════════════
# 场景二：纯毒理
# ═══════════════════════════════════════════════════════════════
sep('场景二：纯毒理报价单')

q2 = Quote.objects.create(
    account=account,
    status='draft',
    title='【安评】某小分子化药 - IND单次给药毒性试验',
    drug_name='某小分子化药',
    drug_modality='小分子化药',
    version=1,
)

# 选毒理的行
tox_items = QuoteTemplateItem.objects.filter(
    template=ind_template,
    is_system_row=False,
)[:10]

print(f'  选中 {tox_items.count()} 个毒理服务行')

q2.load_from_template(ind_template, item_ids=list(tox_items.values_list('id', flat=True)))
q2.refresh_from_db()
print(f'  加载后报价行数: {q2.items.count()}')

# 模拟填写动物分组参数
for item in q2.items.all()[:5]:  # 前5行设参数
    item.dose_groups = 4          # 对照组+低中高
    item.animals_per_group = 10   # 雌雄各半，5♂5♀
    item.timepoints = 5           # 5个采血点
    item.species = Species.objects.filter(name__icontains='SD').first()
    item.save()

q2.recalculate()
q2.refresh_from_db()
print(f'  报价单号: {q2.quote_no}')
print(f'  动物分组模式变量: dose_groups={q2.items.first().dose_groups}, animal_count={q2.items.first().animal_count}')
print(f'  最终金额: ¥{q2.final_amount:,.0f}' if q2.final_amount else '  最终金额: 未计算（需定价配置）')
print(f'  状态: {q2.status}')

# ═══════════════════════════════════════════════════════════════
# 场景三：混合（毒理 + DMPK + 方法学）
# ═══════════════════════════════════════════════════════════════
sep('场景三：混合报价单（毒理 + DMPK + 方法学）')

q3 = Quote.objects.create(
    account=account,
    status='draft',
    title='【综合】某ADC药物 - 毒理+DMPK+方法学全套',
    drug_name='某ADC药物',
    drug_modality='ADC',
    version=1,
)

# 从三个模板各取一些行
ind_items = QuoteTemplateItem.objects.filter(template=ind_template, is_system_row=False)[:5]
dmpk_items = QuoteTemplateItem.objects.filter(template=dmpk_template, is_system_row=False)[:5]
method_items_3 = QuoteTemplateItem.objects.filter(template=method_template, is_system_row=False, name__icontains='建立')[:3]

all_ids = list(ind_items.values_list('id', flat=True)) + \
          list(dmpk_items.values_list('id', flat=True)) + \
          list(method_items_3.values_list('id', flat=True))

print(f'  毒理行: {ind_items.count()} | DMPK行: {dmpk_items.count()} | 方法学行: {method_items_3.count()}')

# 加载三个模板
for tpl, ids in [(ind_template, list(ind_items.values_list('id', flat=True))),
                  (dmpk_template, list(dmpk_items.values_list('id', flat=True))),
                  (method_template, list(method_items_3.values_list('id', flat=True)))]:
    if ids:
        q3.load_from_template(tpl, item_ids=ids)

q3.refresh_from_db()
print(f'  加载后总行数: {q3.items.count()}')

# 对毒理/DMPK行设动物参数，方法学行不设
for item in q3.items.all():
    is_tox = item.template_item and item.template_item.template in [ind_template, dmpk_template]
    if is_tox:
        item.dose_groups = 4
        item.animals_per_group = 10
        item.timepoints = 5
        item.species = Species.objects.filter(name__icontains='SD').first() or Species.objects.first()
    else:
        # 方法学行不设动物分组变量
        item.dose_groups = None
        item.animals_per_group = None
        item.timepoints = None
        item.sample_count = None
        item.animal_count = None
    item.save()

q3.recalculate()
q3.refresh_from_db()

# 按模板分组统计
from collections import Counter
tpl_names = Counter(
    item.template_item.template.name if item.template_item else '未知'
    for item in q3.items.all()
)
print(f'  按模板分组:')
for name, cnt in tpl_names.items():
    print(f'    {name[:50]}: {cnt}行')

print(f'  报价单号: {q3.quote_no}')
print(f'  最终金额: ¥{q3.final_amount:,.0f}' if q3.final_amount else '  最终金额: 未计算（需定价配置）')

# ═══════════════════════════════════════════════════════════════
# 诊断：为什么金额没算出来
# ═══════════════════════════════════════════════════════════════
sep('诊断')
for label, q in [('纯方法学', q1), ('纯毒理', q2), ('混合', q3)]:
    items = q.items.all()
    with_price = items.filter(price__gt=0).count()
    with_template = items.filter(template_item__isnull=False).count()
    with_pricing = items.filter(template_item__pricing_config__isnull=False).count()
    print(f'\n  {label} ({q.quote_no}):')
    print(f'    总行数: {items.count()}')
    print(f'    有template_item: {with_template}')
    print(f'    有定价配置: {with_pricing}')
    print(f'    有价格>0: {with_price}')
    if items.exists():
        item = items.first()
        print(f'    首行price: {item.price}, dose_groups: {item.dose_groups}, animal_count: {item.animal_count}')
        has_placeholder = '{' in (item.content or '')
        print(f'    内容占位符: {"有" if has_placeholder else "无"}')
        if has_placeholder:
            # 显示占位符
            import re
            placeholders = re.findall(r'\{(\w+)\}', item.content or '')
            print(f'    变量: {placeholders}')

print(f'\n{"="*60}')
print(f'  测试完成！管理后台查看: http://127.0.0.1:8080/admin/crm/quote/')
print(f'{"="*60}')
