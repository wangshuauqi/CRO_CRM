"""报价 API（模板·定价·报价单）"""
from rest_framework import viewsets
from ..models import QuoteTemplate, QuoteTemplateItem, PricingConfig, Quote
from ..serializers import (
    QuoteTemplateSerializer, QuoteTemplateItemSerializer,
    PricingConfigSerializer, QuoteSerializer,
)


class QuoteTemplateViewSet(viewsets.ModelViewSet):
    queryset = QuoteTemplate.objects.filter(is_active=True)
    serializer_class = QuoteTemplateSerializer


class QuoteTemplateItemViewSet(viewsets.ModelViewSet):
    queryset = QuoteTemplateItem.objects.select_related('template').all()
    serializer_class = QuoteTemplateItemSerializer
    filterset_fields = ['template', 'template__category']


class PricingConfigViewSet(viewsets.ModelViewSet):
    queryset = PricingConfig.objects.select_related('template_item').prefetch_related('tiers').all()
    serializer_class = PricingConfigSerializer


class QuoteViewSet(viewsets.ModelViewSet):
    queryset = Quote.objects.select_related('account').prefetch_related('items').all()
    serializer_class = QuoteSerializer
    filterset_fields = ['status', 'account', 'prepared_by', 'requested_by']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(requested_by=self.request.user)
