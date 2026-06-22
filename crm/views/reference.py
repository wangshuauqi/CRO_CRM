"""配置数据 API（竞品·品系·药物类型）"""
from rest_framework import viewsets
from ..models import CompetitorIntel, AnimalCategory, Species, SpeciesInventory, DrugTypeConfig
from ..serializers import (
    CompetitorIntelSerializer, AnimalCategorySerializer, SpeciesSerializer,
    SpeciesInventorySerializer, DrugTypeConfigSerializer,
)


class CompetitorIntelViewSet(viewsets.ModelViewSet):
    queryset = CompetitorIntel.objects.select_related('account').all()
    serializer_class = CompetitorIntelSerializer
    filterset_fields = ['discovered_stage', 'competitor_type', 'result']


class AnimalCategoryViewSet(viewsets.ModelViewSet):
    queryset = AnimalCategory.objects.all()
    serializer_class = AnimalCategorySerializer


class SpeciesViewSet(viewsets.ModelViewSet):
    queryset = Species.objects.filter(is_active=True).select_related('category')
    serializer_class = SpeciesSerializer
    filterset_fields = ['category', 'is_active']


class SpeciesInventoryViewSet(viewsets.ModelViewSet):
    queryset = SpeciesInventory.objects.filter(is_active=True).select_related('species__category')
    serializer_class = SpeciesInventorySerializer
    filterset_fields = ['species', 'species__category', 'is_active']
    search_fields = ['name', 'species__name']


class DrugTypeConfigViewSet(viewsets.ModelViewSet):
    queryset = DrugTypeConfig.objects.filter(is_active=True)
    serializer_class = DrugTypeConfigSerializer
