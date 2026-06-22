#!/usr/bin/env python3
"""分析 sample_count 计算规律"""
import os, sys, django, re
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from collections import defaultdict

all_items = QuoteTemplateItem.objects.all()

# 找所有提到样本计算逻辑的模板（不一定用了 {sample_count}）
print("=" * 70)
print("1. 含样本计算逻辑的所有模板")
print("=" * 70)

sample_patterns = [
    # 模式1: 明确的数学公式 (数字 × 数字 × 数字)
    (r'(\d+)\s*[×xX\*]\s*(\d+)\s*[×xX\*]\s*(\d+)', '三数相乘'),
    (r'(\d+)\s*[×xX\*]\s*(\d+)', '两数相乘'),
    # 模式2: 括号中的计算
    (r'（(\d+[×xX\*\+]\d+[×xX\*\+]\d+[×xX\*\+\d]*)）', '括号公式'),
    # 模式3: 时间点
    (r'(\d+)\s*个时间点', '时间点数'),
    # 模式4: 采血
    (r'采集.*?(\d+).*?时间点', '采血+时间点'),
]

formula_items = []
for item in all_items:
    ct = (item.content_template or '') + ' ' + item.name
    found_formulas = []

    # 找时间点
    tp_match = re.search(r'(\d+)\s*个时间点', ct)
    timepoints = int(tp_match.group(1)) if tp_match else None

    # 找采血时间点
    bleed_match = re.findall(r'药[前后].*?(\d+)\s*个时间点', ct)

    # 找乘号公式
    multi_match = re.findall(r'(\d+)\s*[×xX\*]\s*(\d+)\s*[×xX\*]\s*(\d+)', ct)
    if not multi_match:
        multi_match = re.findall(r'(\d+)\s*[×xX\*]\s*(\d+)', ct)

    if timepoints or bleed_match or multi_match:
        formula_items.append((item, timepoints, multi_match))

        if len(formula_items) <= 15:
            print(f"\n[{item.id}] {item.name[:70]}")
            print(f"  模板: {item.template.name[:30]}")
            if timepoints:
                print(f"  时间点: {timepoints}")
            if multi_match:
                print(f"  数学公式: {multi_match}")
            # Show related content lines
            for line in ct.split('\n'):
                if any(kw in line for kw in ['时间点','采血','样本','×','x','X','*','公式','计算']):
                    print(f"  > {line.strip()[:130]}")

print(f"\n\n总共有样本计算线索的模板: {len(formula_items)} 项")

# 2. 找带 {sample_count} 的 + 其配对的设计行
print("\n" + "=" * 70)
print("2. {sample_count} 模板的计算公式提取")
print("=" * 70)

sample_items = all_items.filter(content_template__icontains='{sample_count}')
print(f"含{{sample_count}}: {sample_items.count()} 项\n")

for item in sample_items:
    ct = item.content_template or ''
    name = item.name

    # 提取公式
    formulas = re.findall(r'[（(]\s*(\d+[×xX\*\+\-\s\d]+)\s*[）)]', ct)
    timepoints = re.findall(r'(\d+)\s*个时间点', ct)

    print(f"[{item.id}] {name[:70]}")
    if formulas:
        print(f"  公式: {formulas}")
    if timepoints:
        print(f"  时间点: {timepoints}")
    for line in ct.split('\n'):
        if '{sample_count}' in line or '样本' in line:
            print(f"  > {line.strip()[:150]}")
    print()

# 3. 推导计算规则
print("=" * 70)
print("3. 推导的样本数计算公式")
print("=" * 70)

# 分析所有公式中的数字模式
all_formulas = []
for item in all_items:
    ct = item.content_template or ''
    formulas = re.findall(r'[（(]\s*(\d+[×xX\*\+\-\s\d]+)\s*[）)]', ct)
    for f in formulas:
        all_formulas.append(f)

print("\n找到的公式示例:")
for f in all_formulas[:10]:
    print(f"  {f}")

# 关键: 样本数是否总是跟 animal_count 和 timepoints 有关?
print("\n样本数计算规律:")
print("""
常见CRO样本数公式:
  药代DMPK: sample_count = animal_count × timepoints × 2(雌雄)
  毒代TK:   sample_count = 卫星组动物 × timepoints × 2
  生物分析: sample_count = 直接指定(与检测方法有关)

简化方案:
  BD填 时间点数 → sample_count = animal_count × timepoints × 2
  如果不需要×2(单性别), 手动覆盖
""")
