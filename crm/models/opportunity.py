"""opportunity"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .account import Account


# ============================================================

class Opportunity(models.Model):
    """商机"""

    class Stage(models.TextChoices):
        INITIAL = 'initial', '初步接触'
        NEEDS = 'needs', '需求评估'
        SOLUTION = 'solution', '方案设计'
        QUOTED = 'quoted', '已报价'
        NEGOTIATION = 'negotiation', '谈判'
        CONTRACT = 'contract', '待签约'
        WON = 'won', '赢单'
        LOST = 'lost', '丢单'

    class Priority(models.TextChoices):
        HOT = 'hot', '热(3月内)'
        WARM = 'warm', '温(3-6月)'
        COLD = 'cold', '冷(6月+)'

    class HealthStatus(models.TextChoices):
        HEALTHY = 'healthy', '正常'
        STALLED = 'stalled', '停滞(7-14天未跟进)'
        AT_RISK = 'at_risk', '高危(>14天未跟进)'

    title = models.CharField('商机名称', max_length=200)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='opportunities', verbose_name='申办方')
    stage = models.CharField('阶段', max_length=20, choices=Stage, default=Stage.INITIAL)
    priority = models.CharField('热度', max_length=10, choices=Priority, default=Priority.WARM)
    probability = models.IntegerField('赢单概率(%)', default=20)
    health = models.CharField('健康度', max_length=20, choices=HealthStatus, default=HealthStatus.HEALTHY,
        help_text='自动计算：7天内有过活动=正常，7-14天=停滞，>14天=高危')

    # 公海池相关
    is_public = models.BooleanField('公海池', default=False,
        help_text='丢单/长期休眠的客户，其商机进入公海池，其他BD可以捡起')

    drug_name = models.CharField('药物名称/代号', max_length=200, blank=True)
    drug_modality = models.CharField('药物类型', max_length=100, blank=True)
    indication = models.CharField('适应症', max_length=200, blank=True)
    needed_services = models.TextField('需要的服务', blank=True)

    estimated_value = models.DecimalField('预估合同额', max_digits=15, decimal_places=2, null=True, blank=True)
    expected_close_date = models.DateField('预计签约', null=True, blank=True)
    bd_owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='BD负责人', related_name='owned_opportunities')

    closed_at = models.DateTimeField('结单时间', null=True, blank=True)
    lost_reason = models.TextField('丢单原因', blank=True)
    lost_to_competitor = models.CharField('输给谁', max_length=200, blank=True)
    win_note = models.TextField('赢单经验', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '商机'
        verbose_name_plural = '③ 商机漏斗'
        ordering = ['-updated_at']

    def __str__(self):
        return self.title


def calculate_opportunity_health(opportunity_or_queryset=None):
    from crm.models.activity import BDActivity
    """
    重新计算一个或所有活跃商机的健康度。
    规则：
      - healthy: 最近关联活动在 7 天内，或无活动但创建在 7 天内
      - stalled: 7-14 天
      - at_risk: >14 天
    """
    from datetime import date
    today = date.today()

    if opportunity_or_queryset is None:
        opportunities = Opportunity.objects.exclude(stage__in=['won', 'lost'])
    elif hasattr(opportunity_or_queryset, 'health'):
        opportunities = Opportunity.objects.filter(pk=opportunity_or_queryset.pk)
    else:
        opportunities = opportunity_or_queryset

    updates = {'healthy': [], 'stalled': [], 'at_risk': []}

    for opp in opportunities:
        last_activity = BDActivity.objects.filter(
            opportunity=opp
        ).order_by('-activity_date').first()

        if last_activity:
            days_since = (today - last_activity.activity_date).days
        else:
            days_since = (today - opp.created_at.date()).days

        if days_since <= 7:
            new_health = 'healthy'
        elif days_since <= 14:
            new_health = 'stalled'
        else:
            new_health = 'at_risk'

        if opp.health != new_health:
            updates[new_health].append(opp.pk)

    for health_status, pks in updates.items():
        if pks:
            Opportunity.objects.filter(pk__in=pks).update(health=health_status)

# ============================================================

class CompetitorIntel(models.Model):
    """竞争情报 — 获客时/报价中/招标中/执行中 多阶段记录"""

    class Stage(models.TextChoices):
        ACQUISITION = 'acquisition', '获客时'
        QUOTING = 'quoting', '报价中'
        BIDDING = 'bidding', '招标中'
        EXECUTION = 'execution', '执行中'

    class CompetitorType(models.TextChoices):
        GLOBAL_CRO = 'global', '跨国CRO'
        DOMESTIC_CRO = 'domestic', '国内CRO'
        SPECIALIZED = 'specialized', '细分专精'
        UNKNOWN = 'unknown', '不明'

    # 多阶段关联（至少填 account）
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='competitor_intel', verbose_name='客户')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='商机')
    quote = models.ForeignKey('Quote', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='报价方案')

    discovered_stage = models.CharField('发现阶段', max_length=20, choices=Stage, default=Stage.ACQUISITION)
    competitor_name = models.CharField('竞争对手', max_length=200)
    competitor_type = models.CharField('类型', max_length=20, choices=CompetitorType, default=CompetitorType.DOMESTIC_CRO)
    estimated_price = models.CharField('推测报价', max_length=200, blank=True)
    competitive_advantage = models.TextField('对方优势', blank=True)
    our_advantage = models.TextField('我方优势', blank=True)
    result = models.CharField('结果', max_length=20, choices=[('won','赢了'),('lost','输了'),('unknown','未知')], default='unknown')
    intel_source = models.CharField('信息来源', max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '竞争情报'
        verbose_name_plural = '④ 竞争情报'

    def __str__(self):
        return f'{self.competitor_name} — {self.get_discovered_stage_display()}'
