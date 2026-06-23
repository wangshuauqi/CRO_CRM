#!/usr/bin/env python3
"""生成 2 个全量测试报价单：纯方法学(54行) + 纯毒理(70行)"""
import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import django; django.setup()

from crm.models import Account, Quote, QuoteTemplate, QuoteTemplateItem, Species

account = Account.objects.first()
if not account:
    print('ERROR: No account found')
    sys.exit(1)

# ── 方法学模板：全部 54 行 ──
method_tpl = QuoteTemplate.objects.get(name__icontains='方法学')
method_items = QuoteTemplateItem.objects.filter(template=method_tpl, is_system_row=False)
print(f'方法学模板: {method_items.count()}行 (pricing_mode=fixed)')

Quote.objects.filter(quote_no__startswith='QT-20260623').delete()

q1 = Quote.objects.create(account=account, status='draft',
    title='【方法学-全量】LC-MS/MS+ELISA+ADA+qPCR+流式 — 方法学验证全套',
    drug_name='某ADC药物', drug_modality='ADC', version=1)
q1.load_from_template(method_tpl, item_ids=list(method_items.values_list('id', flat=True)))
q1.recalculate()
print(f'QT-1 ({q1.quote_no}): {q1.items.count()}行, price={q1.final_amount:.0f}万')

# 对几个关键行设价格
for item in q1.items.all():
    if not item.price:
        item.price = item.template_item.reference_price or 10
        item.price_auto_calculated = False
        item.save()
q1.recalculate()
print(f'  after manual: {q1.final_amount:.0f}万')

# ── 毒理模板：全部 70 行 ──
ind_tpl = QuoteTemplate.objects.get(name__icontains='IND-单次')
ind_items = QuoteTemplateItem.objects.filter(template=ind_tpl, is_system_row=False)
print(f'毒理模板: {ind_items.count()}行 (pricing_mode=animal_group)')

sd_rat = Species.objects.filter(name__icontains='SD').first()

q2 = Quote.objects.create(account=account, status='draft',
    title='【毒理-全量】IND单次给药毒性全套 — SD大鼠·经口灌胃·GLP',
    drug_name='某小分子化药', drug_modality='小分子化药', version=1)
q2.load_from_template(ind_tpl, item_ids=list(ind_items.values_list('id', flat=True)))

# 给每行填动物参数
for item in q2.items.all():
    item.dose_groups = 4
    item.animals_per_group = 10
    item.timepoints = 5
    if sd_rat:
        item.species = sd_rat
    item.save()

q2.recalculate()
print(f'QT-2 ({q2.quote_no}): {q2.items.count()}行, price={q2.final_amount:.0f}万')

# ── 验证 ──
print()
print('=' * 50)
print('验证 get_fieldsets:')
from django.contrib.admin.sites import site
from crm.admin.inlines import QuoteLineItemInline
from crm.models import QuoteLineItem
inline = QuoteLineItemInline(Quote, site)

# 测试固定价行
fixed_item = QuoteLineItem.objects.filter(template_item__pricing_mode='fixed').first()
if fixed_item:
    fs = inline.get_fieldsets(None, fixed_item)
    titles = [f[0] for f in fs]
    print(f'  固定价行 fieldsets: {titles}')
    ok = '🔢 变量区' not in titles
    status = '已隐藏 OK' if ok else 'FAIL 还在!'
    print(f'  变量区: {status}')
    # 检查金额描述
    for t, opts in fs:
        if t == '金额':
            print(f'  金额描述: {opts.get(\"description\", \"\")[:60]}...')

# 测试分组价行
group_item = QuoteLineItem.objects.filter(template_item__pricing_mode='animal_group').first()
if group_item:
    fs = inline.get_fieldsets(None, group_item)
    titles = [f[0] for f in fs]
    print(f'  分组价行 fieldsets: {titles}')
    ok = '🔢 变量区' in titles
    status = '存在 OK' if ok else 'FAIL 不见了!'
    print(f'  变量区: {status}')
    for t, opts in fs:
        if t == '金额':
            print(f'  金额描述: {opts.get(\"description\", \"\")[:60]}...')

print()
print(f'管理后台: http://127.0.0.1:8080/admin/crm/quote/')
