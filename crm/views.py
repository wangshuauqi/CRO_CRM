from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    Account, AnimalCategory, BDActivity, CompetitorIntel, Contact, Contract,
    DrugTypeConfig, Opportunity, PricingConfig, Quote, QuoteTemplate,
    QuoteTemplateItem, Species, SpeciesInventory, Task,
)
from .serializers import (
    AccountSerializer, AnimalCategorySerializer, BDActivitySerializer,
    CompetitorIntelSerializer, ContactSerializer, ContractSerializer,
    DrugTypeConfigSerializer, OpportunitySerializer, PricingConfigSerializer,
    QuoteSerializer, QuoteTemplateItemSerializer, QuoteTemplateSerializer,
    SpeciesInventorySerializer, SpeciesSerializer, TaskSerializer,
)

class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.prefetch_related('contacts').all()
    serializer_class = AccountSerializer
    filterset_fields = ['tier', 'status', 'account_type', 'source_channel', 'bd_owner']
    search_fields = ['name', 'short_name', 'main_therapeutic_areas']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(bd_owner=self.request.user)

    @action(detail=True, methods=['get'])
    def activities(self, request, pk=None):
        return Response(BDActivitySerializer(
            self.get_object().activities.all().order_by('-activity_date')[:50], many=True
        ).data)

class ContactViewSet(viewsets.ModelViewSet):
    queryset = Contact.objects.select_related('account').all()
    serializer_class = ContactSerializer
    filterset_fields = ['role', 'account', 'is_key_decision_maker']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(account__bd_owner=self.request.user)

class BDActivityViewSet(viewsets.ModelViewSet):
    queryset = BDActivity.objects.select_related('account', 'created_by').all()
    serializer_class = BDActivitySerializer
    filterset_fields = ['activity_type', 'priority', 'created_by', 'activity_date']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(created_by=self.request.user)

class OpportunityViewSet(viewsets.ModelViewSet):
    queryset = Opportunity.objects.select_related('account', 'bd_owner').all()
    serializer_class = OpportunitySerializer
    filterset_fields = ['stage', 'priority', 'bd_owner']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(bd_owner=self.request.user)

    @action(detail=True, methods=['patch'])
    def update_stage(self, request, pk=None):
        """拖拽看板时更新商机阶段"""
        opp = self.get_object()
        new_stage = request.data.get('stage')
        if new_stage:
            opp.stage = new_stage
            opp.save(update_fields=['stage', 'updated_at'])
            return Response({'status': 'ok', 'stage': opp.get_stage_display()})
        return Response({'status': 'error', 'message': '缺少stage参数'}, status=400)

    @action(detail=True, methods=['patch'])
    def update_field(self, request, pk=None):
        """快捷更新商机字段（title/priority/estimated_value/probability等）"""
        opp = self.get_object()
        allowed = {'title', 'priority', 'probability', 'estimated_value',
                   'expected_close_date', 'bd_owner', 'is_public',
                   'drug_name', 'drug_modality', 'indication', 'needed_services',
                   'stage'}
        updates = {}
        for field, value in request.data.items():
            if field in allowed:
                updates[field] = value
        if not updates:
            return Response({'status': 'error', 'message': 'No valid fields'}, status=400)
        for field, value in updates.items():
            setattr(opp, field, value)
        opp.save(update_fields=list(updates) + ['updated_at'])
        return Response({'status': 'ok', 'updated': list(updates.keys())})

    @action(detail=True, methods=['get'])
    def activities(self, request, pk=None):
        """获取商机关联的近期活动"""
        opp = self.get_object()
        acts = BDActivity.objects.filter(opportunity=opp).select_related(
            'created_by').order_by('-activity_date')[:20]
        return Response(BDActivitySerializer(acts, many=True).data)

    @action(detail=True, methods=['post'])
    def add_activity(self, request, pk=None):
        """快捷创建关联活动"""
        opp = self.get_object()
        data = {**request.data, 'account': opp.account_id, 'opportunity': opp.id}
        serializer = BDActivitySerializer(data=data)
        if serializer.is_valid():
            serializer.save(created_by=request.user, account=opp.account, opportunity=opp)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    filterset_fields = ['status', 'priority', 'assigned_to', 'due_date']
    search_fields = ['title', 'description']

    def get_queryset(self):
        qs = Task.objects.select_related('assigned_to', 'account')
        if not self.request.user.is_superuser:
            qs = qs.filter(assigned_to=self.request.user)
        return qs

    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        task = self.get_object()
        # 只能更新自己的任务
        if not request.user.is_superuser and task.assigned_to != request.user:
            return Response({'status': 'error', 'message': '无权操作'}, status=403)
        new_status = request.data.get('status')
        if new_status:
            task.status = new_status
            if new_status == 'done':
                from django.utils import timezone
                task.completed_at = timezone.now()
            task.save(update_fields=['status', 'updated_at', 'completed_at'])
            return Response({'status': 'ok'})
        return Response({'status': 'error'}, status=400)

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

class ContractViewSet(viewsets.ModelViewSet):
    queryset = Contract.objects.select_related('account').prefetch_related('milestones').all()
    serializer_class = ContractSerializer
    filterset_fields = ['status', 'account']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(owner=self.request.user)
