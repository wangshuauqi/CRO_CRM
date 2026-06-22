"""messaging"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .account import Account, Contact
from .opportunity import Opportunity
from .quotation import Quote


# ============================================================

class EmailAccount(models.Model):
    """邮件账户配置"""

    class Mode(models.TextChoices):
        SIMULATED = 'simulated', '模拟模式（手工记录邮件）'
        REAL = 'real', '真实模式（IMAP/SMTP自动同步）'

    name = models.CharField('账户名称', max_length=100, help_text='如：公司邮箱/张经理企业邮箱')
    email = models.EmailField('邮箱地址')
    mode = models.CharField('模式', max_length=20, choices=Mode, default=Mode.SIMULATED)

    # SMTP/IMAP 配置（真实模式时使用）
    smtp_host = models.CharField('SMTP服务器', max_length=200, blank=True, default='smtp.qiye.aliyun.com')
    smtp_port = models.IntegerField('SMTP端口', default=587)
    imap_host = models.CharField('IMAP服务器', max_length=200, blank=True, default='imap.qiye.aliyun.com')
    imap_port = models.IntegerField('IMAP端口', default=993)
    username = models.CharField('用户名', max_length=200, blank=True)
    password = models.CharField('密码/授权码', max_length=200, blank=True)
    use_ssl = models.BooleanField('使用SSL', default=True)

    is_active = models.BooleanField('启用', default=True)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='所属用户')

    class Meta:
        verbose_name = '邮件账户'
        verbose_name_plural = '📧 邮件账户'

    def __str__(self):
        return f'{self.name} ({self.email}) [{self.get_mode_display()}]'


class EmailMessage(models.Model):
    """邮件记录"""

    class Direction(models.TextChoices):
        INCOMING = 'in', '收件'
        OUTGOING = 'out', '发件'

    account = models.ForeignKey(EmailAccount, on_delete=models.CASCADE, related_name='messages', verbose_name='邮箱')
    direction = models.CharField('方向', max_length=5, choices=Direction, default=Direction.INCOMING)

    # 关联 CRM 对象
    contact_account = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='关联客户', related_name='emails')
    contact_person = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='关联联系人')

    # 邮件内容
    subject = models.CharField('主题', max_length=500)
    from_address = models.EmailField('发件人')
    to_address = models.TextField('收件人', help_text='多个收件人逗号分隔')
    body = models.TextField('正文', blank=True)
    has_attachment = models.BooleanField('有附件', default=False)

    # 关联商机或报价
    opportunity = models.ForeignKey(Opportunity, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='关联商机')
    quote = models.ForeignKey(Quote, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='关联报价')

    sent_at = models.DateTimeField('发送/接收时间', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '邮件记录'
        verbose_name_plural = '📧 邮件记录'
        ordering = ['-sent_at', '-created_at']

    def __str__(self):
        return f'[{self.get_direction_display()}] {self.subject[:60]}'

# ============================================================

class WeeklyReport(models.Model):
    """BD 周报记录"""
    week_start = models.DateField('周一开始')
    week_end = models.DateField('周日结束')
    content = models.TextField('周报内容')
    ai_generated = models.BooleanField('AI生成', default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '周报'
        verbose_name_plural = '📋 历史周报'
        ordering = ['-week_start']

    def __str__(self):
        return f'周报 {self.week_start} ~ {self.week_end}'
