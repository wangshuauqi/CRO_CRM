"""商机管理 Admin (③)"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import Opportunity


@admin.register(Opportunity)
class OpportunityAdmin(ModelAdmin):
    list_display = ('title_preview', 'account_link', 'stage_badge', 'priority_badge',
                    'health_badge', 'is_public', 'probability_display',
                    'estimated_value_display', 'bd_owner', 'updated_at')
    list_filter = ('stage', 'priority', 'health')
    list_editable = ('is_public',)
    search_fields = ('title', 'account__name', 'drug_name', 'indication', 'needed_services')
    ordering = ('-updated_at',)

    fieldsets = (
        ('基本信息', {'fields': ('title', 'account', ('stage', 'priority', 'probability'), ('health', 'is_public'))}),
        ('药物信息', {'fields': ('drug_name', 'drug_modality', 'indication')}),
        ('服务需求', {'fields': ('needed_services',)}),
        ('商务', {'fields': ('estimated_value', 'expected_close_date', 'bd_owner')}),
        ('结果', {'fields': ('closed_at', 'lost_reason', 'lost_to_competitor', 'win_note')}),
    )

    @display(description='商机')
    def title_preview(self, obj): return obj.title[:50]
    @display(description='客户')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)
    @display(description='健康')
    def health_badge(self, obj):
        c = {'healthy':'#27ae60','stalled':'#f39c12','at_risk':'#e74c3c'}.get(obj.health,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_health_display())
    @display(description='阶段')
    def stage_badge(self, obj):
        c = {'initial':'#95a5a6','needs':'#3498db','solution':'#9b59b6','quoted':'#f39c12',
             'negotiation':'#e67e22','contract':'#2ecc71','won':'#27ae60','lost':'#e74c3c'}.get(obj.stage,'#333')
        return format_html('<span style="color:{};font-weight:600">{}</span>', c, obj.get_stage_display())
    @display(description='热度')
    def priority_badge(self, obj): return obj.get_priority_display()
    @display(description='概率')
    def probability_display(self, obj):
        c = '#27ae60' if obj.probability>=60 else '#f39c12' if obj.probability>=30 else '#e74c3c'
        return format_html('<b style="color:{}">{}%</b>', c, obj.probability)
    @display(description='预估')
    def estimated_value_display(self, obj):
        return f'¥{obj.estimated_value:,.0f}' if obj.estimated_value else '-'

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        from crm.models import calculate_opportunity_health
        calculate_opportunity_health(obj)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(bd_owner=request.user)
