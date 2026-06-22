"""
CRO CRM Admin v5
"""
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.urls import reverse, path
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import display

from .models import (
    Account, AnimalCategory, BDActivity, CompetitorIntel, Contact, Contract,
    CostBreakdownRow, DrugTypeConfig, EmailAccount, EmailMessage,
    Opportunity, PaymentMilestone, PricingConfig, PricingTier,
    Quote, QuoteLineItem, QuoteTemplate, QuoteTemplateItem,
    Region, Species, SpeciesInventory, Study, Task, UserProfile, WeeklyReport,
)


# ═══════════════════════════════════════════════════════════
# 内联
# ═══════════════════════════════════════════════════════════

class ContactInline(TabularInline):
    model = Contact; extra = 0
    fields = ('name', 'title', 'role', 'mobile', 'is_key_decision_maker')

class BDActivityInline(TabularInline):
    model = BDActivity; extra = 0
    fields = ('activity_type', 'title', 'activity_date', 'next_activity_date', 'priority')
    show_change_link = True

class CostBreakdownInline(StackedInline):
    model = CostBreakdownRow; extra = 1; fk_name = 'quote'
    fieldsets = (
        (None, {
            'fields': ('line_item', ('category', 'work_item'), ('quantity', 'frequency', 'unit_price'), 'line_total', 'sort_order'),
            'description': '单项合计 = 基本数量 × 频次 × 单价。频次=天数/组织数/采血次数/观察次数，自动计算。'
        }),
    )
    readonly_fields = ('line_total',)

class QuoteLineItemInline(StackedInline):
    model = QuoteLineItem; extra = 0
    fieldsets = (
        ('基本信息', {
            'fields': (('seq_number', 'name'), 'section_title'),
            'description': '提示：先用上方的"📂 从模板载入报价行"按钮批量载入，再逐行修改数量。不要手动逐行添加！'
        }),
        ('🔢 修改变量（保存后内容数字自动更新，不要直接改内容！）', {
            'fields': (
                ('dose_groups', 'animals_per_group'),
                ('animal_count', 'timepoints', 'sample_count', 'study_duration_weeks'),
                ('species', 'is_glp'),
            ),
            'description': (
                '<div style="background:#FFF3CD;padding:8px 12px;border-radius:6px;font-size:13px;">'
                '<b>自动计算：</b>'
                '动物总数 = 剂量组数 x 每组动物数 | '
                '样本总数 = 动物总数 x 时间点数 x 2(雌雄) | '
                '动物费 = 动物总数 x 品系单价<br>'
                '<b>提示：</b>改这里的数字 -> 保存 -> 主要内容里的数字自动更新。<b>不要直接改主要内容里的数字！</b>'
                '</div>'
            )
        }),
        ('主要内容（由上方变量自动生成）', {
            'fields': ('content', 'content_auto_generated'),
            'description': '此文本由上方变量自动生成。启用"文本自动生成"时，改变量保存后此处自动更新。关闭后可手动编辑，但下次开启自动生成时会被覆盖。'
        }),
        ('金额', {
            'fields': ('price', 'price_auto_calculated'),
        }),
        ('其他', {
            'fields': ('duration', 'notes', 'is_optional', 'sort_order'),
        }),
    )

class QuoteTemplateItemInline(TabularInline):
    model = QuoteTemplateItem; extra = 1
    fields = ('section_title', 'name', 'subtitle', 'reference_price', 'typical_duration', 'compliance_note', 'is_optional', 'sort_order')

class PricingTierInline(TabularInline):
    model = PricingTier; extra = 1
    fields = ('apply_to', 'min_qty', 'max_qty', 'discount_rate', 'sort_order')

class PaymentMilestoneInline(TabularInline):
    model = PaymentMilestone; extra = 1
    fields = ('name', 'percentage', 'amount', 'planned_date', 'actual_date', 'is_paid')


# ═══════════════════════════════════════════════════════════
# ① 客户管理
# ═══════════════════════════════════════════════════════════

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


# ═══════════════════════════════════════════════════════════
# ② BD 日常动态（最常用）
# ═══════════════════════════════════════════════════════════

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


# ═══════════════════════════════════════════════════════════
# ③ 商机
# ═══════════════════════════════════════════════════════════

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


# ═══════════════════════════════════════════════════════════
# ④ 竞争情报
# ═══════════════════════════════════════════════════════════

