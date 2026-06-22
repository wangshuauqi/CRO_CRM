from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_index, name='dashboard-index'),
    path('kanban/', views.kanban_board, name='dashboard-kanban'),
    path('calendar/', views.calendar_view, name='dashboard-calendar'),
    path('weekly/', views.weekly_report, name='dashboard-weekly'),
    path('ai/', views.ai_center, name='dashboard-ai'),
    path('workspace/', views.workspace, name='dashboard-workspace'),
]

# API patterns
api_patterns = [
    path('summary/', views.SummaryView.as_view(), name='dashboard-summary'),
    path('bd-activity/', views.BDActivitySummaryView.as_view(), name='bd-activity'),
    path('lead-source/', views.LeadSourceView.as_view(), name='lead-source'),
    path('opportunity-funnel/', views.OpportunityFunnelView.as_view(), name='opportunity-funnel'),
    path('quote-analysis/', views.QuoteAnalysisView.as_view(), name='quote-analysis'),
    path('collection/', views.CollectionView.as_view(), name='collection'),
    path('calendar-events/', views.CalendarEventsView.as_view(), name='calendar-events'),
    path('weekly-report/', views.WeeklyReportView.as_view(), name='weekly-report'),
    path('workspace-data/', views.WorkspaceDataView.as_view(), name='workspace-data'),
]
