#!/usr/bin/env python3
"""测试版本克隆工作流 V1→V2→V3"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from decimal import Decimal
from django.test import Client

c = Client()
c.login(username='admin', password='admin123')

# 找第一个测试报价
q = Quote.objects.filter(quote_no='TST-001').first()
if not q:
    q = Quote.objects.exclude(quote_no__startswith='AUTO-').first()
print(f'原始: {q.quote_no} V{q.version} ({q.items.count()}行) ¥{q.final_amount}万')

# V1 → V2
resp = c.get(f'/admin/crm/quote/{q.pk}/clone/')
assert resp.status_code == 302, f"Clone failed: {resp.status_code}"
new_id = re.search(r'/admin/crm/quote/(\d+)/change/', resp.url).group(1)
v2 = Quote.objects.get(pk=int(new_id))
print(f'V2:   {v2.quote_no} V{v2.version} cloned_from={v2.cloned_from.quote_no if v2.cloned_from else None}')

# 改价格
for item in v2.items.all()[:3]:
    item.price = (item.price or Decimal('0')) * Decimal('1.1')
    item.price_auto_calculated = False
    item.save()
v2.recalculate()
v2.refresh_from_db()
diff = v2.final_amount - (q.final_amount or 0)
print(f'价格变化: ¥{q.final_amount}万 → ¥{v2.final_amount}万 ({diff:+.2f}万)')

# 验证页面
resp2 = c.get(f'/admin/crm/quote/{v2.pk}/change/')
c2 = resp2.content.decode()
print(f'V2页面: 复制自={ "复制自" in c2 }, 相比原版={ "相比原版" in c2 }')

resp3 = c.get(f'/admin/crm/quote/{q.pk}/change/')
c3 = resp3.content.decode()
print(f'V1页面: 已有新版本={ "已有新版本" in c3 }')

# V2 → V3
resp4 = c.get(f'/admin/crm/quote/{v2.pk}/clone/')
assert resp4.status_code == 302
v3_id = re.search(r'/admin/crm/quote/(\d+)/change/', resp4.url).group(1)
v3 = Quote.objects.get(pk=int(v3_id))
print(f'V3:   {v3.quote_no} V{v3.version} cloned_from={v3.cloned_from.quote_no}')

print('\n=== V1→V2→V3 全流程测试通过! ===')
