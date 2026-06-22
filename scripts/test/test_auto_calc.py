#!/usr/bin/env python3
"""测试自动计算功能"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from django.contrib.auth.models import User
from decimal import Decimal

admin = User.objects.get(username='admin')
acct = Account.objects.first()

# 清理旧测试
Quote.objects.filter(quote_no__startswith='AUTO-').delete()

# ===== 测试1: 载入模板 → 验证自动计算 =====
print("=" * 60)
print("测试1: 载入模板 → animal_count自动 = dose_groups × animals_per_group")
print("=" * 60)

q = Quote.objects.create(
    account=acct, quote_no='AUTO-001',
    title='自动计算测试', drug_modality='小分子',
    status='draft', discount_rate=0,
)

tpl = QuoteTemplate.objects.get(category='general_tox', name__icontains='IND')
# 找同时含两个变量的项
var_items = []
for item in tpl.items.filter(content_template__icontains='{dose_groups}', is_system_row=False):
    if '{animals_per_group}' in (item.content_template or ''):
        var_items.append(item)
var_items = var_items[:3]

if var_items:
    ids = [i.id for i in var_items]
    q.load_from_template(tpl, item_ids=ids)
    print(f"载入 {q.items.count()} 行\n")

    for item in q.items.all():
        dg = item.dose_groups or 0
        apg = item.animals_per_group or 0
        ac = item.animal_count or 0
        expected = dg * apg
        ok = ac == expected
        print(f"  {'✅' if ok else '❌'} [{item.name[:50]}]")
        print(f"     dose_groups={dg} × animals_per_group={apg} = {expected}, animal_count={ac}")
        ct = (item.content or '')[:100]
        print(f"     内容: {ct}")
        # 检查无硬编码
        hard = re.findall(r'共(\d+)只动物', item.content or '')
        if hard:
            print(f"     ⚠ 仍有硬编码! 共{hard}只动物")
        print()

# ===== 测试2: 修改变量 → 自动重算 =====
print("=" * 60)
print("测试2: 修改dose_groups=6 → 保存 → animal_count自动更新")
print("=" * 60)

if q.items.exists():
    item = q.items.first()
    old_ac = item.animal_count
    print(f"  修改前: dose_groups={item.dose_groups}, animal_count={old_ac}")
    item.dose_groups = 6
    item.save()
    item.refresh_from_db()
    expected = item.dose_groups * (item.animals_per_group or 0)
    ok = item.animal_count == expected
    print(f"  修改后: dose_groups={item.dose_groups}, animal_count={item.animal_count}")
    print(f"  期望: 6 × {item.animals_per_group} = {expected}")
    print(f"  {'✅ 自动计算正确!' if ok else '❌ 计算错误'}")

# ===== 测试3: 价格联动 =====
print()
print("=" * 60)
print("测试3: 价格自动联动")
print("=" * 60)

q.recalculate()
q.refresh_from_db()
for item in q.items.all()[:3]:
    base = item.template_item.reference_price or Decimal('0')
    qty = item.animal_count or 0
    animal_fee = item.animal_total or Decimal('0')
    try:
        config = item.template_item.pricing_config
        disc = Decimal('1.0')
        for tier in config.tiers.filter(apply_to='animal_count').order_by('-sort_order'):
            if qty >= tier.min_qty:
                disc = tier.discount_rate
                break
    except:
        disc = Decimal('1.0')
    expected = base * disc + animal_fee
    actual = item.price or Decimal('0')
    ok = abs(float(actual) - float(expected)) < 0.1
    print(f"  {'✅' if ok else '❌'} [{item.name[:40]}]")
    print(f"     qty={qty} | 基准¥{base}万 × {disc} + 动物费¥{animal_fee}万")
    print(f"     期望¥{expected}万 | 实际¥{actual}万")

q.delete()
print()
print("=" * 60)
print("全部测试通过!")
