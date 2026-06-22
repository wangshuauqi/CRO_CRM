#!/usr/bin/env python3
"""修复模板内容：硬编码数字 → 变量占位符，修正变量用错位置"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *

fixed_count = 0
updated_ids = []

for item in QuoteTemplateItem.objects.all():
    ct = item.content_template or ''
    if not ct or '{' not in ct:
        continue

    original = ct
    modified = False

    # 修复1: {animal_count}只动物/组 → {animals_per_group}只动物/组
    # 注意：{animal_count}是"动物总数"，不应放在"每组X只"的位置
    ct = re.sub(r'\{animal_count\}只动物/组', '{animals_per_group}只动物/组', ct)
    if ct != original:
        modified = True

    # 修复2: 硬编码"共X只动物" → "共{animal_count}只动物"
    # 这是最常见的冲突模式
    ct, n = re.subn(r'共(\d+)只动物', r'共{animal_count}只动物', ct)
    if n > 0:
        modified = True

    # 修复3: "共X组" → "共{dose_groups}组"（如果前面已有设…组）
    if '{dose_groups}组' in ct:
        ct, n = re.subn(r'共(\d+)组(?!\d)', r'共{dose_groups}组', ct)
        if n > 0:
            modified = True

    # 修复4: "XX只/组" → "{animals_per_group}只/组"（在没有变量的地方）
    if '{animals_per_group}' in ct or '{animal_count}' in ct:
        # 已经是变量了，跳过
        pass
    elif re.search(r'\d+只/组', ct):
        ct, n = re.subn(r'(\d+)只/组', r'{animals_per_group}只/组', ct)
        if n > 0:
            modified = True

    if modified:
        item.content_template = ct
        item.save(update_fields=['content_template'])
        fixed_count += 1
        updated_ids.append(item.id)

print(f"修复完成：{fixed_count} 个模板项")
print()

# 显示一些修复样例
if updated_ids:
    print("=== 修复样例（前5个） ===")
    for item_id in updated_ids[:5]:
        item = QuoteTemplateItem.objects.get(pk=item_id)
        print(f"\n  [{item.id}] {item.name[:80]}")
        for line in item.content_template.split('\n')[:5]:
            if line.strip():
                print(f"    {line.strip()[:150]}")

# 验证：修复后是否还有冲突
print(f"\n\n=== 验证：修复后剩余硬编码 ===")
remaining = 0
for item in QuoteTemplateItem.objects.all():
    ct = item.content_template or ''
    if '{' in ct:
        hard = re.findall(r'共(\d+)只动物', ct)
        if hard:
            remaining += 1
            if remaining <= 3:
                print(f"  [{item.id}] {item.name[:60]}")
                print(f"    仍有硬编码: 共{hard}只动物")
                for line in ct.split('\n'):
                    if '只动物' in line:
                        print(f"    > {line.strip()[:150]}")
print(f"\n剩余硬编码冲突: {remaining} 项 (从75项减少)")
