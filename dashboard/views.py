"""
数据看板 v5 — BD活动/获客/商机漏斗/报价/回款 + 可视化页面
"""
from datetime import date, timedelta
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from crm.models import Region
from django.db.models import Count, Sum, Q, Avg
from django.db.models.functions import TruncMonth
from rest_framework.response import Response
from rest_framework.views import APIView

from crm.models import (
    Account, BDActivity, CompetitorIntel, Contract, Opportunity, Quote, Task,
)


def _filter_by_user(queryset, request, owner_field='bd_owner'):
    """非管理员只看自己的数据"""
    if request.user.is_superuser:
        return queryset
    return queryset.filter(**{owner_field: request.user})


def _filter_by_region(queryset, request, account_field='account'):
    """按区域筛选。account_field 为 Account 自身时传 'self'"""
    region_id = request.GET.get('region', 'all')
    if region_id == 'all':
        return queryset
    if account_field == 'self':
        return queryset.filter(region_id=region_id)
    return queryset.filter(**{f'{account_field}__region_id': region_id})


class SummaryView(APIView):
    """首页概览"""
    def get(self, request):
        today = date.today(); month_start = today.replace(day=1)
        week_start = today - timedelta(days=today.weekday())

        def _uf(qs, field='bd_owner'):
            return _filter_by_user(qs, request, field)
        def _rf(qs, account_field='account'):
            return _filter_by_region(qs, request, account_field)

        return Response({
            'bd_activities': {
                'today': _rf(_uf(BDActivity.objects.filter(activity_date=today), 'created_by')).count(),
                'this_week': _rf(_uf(BDActivity.objects.filter(activity_date__gte=week_start), 'created_by')).count(),
                'this_month': _rf(_uf(BDActivity.objects.filter(activity_date__gte=month_start), 'created_by')).count(),
            },
            'accounts': {
                'total': _rf(_uf(Account.objects), 'self').count(),
                'new_this_month': _rf(_uf(Account.objects.filter(created_at__date__gte=month_start)), 'self').count(),
            },
            'opportunities': {
                'active': _rf(_uf(Opportunity.objects.exclude(stage__in=['won','lost']))).count(),
                'pipeline_value': float(_rf(_uf(Opportunity.objects.exclude(stage__in=['won','lost'])))
                    .aggregate(t=Sum('estimated_value'))['t'] or 0),
                'won_this_month': _rf(_uf(Opportunity.objects.filter(stage='won', closed_at__date__gte=month_start))).count(),
            },
            'quotes': {
                'submitted_this_month': _rf(_uf(Quote.objects.filter(submitted_at__date__gte=month_start), 'requested_by')).count(),
                'accepted_this_month': _rf(_uf(Quote.objects.filter(status='accepted', updated_at__date__gte=month_start), 'requested_by')).count(),
            },
            'receivable': float(_rf(_uf(Contract.objects.filter(status='executing'), 'owner'))
                .aggregate(t=Sum('total_value')-Sum('total_received'))['t'] or 0),
            'tasks': {
                'todo': _rf(_uf(Task.objects.filter(status='todo'), 'assigned_to')).count(),
                'overdue': _rf(_uf(Task.objects.filter(status='todo', due_date__lt=today), 'assigned_to')).count(),
                'in_progress': _rf(_uf(Task.objects.filter(status='in_progress'), 'assigned_to')).count(),
            },
        })


class BDActivitySummaryView(APIView):
    """BD活跃度"""
    def get(self, request):
        today = date.today(); week_start = today - timedelta(days=today.weekday())

        base_acts = _filter_by_region(_filter_by_user(BDActivity.objects, request, 'created_by'), request)
        bd_stats = (base_acts.filter(activity_date__gte=week_start)
            .values('created_by__username').annotate(
                total=Count('id'),
                visits=Count('id', filter=Q(activity_type='visit')),
                calls=Count('id', filter=Q(activity_type='phone')),
            ).order_by('-total'))

        overdue = (base_acts.filter(
            next_activity_date__date__lte=today, next_activity_date__isnull=False)
            .select_related('account','created_by')
            .values('id','title','next_activity_date','account__name','created_by__username')
            .order_by('next_activity_date')[:20])

        return Response({
            'bd_weekly_stats': list(bd_stats),
            'overdue_followups': list(overdue),
        })


