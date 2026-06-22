"""合同管理 Admin (⑥)"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import Contract
from .inlines import PaymentMilestoneInline


@admin.register(Contract)
class ContractAdmin(ModelAdmin):
    list_display = ('contract_no', 'account_link', 'title_preview', 'status_badge',
                    'total_value_display', 'received_display', 'collection_rate_display',
                    'signed_at', 'owner')
    list_filter = ('status',)
    search_fields = ('contract_no', 'account__name', 'title')
    inlines = [PaymentMilestoneInline]
    date_hierarchy = 'signed_at'

    @display(description='客户')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)
    @display(description='合同')
    def title_preview(self, obj): return obj.title[:50]
    @display(description='状态')
    def status_badge(self, obj):
        c = {'draft':'#95a5a6','review':'#3498db','signing':'#f39c12','executing':'#27ae60',
             'completed':'#2c3e50','terminated':'#e74c3c'}.get(obj.status,'#333')
        return format_html('<span style="color:{};font-weight:600">{}</span>', c, obj.get_status_display())
    @display(description='合同金额')
    def total_value_display(self, obj): return f'¥{obj.total_value:,.0f}'
    @display(description='已回款')
    def received_display(self, obj): return f'¥{obj.total_received:,.0f}'
    @display(description='回款率')
    def collection_rate_display(self, obj):
        rate = obj.collection_rate
        c = '#27ae60' if rate>=80 else '#f39c12' if rate>=50 else '#e74c3c'
        return format_html('<b style="color:{}">{}%</b>', c, rate)
