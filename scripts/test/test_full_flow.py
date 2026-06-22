#!/usr/bin/env python3
"""完整流程测试: 创建报价 → 改参数 → V1→V2 → 验证全链路"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from django.contrib.auth.models import User
from decimal import Decimal

admin = User.objects.get(username='admin')
acct = Account.objects.first()

# 清理旧测试
Quote.objects.filter(quote_no__startswith='FULL-').delete()

# ============================================================
# 测试A: DMPK药代 — 食蟹猴单次给药
# ============================================================
print("=" * 70)
print("测试A: 食蟹猴DMPK — V1→V2 参数变化对比")
print("=" * 70)

tpl_dmpk = QuoteTemplate.objects.get(category='dmpk')
# 找含完整变量的项: dose_groups + animals_per_group + timepoints
dmpk_vars = []
for item in tpl_dmpk.items.filter(content_template__icontains='{dose_groups}', is_system_row=False):
    ct = item.content_template or ''
    if '{animals_per_group}' in ct:
        try:
            tp = item.pricing_config.default_variables.get('timepoints')
        except:
            tp = None
        if tp and '重复给药' not in item.name:  # 单次给药
            dmpk_vars.append(item)

monkey_items = [i for i in dmpk_vars if i.applicable_species.filter(name='食蟹猴').exists()][:4]
rat_items = [i for i in dmpk_vars if i.applicable_species.filter(name='SD大鼠').exists()][:2]
all_items = monkey_items + rat_items

if all_items:
    ids = [i.id for i in all_items]
    qA_v1 = Quote.objects.create(
        account=acct, quote_no='FULL-001',
        title='食蟹猴DMPK单次给药PK研究',
        drug_modality='小分子', status='draft', discount_rate=0,
    )
    qA_v1.load_from_template(tpl_dmpk, item_ids=ids)

    # 设置参数
    for item in qA_v1.items.all():
        item.dose_groups = 4
        item.animals_per_group = 3  # 猴子每组3只
        item.species = Species.objects.filter(name='食蟹猴').first()
        tp_default = None
        try:
            tp_default = item.template_item.pricing_config.default_variables.get('timepoints')
        except:
            pass
        item.timepoints = tp_default or 10
        item.price_auto_calculated = True
        item.content_auto_generated = True
        item.save()

    qA_v1.recalculate()
    qA_v1.refresh_from_db()
    print(f"V1: {qA_v1.quote_no} | {qA_v1.items.count()}行 | 小计¥{qA_v1.subtotal}万 | 最终¥{qA_v1.final_amount}万")

    # 明细
    for item in qA_v1.items.all():
        print(f"  [{item.name[:40]}] ac={item.animal_count} tp={item.timepoints} sample={item.sample_count} | ¥{item.price}万")

    # ---- V2: 客户反馈价格太高，减少动物数 ----
    qA_v2 = Quote.objects.create(
        account=acct, quote_no='FULL-001-V2',
        title='食蟹猴DMPK单次给药PK研究',
        drug_modality='小分子', status='draft', discount_rate=0,
        version=2, cloned_from=qA_v1,
    )
    for item in qA_v1.items.all():
        new_item = QuoteLineItem.objects.create(
            quote=qA_v2, template_item=item.template_item,
            name=item.name, content=item.template_item.content_template if item.template_item else '',
            content_auto_generated=True, price_auto_calculated=True,
            dose_groups=3,  # 减少1组
            animals_per_group=3,
            timepoints=item.timepoints,
            species=item.species,
            sort_order=item.sort_order,
        )
        new_item.save()

    qA_v2.recalculate()
    qA_v2.refresh_from_db()

    diff = qA_v2.final_amount - qA_v1.final_amount
    print(f"\nV2: {qA_v2.quote_no} (复制自V1) | {qA_v2.items.count()}行 | 小计¥{qA_v2.subtotal}万 | 最终¥{qA_v2.final_amount}万")
    print(f"相比V1: {diff:+.2f}万 (剂量组 4→3)")

    # 明细对比
    print("\nV1→V2 对比:")
    for v1_item, v2_item in zip(qA_v1.items.all(), qA_v2.items.all()):
        ac_change = v2_item.animal_count - v1_item.animal_count
        price_change = float(v2_item.price or 0) - float(v1_item.price or 0)
        print(f"  [{v1_item.name[:30]}] ac:{v1_item.animal_count}→{v2_item.animal_count} | sample:{v1_item.sample_count}→{v2_item.sample_count} | ¥{v1_item.price}→¥{v2_item.price}万 ({price_change:+.1f})")

print()

# ============================================================
# 测试B: 生殖毒性 — 大鼠I段 (含TK卫星组)
# ============================================================
print("=" * 70)
print("测试B: 大鼠I段生殖毒性 — 不同参数对比")
print("=" * 70)

tpl_repro = QuoteTemplate.objects.get(category='repro_tox')
repro_items = []
for item in tpl_repro.items.filter(content_template__icontains='{dose_groups}', is_system_row=False):
    ct = item.content_template or ''
    if '{animals_per_group}' in ct and 'I段' in item.name:
        repro_items.append(item)

if repro_items:
    ids = [i.id for i in repro_items[:4]]
    qB_v1 = Quote.objects.create(
        account=Account.objects.all()[1], quote_no='FULL-002',
        title='SD大鼠I段生殖毒性试验',
        drug_modality='小分子', status='draft', discount_rate=0,
    )
    qB_v1.load_from_template(tpl_repro, item_ids=ids)

    for item in qB_v1.items.all():
        item.dose_groups = 4
        item.animals_per_group = 20  # 生殖毒性每组20只
        item.species = Species.objects.filter(name='SD大鼠').first()
        tp_default = None
        try:
            tp_default = item.template_item.pricing_config.default_variables.get('timepoints')
        except:
            pass
        item.timepoints = tp_default or 2
        item.price_auto_calculated = True
        item.content_auto_generated = True
        item.save()

    qB_v1.recalculate()
    qB_v1.refresh_from_db()
    print(f"V1: {qB_v1.quote_no} | {qB_v1.items.count()}行 | 小计¥{qB_v1.subtotal}万 | 最终¥{qB_v1.final_amount}万")

    for item in qB_v1.items.all():
        print(f"  [{item.name[:40]}] ac={item.animal_count} tp={item.timepoints} sample={item.sample_count} | ¥{item.price}万")

    # V2: 调整每组动物数 20→25
    qB_v2 = Quote.objects.create(
        account=Account.objects.all()[1], quote_no='FULL-002-V2',
        title='SD大鼠I段生殖毒性试验',
        drug_modality='小分子', status='draft', discount_rate=0,
        version=2, cloned_from=qB_v1,
    )
    for item in qB_v1.items.all():
        new_item = QuoteLineItem.objects.create(
            quote=qB_v2, template_item=item.template_item,
            name=item.name, content=item.template_item.content_template if item.template_item else '',
            content_auto_generated=True, price_auto_calculated=True,
            dose_groups=4,
            animals_per_group=25,  # 每组25只
            timepoints=item.timepoints,
            species=item.species,
            sort_order=item.sort_order,
        )
        new_item.save()

    qB_v2.recalculate()
    qB_v2.refresh_from_db()
    diff = qB_v2.final_amount - qB_v1.final_amount
    print(f"\nV2: {qB_v2.quote_no} | {qB_v2.items.count()}行 | 小计¥{qB_v2.subtotal}万 | 最终¥{qB_v2.final_amount}万")
    print(f"相比V1: {diff:+.2f}万 (每组动物 20→25)")

    for v1_item, v2_item in zip(qB_v1.items.all(), qB_v2.items.all()):
        ac_change = v2_item.animal_count - v1_item.animal_count
        sample_change = (v2_item.sample_count or 0) - (v1_item.sample_count or 0)
        print(f"  [{v1_item.name[:30]}] ac:{v1_item.animal_count}→{v2_item.animal_count} (+{ac_change}) | sample:{v1_item.sample_count}→{v2_item.sample_count} (+{sample_change})")
        # 验证公式
        exp_ac = v2_item.dose_groups * v2_item.animals_per_group
        exp_sample = exp_ac * v2_item.timepoints * 2 if v2_item.timepoints else None
        ac_ok = v2_item.animal_count == exp_ac
        sm_ok = v2_item.sample_count == exp_sample if exp_sample else True
        print(f"    ac={v2_item.animal_count}(期望{exp_ac}) {'✅' if ac_ok else '❌'} | sample={v2_item.sample_count}(期望{exp_sample}) {'✅' if sm_ok else '❌'}")

print()
print("=" * 70)
print("全流程测试完成!")
print("=" * 70)
print(f"访问: http://127.0.0.1:8080/admin/crm/quote/")
print(f"  FULL-001-V1 (食蟹猴DMPK V1) → FULL-001-V2 (V2)")
print(f"  FULL-002-V1 (大鼠生殖毒性 V1) → FULL-002-V2 (V2)")
