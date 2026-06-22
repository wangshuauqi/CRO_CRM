"""客户·联系人 API"""
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import Account, Contact
from ..serializers import AccountSerializer, BDActivitySerializer, ContactSerializer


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
