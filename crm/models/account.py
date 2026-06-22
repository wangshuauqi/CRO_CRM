"""account"""
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal

from .reference import Region


# ============================================================

class Account(models.Model):
    """申办方"""

    class Type(models.TextChoices):
        PHARMA = 'pharma', '制药企业'
        BIOTECH = 'biotech', '生物科技/初创'
        ACADEMIC = 'academic', '科研院所/高校'
        HOSPITAL = 'hospital', '医院/临床机构'
        GOV = 'gov', '政府/事业单位'
        MED_DEVICE = 'device', '医疗器械'
        OTHER = 'other', '其他'

    class Tier(models.TextChoices):
        STRATEGIC = 'S', '战略'
        KEY = 'A', '重点'
        GROWING = 'B', '成长'
        NEW = 'C', '新开发'

    class Status(models.TextChoices):
        ACTIVE = 'active', '合作中'
        PIPELINE = 'pipeline', '在谈'
        DORMANT = 'dormant', '休眠'
        LOST = 'lost', '流失'

    name = models.CharField('公司名称', max_length=200)
    short_name = models.CharField('简称', max_length=100, blank=True)
    account_type = models.CharField('企业类型', max_length=20, choices=Type, default=Type.PHARMA)
    tier = models.CharField('客户分级', max_length=1, choices=Tier, default=Tier.NEW)
    status = models.CharField('合作状态', max_length=20, choices=Status, default=Status.PIPELINE)

    # 药企画像
    pipeline_scale = models.CharField('研发管线规模', max_length=100, blank=True)
    main_therapeutic_areas = models.CharField('主要治疗领域', max_length=500, blank=True)
    drug_modality_focus = models.CharField('药物类型偏好', max_length=300, blank=True)
    has_ind_approval = models.BooleanField('有IND批件', default=False)

    # 工商信息（企查查API填充）
    credit_code = models.CharField('统一社会信用代码', max_length=50, blank=True)
    registered_capital = models.CharField('注册资本', max_length=50, blank=True)
    province = models.CharField('省份', max_length=50, blank=True)
    city = models.CharField('城市', max_length=50, blank=True)
    address = models.TextField('地址', blank=True)
    website = models.URLField('官网', blank=True)

    # 获客来源
    class SourceChannel(models.TextChoices):
        CONFERENCE = 'conference', '行业会议/展会'
        REFERRAL = 'referral', '客户/同行转介绍'
        WEBSITE = 'website', '官网咨询/留言'
        INBOUND = 'inbound', '客户主动联系'
        COLD_CALL = 'cold_call', 'BD主动开发'
        JOURNAL = 'journal', '学术期刊/论文'
        PLATFORM = 'platform', '第三方平台'
        OTHER = 'other', '其他'

    source_channel = models.CharField('获客渠道', max_length=20, choices=SourceChannel, blank=True)
    source_detail = models.CharField('来源详情', max_length=200, blank=True)

    # 分区
    region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='所属区域', related_name='accounts')

    # BD归属
    bd_owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
        verbose_name='BD负责人', related_name='owned_accounts')
    # 以下两个字段由 BDActivity 保存时自动更新
    last_activity_date = models.DateField('最近活动', null=True, blank=True)
    next_activity_date = models.DateTimeField('下次跟进', null=True, blank=True)

    # 统计
    total_contract_value = models.DecimalField('累计合同额', max_digits=15, decimal_places=2, default=0)
    active_project_count = models.IntegerField('进行中项目', default=0)
    remark = models.TextField('备注', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '申办方'
        verbose_name_plural = '① 客户管理'
        ordering = ['-updated_at']

    def __str__(self):
        return f'{self.name}'


class Contact(models.Model):
    """联系人"""
    class Role(models.TextChoices):
        DECISION_MAKER = 'dm', '决策层'
        PROJECT_LEAD = 'pm', '项目负责人'
        SCIENTIST = 'sci', '科学家/医学顾问'
        PURCHASING = 'pur', '采购/外包管理'
        LEGAL = 'legal', '法务'
        FINANCE = 'fin', '财务'

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='contacts', verbose_name='申办方')
    name = models.CharField('姓名', max_length=50)
    title = models.CharField('职位', max_length=100, blank=True)
    department = models.CharField('部门', max_length=100, blank=True)
    role = models.CharField('角色', max_length=20, choices=Role, default=Role.PROJECT_LEAD)
    mobile = models.CharField('手机', max_length=20, blank=True)
    email = models.EmailField('邮箱', blank=True)
    wechat = models.CharField('微信', max_length=50, blank=True)
    is_key_decision_maker = models.BooleanField('关键决策人', default=False)
    influence_level = models.IntegerField('影响力(1-5)', default=3, choices=[(i,str(i)) for i in range(1,6)])
    communication_preference = models.CharField('沟通偏好', max_length=50, blank=True)
    personal_notes = models.TextField('个人备忘', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '联系人'
        verbose_name_plural = '联系人'

    def __str__(self):
        return f'{self.name} — {self.account.name}'
