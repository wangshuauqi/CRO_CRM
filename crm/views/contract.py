"""合同 API"""
from rest_framework import viewsets
from ..models import Contract
from ..serializers import ContractSerializer


class ContractViewSet(viewsets.ModelViewSet):
    queryset = Contract.objects.select_related('account').prefetch_related('milestones').all()
    serializer_class = ContractSerializer
    filterset_fields = ['status', 'account']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(owner=self.request.user)
