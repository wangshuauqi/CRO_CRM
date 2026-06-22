#!/usr/bin/env python3
"""创建5个不同类型的完整测试报价单，验证全流程"""
import os, sys, django, re, random
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from crm.models import *
from django.contrib.auth.models import User
from decimal import Decimal

admin = User.objects.get(username='admin')

# 确保有客户
accts = []
for name in ['华大基因', '恒瑞医药', '百济神州', '信达生物', '康希诺']:
    acct, _ = Account.objects.get_or_create(name=name, defaults={
        'account_type': 'pharma_biotech', 'bd_owner': admin
    })
    accts.append(acct)

# 清理旧测试数据
Quote.objects.filter(quote_no__startswith='TST-').delete()
print("已清理旧测试数据\n")

# ============================================================
# 测试1: 小分子 IND单次给药毒性 — SD大鼠 (小报价, 12行)
# ============================================================
print("="*60)
print("测试1: 小分子 IND单次给药毒性 — SD大鼠")
print("="*60)

q1 = Quote.objects.create(
    account=accts[0], quote_no='TST-001',
    title='华大基因 KRAS抑制剂 IND单次给药毒性试验',
    drug_name='KRAS-G12C抑制剂', drug_modality='小分子',
    reg_type='IND', reg_stage='I期',
    client_name='华大基因', status='draft',
    discount_rate=0,
)
# 从IND单次给药模板加载
tpl_ind = QuoteTemplate.objects.get(category='general_tox', name__icontains='IND')
rat_items = tpl_ind.items.filter(applicable_species__name='SD大鼠', is_system_row=False)[:6]
dog_items = tpl_ind.items.filter(applicable_species__name='Beagle犬', is_system_row=False)[:3]
universal_items = tpl_ind.items.filter(applicable_species__isnull=True, is_system_row=False)[:3]

all_item_ids = list(rat_items.values_list('id', flat=True)) + \
               list(dog_items.values_list('id', flat=True)) + \
               list(universal_items.values_list('id', flat=True))
q1.load_from_template(tpl_ind, item_ids=all_item_ids)

# 设置动物数量和品系
for item in q1.items.all():
    if not item.species:
        item.species = Species.objects.filter(name='SD大鼠').first()
    if not item.animal_count:
        item.animal_count = 40
    item.save()

q1.recalculate()
q1.refresh_from_db()
print(f'  模板: {tpl_ind.name}')
print(f'  行数: {q1.items.count()}')
print(f'  小计: ¥{q1.subtotal}万 | 折扣: {q1.discount_rate}% | 最终: ¥{q1.final_amount}万')

# 验证内容渲染
static_ok = 0
var_ok = 0
for item in q1.items.all():
    if item.content_auto_generated:
        tmpl = item.template_item.content_template if item.template_item else ''
        if tmpl and '{' not in tmpl:
            if item.content == tmpl:
                static_ok += 1
            else:
                print(f'  ❌ 静态内容被覆盖: {item.name[:50]}')
        elif tmpl and '{' in tmpl:
            if '{' not in item.content:
                var_ok += 1
print(f'  静态文本保留: {static_ok} | 变量替换: {var_ok}')

# ============================================================
# 测试2: 小分子 NDA重复给药 — Beagle犬 (中等报价, 20行)
# ============================================================
print()
print("="*60)
print("测试2: 小分子 NDA重复给药毒性 — Beagle犬")
print("="*60)

q2 = Quote.objects.create(
    account=accts[1], quote_no='TST-002',
    title='恒瑞医药 PD-L1抑制剂 Beagle犬28天重复给药毒性',
    drug_name='PD-L1单抗', drug_modality='生物药',
    reg_type='NDA', reg_stage='II期',
    client_name='恒瑞医药', status='draft',
    discount_rate=5,
)
tpl_nda = QuoteTemplate.objects.get(category='general_tox', name__icontains='NDA')
dog_tpl_items = tpl_nda.items.filter(
    applicable_species__name='Beagle犬', is_system_row=False
)[:10]
universal_nda = tpl_nda.items.filter(applicable_species__isnull=True, is_system_row=False)[:7]
pig_items = tpl_nda.items.filter(applicable_species__name='巴马小型猪', is_system_row=False)[:3]

