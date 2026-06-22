"""
CRO CRM v5 — 赛赋医药客户关系管理系统

设计原则：
  1. CRM为主线，报价为子模块
  2. 变量驱动文本自动生成，允许手动覆盖
  3. 阶梯定价（可配置），不追求完美公式
  4. 竞争情报多阶段关联
  5. BD+报价组角色协作
  6. Account:Opportunity 1:N（一个客户多个商机/项目）
  7. BD分区管理（华东/华北/华南等）


═══ 快速索引：哪个模型在哪个文件 ═══

  报价相关（报价组开发）:
    reference.py  — AnimalCategory, Species, SpeciesInventory, DrugTypeConfig, Region
    template.py   — QuoteTemplate, Study, QuoteTemplateItem
    pricing.py    — PricingConfig, PricingTier
    quotation.py  — Quote, QuoteLineItem, CostBreakdownRow
    contract.py   — Contract, PaymentMilestone

  BD业务相关（BD组开发）:
    account.py    — Account, Contact, UserProfile
    activity.py   — BDActivity, Task
    opportunity.py — Opportunity, CompetitorIntel, calculate_opportunity_health()

  其他:
    messaging.py  — EmailAccount, EmailMessage, WeeklyReport

  用法: from crm.models import Quote  # 和拆分前完全一样
"""
from django.contrib.auth.models import User
from django.db import models

from .reference import *    # 品系·分区
from .account import *      # 客户·联系人
from .activity import *     # BD活动·任务
from .opportunity import *  # 商机·竞争情报
from .template import *     # 报价模板·Study
from .pricing import *      # 定价配置
from .quotation import *    # 报价单·行项目
from .contract import *     # 合同·付款
from .messaging import *    # 邮件·周报
