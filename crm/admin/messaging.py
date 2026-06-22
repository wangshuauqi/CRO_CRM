"""邮件/周报/任务 Admin"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import EmailAccount, EmailMessage, WeeklyReport, Task


@admin.register(EmailAccount)
class EmailAccountAdmin(ModelAdmin):
    list_display = ('name', 'email', 'mode_badge', 'owner', 'is_active')
    list_filter = ('mode', 'is_active')
    search_fields = ('name', 'email')

    fieldsets = (
        ('基本信息', {'fields': ('name', 'email', 'mode', 'owner', 'is_active')}),
        ('SMTP/IMAP 配置（真实模式时填写）', {
            'fields': (('smtp_host', 'smtp_port'), ('imap_host', 'imap_port'),
                       ('username', 'password'), 'use_ssl'),
            'classes': ('collapse',),
            'description': '模拟模式下无需填写。切换为真实模式后，系统自动通过IMAP拉取邮件、通过SMTP发送邮件。'
        }),
    )

    @display(description='模式')
    def mode_badge(self, obj):
        c = '#95a5a6' if obj.mode == 'simulated' else '#27ae60'
        return format_html('<b style="color:{}">{}</b>', c, obj.get_mode_display())


@admin.register(EmailMessage)
class EmailMessageAdmin(ModelAdmin):
    list_display = ('subject_preview', 'direction_icon', 'contact_account_link',
                    'from_address', 'sent_at', 'has_attachment')
    list_filter = ('direction', 'account', 'has_attachment')
    search_fields = ('subject', 'body', 'from_address', 'to_address',
                     'contact_account__name', 'contact_person__name')
    date_hierarchy = 'sent_at'

    fieldsets = (
        (None, {'fields': ('account', 'direction', ('contact_account', 'contact_person'))}),
        ('邮件内容', {'fields': ('subject', 'from_address', 'to_address', 'body', 'has_attachment')}),
        ('业务关联', {'fields': ('opportunity', 'quote'), 'classes': ('collapse',)}),
        ('时间', {'fields': ('sent_at',)}),
    )

    @display(description='主题')
    def subject_preview(self, obj): return obj.subject[:60]
    @display(description='')
    def direction_icon(self, obj): return '📥' if obj.direction == 'in' else '📤'
    @display(description='客户')
    def contact_account_link(self, obj):
        if obj.contact_account:
            url = reverse('admin:crm_account_change', args=[obj.contact_account_id])
            return format_html('<a href="{}">{}</a>', url, obj.contact_account.name)
        return '-'


@admin.register(WeeklyReport)
class WeeklyReportAdmin(ModelAdmin):
    list_display = ('__str__', 'ai_generated', 'created_by', 'created_at')
    list_filter = ('ai_generated',)
    search_fields = ('content',)
    readonly_fields = ('created_at',)


@admin.register(Task)
class TaskAdmin(ModelAdmin):
    list_display = ('title_preview', 'status', 'status_badge', 'priority_badge',
                    'account_link', 'assigned_to', 'due_date', 'created_at')
    list_filter = ('status', 'priority', 'assigned_to')
    list_editable = ('status', 'assigned_to')
    search_fields = ('title', 'description', 'account__name')
    date_hierarchy = 'due_date'

    fieldsets = (
        (None, {'fields': ('title', 'description', ('status', 'priority'))}),
        ('关联', {'fields': ('account', 'opportunity')}),
        ('分配', {'fields': ('assigned_to', 'created_by', 'due_date')}),
    )

    @display(description='任务')
    def title_preview(self, obj): return obj.title[:60]
    @display(description='状态')
    def status_badge(self, obj):
        c = {'todo':'#95a5a6','in_progress':'#3498db','done':'#27ae60','cancelled':'#e74c3c'}.get(obj.status,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_status_display())
    @display(description='优先级')
    def priority_badge(self, obj):
        c = {'high':'#e74c3c','medium':'#f39c12','low':'#95a5a6'}.get(obj.priority,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_priority_display())
    @display(description='客户')
    def account_link(self, obj):
        if obj.account:
            url = reverse('admin:crm_account_change', args=[obj.account_id])
            return format_html('<a href="{}">{}</a>', url, obj.account.name)
        return '-'