@admin.register(CompetitorIntel)
class CompetitorIntelAdmin(ModelAdmin):
    list_display = ('competitor_name', 'competitor_type', 'discovered_stage',
                    'account_link', 'result_badge', 'estimated_price', 'created_at')
    list_filter = ('discovered_stage', 'competitor_type', 'result')
    search_fields = ('competitor_name', 'account__name', 'intel_source')

    @display(description='客户')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)
    @display(description='结果')
    def result_badge(self, obj):
        c = {'won':'#27ae60','lost':'#e74c3c','unknown':'#95a5a6'}.get(obj.result,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_result_display())


# ═══════════════════════════════════════════════════════════
# 分区 & 用户
# ═══════════════════════════════════════════════════════════

@admin.register(Region)
class RegionAdmin(ModelAdmin):
    list_display = ('name', 'manager', 'description', 'is_active', 'sort_order')
    list_editable = ('manager', 'is_active')
    search_fields = ('name', 'description')

@admin.register(UserProfile)
class UserProfileAdmin(ModelAdmin):
    list_display = ('user', 'region', 'title', 'is_quote_team')
    list_filter = ('region', 'is_quote_team')
    search_fields = ('user__username', 'title')

# ═══════════════════════════════════════════════════════════
# 配置数据
# ═══════════════════════════════════════════════════════════

@admin.register(AnimalCategory)
class AnimalCategoryAdmin(ModelAdmin):
    list_display = ('name', 'icon', 'sort_order', 'is_active')
    list_editable = ('sort_order', 'is_active')
    search_fields = ('name',)


@admin.register(Species)
class SpeciesAdmin(ModelAdmin):
    list_display = ('icon', 'name', 'category_link', 'price_per_animal', 'is_active', 'sort_order')
    list_editable = ('name', 'price_per_animal', 'is_active', 'sort_order')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'category__name')
    autocomplete_fields = ('category',)

    @display(description='大类')
    def category_link(self, obj): return obj.category.name


@admin.register(SpeciesInventory)
class SpeciesInventoryAdmin(ModelAdmin):
    list_display = ('name', 'species_link', 'category_name', 'remarks', 'is_active')
    list_filter = ('species__category', 'species', 'is_active')
    search_fields = ('name', 'species__name', 'remarks')
    search_fields = ('name', 'species__name', 'remarks')
    autocomplete_fields = ('species',)

    @display(description='所属品系')
    def species_link(self, obj): return obj.species.name

    @display(description='大类')
    def category_name(self, obj): return obj.species.category.name

@admin.register(DrugTypeConfig)
class DrugTypeConfigAdmin(ModelAdmin):
    list_display = ('name', 'suggested_multiplier', 'is_active')
    list_editable = ('suggested_multiplier',)