class LeadSourceView(APIView):
    """获客渠道分析"""
    def get(self, request):
        base = _filter_by_region(_filter_by_user(Account.objects, request), request, 'self')
        by_source = (base.values('source_channel').annotate(
            total=Count('id'), active=Count('id', filter=Q(status='active')),
        ).order_by('-total'))

        by_source_revenue = (base.filter(contracts__status='executing')
            .values('source_channel').annotate(
                total_revenue=Sum('contracts__total_value'), contract_count=Count('contracts'),
            ).order_by('-total_revenue'))

        six_mo_ago = date.today() - timedelta(days=180)
        monthly = (base.filter(created_at__date__gte=six_mo_ago)
            .annotate(month=TruncMonth('created_at')).values('month')
            .annotate(count=Count('id')).order_by('month'))

        return Response({
            'by_source': list(by_source),
            'by_source_revenue': list(by_source_revenue),
            'monthly_new': list(monthly),
        })


class OpportunityFunnelView(APIView):
    """商机漏斗"""
    def get(self, request):
        base = _filter_by_region(_filter_by_user(Opportunity.objects, request), request)
        stages = ['initial','needs','solution','quoted','negotiation','contract','won']
        labels = {'initial':'初步接触','needs':'需求评估','solution':'方案设计',
                  'quoted':'已报价','negotiation':'谈判','contract':'待签约','won':'赢单'}
        counts = dict(base.values('stage').annotate(c=Count('id')).values_list('stage','c'))
        values = dict(base.values('stage').annotate(t=Sum('estimated_value')).values_list('stage','t'))
        funnel = [{'stage':s, 'label':labels.get(s,s), 'count':counts.get(s,0),
                   'total_value':float(values.get(s) or 0)} for s in stages]
        return Response({'funnel': funnel})


class QuoteAnalysisView(APIView):
    """报价分析"""
    def get(self, request):
        base = _filter_by_region(_filter_by_user(Quote.objects, request, 'requested_by'), request)
        submitted = base.exclude(status='draft').count()
        accepted = base.filter(status='accepted').count()

        six_mo_ago = date.today() - timedelta(days=180)
        monthly = (base.filter(created_at__date__gte=six_mo_ago)
            .annotate(month=TruncMonth('created_at')).values('month').annotate(
                total=Count('id'), accepted=Count('id', filter=Q(status='accepted')),
                amount=Sum('final_amount'),
            ).order_by('month'))

        return Response({
            'conversion_rate': round(accepted/submitted*100,1) if submitted else 0,
            'monthly_trend': list(monthly),
        })


class CalendarEventsView(APIView):
    """BD活动日历事件"""
    def get(self, request):
        base = _filter_by_region(_filter_by_user(BDActivity.objects, request, 'created_by'), request)
        activities = base.select_related('account', 'created_by').filter(
            activity_date__isnull=False
        ).order_by('-activity_date')[:200]

        events = []
        for a in activities:
            events.append({
                'id': a.id,
                'title': f'{a.get_activity_type_display()}: {a.account.name}',
                'start': str(a.activity_date),
                'url': f'/admin/crm/bdactivity/{a.id}/change/',
                'backgroundColor': {
                    'visit': '#2980B9', 'phone': '#27AE60', 'online': '#8E44AD',
                    'conference': '#E67E22', 'lab_tour': '#16A085', 'proposal': '#F39C12',
                    'negotiation': '#E74C3C', 'dinner': '#D35400', 'followup': '#3498DB',
                    'internal': '#95A5A6', 'other': '#7F8C8D',
                }.get(a.activity_type, '#2980B9'),
                'extendedProps': {
                    'account': a.account.name,
                    'type': a.get_activity_type_display(),
                    'bd': a.created_by.get_full_name() or a.created_by.username,
                }
            })

            # 如果有下次跟进时间，也作为一个事件
            if a.next_activity_date:
                events.append({
                    'id': f'{a.id}-next',
                    'title': f'📌 跟进: {a.account.name}',
                    'start': a.next_activity_date.strftime('%Y-%m-%dT%H:%M'),
                    'url': f'/admin/crm/bdactivity/{a.id}/change/',
                    'backgroundColor': '#F39C12',
                    'extendedProps': {
                        'account': a.account.name,
                        'type': '下次跟进',
                        'bd': a.created_by.get_full_name() or a.created_by.username,
                    }
                })

        return Response({'events': events})


