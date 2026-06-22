"""BD 活动 API"""
from rest_framework import viewsets
from ..models import BDActivity
from ..serializers import BDActivitySerializer


class BDActivityViewSet(viewsets.ModelViewSet):
    queryset = BDActivity.objects.select_related('account', 'created_by').all()
    serializer_class = BDActivitySerializer
    filterset_fields = ['activity_type', 'priority', 'created_by', 'activity_date']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser: return qs
        return qs.filter(created_by=self.request.user)
