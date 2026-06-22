"""contract"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .account import Account
from .opportunity import Opportunity
from .quotation import Quote


# ============================================================

class Contract(models.Model):
    """合同"""

    class Status(models.TextChoices):
        DRAFT = 'draft', '起草'
        REVIEW = 'review', '审核'
        SIGNING = 'signing', '签署中'
        EXECUTING = 'executing', '执行中'
        COMPLETED = 'completed', '已完成'
        TERMINATED = 'terminated', '已终止'

    contract_no = models.CharField('合同编号', max_length=50, unique=True)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='contracts', verbose_name='申办方')
    quote = models.ForeignKey(Quote, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='来源报价')
    status = models.CharField('状态', max_length=20, choices=Status, default=Status.DRAFT)
    title = models.CharField('合同名称', max_length=300)
    total_value = models.DecimalField('合同金额', max_digits=15, decimal_places=2)
    total_received = models.DecimalField('已回款', max_digits=15, decimal_places=2, default=0)
    signed_at = models.DateField('签署日期', null=True, blank=True)
    effective_date = models.DateField('生效日期', null=True, blank=True)
    expiration_date = models.DateField('到期日期', null=True, blank=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='负责人', related_name='owned_contracts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '合同'
        verbose_name_plural = '⑥ 合同管理'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.contract_no}'

    @property
    def receivable(self):
        return self.total_value - self.total_received

    @property
    def collection_rate(self):
        if self.total_value > 0:
            return round(float(self.total_received / self.total_value) * 100, 1)
        return 0


class PaymentMilestone(models.Model):
    """回款里程碑"""
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='milestones', verbose_name='合同')
    name = models.CharField('里程碑', max_length=200)
    percentage = models.DecimalField('占比(%)', max_digits=5, decimal_places=2)
    amount = models.DecimalField('金额', max_digits=15, decimal_places=2)
    planned_date = models.DateField('计划日期')
    actual_date = models.DateField('实际日期', null=True, blank=True)
    is_paid = models.BooleanField('已回款', default=False)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '回款里程碑'
        verbose_name_plural = '回款里程碑'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.name} ({self.percentage}%)'