class WeeklyReportView(APIView):
    """BD 周报自动汇总"""
    def get(self, request):
        from datetime import date, timedelta
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        base_acts = _filter_by_region(_filter_by_user(BDActivity.objects, request, 'created_by'), request)
        activities = base_acts.filter(activity_date__gte=week_start)
        by_user = activities.values('created_by__username').annotate(
            total=Count('id'),
            visits=Count('id', filter=Q(activity_type='visit')),
            calls=Count('id', filter=Q(activity_type='phone')),
            proposals=Count('id', filter=Q(activity_type='proposal')),
            conferences=Count('id', filter=Q(activity_type='conference')),
        ).order_by('-total')

        base_opps = _filter_by_region(_filter_by_user(Opportunity.objects, request), request)
        new_opps = base_opps.filter(created_at__date__gte=week_start).count()
        won_opps = base_opps.filter(stage='won', closed_at__date__gte=week_start).count()
        at_risk = base_opps.filter(health='at_risk').exclude(stage__in=['won','lost']).count()
        stalled = base_opps.filter(health='stalled').exclude(stage__in=['won','lost']).count()

        new_quotes = _filter_by_region(_filter_by_user(Quote.objects, request, 'requested_by'), request).filter(created_at__date__gte=week_start).count()

        return Response({
            'week': f'{week_start} ~ {today}',
            'by_user': list(by_user),
            'summary': {
                'total_activities': activities.count(),
                'new_opportunities': new_opps,
                'won_opportunities': won_opps,
                'new_quotes': new_quotes,
                'at_risk_opportunities': at_risk,
                'stalled_opportunities': stalled,
            }
        })

class CollectionView(APIView):
    """回款状态"""
    def get(self, request):
        contracts = _filter_by_region(_filter_by_user(
            Contract.objects.filter(status__in=['executing','completed']).select_related('account'),
            request, 'owner'
        ), request)
        total_value = sum(c.total_value for c in contracts)
        total_received = sum(c.total_received for c in contracts)

        overdue = []
        for c in contracts:
            for m in c.milestones.filter(is_paid=False, planned_date__lt=date.today()):
                overdue.append({'contract_no':c.contract_no, 'account':c.account.name,
                    'milestone':m.name, 'amount':float(m.amount),
                    'planned_date':m.planned_date.isoformat(),
                    'days_overdue':(date.today()-m.planned_date).days})

        return Response({
            'total_value': float(total_value), 'total_received': float(total_received),
            'total_pending': float(total_value-total_received),
            'collection_rate': round(total_received/total_value*100,1) if total_value else 0,
            'overdue_milestones': overdue,
        })


@staff_member_required
def dashboard_index(request):
    """可视化看板页面"""
    region_id = request.GET.get('region', 'all')
    regions = Region.objects.filter(is_active=True)
    selected_region = None
    if region_id != 'all':
        try:
            selected_region = Region.objects.get(pk=region_id)
        except Region.DoesNotExist:
            pass

    return render(request, 'dashboard/index.html', {
        'regions': regions,
        'selected_region': selected_region,
        'title': 'CRO CRM 数据看板',
        'site_title': 'CRO CRM',
        'has_permission': True,
    })


@staff_member_required
def ai_center(request):
    """AI 智能体中心"""
    return render(request, 'dashboard/ai.html', {
        'title': 'AI 智能体', 'has_permission': True,
    })

@staff_member_required
def weekly_report(request):
    """BD 周报页面"""
    return render(request, 'dashboard/weekly.html', {
        'title': 'BD 周报', 'has_permission': True,
    })

@staff_member_required
def calendar_view(request):
    """BD 活动日历"""
    region_id = request.GET.get('region', 'all')
    regions = Region.objects.filter(is_active=True)
    return render(request, 'dashboard/calendar.html', {
        'regions': regions,
        'title': 'BD 活动日历',
        'has_permission': True,
    })


