#!/usr/bin/env python3
"""分析雌雄各半和样本计算的规律"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from collections import Counter

all_items = QuoteTemplateItem.objects.all()

print("=" * 70)
print("1. 雌雄各半 模式分析")
print("=" * 70)

half_items = all_items.filter(content_template__icontains='雌雄各半')
print(f"含'雌雄各半'的模板: {half_items.count()} 项\n")

# 分析每组动物数的含义
for item in half_items[:8]:
    ct = item.content_template or ''
    print(f"[{item.id}] {item.name[:60]}")
    for line in ct.split('\n'):
        if '雌雄各半' in line or '只动物' in line or '只/' in line:
            print(f"  > {line.strip()[:130]}")
    # 检查是否有额外的计算
    total_mentions = re.findall(r'共(\d+)只动物', ct)
    if total_mentions:
        print(f"  硬编码总数: {total_mentions}")
    print()

print("\n" + "=" * 70)
print("2. 雌雄各半的计算规律")
print("=" * 70)

# 分类
patterns = Counter()
for item in half_items:
    ct = item.content_template or ''
    # 模式1: X只动物/组，雌雄各半，共Y只 → Y = 组数 × X
    if re.search(r'\d+只动物/组.*雌雄各半.*共\d+只', ct):
        patterns['每组X只(含雌雄)→总=组×X'] += 1
    # 模式2: 每组雌X只雄X只 → 总 = 组 × X × 2
    if re.search(r'雌\d+只.*雄\d+只', ct):
        patterns['雌X只+雄X只=每组2X'] += 1
    # 模式3: 有变量占位符
    if '{animals_per_group}' in ct and '{animal_count}' in ct:
        patterns['变量驱动(apg×dg=ac)'] += 1

for p, c in patterns.most_common():
    print(f"  {p}: {c} 项")

print("\n" + "=" * 70)
print("3. 样本数 {sample_count} 计算规律")
print("=" * 70)

sample_items = all_items.filter(content_template__icontains='{sample_count}')
print(f"含{{sample_count}}的模板: {sample_items.count()} 项\n")

for item in sample_items[:8]:
    ct = item.content_template or ''
    print(f"[{item.id}] {item.name[:60]}")
    for line in ct.split('\n'):
        if '{sample_count}' in line or '样本' in line or '时间点' in line or '采血' in line:
            print(f"  > {line.strip()[:130]}")
    # 检查计算公式
    formula_match = re.findall(r'(\d+[×xX\*×]\d+[×xX\*×]\d+)', ct)
    if formula_match:
        print(f"  隐含公式: {formula_match}")
    print()

print("=" * 70)
print("4. 关键问题: 动物总数到底怎么算")
print("=" * 70)

# 具体检查用户提到的那类模板
for item in half_items:
    ct = item.content_template or ''
    if '{dose_groups}' in ct and '{animals_per_group}' in ct and '{animal_count}' in ct:
        # 找到了标准模式
        print(f"\n[{item.id}] {item.name[:70]}")
        print(f"  变量: dose_groups={{{dose_groups}}}, animals_per_group={{{animals_per_group}}}, animal_count={{{animal_count}}}")
        # 判断计算逻辑
        if '雌雄各半' in ct:
            # 雌雄各半: animal_count = dose_groups × animals_per_group
            # 这里的animals_per_group已经包含了雌雄总数
            print(f"  计算: animal_count = dose_groups × animals_per_group ({item.dose_groups if hasattr(item,'dose_groups') else '?'} × {item.dose_groups if hasattr(item,'dose_groups') else '?'})")
            print(f"  说明: animals_per_group 已是雌雄合计，直接乘组数即可")
        # 检查有没有其他组(卫星组等)导致总数≠主试验组
        extra_lines = [l for l in ct.split('\n') if '共' in l and '只动物' in l and '{' not in l]
        if extra_lines:
            print(f"  ⚠ 仍含硬编码: {extra_lines}")
        break

print("\n" + "=" * 70)
print("5. 建议的计算规则")
print("=" * 70)
print("""
主试验组: animal_count = dose_groups × animals_per_group
  - animals_per_group 已经是雌雄合计(如10只=5雄+5雌)
  - 不需要额外×2

含卫星组: animal_count = 主试验组 + 卫星组
  - 主试验组和卫星组分别用各自的 dose_groups × animals_per_group
  - 需要模板把卫星组拆成独立行

样本数: sample_count = animal_count × 时间点数 × 2(雌雄)
  - 或更通用的: BD手动填写，但提供计算公式提示
""")
