"""报价模板库 Admin (⑤ 模板)"""
from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import QuoteTemplate, Study, QuoteTemplateItem, PricingConfig
from .inlines import QuoteTemplateItemInline, PricingTierInline


@admin.register(QuoteTemplate)
class QuoteTemplateAdmin(ModelAdmin):
    list_display = ('name', 'drug_modality', 'category', 'item_count', 'is_active')
    list_filter = ('drug_modality', 'category', 'is_active')
    search_fields = ('name', 'description')
    inlines = [QuoteTemplateItemInline]

    @display(description='模板行数')
    def item_count(self, obj): return obj.items.count()


@admin.register(Study)
class StudyAdmin(ModelAdmin):
    list_display = ('name', 'subtitle', 'study_type', 'drug_modality', 'cell_count', 'is_active')
    list_filter = ('study_type', 'drug_modality', 'is_active')
    search_fields = ('name', 'subtitle')
    fieldsets = (
        ('基本信息', {'fields': ('name', 'subtitle', 'study_type', 'drug_modality')}),
        ('周期与备注', {'fields': ('typical_duration', 'notes')}),
        ('其他', {'fields': ('is_active', 'sort_order')}),
    )

    @display(description='Cell数')
    def cell_count(self, obj): return obj.cells.count()


@admin.register(QuoteTemplateItem)
class QuoteTemplateItemAdmin(ModelAdmin):
    list_display = ('name_preview', 'subtitle_preview', 'mode_badge', 'summary_col', 'template_link',
                    'reference_price', 'species_tags', 'compliance_note', 'is_package', 'is_optional')
    list_filter = ('pricing_mode', 'template__category', 'compliance_note', 'is_package', 'is_optional', 'is_system_row')
    search_fields = ('name', 'subtitle', 'content_template')
    filter_horizontal = ('applicable_species',)
    readonly_fields = ('content_summary_display',)

    fieldsets = (
        ('基本信息', {
            'fields': ('template', 'study', ('name', 'subtitle'), 'cell_label',
                       ('pricing_mode', 'is_package', 'is_optional', 'is_system_row')),
            'description': ('定价模式说明：<b>动物分组模式</b>=需要填剂量组/动物数/时间点，走阶梯定价。'
                           '<b>固定报价模式</b>=无动物分组，按参考价直接报价。'
                           '改为固定报价后，操作界面自动隐藏动物变量区。')
        }),
        ('模板文本', {
            'fields': ('content_template', 'content_summary_display', 'terms_note'),
            'description': '用{变量名}作为占位符。无占位符则保留原文不动。content_summary为列表显示摘要(自动截取前80字)。'
        }),
        ('定价', {'fields': ('reference_price', 'typical_duration')}),
        ('品系与合规', {'fields': ('applicable_species', 'compliance_note')}),
        ('排序', {'fields': ('sort_order',)}),
    )

    @display(description='项目')
    def name_preview(self, obj):
        s = obj.name[:60]
        if obj.subtitle:
            s += f' — {obj.subtitle[:40]}'
        return s

    @display(description='规格')
    def subtitle_preview(self, obj):
        return obj.subtitle[:50] if obj.subtitle else '—'

    @display(description='内容摘要')
    def summary_col(self, obj):
        return obj.content_summary[:60]

    @display(description='内容摘要(自动)')
    def content_summary_display(self, obj):
        return obj.content_summary or '(内容为空)'

    @display(description='适用品系')
    def species_tags(self, obj):
        sp_list = list(obj.applicable_species.values_list('name', flat=True))
        return ', '.join(sp_list) if sp_list else '通用'

    @display(description='模板')
    def template_link(self, obj): return obj.template.name

    @display(description='定价模式')
    def mode_badge(self, obj):
        if obj.pricing_mode == 'fixed':
            return format_html('<span style="color:#2980B9;font-weight:600">🔵 固定报价</span>')
        return format_html('<span style="color:#27AE60;font-weight:600">🟢 动物分组</span>')


@admin.register(PricingConfig)
class PricingConfigAdmin(ModelAdmin):
    list_display = ('name', 'template_item_link', 'item_summary', 'item_price', 'tier_count')
    search_fields = ('name', 'template_item__name', 'template_item__content_template')
    inlines = [PricingTierInline]

    @display(description='模板行')
    def template_item_link(self, obj): return obj.template_item.name[:60]

    @display(description='内容摘要')
    def item_summary(self, obj): return obj.template_item.content_summary[:60]

    @display(description='参考价')
    def item_price(self, obj): return f'{obj.template_item.reference_price}万'

    @display(description='阶梯数')
    def tier_count(self, obj): return obj.tiers.count()
