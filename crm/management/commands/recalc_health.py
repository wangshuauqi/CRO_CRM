from django.core.management.base import BaseCommand
from crm.models import calculate_opportunity_health, Opportunity


class Command(BaseCommand):
    help = '重新计算所有活跃商机的健康度'

    def handle(self, *args, **options):
        opps = Opportunity.objects.exclude(stage__in=['won', 'lost'])
        total = opps.count()
        calculate_opportunity_health(opps)
        self.stdout.write(self.style.SUCCESS(f'已更新 {total} 个商机的健康度'))
