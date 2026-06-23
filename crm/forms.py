"""自定义表单 — 根据定价模式动态显示/隐藏字段"""
from django import forms
from .models import QuoteLineItem


class QuoteLineItemForm(forms.ModelForm):
    """报价行表单：固定报价模式隐藏动物变量"""

    class Meta:
        model = QuoteLineItem
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        if instance and instance.pk:
            # 已有实例：从 template_item 判断定价模式
            tpl_item = instance.template_item
            is_fixed = tpl_item and tpl_item.pricing_mode == 'fixed'
        else:
            # 新实例（手动添加行）：默认显示全部字段
            is_fixed = False

        if is_fixed:
            # 固定报价模式：隐藏动物变量字段
            animal_fields = [
                'dose_groups', 'animals_per_group', 'animal_count',
                'timepoints', 'sample_count', 'study_duration_weeks',
                'species', 'is_glp',
            ]
            for field in animal_fields:
                if field in self.fields:
                    self.fields[field].widget = forms.HiddenInput()
