"""任务 API"""
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import Task
from ..serializers import TaskSerializer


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
