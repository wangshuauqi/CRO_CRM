"""报价管理 Admin (⑤ 报价) — 核心模块"""
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.urls import reverse, path
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import Quote, QuoteLineItem, QuoteTemplate, QuoteTemplateItem, Species


@admin.register(Quote)
class QuoteAdmin(ModelAdmin):
    list_display = ('quote_no', 'account_link', 'title_preview', 'status_badge',
                    'final_amount_display', 'prepared_by', 'requested_by', 'created_at')
    list_filter = ('status', 'prepared_by', 'requested_by')
    search_fields = ('quote_no', 'account__name', 'title', 'drug_name')
    ordering = ('-created_at',)
    inlines = []  # 延迟引用，在 __init__.py 中注入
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

            if quote.cloned_from:
                src = quote.cloned_from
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
        from ..export import export_quote_to_word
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
        existing_versions = [original.version]
        for clone in Quote.objects.filter(cloned_from=original):
            existing_versions.append(clone.version)
        new_version = max(existing_versions) + 1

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
        from ..export import export_quote_to_word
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
        all_species = Species.objects.filter(is_active=True).order_by('name')
        drug_modalities = list(QuoteTemplate.objects.filter(is_active=True)
            .values_list('drug_modality', flat=True).distinct().order_by('drug_modality'))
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
            item_ids = [int(x) for x in ids_str.split(',') if x.strip().isdigit()]
            items = QuoteTemplateItem.objects.filter(id__in=item_ids).select_related('template', 'study').order_by('template', 'sort_order')
            if items.exists():
                expanded_ids = set(item_ids)
                for item in items:
                    if item.is_package and item.study:
                        for cell in item.study.cells.all():
                            expanded_ids.add(cell.id)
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
