#!/usr/bin/env python3
"""为BD工作台创建丰富的测试数据"""
import os, sys, django, random
from datetime import timedelta
from django.utils import timezone
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
django.setup()

from crm.models import *
from django.contrib.auth.models import User

admin = User.objects.get(username='admin')
today = timezone.now().date()

# ========== 客户 ==========
print("=== 客户 ===")
clients = [
    ('华大基因', '北京'), ('恒瑞医药', '上海'), ('百济神州', '北京'),
    ('信达生物', '苏州'), ('康希诺', '上海'), ('石药集团', '石家庄'),
    ('齐鲁制药', '济南'), ('复星医药', '上海'), ('君实生物', '上海'),
    ('康宁杰瑞', '苏州'),
]
accounts = []
for name, rn in clients:
    region, _ = Region.objects.get_or_create(name=rn)
    acct, created = Account.objects.get_or_create(name=name, defaults={
        'account_type': 'pharma', 'short_name': name[:4], 'region': region,
    })
    if created: print(f"  + {name}")
    accounts.append(acct)

# ========== 商机 ==========
print("\n=== 商机 ===")
opp_data = [
    ('KRAS抑制剂 IND全套毒理', 0, 'contract', 'hot'),
    ('PD-L1双抗 食蟹猴28天重复给药', 1, 'negotiation', 'hot'),
    ('EGFR-TKI DMPK筛选', 2, 'quoted', 'warm'),
    ('CD47抗体 致癌试验(小鼠)', 3, 'quoted', 'warm'),
    ('BTK抑制剂 生物分析方法学', 4, 'solution', 'hot'),
    ('HER2-ADC 生殖毒性I段', 5, 'solution', 'warm'),
    ('mRNA疫苗 安全药理全套', 6, 'needs', 'warm'),
    ('GLP-1类似物 单次给药毒性', 7, 'needs', 'warm'),
    ('TIGIT单抗 食蟹猴PK', 8, 'initial', 'hot'),
    ('CD3双抗 小鼠预试验', 9, 'initial', 'warm'),
    ('CAR-T 生物分布+毒性', 2, 'contract', 'hot'),
    ('双抗ADC 重复给药9个月', 1, 'needs', 'hot'),
    ('siRNA肝靶向 毒理筛选', 0, 'solution', 'warm'),
    ('AAV基因治疗 IND全套', 5, 'quoted', 'warm'),
    ('PROTAC分子 DMPK评价', 6, 'initial', 'warm'),
]

opportunities = []
for title, ai, stage, pri in opp_data:
    opp = Opportunity.objects.create(
        account=accounts[ai], title=title, stage=stage, priority=pri,
        probability=random.choice([30,50,70,80,90]),
        expected_close_date=today + timedelta(days=random.randint(10,90)),
        bd_owner=admin,
    )
    opportunities.append(opp)
    print(f"  + [{opp.get_stage_display()}] {title}")

# ========== BD活动 ==========
print("\n=== BD活动 ===")
act_data = [
    (0, 'negotiation', '商务条款最终确认-KRAS合同', 1),
    (0, 'followup', '催签合同-法务已过', 2),
    (1, 'proposal', '发送PD-L1食蟹猴28天报价方案', 3),
    (1, 'online', '线上讨论给药方案细节', 10),
    (2, 'followup', '跟进EGFR-TKI方案修改意见', 7),
    (2, 'phone', '沟通代谢产物信息补充', 14),
    (3, 'visit', '拜访信达生物研发VP', 2),
    (3, 'phone', '确认致癌试验种属选择', 15),
    (4, 'proposal', '准备BTK抑制剂报价方案', 4),
    (5, 'online', 'HER2-ADC生殖毒性方案评审', 6),
    (6, 'phone', '初步沟通mRNA疫苗需求', 12),
    (7, 'followup', '发送GLP-1安全性评价案例', 20),
    (8, 'visit', '首次拜访君实生物BD总监', 8),
    (9, 'phone', '了解CD3双抗预试验需求', 25),
    (0, 'internal', 'KRAS项目内部kickoff', 5),
    (7, 'online', 'siRNA毒理方案内部评审', 9),
]

for oi, atype, title, days_ago in act_data:
    opp = opportunities[oi]
    BDActivity.objects.create(
        account=opp.account, opportunity=opp,
        activity_type=atype, title=title,
        activity_date=today - timedelta(days=days_ago),
        next_activity_date=timezone.now() + timedelta(days=random.randint(3,30)),
        created_by=admin, priority=random.choice(['urgent','normal','normal']),
    )
    print(f"  + [{atype}] {title} ({days_ago}天前)")

# ========== 任务 ==========
print("\n=== 任务 ===")
task_data = [
    ('催签华大基因KRAS合同', 'high', 0),
    ('修改PD-L1报价方案(食蟹猴剂量调整)', 'high', 1),
    ('发送百济神州BTK抑制剂报价', 'high', 0),
    ('准备信达生物致癌试验技术方案', 'medium', 3),
    ('回复康希诺mRNA疫苗询价', 'medium', 2),
    ('整理本周跟进记录', 'medium', 1),
    ('更新报价模板-新增LNP包裹检测项', 'low', 5),
    ('竞争对手分析-WuXi安评报价对比', 'low', 7),
]

for title, pri, due_days in task_data:
    Task.objects.create(
        title=title, assigned_to=admin,
        priority=pri, due_date=today + timedelta(days=due_days),
        status='todo' if due_days > 1 else 'in_progress',
    )
    print(f"  + [{pri}] {title}")

# ========== 更新健康度 ==========
for opp in opportunities:
    latest = opp.bdactivity_set.order_by('-activity_date').first()
    if latest:
        days_since = (today - latest.activity_date).days
    else:
        days_since = (today - opp.created_at.date()).days
    if days_since <= 7:
        opp.health = 'healthy'
    elif days_since <= 14:
        opp.health = 'stalled'
    else:
        opp.health = 'at_risk'
    opp.save(update_fields=['health'])

print(f"\n=== 完成 ===")
print(f"  客户:{Account.objects.count()} 商机:{Opportunity.objects.count()} 活动:{BDActivity.objects.count()} 任务:{Task.objects.count()}")
print(f"  http://127.0.0.1:8080/dashboard/workspace/")
