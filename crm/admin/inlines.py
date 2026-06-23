"""Admin 内联类"""
from unfold.admin import TabularInline, StackedInline
from ..models import Contact, BDActivity, CostBreakdownRow, QuoteLineItem, QuoteTemplateItem, PricingTier, PaymentMilestone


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
    form = None  # 将在 __init__.py 中延迟注入

    fieldsets = (
        ('基本信息', {
            'fields': (('seq_number', 'name'), 'section_title', 'pricing_mode_display'),
            'description': ('先用上方的"📂 从模板载入报价行"批量载入，再逐行修改。')
        }),
        ('🔢 变量区', {
            'fields': (
                ('dose_groups', 'animals_per_group'),
                ('animal_count', 'timepoints', 'sample_count', 'study_duration_weeks'),
                ('species', 'is_glp'),
            ),
            'description': (
                '<div style="background:#FFF3CD;padding:8px 12px;border-radius:6px;font-size:13px;">'
                '<b>自动计算：</b>动物总数=剂量组数×每组动物数 | 样本总数=动物总数×时间点数×2(雌雄)<br>'
                '<b>固定价行此区域自动隐藏。</b>'
                '</div>'
            )
        }),
        ('主要内容', {
            'fields': ('content', 'content_auto_generated'),
            'description': '有占位符({变量名})时勾选"文本自动生成"，保存时变量区数字自动替换到内容中。'
        }),
        ('金额', {
            'fields': ('price', 'price_auto_calculated'),
            'description': '',  # 由 get_fieldsets 动态设置
        }),
        ('其他', {
            'fields': ('duration', 'notes', 'is_optional', 'sort_order'),
        }),
    )
    readonly_fields = ('pricing_mode_display',)

    def get_fieldsets(self, request, obj=None):
        """根据定价模式返回不同的 fieldset：固定价隐藏变量区 + 不同金额描述"""
        fieldsets = super().get_fieldsets(request, obj)
        from crm.models import QuoteLineItem
        if not isinstance(obj, QuoteLineItem) or not obj.pk:
            return fieldsets

        is_fixed = obj.template_item and obj.template_item.pricing_mode == 'fixed'
        new_fieldsets = []

        for fs in fieldsets:
            title = fs[0]
            opts = fs[1] if len(fs) > 1 else {}

            # 固定价：跳过变量区
            if is_fixed and title.startswith('🔢'):
                continue

            # 替换金额描述
            if title == '金额':
                opts = dict(opts)
                if is_fixed:
                    opts['description'] = '价格可直接手动修改，不会被系统覆盖。如需恢复参考价，请重新从模板载入。'
                else:
                    opts['description'] = '勾选"价格自动计算"时，系统按 animal_count 匹配阶梯折扣自动算。取消后可手动修改。'
                new_fieldsets.append((title, opts))
            else:
                new_fieldsets.append(fs)

        return new_fieldsets

    def pricing_mode_display(self, obj):
        if obj.template_item and obj.template_item.pricing_mode == 'fixed':
            return '🔵 固定报价模式 — 该行不涉及动物分组，跳过变量区，直接看金额'
        elif obj.template_item and obj.template_item.pricing_mode == 'animal_group':
            return '🟢 动物分组模式 — 请在变量区填写剂量组数/每组动物数/时间点'
        return '—'

class QuoteTemplateItemInline(TabularInline):
    model = QuoteTemplateItem; extra = 1
    fields = ('section_title', 'name', 'subtitle', 'reference_price', 'typical_duration', 'compliance_note', 'is_optional', 'sort_order')

class PricingTierInline(TabularInline):
    model = PricingTier; extra = 1
    fields = ('apply_to', 'min_qty', 'max_qty', 'discount_rate', 'sort_order')

class PaymentMilestoneInline(TabularInline):
    model = PaymentMilestone; extra = 1
    fields = ('name', 'percentage', 'amount', 'planned_date', 'actual_date', 'is_paid')
