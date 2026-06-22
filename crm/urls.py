from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views, ai_views

router = DefaultRouter()
router.register(r'accounts', views.AccountViewSet)
router.register(r'contacts', views.ContactViewSet)
router.register(r'activities', views.BDActivityViewSet)
router.register(r'opportunities', views.OpportunityViewSet)
router.register(r'competitors', views.CompetitorIntelViewSet)
router.register(r'animal-categories', views.AnimalCategoryViewSet)
router.register(r'species', views.SpeciesViewSet)
router.register(r'species-inventory', views.SpeciesInventoryViewSet)
router.register(r'drug-types', views.DrugTypeConfigViewSet)
router.register(r'templates', views.QuoteTemplateViewSet)
router.register(r'template-items', views.QuoteTemplateItemViewSet)
router.register(r'pricing-configs', views.PricingConfigViewSet)
router.register(r'quotes', views.QuoteViewSet)
router.register(r'contracts', views.ContractViewSet)
router.register(r'tasks', views.TaskViewSet, basename='task')

urlpatterns = [
    path('', include(router.urls)),
    path('ai/account-brief/<int:account_id>/', ai_views.AIAccountBriefView.as_view(), name='ai-account-brief'),
    path('ai/weekly-summary/', ai_views.AIWeeklySummaryView.as_view(), name='ai-weekly-summary'),
    path('ai/analysis/', ai_views.AIAnalysisView.as_view(), name='ai-analysis'),
    path('ai/save-weekly/', ai_views.SaveWeeklyReportView.as_view(), name='ai-save-weekly'),
    path('ai/chat/', ai_views.AIChatView.as_view(), name='ai-chat'),
]