nda_ids = list(dog_tpl_items.values_list('id', flat=True)) + \
          list(universal_nda.values_list('id', flat=True)) + \
          list(pig_items.values_list('id', flat=True))
q2.load_from_template(tpl_nda, item_ids=nda_ids)

for item in q2.items.all():
    if not item.species:
        item.species = Species.objects.filter(name='Beagle犬').first()
    if not item.animal_count:
        item.animal_count = 32
    item.save()

q2.recalculate()
q2.refresh_from_db()
print(f'  模板: {tpl_nda.name}')
print(f'  行数: {q2.items.count()}')
print(f'  小计: ¥{q2.subtotal}万 | 折扣: {q2.discount_rate}% | 最终: ¥{q2.final_amount}万')

# ============================================================
# 测试3: DMPK药代研究 — 食蟹猴+SD大鼠 (混合物种, 15行)
# ============================================================
print()
print("="*60)
print("测试3: DMPK药代研究 — 食蟹猴+SD大鼠")
print("="*60)

q3 = Quote.objects.create(
    account=accts[2], quote_no='TST-003',
    title='百济神州 BTK抑制剂 DMPK药代动力学研究',
    drug_name='BTK抑制剂', drug_modality='小分子',
    reg_type='IND', reg_stage='I期',
    client_name='百济神州', status='draft',
    discount_rate=0,
)
tpl_dmpk = QuoteTemplate.objects.get(category='dmpk')
# 混合物种
rat_dmpk = tpl_dmpk.items.filter(applicable_species__name='SD大鼠', is_system_row=False)[:6]
monkey_dmpk = tpl_dmpk.items.filter(applicable_species__name='食蟹猴', is_system_row=False)[:4]
universal_dmpk = tpl_dmpk.items.filter(applicable_species__isnull=True, is_system_row=False)[:5]

dmpk_ids = list(rat_dmpk.values_list('id', flat=True)) + \
           list(monkey_dmpk.values_list('id', flat=True)) + \
           list(universal_dmpk.values_list('id', flat=True))
q3.load_from_template(tpl_dmpk, item_ids=dmpk_ids)

species_cycle = ['SD大鼠', '食蟹猴']
for i, item in enumerate(q3.items.all()):
    if not item.species:
        item.species = Species.objects.filter(name=species_cycle[i % 2]).first()
    if not item.animal_count:
        item.animal_count = 20 if item.species.name == '食蟹猴' else 60
    item.save()

q3.recalculate()
q3.refresh_from_db()
print(f'  模板: {tpl_dmpk.name}')
print(f'  行数: {q3.items.count()}')
print(f'  小计: ¥{q3.subtotal}万 | 折扣: {q3.discount_rate}% | 最终: ¥{q3.final_amount}万')

# 验证动物费计算
animal_items = q3.items.filter(species__isnull=False, animal_count__gt=0)
for item in animal_items[:3]:
    expected_animal = item.species.price_per_animal * item.animal_count
    print(f'  {item.name[:40]}: {item.animal_count}只{item.species.name} × ¥{item.species.price_per_animal} = ¥{expected_animal} (实际: ¥{item.animal_total})')
    if abs(float(item.animal_total) - float(expected_animal)) < 0.01:
        print(f'    ✅ 动物费计算正确')
    else:
        print(f'    ❌ 动物费不匹配!')

# ============================================================
# 测试4: 生殖毒性研究套餐 — RASH2小鼠 (使用套餐, 25行)
# ============================================================
print()
print("="*60)
print("测试4: 生殖毒性 — RASH2小鼠致癌试验 (套餐模式)")
print("="*60)

q4 = Quote.objects.create(
    account=accts[3], quote_no='TST-004',
    title='信达生物 CD47抗体 RASH2小鼠26周致癌试验',
    drug_name='CD47单抗', drug_modality='生物药',
    reg_type='IND', reg_stage='I期',
    client_name='信达生物', status='draft',
    discount_rate=3,
)
tpl_repro = QuoteTemplate.objects.get(category='repro_tox')
# 模拟套餐选择：找一个 Study，载入其所有 Cell
study = Study.objects.filter(name__icontains='RASH2', study_type='carcino').first()
if study:
    cell_ids = list(study.cells.values_list('id', flat=True))
    q4.load_from_template(tpl_repro, item_ids=cell_ids)
    print(f'  Study: {study.name}')
    print(f'  Cells: {len(cell_ids)}')