class WorkspaceDataView(APIView):
    """BD工作台聚合数据 — 看板 + 今日任务 + 近期跟进 + 日历事件"""

    def get(self, request):
        today = date.today()
        region_id = request.GET.get('region', 'all')

        # BD只看自己的数据；管理员/大区总监看全部
        user = request.user
        if user.is_superuser:
            opportunities = Opportunity.objects.select_related('account', 'bd_owner').exclude(
                stage__in=['won', 'lost']
            ).order_by('-priority', '-updated_at')
        else:
            opportunities = Opportunity.objects.select_related('account', 'bd_owner').filter(
                bd_owner=user
            ).exclude(stage__in=['won', 'lost']).order_by('-priority', '-updated_at')

        if region_id != 'all':
            opportunities = opportunities.filter(account__region_id=region_id)

        stages = ['initial', 'needs', 'solution', 'quoted', 'negotiation', 'contract']
        kanban = {s: [] for s in stages}
        for opp in opportunities:
            if opp.stage in kanban:
                kanban[opp.stage].append({
                    'id': opp.id,
                    'title': opp.title,
                    'account_name': opp.account.short_name or opp.account.name,
                    'account_id': opp.account_id,
                    'priority': opp.priority,
                    'health': opp.health,
                    'estimated_value': float(opp.estimated_value) if opp.estimated_value else None,
                    'probability': opp.probability,
                    'bd_owner_name': opp.bd_owner.get_full_name() or opp.bd_owner.username if opp.bd_owner else '',
                    'expected_close_date': str(opp.expected_close_date) if opp.expected_close_date else None,
                    'updated_at': str(opp.updated_at.date()),
                })

        # 今日任务
        tasks_qs = Task.objects.filter(
            assigned_to=request.user, status__in=['todo', 'in_progress']
        ).select_related('account').order_by('due_date')[:10]
        today_tasks = [{
            'id': t.id, 'title': t.title, 'status': t.status, 'priority': t.priority,
            'due_date': str(t.due_date) if t.due_date else None,
            'account_name': t.account.name if t.account else '',
            'account_id': t.account_id,
        } for t in tasks_qs]

        # 近期跟进（按 next_activity_date 升序）
        upcoming = BDActivity.objects.filter(
            created_by=request.user, next_activity_date__isnull=False,
            next_activity_date__date__gte=today
        ).select_related('account').order_by('next_activity_date')[:10]
        upcoming_activities = [{
            'id': a.id, 'title': a.title, 'activity_type': a.activity_type,
            'next_activity_date': str(a.next_activity_date),
            'account_name': a.account.name,
        } for a in upcoming]

        # 本周活动日历
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        week_acts = BDActivity.objects.filter(
            activity_date__gte=week_start, activity_date__lte=week_end
        ).select_related('account', 'created_by').order_by('activity_date')[:100]
        events = []
        colors = {
            'visit': '#2980B9', 'phone': '#27AE60', 'online': '#8E44AD',
            'conference': '#E67E22', 'lab_tour': '#16A085', 'proposal': '#F39C12',
            'negotiation': '#E74C3C', 'dinner': '#D35400', 'followup': '#3498DB',
            'internal': '#95A5A6', 'other': '#7F8C8D',
        }
        for a in week_acts:
            events.append({
                'id': a.id, 'title': f'{a.get_activity_type_display()}: {a.account.name}',
                'start': str(a.activity_date), 'activity_type': a.activity_type,
                'account_name': a.account.name,
                'backgroundColor': colors.get(a.activity_type, '#2980B9'),
            })

        return Response({
            'kanban': kanban,
            'today_tasks': today_tasks,
            'upcoming_activities': upcoming_activities,
            'events': events,
            'today': str(today),
        })


@staff_member_required
def workspace(request):
    """BD工作台 — 统一操作界面"""
    regions = Region.objects.filter(is_active=True)
    return render(request, 'dashboard/workspace.html', {
        'regions': regions,
        'title': 'BD工作台',
        'has_permission': True,
    })


@staff_member_required
def kanban_board(request):
    """商机看板 — 拖拽式 Pipeline"""
    from crm.models import Opportunity
    region_id = request.GET.get('region', 'all')
    regions = Region.objects.filter(is_active=True)

    opportunities = _filter_by_user(
        Opportunity.objects.select_related('account', 'bd_owner').exclude(
            stage__in=['won', 'lost']
        ).order_by('-priority', '-updated_at'),
        request
    )

    if region_id != 'all':
        opportunities = opportunities.filter(account__region_id=region_id)

    stages = [
        ('initial', '初步接触', '#95a5a6'),
        ('needs', '需求评估', '#3498db'),
        ('solution', '方案设计', '#9b59b6'),
        ('quoted', '已报价', '#f39c12'),
        ('negotiation', '商务谈判', '#e67e22'),
        ('contract', '待签约', '#2ecc71'),
    ]

    # 按阶段分组
    grouped = {s[0]: [] for s in stages}
    for opp in opportunities:
        if opp.stage in grouped:
            grouped[opp.stage].append(opp)

    stage_data = [
        {'key': s[0], 'label': s[1], 'color': s[2], 'items': grouped[s[0]]}
        for s in stages
    ]

    return render(request, 'dashboard/kanban.html', {
        'stage_data': stage_data,
        'regions': regions,
        'title': '商机看板',
        'has_permission': True,
    })
