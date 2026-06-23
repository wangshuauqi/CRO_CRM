"""activity"""
from .reference import Region

from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .account import Account
from .opportunity import Opportunity
from .account import Contact


# ============================================================

class UserProfile(models.Model):
    """BD用户扩展信息"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='所属区域', related_name='bd_users')
    phone = models.CharField('手机', max_length=20, blank=True)
    title = models.CharField('职位', max_length=100, blank=True, help_text='BD经理/大区负责人/报价工程师')
    is_quote_team = models.BooleanField('报价组成员', default=False)

    class Meta:
        verbose_name = 'BD用户信息'
        verbose_name_plural = 'BD用户信息'

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} - {self.region or "未分配"}'


class BDActivity(models.Model):
    """BD日常活动 — 最常用的模块"""

    class Type(models.TextChoices):
        PHONE = 'phone', '📞 电话'
        VISIT = 'visit', '🏢 拜访'
        ONLINE = 'online', '💻 线上会议'
        CONFERENCE = 'conference', '🎤 行业会议'
        LAB_TOUR = 'lab_tour', '🔬 实验室参观'
        PROPOSAL = 'proposal', '📝 方案/报价'
        NEGOTIATION = 'negotiation', '🤝 商务谈判'
        DINNER = 'dinner', '🍽️ 商务宴请'
        FOLLOWUP = 'followup', '📋 跟进'
        INTERNAL = 'internal', '👥 内部会议'
        OTHER = 'other', '📌 其他'

    class Priority(models.TextChoices):
        URGENT = 'urgent', '紧急'
        NORMAL = 'normal', '正常'
        LOW = 'low', '低'

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='activities', verbose_name='申办方')
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='联系人')
    opportunity = models.ForeignKey('Opportunity', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='主要商机')

    # 一次拜访可能讨论多个商机/项目
    other_opportunities = models.TextField('其他讨论的商机/项目', blank=True,
        help_text='一次拜访可能讨论多个项目，在此列出其他商机的编号或简要说明')

    activity_type = models.CharField('类型', max_length=20, choices=Type)
    title = models.CharField('概要', max_length=300)
    content = models.TextField('详细记录', blank=True)

    # 结构化要点
    discussed_services = models.CharField('讨论的服务', max_length=500, blank=True)
    client_budget_indication = models.CharField('预算信号', max_length=100, blank=True,
        help_text='充裕/待确认/不明')
    competitor_mentioned = models.CharField('提及的竞对', max_length=300, blank=True)
    decision_timeline = models.CharField('决策时间线', max_length=200, blank=True)

    # 下一步
    next_step = models.TextField('下一步计划', blank=True)
    next_activity_date = models.DateTimeField('下次活动', null=True, blank=True)
    priority = models.CharField('紧急', max_length=10, choices=Priority, default=Priority.NORMAL)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='BD人员', related_name='bd_activities')
    activity_date = models.DateField('活动日期')
    created_at = models.DateTimeField('记录时间', auto_now_add=True)

    class Meta:
        verbose_name = 'BD活动'
        verbose_name_plural = '② BD日常动态'
        ordering = ['-activity_date', '-created_at']

    def __str__(self):
        return f'{self.get_activity_type_display()} {self.title[:50]}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # 自动更新 Account 的最后活动日期和下次跟进
        account = self.account
        latest = BDActivity.objects.filter(account=account).order_by('-activity_date').first()
        next_planned = BDActivity.objects.filter(
            account=account, next_activity_date__isnull=False
        ).order_by('next_activity_date').first()
        Account.objects.filter(pk=account.pk).update(
            last_activity_date=latest.activity_date if latest else None,
            next_activity_date=next_planned.next_activity_date if next_planned else None,
        )
        # 自动更新关联商机的健康度（延迟导入避免循环引用）
        if self.opportunity_id:
            from .opportunity import calculate_opportunity_health
            calculate_opportunity_health(self.opportunity)

# ============================================================

class Task(models.Model):
    """BD 待办任务"""

    class Status(models.TextChoices):
        TODO = 'todo', '待办'
        IN_PROGRESS = 'in_progress', '进行中'
        DONE = 'done', '已完成'
        CANCELLED = 'cancelled', '已取消'

    class Priority(models.TextChoices):
        HIGH = 'high', '高'
        MEDIUM = 'medium', '中'
        LOW = 'low', '低'

    title = models.CharField('任务标题', max_length=300)
    description = models.TextField('详细描述', blank=True)
    status = models.CharField('状态', max_length=20, choices=Status, default=Status.TODO)
    priority = models.CharField('优先级', max_length=10, choices=Priority, default=Priority.MEDIUM)

    # 关联
    account = models.ForeignKey(Account, on_delete=models.CASCADE, null=True, blank=True,
        related_name='tasks', verbose_name='关联客户')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='关联商机')

    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
        verbose_name='负责人', related_name='assigned_tasks')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
        related_name='created_tasks', verbose_name='创建人')

    due_date = models.DateField('截止日期', null=True, blank=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'BD任务'
        verbose_name_plural = '📝 BD任务'
        ordering = ['-priority', 'due_date', '-created_at']

    def __str__(self):
        return self.title
