"""
给312个模板行预设参考价格和变量占位符
"""
import os, re
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
import django; django.setup()
from crm.models import QuoteTemplateItem, PricingConfig, PricingTier, Species

# ── 价格预设规则 ──
# (品种关键词, 试验类型关键词, 周期关键词) → 参考价格(万元)
PRICE_RULES = [
    # 单次给药毒性 (IND)
    (['小鼠', 'mouse'], ['单次', '急性'], [], 18),
    (['小鼠', 'mouse'], ['重复给药', '13周', '26周', '6个月', '长周期'], [], 70),
    (['小鼠', 'mouse'], ['重复给药', '28天', '4周'], [], 35),
    (['小鼠', 'mouse'], [], [], 20),  # 小鼠默认

    (['大鼠', 'rat'], ['单次', '急性'], [], 22),
    (['大鼠', 'rat'], ['重复给药', '13周', '恢复4周'], [], 85),
    (['大鼠', 'rat'], ['重复给药', '26周', '6个月', '长周期'], [], 140),
    (['大鼠', 'rat'], ['重复给药', '28天', '4周'], [], 40),
    (['大鼠', 'rat'], ['生殖', '生育力', '致畸', '围产期'], [], 35),
    (['大鼠', 'rat'], ['致癌'], [], 120),
    (['大鼠', 'rat'], [], [], 25),  # 大鼠默认

    (['犬', 'Beagle', 'beagle'], ['单次', '急性'], [], 35),
    (['犬', 'Beagle', 'beagle'], ['重复给药', '13周', '26周', '6个月', '长周期'], [], 130),
    (['犬', 'Beagle', 'beagle'], ['重复给药', '28天', '4周'], [], 55),
    (['犬', 'Beagle', 'beagle'], [], [], 40),  # 犬默认

    (['猴', '食蟹猴', '恒河猴', '狨猴'], ['单次', '急性'], [], 55),
    (['猴', '食蟹猴', '恒河猴', '狨猴'], ['重复给药', '13周', '26周', '6个月', '长周期'], [], 200),
    (['猴', '食蟹猴', '恒河猴', '狨猴'], ['重复给药', '28天', '4周'], [], 90),
    (['猴', '食蟹猴', '恒河猴', '狨猴'], ['PK', 'TK', '药代'], [], 40),
    (['猴', '食蟹猴', '恒河猴', '狨猴'], [], [], 60),  # 猴默认

    (['豚鼠'], [], [], 15),
    (['兔'], [], [], 15),
    (['小型猪'], [], [], 30),

    # DMPK/药代
    (['PK', 'TK', '药代', 'ADME', '组织分布'], ['大鼠', 'rat'], [], 20),
    (['PK', 'TK', '药代', 'ADME', '组织分布'], ['犬', 'Beagle'], [], 30),
    (['PK', 'TK', '药代', 'ADME', '组织分布'], [], [], 25),

    # 方法学/生物分析
    (['方法', '验证', '方法学', 'LC-MS', 'ELISA', 'MSD'], [], [], 8),

    # 安全药理
    (['安全药理', 'FOB', '遥测', '呼吸'], [], [], 25),

    # 遗传毒理
    (['Ames', '微核', '染色体', '遗传'], [], [], 10),

    # 局部毒性/过敏/溶血
    (['局部', '过敏', '溶血', '刺激'], [], [], 8),

    # 免疫原性/ADA
    (['免疫原性', 'ADA', '免疫毒性'], [], [], 15),

    # 组织交叉反应
    (['组织交叉', 'TCR'], [], [], 10),
]

# ── 变量占位符替换 ──
VARIABLE_PATTERNS = [
    # (正则匹配模式, 替换为)
    (r'(\d+)\s*只(?!/天)', r' {animal_count}只'),  # "40只" → "{animal_count}只"
    (r'(\d+)\s*组(?!/天)', r' {dose_groups}组'),   # "4组" → "{dose_groups}组"
    (r'(\d+)\s*个样本', r' {sample_count}个样本'),  # "520个样本" → "{sample_count}个样本"
    (r'给药\s*(\d+)\s*周', r'给药 {study_duration_weeks} 周'),
    (r'观测\s*(\d+)\s*天', r'观测 {study_duration_weeks} 天'),
    (r'(\d+)\s*只/组', r' {animals_per_group}只/组'),
]


def match_price(item):
    """根据项目名称匹配参考价格"""
    name = item.name
    for keywords, types, durations, price in PRICE_RULES:
        kw_match = any(k.lower() in name.lower() for k in keywords) if keywords else True
        type_match = any(t in name for t in types) if types else True
        dur_match = any(d in name for d in durations) if durations else True
        if kw_match and type_match and dur_match:
            return price
    return 25  # 默认25万


def add_variables_to_content(content):
    """给内容文本加上变量占位符"""
    if not content:
        return content
    result = content
    for pattern, replacement in VARIABLE_PATTERNS:
        result = re.sub(pattern, replacement, result, count=1)
    return result


def setup():
    items = QuoteTemplateItem.objects.all()
    total = items.count()

    # 清除旧配置
    PricingTier.objects.all().delete()
    PricingConfig.objects.all().delete()

    updated_content = 0
    updated_price = 0

    default_tiers = [
        (0, 20, 1.00),
        (21, 50, 0.95),
        (51, 100, 0.90),
        (101, 9999, 0.85),
    ]

    for item in items:
        # 1. 设置参考价格
        price = match_price(item)
        item.reference_price = price
        item.save(update_fields=['reference_price'])
        updated_price += 1

        # 2. 添加变量占位符
        old_content = item.content_template
        new_content = add_variables_to_content(old_content)
        if new_content != old_content:
            item.content_template = new_content
            item.save(update_fields=['content_template'])
            updated_content += 1

        # 3. 创建定价配置 + 阶梯
        config = PricingConfig.objects.create(
            template_item=item,
            name=f'{item.name[:50]}定价',
            default_variables={'animal_count': 40, 'dose_groups': 4,
                              'sample_count': 520, 'study_duration_weeks': 4,
                              'animals_per_group': 10},
        )
        for i, (lo, hi, rate) in enumerate(default_tiers):
            PricingTier.objects.create(
                config=config,
                apply_to='animal_count',
                min_qty=lo, max_qty=hi,
                discount_rate=rate,
                sort_order=i,
            )

    print(f'完成: {total}个模板行')
    print(f'  参考价格: {updated_price}个已设置')
    print(f'  变量占位符: {updated_content}个已添加')
    print(f'  阶梯定价: {total}个配置已创建 (0-20/21-50/51-100/101+)')

    # 统计价格分布
    from collections import Counter
    prices = Counter(item.reference_price for item in QuoteTemplateItem.objects.all())
    print('\n价格分布:')
    for p, c in sorted(prices.items()):
        print(f'  {p}万: {c}个项目')


if __name__ == '__main__':
    setup()
