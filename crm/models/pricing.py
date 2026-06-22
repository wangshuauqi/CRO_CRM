"""pricing"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .template import QuoteTemplateItem


# ============================================================

class PricingConfig(models.Model):
    """定价配置 — 附属于模板行"""

    template_item = models.OneToOneField(QuoteTemplateItem, on_delete=models.CASCADE,
        related_name='pricing_config', verbose_name='模板行')
    name = models.CharField('配置名称', max_length=200)

    # 基础变量默认值（JSON）
    # {"dose_groups":4, "animals_per_group":10, "sample_count":520, "is_glp":true,
    #  "study_duration_weeks":4, "overhead_rate":0.15}
    default_variables = models.JSONField('默认变量', default=dict)

    class Meta:
        verbose_name = '定价配置'
        verbose_name_plural = '💰 定价配置'

    def __str__(self):
        return self.name


class PricingTier(models.Model):
    """定价阶梯"""

    class ApplyTo(models.TextChoices):
        ANIMAL = 'animal', '动物费'
        STUDY = 'study', '研究费'
        SAMPLE = 'sample', '分析费'
        TOTAL = 'total', '全部'

    config = models.ForeignKey(PricingConfig, on_delete=models.CASCADE, related_name='tiers', verbose_name='配置')
    apply_to = models.CharField('适用', max_length=20, choices=ApplyTo, default=ApplyTo.TOTAL)
    min_qty = models.IntegerField('最小数量', default=0)
    max_qty = models.IntegerField('最大数量', default=999999, help_text='999999=不设上限')
    discount_rate = models.DecimalField('折扣率', max_digits=5, decimal_places=2,
        help_text='1.00=全价, 0.95=九五折, 0.85=八五折')
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '定价阶梯'
        verbose_name_plural = '定价阶梯'
        ordering = ['config', 'sort_order']

    def __str__(self):
        return f'{self.get_apply_to_display()}: {self.min_qty}-{self.max_qty} → {self.discount_rate}'
