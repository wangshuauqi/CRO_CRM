"""template"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .reference import Species


# ============================================================

class QuoteTemplate(models.Model):
    """报价模板 — 对应真实Word模板文件"""

    class Category(models.TextChoices):
        GENERAL_TOX = 'general_tox', '一般毒理学'
        SAFETY_PHARM = 'safety_pharm', '安全药理学'
        GENETOX = 'genetox', '遗传毒理学'
        REPRO_TOX = 'repro_tox', '生殖毒理学'
        DMPK = 'dmpk', '药代动力学(DMPK)'
        BIOANALYSIS = 'bioanalysis', '生物分析'
        CLINICAL_BIO = 'clinical_bio', '临床生物样品检测'
        PHARMACOLOGY = 'pharmacology', '药理药效'
        REGULATORY = 'regulatory', '注册事务'

    name = models.CharField('模板名称', max_length=200, help_text='如:【小分子】【安评】')
    drug_modality = models.CharField('适用药物类型', max_length=100, help_text='小分子/生物制品/细胞基因治疗/通用')
    category = models.CharField('试验类型', max_length=20, choices=Category, default=Category.GENERAL_TOX)
    description = models.TextField('说明', blank=True)
    source_file = models.CharField('源文件', max_length=300, blank=True, help_text='对应的Word模板文件名')
    is_active = models.BooleanField('启用', default=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '报价模板'
        verbose_name_plural = '📂 报价模板库'
        ordering = ['category', 'sort_order']

    def __str__(self):
        return self.name


class Study(models.Model):
    """研究方案 — 一个完整的临床前研究（含多个 Word 单元格拆出的子项）"""

    class StudyType(models.TextChoices):
        TOX_SINGLE = 'tox_single', '单次给药毒性'
        TOX_REPEAT = 'tox_repeat', '重复给药毒性'
        DMPK = 'dmpk', '药代动力学(DMPK)'
        GENOTOX = 'genotox', '遗传毒性'
        SAFETY_PHARM = 'safety_pharm', '安全药理'
        REPRO_TOX = 'repro_tox', '生殖毒性'
        CARCINO = 'carcino', '致癌试验'
        BIOANALYSIS = 'bioanalysis', '生物分析'
        OTHER = 'other', '其他'

    name = models.CharField('研究方案名称', max_length=300, help_text='"大鼠28天重复给药毒性试验"')
    subtitle = models.CharField('规格描述', max_length=200, blank=True, help_text='"SD大鼠·经口灌胃·GLP·4组"')
    study_type = models.CharField('研究类型', max_length=30, choices=StudyType, default=StudyType.OTHER)
    drug_modality = models.CharField('药物类型', max_length=100, blank=True, help_text='化药/生物药/中药等')
    typical_duration = models.CharField('典型周期(月)', max_length=50, blank=True, help_text='"6-8"')
    notes = models.TextField('方案备注', blank=True, help_text='共享的备注条款，如货期、价格说明等')
    is_active = models.BooleanField('启用', default=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '研究方案'
        verbose_name_plural = '📋 研究方案'
        ordering = ['study_type', 'sort_order']

    def __str__(self):
        s = self.name
        if self.subtitle:
            s += f' — {self.subtitle}'
        return s


class QuoteTemplateItem(models.Model):
    """模板行 — 预配置的报价行。属于某个 Study 的一个 Word 单元格。"""

    template = models.ForeignKey(QuoteTemplate, on_delete=models.CASCADE, related_name='items', verbose_name='模板')
    study = models.ForeignKey(Study, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='cells', verbose_name='所属研究方案',
        help_text='同一个 Study 下的多个 Cell 对应 Word 中的多个单元格，载入时自动带入')
    section_title = models.CharField('所属节', max_length=200, help_text='"一、药代试验计划列表"')
    name = models.CharField('项目名称', max_length=300, help_text='"大鼠单次给药毒性试验"')
    subtitle = models.CharField('规格描述', max_length=200, blank=True,
        help_text='区分同名项目的关键信息，如"SD大鼠·经口灌胃·GLP"。列表中选择模板时显示。')
    cell_label = models.CharField('单元格标签', max_length=100, blank=True,
        help_text='Word单元格标识，如"试验设计"/"TK卫星组"/"生物样本分析及报告"。同一Study下不可重复。')

    # 文本模板（含占位符 {animal_count} {dose_groups} 等）
    content_template = models.TextField('主要内容模板', blank=True,
        help_text='包含【试验设计】【给药方式】【检测指标】等，用{变量名}作为占位符。无占位符则保留原文。')
    terms_note = models.TextField('备注条款', blank=True,
        help_text='商业条款/备注，如"动物价格以实际采购价格为准，货期45天"。独立于主要内容，导出时显示在备注列。')

    class PricingMode(models.TextChoices):
        ANIMAL_GROUP = 'animal_group', '🟢 动物分组模式'
        FIXED = 'fixed', '🔵 固定报价模式'

    # 定价模式
    pricing_mode = models.CharField('定价模式', max_length=20, choices=PricingMode,
        default=PricingMode.ANIMAL_GROUP,
        help_text='动物分组模式：需要填剂量组/动物数/时间点，走阶梯定价。固定报价模式：无动物分组，按参考价直接报价。')

    # 参考定价
    reference_price = models.DecimalField('参考报价(万元)', max_digits=12, decimal_places=1, null=True, blank=True)
    typical_duration = models.CharField('典型周期(月)', max_length=200, blank=True, help_text='"2-3"')
    compliance_note = models.CharField('合规标注', max_length=200, blank=True, help_text='GLP/Non-GLP')

    # 适用品系 — 从内容自动识别 + 手动调整
    applicable_species = models.ManyToManyField(Species, blank=True, verbose_name='适用品系',
        help_text='自动从内容识别，可手动修改。未关联品系 = 通用（所有品系适用）。')

    # 行属性
    is_package = models.BooleanField('套餐入口', default=False,
        help_text='勾选后，此行为套餐总目，载入时自动带入其 Study 下的所有 Cell')
    is_optional = models.BooleanField('选做', default=False)
    is_system_row = models.BooleanField('系统行', default=False,
        help_text='如"合计"行，不在模板选择页显示，载入报价后自动生成')
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '模板行'
        verbose_name_plural = '模板行'
        ordering = ['template', 'sort_order']

    def __str__(self):
        s = f'{self.template.name} > {self.name}'
        if self.subtitle:
            s += f' — {self.subtitle}'
        return s

    @property
    def content_summary(self):
        """内容摘要（取前80字），用于列表显示"""
        ct = self.content_template or ''
        return ct[:80] + ('…' if len(ct) > 80 else '')
