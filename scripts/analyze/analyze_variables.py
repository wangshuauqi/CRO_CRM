#!/usr/bin/env python3
"""分析模板中变量之间的计算关系"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *

all_items = QuoteTemplateItem.objects.all()
print("=" * 70)
print("变量计算关系分析")
print("=" * 70)

# ============================================================
# 1. 找出所有含变量的模板，按计算模式分类
# ============================================================
print("\n--- 含 {dose_groups} 的项 ---")
dose_items = all_items.filter(content_template__icontains='{dose_groups}')
print(f"共 {dose_items.count()} 项")
for item in dose_items[:5]:
    lines = [l.strip() for l in item.content_template.split('\n') if '{' in l]
    print(f"\n  [{item.id}] {item.name[:80]}")
    for line in lines[:3]:
        print(f"    {line[:150]}")

print("\n\n--- 含 {animal_count} 的项 ---")
ac_items = all_items.filter(content_template__icontains='{animal_count}')
print(f"共 {ac_items.count()} 项")

print("\n\n--- 含 {sample_count} 的项 ---")
sc_items = all_items.filter(content_template__icontains='{sample_count}')
print(f"共 {sc_items.count()} 项")

# ============================================================
# 2. 重点分析: 硬编码数字 vs 变量 的冲突
# ============================================================
print("\n\n" + "=" * 70)
print("硬编码数字 vs 变量占位符 冲突分析")
print("=" * 70)

# 找模板中同时包含"共X只"硬编码数字和{animal_count}变量的
conflict_items = []
for item in all_items:
    ct = item.content_template or ''
    # 找"共XX只动物"硬编码(非变量)
    hardcoded = re.findall(r'共(\d+)只动物', ct)
    has_var = '{animal_count}' in ct
    if hardcoded and has_var:
        conflict_items.append((item, hardcoded))

print(f"\n模板中既有硬编码'共X只动物'又有{{animal_count}}变量: {len(conflict_items)} 项")
for item, hard_nums in conflict_items[:5]:
    print(f"\n  [{item.id}] {item.name[:80]}")
    print(f"  硬编码数字: 共{hard_nums}只动物")
    print(f"  但又有{{animal_count}}变量 — 冲突！")
    # 显示相关行
    for line in item.content_template.split('\n'):
        if '只动物' in line or '{animal_count}' in line:
            print(f"    > {line.strip()[:150]}")

# 反过来: 只有硬编码没有变量的
only_hardcoded = []
for item in all_items:
    ct = item.content_template or ''
    hardcoded = re.findall(r'共(\d+)只动物', ct)
    if hardcoded and '{animal_count}' not in ct:
        only_hardcoded.append((item, hardcoded))

print(f"\n\n只有硬编码'共X只动物'，没有{{animal_count}}变量: {len(only_hardcoded)} 项")
for item, hard_nums in only_hardcoded[:5]:
    print(f"\n  [{item.id}] {item.name[:80]}")
    print(f"  硬编码: {hard_nums}")
    for line in item.content_template.split('\n'):
        if '只动物' in line:
            print(f"    > {line.strip()[:150]}")

# ============================================================
# 3. 分析计算关系
# ============================================================
print("\n\n" + "=" * 70)
print("标准计算关系分析")
print("=" * 70)

# 模式A: 剂量组×每组动物=总动物数(主试验组)
# 模式B: 总动物=主试验+卫星组+...
# 模式C: 样本数=动物数×时间点数×2(雌雄)
# 模式D: 雌雄各半→总数必须是偶数

calc_patterns = {
    'A_主试验组': [],
    'B_含卫星组': [],
    'C_样本计算': [],
    'D_其他': [],
}

for item in all_items:
    ct = item.content_template or ''
    if '{dose_groups}' in ct and '{animals_per_group}' in ct and '{animal_count}' in ct:
        if '卫星' in ct or 'TK' in ct:
            calc_patterns['B_含卫星组'].append(item)
        else:
            calc_patterns['A_主试验组'].append(item)
    elif '{sample_count}' in ct and ('时间点' in ct or '采血' in ct):
        calc_patterns['C_样本计算'].append(item)
    elif '{' in ct:
        calc_patterns['D_其他'].append(item)

for pattern, items in calc_patterns.items():
    print(f"\n{pattern}: {len(items)} 项")
    if items:
        item = items[0]
        print(f"  示例 [{item.id}] {item.name[:70]}")
        for line in item.content_template.split('\n')[:8]:
            if line.strip():
                print(f"    {line.strip()[:150]}")

# ============================================================
# 4. 关键发现总结
# ============================================================
print("\n\n" + "=" * 70)
print("关键发现")
print("=" * 70)

# 统计各种模式
total_with_vars = all_items.exclude(content_template='').filter(content_template__icontains='{').count()
print(f"\n含变量占位符的模板项: {total_with_vars}")

# 硬编码数字统计
all_text = '\n'.join(i.content_template or '' for i in all_items)
hardcoded_animal_counts = re.findall(r'共(\d+)只动物', all_text)
hardcoded_groups = re.findall(r'共(\d+)组', all_text)
print(f"模板中硬编码'共X只动物': {len(hardcoded_animal_counts)} 处, 数值: {sorted(set(hardcoded_animal_counts))}")
print(f"模板中硬编码'共X组': {len(hardcoded_groups)} 处, 数值: {sorted(set(hardcoded_groups))}")

# 变量使用统计
uses_animal_count = all_items.filter(content_template__icontains='{animal_count}').count()
uses_dose_groups = all_items.filter(content_template__icontains='{dose_groups}').count()
uses_animals_per_group = all_items.filter(content_template__icontains='{animals_per_group}').count()
uses_sample_count = all_items.filter(content_template__icontains='{sample_count}').count()
uses_duration = all_items.filter(content_template__icontains='{study_duration_weeks}').count()

print(f"\n变量使用频率:")
print(f"  {{animal_count}}: {uses_animal_count} 项")
print(f"  {{dose_groups}}: {uses_dose_groups} 项")
print(f"  {{animals_per_group}}: {uses_animals_per_group} 项")
print(f"  {{sample_count}}: {uses_sample_count} 项")
print(f"  {{study_duration_weeks}}: {uses_duration} 项")

print("\n分析完成。")
