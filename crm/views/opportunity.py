"""商机 API"""
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import Opportunity, BDActivity
from ..serializers import OpportunitySerializer, BDActivitySerializer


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
