"""配置数据 Admin"""
from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from ..models import Region, UserProfile, AnimalCategory, Species, SpeciesInventory, DrugTypeConfig, CompetitorIntel
from django.urls import reverse
from django.utils.html import format_html


# ═══════════════════════════ 竞争情报 ═══════════════════════════
@admin.register(CompetitorIntel)
class CompetitorIntelAdmin(ModelAdmin):
    list_display = ('competitor_name', 'competitor_type', 'discovered_stage',
                    'account_link', 'result_badge', 'estimated_price', 'created_at')
    list_filter = ('discovered_stage', 'competitor_type', 'result')
    search_fields = ('competitor_name', 'account__name', 'intel_source')

    @display(description='客户')
    def account_link(self, obj):
        url = reverse('admin:crm_account_change', args=[obj.account_id])
        return format_html('<a href="{}">{}</a>', url, obj.account.name)
    @display(description='结果')
    def result_badge(self, obj):
        c = {'won':'#27ae60','lost':'#e74c3c','unknown':'#95a5a6'}.get(obj.result,'#333')
        return format_html('<b style="color:{}">{}</b>', c, obj.get_result_display())


# ═══════════════════════════ 分区 & 用户 ═══════════════════════════
@admin.register(Region)
class RegionAdmin(ModelAdmin):
    list_display = ('name', 'manager', 'description', 'is_active', 'sort_order')
    list_editable = ('manager', 'is_active')
    search_fields = ('name', 'description')

@admin.register(UserProfile)
class UserProfileAdmin(ModelAdmin):
    list_display = ('user', 'region', 'title', 'is_quote_team')
    list_filter = ('region', 'is_quote_team')
    search_fields = ('user__username', 'title')


# ═══════════════════════════ 品系/动物 ═══════════════════════════
@admin.register(AnimalCategory)
class AnimalCategoryAdmin(ModelAdmin):
    list_display = ('name', 'icon', 'sort_order', 'is_active')
    list_editable = ('sort_order', 'is_active')
    search_fields = ('name',)

@admin.register(Species)
class SpeciesAdmin(ModelAdmin):
    list_display = ('icon', 'name', 'category_link', 'price_per_animal', 'is_active', 'sort_order')
    list_editable = ('name', 'price_per_animal', 'is_active', 'sort_order')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'category__name')
    autocomplete_fields = ('category',)

    @display(description='大类')
    def category_link(self, obj): return obj.category.name

@admin.register(SpeciesInventory)
class SpeciesInventoryAdmin(ModelAdmin):
    list_display = ('name', 'species_link', 'category_name', 'remarks', 'is_active')
    list_filter = ('species__category', 'species', 'is_active')
    search_fields = ('name', 'species__name', 'remarks')
    autocomplete_fields = ('species',)

    @display(description='所属品系')
    def species_link(self, obj): return obj.species.name
    @display(description='大类')
    def category_name(self, obj): return obj.species.category.name

@admin.register(DrugTypeConfig)
class DrugTypeConfigAdmin(ModelAdmin):
    list_display = ('name', 'suggested_multiplier', 'is_active')
    list_editable = ('suggested_multiplier',)
