"""BD 日常活动 Admin (②)"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import BDActivity


@admin.register(BDActivity)
class BDActivityAdmin(ModelAdmin):
    list_display = ('activity_date', 'activity_type_icon', 'account_link',
                    'title_preview', 'opportunity_link', 'priority_badge',
                    'next_activity_date', 'created_by')
    list_filter = ('activity_type', 'priority', 'activity_date', 'created_by')
    search_fields = ('title', 'content', 'account__name', 'discussed_services', 'competitor_mentioned')
    date_hierarchy = 'activity_date'
    ordering = ('-activity_date', '-created_at')

    fieldsets = (
        ('活动信息', {'fields': ('activity_type', 'title', 'activity_date', 'priority',
            ('account', 'contact', 'opportunity'), 'other_opportunities')}),
        ('活动记录', {'fields': ('content',)}),
        ('结构化要点', {'fields': ('discussed_services', 'client_budget_indication', 'competitor_mentioned', 'decision_timeline')}),
        ('下一步', {'fields': ('next_step', 'next_activity_date', 'created_by')}),
    )

    @display(description='类型')
    def activity_type_icon(self, obj): return f'{obj.get_activity_type_display()}'

    @display(description='客户')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)

    @display(description='概要')
    def title_preview(self, obj): return obj.title[:60] + ('...' if len(obj.title) > 60 else '')

    @display(description='商机')
    def opportunity_link(self, obj):
        if obj.opportunity:
            url = reverse('admin:crm_opportunity_change', args=[obj.opportunity_id])
            return format_html('<a href="{}">🔗</a>', url)
        return '-'

    @display(description='紧急')
    def priority_badge(self, obj):
        c = {'urgent':'#e74c3c','normal':'#3498db','low':'#95a5a6'}.get(obj.priority,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_priority_display())

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.opportunity_id:
            from crm.models import calculate_opportunity_health
            calculate_opportunity_health(obj.opportunity)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(created_by=request.user)
