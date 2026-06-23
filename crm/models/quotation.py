"""quotation"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .account import Account
from .opportunity import Opportunity
from .template import QuoteTemplate
from .template import QuoteTemplateItem
from .reference import Species
from .pricing import PricingConfig
from .pricing import PricingTier
from .template import Study


# ============================================================

class Quote(models.Model):
    """报价单"""

    class Status(models.TextChoices):
        DRAFT = 'draft', '草稿'
        INTERNAL_REVIEW = 'review', '内部审核'
        SUBMITTED = 'submitted', '已提交客户'
        NEGOTIATING = 'negotiating', '谈判中'
        ACCEPTED = 'accepted', '已接受'
        REJECTED = 'rejected', '已拒绝'
        EXPIRED = 'expired', '已过期'

    quote_no = models.CharField('编号', max_length=100, unique=True, blank=True, help_text='留空自动生成QTN-2026-001格式')
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='quotes', verbose_name='申办方')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='商机')
    status = models.CharField('状态', max_length=20, choices=Status, default=Status.DRAFT)
    title = models.CharField('方案名称', max_length=300)

    # 版本追溯
    version = models.IntegerField('版本号', default=1)
    cloned_from = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='clones', verbose_name='复制自')

    def save(self, *args, **kwargs):
        if not self.quote_no:
            from datetime import date
            today = date.today()
            count = Quote.objects.filter(created_at__date=today).count() + 1
            self.quote_no = 'QT-{}-{:03d}'.format(today.strftime('%Y%m%d'), count)
        # 版本号附加到编号（V1 也标注）
        import re
        base = re.sub(r'-V\d+$', '', self.quote_no)
        if not base.endswith(f'-V{self.version}'):
            self.quote_no = f'{base}-V{self.version}'
        super().save(*args, **kwargs)

    # 头部信息
    client_name = models.CharField('委托方', max_length=200, blank=True)
    client_contact = models.CharField('委托方联系人', max_length=50, blank=True)
    client_phone = models.CharField('委托方电话', max_length=30, blank=True)
    client_email = models.EmailField('委托方邮箱', blank=True)
    safe_contact = models.CharField('SAFE联系人', max_length=50, blank=True)
    safe_phone = models.CharField('SAFE电话', max_length=30, blank=True)
    safe_email = models.EmailField('SAFE邮箱', blank=True)
    quote_date = models.DateField('报价日期', null=True, blank=True)
    valid_until = models.DateField('有效期至', null=True, blank=True)
    drug_name = models.CharField('受试物', max_length=200, blank=True)
    drug_modality = models.CharField('药物类型', max_length=100, blank=True)
    reg_type = models.CharField('申报类型', max_length=100, blank=True)
    reg_stage = models.CharField('申报阶段', max_length=100, blank=True)

    # 汇总
    subtotal = models.DecimalField('小计(万元)', max_digits=15, decimal_places=2, default=0)
    discount_rate = models.DecimalField('折扣率(%)', max_digits=5, decimal_places=2, default=0)
    final_amount = models.DecimalField('最终报价(万元)', max_digits=15, decimal_places=2, default=0)
    optional_amount = models.DecimalField('选做项合计(万元)', max_digits=15, decimal_places=2, default=0)

    # 条款
    terms_notes = models.TextField('备注条款', blank=True, help_text='标准商务条款，可修改')

    # 角色协作
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
        related_name='requested_quotes', verbose_name='BD发起人')
    prepared_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
        related_name='prepared_quotes', verbose_name='报价组制单人')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
        related_name='approved_quotes', verbose_name='审批人')
    submitted_at = models.DateTimeField('提交日期', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '报价单'
        verbose_name_plural = '⑤ 报价管理'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.quote_no} — {self.account.short_name or self.account.name}'

    def recalculate(self):
        """重新计算汇总"""
        total = sum(item.price or 0 for item in self.items.all() if not item.is_optional)
        optional = sum(item.price or 0 for item in self.items.all() if item.is_optional)
        self.subtotal = total
        self.optional_amount = optional
        discount_rate = Decimal(str(self.discount_rate))
        self.final_amount = total * (Decimal('1') - discount_rate / Decimal('100'))
        self.save(update_fields=['subtotal', 'optional_amount', 'final_amount'])

    def fill_from_account(self):
        """从关联客户自动填充委托方信息"""
        if not self.account:
            return
        acc = self.account
        self.client_name = self.client_name or acc.name
        # 取第一个关键决策人或第一个联系人
        contact = acc.contacts.filter(is_key_decision_maker=True).first() or acc.contacts.first()
        if contact:
            self.client_contact = self.client_contact or contact.name
            self.client_phone = self.client_phone or contact.mobile
            self.client_email = self.client_email or contact.email
        self.save(update_fields=['client_name', 'client_contact', 'client_phone', 'client_email'])

    def load_from_template(self, template, item_ids=None):
        """从报价模板载入报价行（复制，不是关联）。item_ids可选，指定只载入选中的行"""
        existing_count = self.items.count()
        tpl_items = template.items.all().order_by('sort_order')
        if item_ids:
            tpl_items = tpl_items.filter(id__in=item_ids).order_by('sort_order')
        for i, tpl_item in enumerate(tpl_items):
            # 合并备注条款 + 合规标注到 notes
            combined_notes = tpl_item.compliance_note or ''
            if tpl_item.terms_note:
                combined_notes = f'{combined_notes}；{tpl_item.terms_note}' if combined_notes else tpl_item.terms_note

            # 从定价配置取默认变量
            defaults = {}
            try:
                config = tpl_item.pricing_config
                if config.default_variables:
                    defaults.update(config.default_variables)
            except Exception:
                pass

            # 如果模板有占位符，智能设置默认值；否则不设（静态文本不需要变量）
            has_vars = bool(tpl_item.content_template and '{' in tpl_item.content_template)
            if has_vars:
                defaults.setdefault('dose_groups', 4)
                defaults.setdefault('animals_per_group', 10)
                defaults.setdefault('study_duration_weeks', 4)
                # animal_count 和 sample_count 由 save() 自动计算

            item = QuoteLineItem.objects.create(
                quote=self,
                template_item=tpl_item,
                section_title=tpl_item.section_title,
                seq_number=existing_count + i + 1,
                name=tpl_item.name,
                content=tpl_item.content_template,
                content_auto_generated=has_vars,  # 有占位符才自动生成，静态文本不自动生成
                dose_groups=defaults.pop('dose_groups', None),
                animals_per_group=defaults.pop('animals_per_group', None),
                animal_count=0,  # 由 recalc_derived_variables 自动算
                sample_count=defaults.pop('sample_count', None),
                study_duration_weeks=defaults.pop('study_duration_weeks', None),
                is_glp=(tpl_item.compliance_note == 'GLP'),
                price=tpl_item.reference_price,
                price_auto_calculated=(tpl_item.pricing_mode != 'fixed'),  # 固定价模式允许手动调价
                duration=tpl_item.typical_duration,
                notes=combined_notes[:200],
                is_optional=tpl_item.is_optional,
                sort_order=existing_count + i + 1,
            )
            # 关联品系：从模板行的适用品系中取第一个
            first_species = tpl_item.applicable_species.first()
            if first_species:
                item.species = first_species

            # 应用剩余的定价配置变量
            for k, v in defaults.items():
                if hasattr(item, k) and getattr(item, k) is None:
                    setattr(item, k, v)

            # 触发自动计算
            item.recalc_derived_variables()
            item.content = item.render_content() if item.content_auto_generated else item.content
            item.price = item.calculate_price() if item.price_auto_calculated else item.price
            item.save()
        self.recalculate()


class QuoteLineItem(models.Model):
    """报价行 — 变量驱动文本自动生成，允许手动覆盖"""

    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='items', verbose_name='报价单')
    template_item = models.ForeignKey(QuoteTemplateItem, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='来源模板行')

    # 节
    section_title = models.CharField('节标题', max_length=200, blank=True)
    seq_number = models.IntegerField('序号', default=0)

    # === 结构化变量（用于定价计算） ===
    dose_groups = models.IntegerField('剂量组数', null=True, blank=True)
    animals_per_group = models.IntegerField('每组动物数', null=True, blank=True)
    animal_count = models.IntegerField('动物总数', null=True, blank=True)
    sample_count = models.IntegerField('样本总数', null=True, blank=True)
    timepoints = models.IntegerField('采血时间点数', null=True, blank=True,
        help_text='药前+药后共几个采血时间点。填了之后样本总数自动=动物总数×时间点数×2(雌雄)')
    study_duration_weeks = models.IntegerField('给药周期(周)', null=True, blank=True)
    is_glp = models.BooleanField('GLP', default=True)
    species = models.ForeignKey(Species, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='品系')

    # === 项目名称 ===
    name = models.CharField('项目名称', max_length=300, blank=True, help_text='模板载入时自动填充，手动添加时必填')

    # === 文本（从变量+模板渲染，也可手动覆盖） ===
    content = models.TextField('主要内容', blank=True)
    content_auto_generated = models.BooleanField('文本自动生成', default=True,
        help_text='True=从变量+模板自动渲染; False=手动改过，不再自动更新')

    # === 金额 ===
    use_cost_breakdown = models.BooleanField('成本明细模式', default=False,
        help_text='开启后展开逐项成本核算（数量×单价×因子），关闭则直接填总价（拍脑门）')
    animal_unit_cost = models.DecimalField('动物单价', max_digits=10, decimal_places=0, null=True, blank=True)
    animal_total = models.DecimalField('动物费小计', max_digits=15, decimal_places=2, default=0)
    price = models.DecimalField('报价(万元)', max_digits=12, decimal_places=2, null=True, blank=True,
        help_text='研究费+动物费的总和。成本明细模式下自动汇总，拍脑门模式下手动填写。')
    price_auto_calculated = models.BooleanField('价格自动计算', default=True,
        help_text='True=从阶梯定价计算; False=手动改过')
    internal_cost = models.DecimalField('内部成本(万元)', max_digits=12, decimal_places=2, null=True, blank=True)

    # === 其他 ===
    duration = models.CharField('时间(月)', max_length=50, blank=True)
    notes = models.CharField('说明', max_length=200, blank=True)
    is_optional = models.BooleanField('选做', default=False)
    is_animal_cost_line = models.BooleanField('动物费行', default=False, help_text='纯动物费行，不参与折扣')
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '报价行'
        verbose_name_plural = '报价行'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.seq_number}. {self.name}'

    def render_content(self):
        """从变量+模板渲染文本。有占位符则替换，无占位符保留原文（静态文本模板）。"""
        if not self.content_auto_generated:
            return self.content
        tmpl = self.template_item.content_template if self.template_item else ''
        if not tmpl:
            return self.content

        # 检测模板中是否有占位符变量
        has_placeholders = any(('{' + k + '}') in tmpl for k in [
            'dose_groups', 'animals_per_group', 'animal_count',
            'sample_count', 'study_duration_weeks'
        ])

        if not has_placeholders:
            # 静态文本模板：保留原文，不做替换也不自动生成
            return tmpl

        # 有占位符：执行变量替换
        vars_map = {
            'dose_groups': self.dose_groups or '?',
            'animals_per_group': self.animals_per_group or '?',
            'animal_count': self.animal_count or '?',
            'sample_count': self.sample_count or '?',
            'study_duration_weeks': self.study_duration_weeks or '?',
        }
        result = tmpl
        for key, val in vars_map.items():
            result = result.replace('{' + key + '}', str(val))
        return result

    def calculate_price(self):
        """根据定价模式计算价格：
        - 动物分组模式：按 animal_count 匹配阶梯折扣
        - 固定报价模式：直接使用参考价
        """
        if not self.price_auto_calculated or not self.template_item:
            return self.price

        # 固定报价模式：直接返回参考价，不走阶梯
        if self.template_item.pricing_mode == 'fixed':
            base = self.template_item.reference_price or Decimal('0')
            return base

        try:
            config = self.template_item.pricing_config
        except PricingConfig.DoesNotExist:
            return self.price

        # 动物分组模式：按数量匹配阶梯折扣
        qty = self.animal_count or self.sample_count or 0
        discount = Decimal('1.0')
        for tier in config.tiers.filter(apply_to='animal').order_by('-sort_order'):
            if qty >= tier.min_qty:
                discount = tier.discount_rate
                break

        base = self.template_item.reference_price or Decimal('0')
        animal_cost = self.animal_total or Decimal('0')
        price = base * discount + animal_cost  # 动物费不打折
        return price

    def recalc_derived_variables(self):
        """根据源变量自动计算衍生变量。被 save() 和 load_from_template() 调用。
        固定报价模式跳过动物计算。"""
        # 固定报价模式：不计算动物相关变量
        if self.template_item and self.template_item.pricing_mode == 'fixed':
            return False

        changed = False

        # 1. 动物总数 = 剂量组数 × 每组动物数（当两者都有值时自动算）
        if self.dose_groups and self.animals_per_group:
            derived = self.dose_groups * self.animals_per_group
            if self.animal_count != derived:
                self.animal_count = derived
                changed = True

        # 2. 动物费 = 数量 × 品系单价（不计折扣）
        if self.species and self.species.price_per_animal and self.animal_count:
            animal_fee = self.species.price_per_animal * self.animal_count
            if self.animal_total != animal_fee:
                self.animal_total = animal_fee
                changed = True

        # 3. 样本数 = 动物总数 × 时间点数 × 2(雌雄各半)
        #    如果模板内容中含"雌雄各半"或"雌雄"，且 timepoints 有值，自动算
        if self.timepoints and self.animal_count:
            ct = self.template_item.content_template if self.template_item else ''
            # 检测是否需要×2(雌雄)
            has_both_sexes = '雌雄各半' in ct or '雌雄' in ct
            multiplier = 2 if has_both_sexes else 1
            derived_sample = self.animal_count * self.timepoints * multiplier
            if self.sample_count != derived_sample:
                self.sample_count = derived_sample
                changed = True

        return changed

    def save(self, *args, **kwargs):
        # 自动计算衍生变量
        if self.content_auto_generated or self.price_auto_calculated:
            self.recalc_derived_variables()
        if self.content_auto_generated:
            self.content = self.render_content()
        if self.price_auto_calculated:
            self.price = self.calculate_price()
        super().save(*args, **kwargs)

# ============================================================

class CostBreakdownRow(models.Model):
    """
    成本明细行
    单项合计 = 基本数量 × 频次 × 单价(元)

    频次含义因工作内容不同：
    - 饲养: 频次 = 动物数 × 天数（动物·天）
    - 临床观察: 频次 = 观察总次数
    - 病理: 频次 = 组织数（每只动物检查的组织数）
    - 采血: 频次 = 采血总次数
    - TK检测: 频次 = 样本总数
    - 给药: 频次 = 给药次数
    """
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, null=True, blank=True,
        related_name='cost_breakdown', verbose_name='报价单（自动关联）')
    line_item = models.ForeignKey(QuoteLineItem, on_delete=models.CASCADE,
        related_name='cost_breakdown', verbose_name='报价行')

    category = models.CharField('分类', max_length=50, help_text='关键参数-主试验 / TK检测 / 交付物 / 管理利润 / 税费 / 高成本材料')
    work_item = models.CharField('工作内容', max_length=100, help_text='饲养/一般临床观察/病理/ELISA VEGF/中文总结报告...')
    quantity = models.DecimalField('基本数量', max_digits=10, decimal_places=0, default=1,
        help_text='动物只数/样本数/组数（如：18只猴、40只大鼠、504个样本）')
    frequency = models.DecimalField('频次', max_digits=10, decimal_places=2, default=1,
        help_text='天数/组织数/采血次数/给药次数/观察次数')
    unit_price = models.DecimalField('单价(元)', max_digits=12, decimal_places=2, default=0,
        help_text='日饲养费/组织单价/样本检测单价/采血单价')

    line_total = models.DecimalField('单项合计(元)', max_digits=15, decimal_places=2, default=0,
        help_text='= 基本数量 × 频次 × 单价，系统自动计算')

    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '成本明细行'
        verbose_name_plural = '成本明细行'
        ordering = ['sort_order']

    def save(self, *args, **kwargs):
        self.line_total = self.quantity * self.frequency * self.unit_price
        if self.line_item:
            self.quote = self.line_item.quote
        super().save(*args, **kwargs)
        if self.line_item:
            total = sum(row.line_total for row in self.line_item.cost_breakdown.all())
            self.line_item.price = total / Decimal('10000')
            self.line_item.save(update_fields=['price'])

    def __str__(self):
        return f'{self.category} > {self.work_item}: ¥{self.line_total:,.0f}'
