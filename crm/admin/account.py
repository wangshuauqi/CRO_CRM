"""客户管理 Admin (①)"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import Account, Contact
from .inlines import ContactInline, BDActivityInline


@admin.register(Account)
class AccountAdmin(ModelAdmin):
    list_display = ('name', 'tier_badge', 'status_badge', 'account_type',
                    'source_channel', 'bd_owner', 'last_activity_date',
                    'total_contract_value_display')
    list_filter = ('tier', 'status', 'account_type', 'source_channel')
    search_fields = ('name', 'short_name', 'main_therapeutic_areas')
    inlines = [ContactInline, BDActivityInline]

    def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
        extra_context = extra_context or {}
        if object_id:
            extra_context['ai_brief_url'] = f'/api/ai/account-brief/{object_id}/'
        return super().changeform_view(request, object_id, form_url, extra_context)

    fieldsets = (
        ('基本信息', {'fields': (('name', 'short_name'), ('account_type', 'tier', 'status'), 'region')}),
        ('药企画像', {'fields': ('pipeline_scale', 'main_therapeutic_areas', 'drug_modality_focus', 'has_ind_approval')}),
        ('工商信息', {'fields': ('credit_code', 'registered_capital', ('province', 'city'), 'address', 'website')}),
        ('获客', {'fields': ('source_channel', 'source_detail')}),
        ('BD归属与跟进', {'fields': ('bd_owner', 'last_activity_date', 'next_activity_date')}),
        ('统计与备注', {'fields': ('total_contract_value', 'active_project_count', 'remark')}),
    )

    @display(description='分级')
    def tier_badge(self, obj):
        c = {'S':'#e74c3c','A':'#e67e22','B':'#3498db','C':'#95a5a6'}.get(obj.tier,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_tier_display())

    @display(description='状态')
    def status_badge(self, obj):
        c = {'active':'#27ae60','pipeline':'#3498db','dormant':'#f39c12','lost':'#e74c3c'}.get(obj.status,'#333')
        return format_html('<span style="color:{};font-weight:500">{}</span>', c, obj.get_status_display())

    @display(description='累计合同额')
    def total_contract_value_display(self, obj):
        return f'¥{obj.total_contract_value:,.0f}' if obj.total_contract_value else '-'

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(bd_owner=request.user)


@admin.register(Contact)
class ContactAdmin(ModelAdmin):
    list_display = ('name', 'account_link', 'title', 'role', 'mobile', 'influence_level', 'is_key_decision_maker')
    list_filter = ('role', 'is_key_decision_maker')
    search_fields = ('name', 'mobile', 'account__name')
    autocomplete_fields = ('account',)

    @display(description='申办方')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)