# ═══════════════════════════════════════════════════════════
# ⑤ 报价模板库
# ═══════════════════════════════════════════════════════════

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
    list_display = ('name_preview', 'subtitle_preview', 'summary_col', 'template_link',
                    'reference_price', 'species_tags', 'compliance_note', 'is_package', 'is_optional')
    list_filter = ('template__category', 'compliance_note', 'is_package', 'is_optional', 'is_system_row')
    search_fields = ('name', 'subtitle', 'content_template')
    filter_horizontal = ('applicable_species',)
    readonly_fields = ('content_summary_display',)

    fieldsets = (
        ('基本信息', {
            'fields': ('template', 'study', ('name', 'subtitle'), 'cell_label',
                       ('is_package', 'is_optional', 'is_system_row')),
            'description': 'subtitle(规格)用于列表中区分同名项目。is_package=勾选后载入Study下所有Cell。'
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

    @display(description='模板行')
    def template_item_link(self, obj): return obj.template_item.name


# ═══════════════════════════════════════════════════════════
# ⑤ 报价管理
# ═══════════════════════════════════════════════════════════

@admin.register(Quote)
class QuoteAdmin(ModelAdmin):
    list_display = ('quote_no', 'account_link', 'title_preview', 'status_badge',
                    'final_amount_display', 'prepared_by', 'requested_by', 'created_at')
    list_filter = ('status', 'prepared_by', 'requested_by')
    search_fields = ('quote_no', 'account__name', 'title', 'drug_name')
    ordering = ('-created_at',)
    inlines = [QuoteLineItemInline]
    actions = ['clone_quote_action', 'fill_from_account_action', 'load_template_action', 'export_word_action']

    fieldsets = (
        ('基本信息', {'fields': ('quote_no', 'account', 'opportunity', 'status', 'title')}),
        ('委托方 & SAFE', {'fields': (('client_name', 'client_contact', 'client_phone', 'client_email'),
            ('safe_contact', 'safe_phone', 'safe_email'), ('quote_date', 'valid_until'))}),
        ('受试物', {'fields': ('drug_name', 'drug_modality', 'reg_type', 'reg_stage')}),
        ('角色协作', {'fields': ('requested_by', 'prepared_by', 'approved_by', 'submitted_at')}),
        ('汇总', {'fields': ('subtotal', 'discount_rate', 'final_amount', 'optional_amount')}),
        ('条款', {'fields': ('terms_notes',)}),
    )

    def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
        extra_context = extra_context or {}
        if object_id:
            quote = Quote.objects.get(pk=object_id)
            version_info = ''

            # 如果是从其他报价复制来的
            if quote.cloned_from:
                src = quote.cloned_from
                # 计算差异
                old_total = src.final_amount or 0
                new_total = quote.final_amount or 0
                diff = new_total - old_total
                diff_str = f'+¥{diff}万' if diff > 0 else f'-¥{abs(diff)}万' if diff < 0 else '价格未变'
                version_info = format_html(
                    '<div style="background:#EBF5FB;border:1px solid #2980B9;border-radius:8px;padding:12px 16px;margin-bottom:16px;">'
                    '📋 本报价单复制自 <a href="{}" style="font-weight:700;">{}</a> (V{})'
                    '&nbsp;|&nbsp; 相比原版: <strong style="color:{}">{}</strong>'
                    '</div>',
                    reverse('admin:crm_quote_change', args=[src.pk]),
                    src.quote_no, src.version,
                    '#E74C3C' if diff > 0 else '#27AE60' if diff < 0 else '#888',
                    diff_str,
                )

            # 如果被其他报价复制了（有新版）
            newer = Quote.objects.filter(cloned_from=quote).order_by('-version').first()
            if newer:
                version_info += format_html(
                    '<div style="background:#FEF9E7;border:1px solid #F39C12;border-radius:8px;padding:12px 16px;margin-bottom:16px;">'
                    '⚠️ 已有新版本 <a href="{}" style="font-weight:700;">{}</a> — 此版本已过时'
                    '</div>',
                    reverse('admin:crm_quote_change', args=[newer.pk]),
                    newer.quote_no,
                )

            buttons_html = format_html(
                '<div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px;">'
                '<a class="button" href="{}" style="background:#2980B9;color:#fff;padding:10px 20px;'
                'border-radius:8px;text-decoration:none;font-weight:500;">📋 从客户填充委托方信息</a>'
                '<a class="button" href="{}" style="background:#27AE60;color:#fff;padding:10px 20px;'
                'border-radius:8px;text-decoration:none;font-weight:500;">📂 从模板载入报价行</a>'
                '<a class="button" href="{}" style="background:#8E44AD;color:#fff;padding:10px 20px;'
                'border-radius:8px;text-decoration:none;font-weight:500;">🔄 重新计算汇总</a>'
                '<a class="button" href="{}" style="background:#E67E22;color:#fff;padding:10px 20px;'
                'border-radius:8px;text-decoration:none;font-weight:500;">📄 导出 Word</a>'
                '<a class="button" href="{}" style="background:#1ABC9C;color:#fff;padding:10px 20px;'
                'border-radius:8px;text-decoration:none;font-weight:500;">📋 复制报价单</a>'
                '</div>',
                reverse('admin:crm_quote_fill_from_account', args=[object_id]),
                reverse('admin:crm_quote_load_template', args=[object_id]),
                reverse('admin:crm_quote_recalculate', args=[object_id]),
                reverse('admin:crm_quote_export_word', args=[object_id]),
                reverse('admin:crm_quote_clone', args=[object_id]),
            )
            extra_context['quick_actions_html'] = format_html('{}{}', version_info, buttons_html)
        return super().changeform_view(request, object_id, form_url, extra_context)

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:quote_id>/fill-from-account/', self.admin_site.admin_view(self.fill_from_account_view),
                name='crm_quote_fill_from_account'),
            path('<int:quote_id>/load-template/', self.admin_site.admin_view(self.load_template_view),
                name='crm_quote_load_template'),
            path('<int:quote_id>/load-template/<int:template_id>/', self.admin_site.admin_view(self.do_load_template),
                name='crm_quote_do_load_template'),
            path('<int:quote_id>/recalculate/', self.admin_site.admin_view(self.recalculate_view),
                name='crm_quote_recalculate'),
            path('<int:quote_id>/export-word/', self.admin_site.admin_view(self.export_word_view),
                name='crm_quote_export_word'),
            path('<int:quote_id>/clone/', self.admin_site.admin_view(self.clone_quote_view),
                name='crm_quote_clone'),
        ]
        return custom_urls + urls

    def export_word_view(self, request, quote_id):
        from .export import export_quote_to_word
        from django.http import HttpResponse
        quote = Quote.objects.get(pk=quote_id)
        buffer = export_quote_to_word(quote)
        filename = f'{quote.quote_no}-{quote.account.short_name or quote.account.name}-报价单.docx'
        response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    def clone_quote_view(self, request, quote_id):
        """复制报价单 — 自动版本递增，生成对比摘要"""
        original = Quote.objects.get(pk=quote_id)

        # 计算新版本号：找到 original 自己及其所有直接 clone 中的最大版本 + 1
        existing_versions = [original.version]
        for clone in Quote.objects.filter(cloned_from=original):
            existing_versions.append(clone.version)
        new_version = max(existing_versions) + 1

        # 复制报价单
        new_quote = Quote.objects.create(
            account=original.account,
            opportunity=original.opportunity,
            status='draft',
            title=original.title,
            version=new_version,
            cloned_from=original,
            client_name=original.client_name,
            client_contact=original.client_contact,
            client_phone=original.client_phone,
            client_email=original.client_email,
            safe_contact=original.safe_contact,
            safe_phone=original.safe_phone,
            safe_email=original.safe_email,
            drug_name=original.drug_name,
            drug_modality=original.drug_modality,
            reg_type=original.reg_type,
            reg_stage=original.reg_stage,
            requested_by=original.requested_by,
            prepared_by=original.prepared_by,
            subtotal=original.subtotal,
            discount_rate=original.discount_rate,
            final_amount=original.final_amount,
            optional_amount=original.optional_amount,
            terms_notes=original.terms_notes,
        )
        # 复制所有行项目
        for item in original.items.all():
            QuoteLineItem.objects.create(
                quote=new_quote,
                template_item=item.template_item,
                section_title=item.section_title,
                seq_number=item.seq_number,
                name=item.name,
                content=item.content,
                content_auto_generated=item.content_auto_generated,
                dose_groups=item.dose_groups,
                animals_per_group=item.animals_per_group,
                animal_count=item.animal_count,
                sample_count=item.sample_count,
                study_duration_weeks=item.study_duration_weeks,
                is_glp=item.is_glp,
                species=item.species,
                price=item.price,
                price_auto_calculated=item.price_auto_calculated,
                internal_cost=item.internal_cost,
                duration=item.duration,
                notes=item.notes,
                is_optional=item.is_optional,
                is_animal_cost_line=item.is_animal_cost_line,
                sort_order=item.sort_order,
            )

        # 更新原始报价状态备注
        if not original.terms_notes:
            original.terms_notes = ''
        original.save()

        messages.success(request,
            f'已复制 {original.quote_no} → {new_quote.quote_no} '
            f'(V{original.version} → V{new_quote.version})，共 {new_quote.items.count()} 行')

        return redirect(reverse('admin:crm_quote_change', args=[new_quote.pk]))

    @admin.action(description='📋 复制报价单')
    def clone_quote_action(self, request, queryset):
        for q in queryset:
            self.clone_quote_view(request, q.pk)
        messages.success(request, f'已复制 {queryset.count()} 个报价单')

    @admin.action(description='📄 导出 Word 报价单')
    def export_word_action(self, request, queryset):
        from .export import export_quote_to_word
        from django.http import HttpResponse
        if queryset.count() == 1:
            quote = queryset.first()
            buffer = export_quote_to_word(quote)
            filename = f'{quote.quote_no}-{quote.account.short_name or quote.account.name}-报价单.docx'
            response = HttpResponse(buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
        messages.warning(request, '请一次只选一个报价单导出')

    @admin.action(description='📋 从客户填充委托方信息')
    def fill_from_account_action(self, request, queryset):
        for quote in queryset:
            quote.fill_from_account()
        messages.success(request, f'已为 {queryset.count()} 个报价单填充委托方信息')

    @admin.action(description='📂 从模板载入报价行')
    def load_template_action(self, request, queryset):
        # 返回到模板选择页面
        if queryset.count() == 1:
            return redirect('admin:crm_quote_load_template', quote_id=queryset.first().pk)
        messages.warning(request, '请一次只选一个报价单载入模板')

    def fill_from_account_view(self, request, quote_id):
        quote = Quote.objects.get(pk=quote_id)
        quote.fill_from_account()
        messages.success(request, f'已从 {quote.account.name} 填充委托方信息')
        return redirect(reverse('admin:crm_quote_change', args=[quote_id]))

    def recalculate_view(self, request, quote_id):
        quote = Quote.objects.get(pk=quote_id)
        quote.recalculate()
        messages.success(request, f'汇总已重新计算：¥{quote.final_amount:,.0f}')
        return redirect(reverse('admin:crm_quote_change', args=[quote_id]))

    def load_template_view(self, request, quote_id):
        """显示模板列表供选择 — 支持品系筛选"""
        from django.template.response import TemplateResponse
        templates = QuoteTemplate.objects.filter(is_active=True).order_by('category', 'name')

        # 收集所有品系（用于筛选下拉）和药物类型
        all_species = Species.objects.filter(is_active=True).order_by('name')
        drug_modalities = list(QuoteTemplate.objects.filter(is_active=True)
            .values_list('drug_modality', flat=True).distinct().order_by('drug_modality'))

        # 每个模板的非系统行数量
        for tpl in templates:
            tpl.visible_count = tpl.items.filter(is_system_row=False).count()

        context = dict(
            self.admin_site.each_context(request),
            title='选择报价模板',
            subtitle=f'报价单 #{quote_id}',
            quote_id=quote_id,
            templates=templates,
            all_species=all_species,
            drug_modalities=drug_modalities,
            opts=Quote._meta,
            has_permission=True,
        )
        return TemplateResponse(request, 'admin/quote_load_template.html', context)

    def do_load_template(self, request, quote_id, template_id):
        quote = Quote.objects.get(pk=quote_id)
        ids_str = request.GET.get('ids', '')
        if ids_str:
            from crm.models import QuoteTemplateItem
            item_ids = [int(x) for x in ids_str.split(',') if x.strip().isdigit()]
            items = QuoteTemplateItem.objects.filter(id__in=item_ids).select_related('template', 'study').order_by('template', 'sort_order')
            if items.exists():
                # 扩展套餐：如果勾了 is_package 的行，自动带上 Study 下所有 Cell
                expanded_ids = set(item_ids)
                for item in items:
                    if item.is_package and item.study:
                        for cell in item.study.cells.all():
                            expanded_ids.add(cell.id)

                # 按模板分组加载
                loaded = 0
                for tpl_id in items.values_list('template_id', flat=True).distinct():
                    tpl = QuoteTemplate.objects.get(pk=tpl_id)
                    tpl_item_ids = [iid for iid in expanded_ids
                                    if QuoteTemplateItem.objects.filter(id=iid, template_id=tpl_id).exists()]
                    if tpl_item_ids:
                        quote.load_from_template(tpl, item_ids=tpl_item_ids)
                        loaded += len(tpl_item_ids)
                messages.success(request, f'已从 {items.values_list("template__name", flat=True).distinct().count()} 个模板载入 {loaded} 行报价')
            else:
                messages.error(request, '未找到选中的模板行')
        else:
            template = QuoteTemplate.objects.get(pk=template_id)
            quote.load_from_template(template)
            messages.success(request, f'已从 {template.name} 载入 {template.items.count()} 行报价')
        return redirect(reverse('admin:crm_quote_change', args=[quote_id]))

    @display(description='客户')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)
    @display(description='方案')
    def title_preview(self, obj): return obj.title[:50]
    @display(description='状态')
    def status_badge(self, obj):
        c = {'draft':'#95a5a6','review':'#3498db','submitted':'#f39c12','negotiating':'#e67e22',
             'accepted':'#27ae60','rejected':'#e74c3c','expired':'#95a5a6'}.get(obj.status,'#333')
        return format_html('<span style="color:{};font-weight:600">{}</span>', c, obj.get_status_display())
    @display(description='最终报价')
    def final_amount_display(self, obj):
        if obj.final_amount:
            return format_html('<b>¥{}</b>', format(int(obj.final_amount), ','))
        return '-'


# ═══════════════════════════════════════════════════════════
# ⑥ 合同
# ═══════════════════════════════════════════════════════════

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
