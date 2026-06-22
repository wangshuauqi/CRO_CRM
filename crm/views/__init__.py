"""
CRO CRM API Views 包

拆分为 7 个子模块，支持多人并行开发：
  account.py     — 客户·联系人 API
  activity.py    — BD 活动 API
  opportunity.py — 商机 API（含 update_stage/update_field/activities/add_activity 自定义操作）
  task.py        — 任务 API（含 update_status 权限校验）
  reference.py   — 配置数据 API（竞品·品系·药物类型）
  quotation.py   — 报价 API（模板·定价·报价单）
  contract.py    — 合同 API
"""

# 强制导入 urls.py 中引用的所有 ViewSet
from .account import AccountViewSet, ContactViewSet
from .activity import BDActivityViewSet
from .opportunity import OpportunityViewSet
from .task import TaskViewSet
from .reference import CompetitorIntelViewSet, AnimalCategoryViewSet, SpeciesViewSet, SpeciesInventoryViewSet, DrugTypeConfigViewSet
from .quotation import QuoteTemplateViewSet, QuoteTemplateItemViewSet, PricingConfigViewSet, QuoteViewSet
from .contract import ContractViewSet
