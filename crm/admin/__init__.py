"""
CRO CRM Admin 包

拆分为 9 个子模块，支持多人并行开发：
  inlines.py     — 内联类（7个Inline）
  account.py     — ① 客户·联系人 Admin
  activity.py    — ② BD活动 Admin
  opportunity.py — ③ 商机 Admin
  reference.py   — ④ 竞争情报·品系·分区 Admin
  template.py    — ⑤ 报价模板 Admin
  quotation.py   — ⑤ 报价单 Admin（核心）
  contract.py    — ⑥ 合同 Admin
  messaging.py   — ⑥ 邮件·周报·任务 Admin
"""

# 导入所有子模块，触发 @admin.register() 装饰器注册
from . import inlines
from . import account
from . import activity
from . import opportunity
from . import reference
from . import template
from . import quotation
from . import contract
from . import messaging

# 延迟注入 QuoteAdmin 的 inlines 和 QuoteLineItemInline 的 form（避免循环引用）
from .inlines import QuoteLineItemInline
from .quotation import QuoteAdmin
from crm.forms import QuoteLineItemForm

if not QuoteAdmin.inlines:
    QuoteAdmin.inlines = [QuoteLineItemInline]
if QuoteLineItemInline.form is None:
    QuoteLineItemInline.form = QuoteLineItemForm
