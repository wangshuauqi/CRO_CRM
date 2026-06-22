import json
from datetime import date, timedelta
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Sum, Q

from .models import (
    Account, BDActivity, CompetitorIntel, Contact, Contract,
    EmailMessage, Opportunity, Quote, Task, WeeklyReport,
)
from .ai_service import generate_account_brief, generate_weekly_summary, analyze_query, _call_ai


class AIAccountBriefView(APIView):
    def get(self, request, account_id):
        try:
            acc = Account.objects.prefetch_related('contacts', 'opportunities').get(pk=account_id)
        except Account.DoesNotExist:
            return Response({'error': 'not found'}, status=404)
        contacts = ', '.join(f'{c.name}({c.get_role_display()})' for c in acc.contacts.all()[:5])
        opps = ', '.join(f'{o.title}({o.get_stage_display()},est{o.estimated_value or "?"})' for o in acc.opportunities.exclude(stage__in=['won','lost'])[:3])
        competitors = ', '.join(f'{c.competitor_name}' for c in acc.competitor_intel.all()[:3])
        latest = BDActivity.objects.filter(account=acc).order_by('-activity_date').first()
        emails = ', '.join(f'[{e.get_direction_display()}]{e.subject[:40]}' for e in acc.emails.all().order_by('-sent_at')[:3])
        data = {
            'name': acc.name, 'account_type': acc.get_account_type_display(),
            'tier': acc.get_tier_display(), 'status': acc.get_status_display(),
            'pipeline_scale': acc.pipeline_scale or '?',
            'therapeutic_areas': acc.main_therapeutic_areas or '?',
            'drug_modality': acc.drug_modality_focus or '?',
            'total_contract_value': str(acc.total_contract_value),
            'active_projects': acc.active_project_count,
            'last_activity': f'{latest.activity_date} {latest.title[:50]}' if latest else 'none',
            'opportunities': opps or 'none', 'contacts': contacts or 'none',
            'competitors': competitors or 'none', 'recent_emails': emails or 'none',
        }
        return Response({'brief': generate_account_brief(data), 'account': acc.name})


class AIWeeklySummaryView(APIView):
    def get(self, request):
        today = date.today(); ws = today - timedelta(days=today.weekday())
        acts = BDActivity.objects.filter(activity_date__gte=ws)
        by_user = list(acts.values('created_by__username').annotate(
            total=Count('id'), visits=Count('id', filter=Q(activity_type='visit')),
            calls=Count('id', filter=Q(activity_type='phone')),
        ).order_by('-total'))
        data = {
            'week': f'{ws} ~ {today}', 'total_activities': acts.count(),
            'new_opportunities': Opportunity.objects.filter(created_at__date__gte=ws).count(),
            'won_opportunities': Opportunity.objects.filter(stage='won', closed_at__date__gte=ws).count(),
            'at_risk': Opportunity.objects.filter(health='at_risk').exclude(stage__in=['won','lost']).count(),
            'stalled': Opportunity.objects.filter(health='stalled').exclude(stage__in=['won','lost']).count(),
            'new_quotes': Quote.objects.filter(created_at__date__gte=ws).count(), 'by_user': by_user,
        }
        return Response({'summary': generate_weekly_summary(data), 'stats': data})


class AIAnalysisView(APIView):
    def post(self, request):
        q = request.data.get('question', '')
        if not q: return Response({'error': 'empty'}, status=400)
        today = date.today()
        ctx = {
            'date': str(today), 'total_accounts': Account.objects.count(),
            'active_opps': Opportunity.objects.exclude(stage__in=['won','lost']).count(),
            'pipeline_value': str(Opportunity.objects.exclude(stage__in=['won','lost']).aggregate(t=Sum('estimated_value'))['t'] or 0),
            'won_month': Opportunity.objects.filter(stage='won', closed_at__date__gte=today.replace(day=1)).count(),
            'receivable': str(Contract.objects.filter(status='executing').aggregate(t=Sum('total_value')-Sum('total_received'))['t'] or 0),
            'pending_tasks': Task.objects.filter(status='todo').count(),
            'by_source': list(Account.objects.values('source_channel').annotate(c=Count('id')).order_by('-c')[:5]),
            'by_region': list(Account.objects.exclude(region__isnull=True).values('region__name').annotate(c=Count('id')).order_by('-c')[:5]),
        }
        return Response({'question': q, 'answer': analyze_query(q, ctx)})


class SaveWeeklyReportView(APIView):
    def post(self, request):
        text = request.data.get('content', '')
        if not text: return Response({'error': 'empty'}, status=400)
        rpt = WeeklyReport.objects.create(week_start=str(date.today()), week_end=str(date.today()),
            content=text, ai_generated=True, created_by=request.user)
        return Response({'status': 'ok', 'id': rpt.id})


class AIChatView(APIView):
    def post(self, request):
        question = request.data.get('question', '')
        ctx = request.data.get('context', '')
        page = request.data.get('page', '')
        if not question: return Response({'error': 'empty'}, status=400)
        today = date.today(); ws = today - timedelta(days=today.weekday())
        sys_ctx = {
            'total_accounts': Account.objects.count(),
            'active_opps': Opportunity.objects.exclude(stage__in=['won','lost']).count(),
            'at_risk': Opportunity.objects.filter(health='at_risk').count(),
            'week_activities': BDActivity.objects.filter(activity_date__gte=ws).count(),
            'pending_tasks': Task.objects.filter(status='todo').count(),
            'receivable': str(Contract.objects.filter(status='executing').aggregate(t=Sum('total_value')-Sum('total_received'))['t'] or 0),
            'current_page': page,
        }
        system = f"System data: {json.dumps(sys_ctx, ensure_ascii=False)}\nRecent: {ctx}\nPage: {page}"
        return Response({'answer': _call_ai(system, question, temperature=0.3)})
