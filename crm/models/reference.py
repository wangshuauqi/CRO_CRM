"""reference"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal



# ============================================================

class AnimalCategory(models.Model):
    """动物大类 — BD 报价时选择的维度"""
    name = models.CharField('大类名称', max_length=50, help_text='犬/小动物/兔/猴/小型猪')
    icon = models.CharField('图标', max_length=10, default='🐭')
    is_active = models.BooleanField('启用', default=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '动物大类'
        verbose_name_plural = '🐾 动物大类'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.icon} {self.name}'


class Species(models.Model):
    """动物品系 — BD 报价层级，关联大类"""
    category = models.ForeignKey(AnimalCategory, on_delete=models.PROTECT, related_name='species', verbose_name='动物大类')
    name = models.CharField('品系名称', max_length=100, help_text='犬/大鼠/IVC大鼠/小鼠/仓鼠/豚鼠/兔/SPF兔/猴/小型猪')
    icon = models.CharField('图标', max_length=10, default='🐭')
    price_per_animal = models.DecimalField('动物单价(万元/只)', max_digits=10, decimal_places=4, default=0,
        help_text='每只动物市场参考价，用于自动计算动物费 = 数量 × 单价')
    is_active = models.BooleanField('启用', default=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '动物品系'
        verbose_name_plural = '🐾 动物品系（报价用）'
        ordering = ['category', 'sort_order']

    def __str__(self):
        return f'{self.icon} {self.name} (¥{self.price_per_animal}万/只)'


class SpeciesInventory(models.Model):
    """存货名称 — 财务/成本核算维度，关联到品系"""
    species = models.ForeignKey(Species, on_delete=models.CASCADE, related_name='inventory_items', verbose_name='所属品系')
    name = models.CharField('存货名称', max_length=200, help_text='普通级比格犬/SD大鼠SPF/KM小鼠SPF...')
    remarks = models.CharField('备注', max_length=200, blank=True)
    is_active = models.BooleanField('启用', default=True)

    class Meta:
        verbose_name = '存货名称'
        verbose_name_plural = '📦 存货名称（财务成本核算）'
        ordering = ['species', 'name']

    def __str__(self):
        return f'{self.name} ({self.species.name})'


class DrugTypeConfig(models.Model):
    """药物类型及建议溢价"""
    name = models.CharField('药物类型', max_length=100, help_text='小分子化药/单克隆抗体/ADC/CAR-T...')
    suggested_multiplier = models.DecimalField('建议溢价系数', max_digits=3, decimal_places=1, default=1.0,
        help_text='仅作为BD报价时的参考建议，不强制应用')
    description = models.TextField('说明', blank=True)
    is_active = models.BooleanField('启用', default=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = '药物类型'
        verbose_name_plural = '💊 药物类型参考'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.name} (×{self.suggested_multiplier})'

# ============================================================

class Region(models.Model):
    """BD分区"""
    name = models.CharField('区域名称', max_length=50, unique=True, help_text='华东/华北/华南/华中/西部/海外')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='大区负责人', related_name='managed_regions')
    description = models.CharField('覆盖范围', max_length=200, blank=True, help_text='上海/江苏/浙江/安徽')
    is_active = models.BooleanField('启用', default=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        verbose_name = 'BD分区'
        verbose_name_plural = '🌍 BD分区'
        ordering = ['sort_order']

    def __str__(self):
        return self.name


def get_default_region():
    """默认区域"""
    region, _ = Region.objects.get_or_create(name='华东', defaults={'description': '上海/江苏/浙江/安徽'})
    return region.pk