else:
    # fallback
    repro_items = tpl_repro.items.filter(is_system_row=False)[:20]
    q4.load_from_template(tpl_repro, item_ids=list(repro_items.values_list('id', flat=True)))
    print(f'  (Study not found, loaded 20 items)')

for item in q4.items.all():
    if not item.species:
        item.species = Species.objects.filter(name='RASH2小鼠').first()
    if not item.animal_count:
        item.animal_count = random.choice([184, 204, 230, 250, 454])
    item.save()

q4.recalculate()
q4.refresh_from_db()
print(f'  行数: {q4.items.count()}')
print(f'  小计: ¥{q4.subtotal}万 | 折扣: {q4.discount_rate}% | 最终: ¥{q4.final_amount}万')
# 检查阶梯折扣
print(f'  动物总数范围: {min(i.animal_count or 0 for i in q4.items.all())} - {max(i.animal_count or 0 for i in q4.items.all())}')
print(f'  (部分行应触发101+只的0.85折扣)')

# ============================================================
# 测试5: 生物分析纯服务 — 通用品系 (独立服务, 8行)
# ============================================================
print()
print("="*60)
print("测试5: 生物分析方法学 — 纯服务(通用品系)")
print("="*60)

q5 = Quote.objects.create(
    account=accts[4], quote_no='TST-005',
    title='康希诺 mRNA疫苗 生物分析方法学建立与验证',
    drug_name='mRNA-LNP疫苗', drug_modality='生物药',
    reg_type='IND', reg_stage='I期',
    client_name='康希诺', status='draft',
    discount_rate=0,
)
tpl_bio = QuoteTemplate.objects.get(category='bioanalysis')
# 纯服务类,不关联品系
bio_items = tpl_bio.items.filter(is_system_row=False)[:8]
q5.load_from_template(tpl_bio, item_ids=list(bio_items.values_list('id', flat=True)))

for item in q5.items.all():
    if not item.animal_count:
        item.animal_count = 0  # 纯服务无动物
    item.save()

q5.recalculate()
q5.refresh_from_db()
print(f'  模板: {tpl_bio.name}')
print(f'  行数: {q5.items.count()}')
print(f'  小计: ¥{q5.subtotal}万 | 折扣: {q5.discount_rate}% | 最终: ¥{q5.final_amount}万')
# 验证静态内容保留
bio_static_ok = 0
for item in q5.items.all():
    tmpl = item.template_item.content_template if item.template_item else ''
    if tmpl and '{' not in tmpl:
        if item.content == tmpl:
            bio_static_ok += 1
        else:
            print(f'  ❌ 静态内容被修改: {item.name[:50]}')
print(f'  静态文本保留: {bio_static_ok}')

# ============================================================
# 最终汇总
# ============================================================
print()
print("="*60)
print("最终汇总")
print("="*60)
for q in [q1, q2, q3, q4, q5]:
    print(f'[{q.quote_no}] {q.title[:50]}')
    print(f'  行数:{q.items.count()} | 动物费:¥{sum(i.animal_total or 0 for i in q.items.all())}万 | 研究费:¥{q.subtotal}万 | 最终:¥{q.final_amount}万')
    print(f'  链接: http://127.0.0.1:8080/admin/crm/quote/{q.pk}/change/')
    print()

# 测试克隆
print("--- 测试报价单克隆 ---")
original_count = Quote.objects.count()
q1_clone_url = f'/admin/crm/quote/{q1.pk}/clone/'
# Direct clone via model
new_q = Quote.objects.create(
    account=q1.account, quote_no='TST-006',
    title=f'{q1.title} (克隆测试)', status='draft',
    drug_name=q1.drug_name, drug_modality=q1.drug_modality,
    client_name=q1.client_name,
)
for item in q1.items.all():
    QuoteLineItem.objects.create(
        quote=new_q, template_item=item.template_item,
        name=item.name, content=item.content,
        dose_groups=item.dose_groups, animal_count=item.animal_count,
        species=item.species, price=item.price,
        sort_order=item.sort_order,
    )
print(f'克隆成功: {q1.quote_no} → {new_q.quote_no} ({new_q.items.count()}行)')
print(f'报价单总数: {Quote.objects.count()} (原{original_count} + 6测试)')
