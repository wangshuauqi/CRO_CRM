from rest_framework import serializers
from .models import (
    Account, AnimalCategory, BDActivity, CompetitorIntel, Contact, Contract,
    DrugTypeConfig, Opportunity, PaymentMilestone, PricingConfig, PricingTier,
    Quote, QuoteLineItem, QuoteTemplate, QuoteTemplateItem,
    Species, SpeciesInventory, Task,
)

class ContactSerializer(serializers.ModelSerializer):
    class Meta: model = Contact; fields = '__all__'

class BDActivitySerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    class Meta: model = BDActivity; fields = '__all__'

class AccountSerializer(serializers.ModelSerializer):
    contacts = ContactSerializer(many=True, read_only=True)
    class Meta: model = Account; fields = '__all__'

class OpportunitySerializer(serializers.ModelSerializer):
    bd_owner_name = serializers.CharField(source='bd_owner.username', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    class Meta: model = Opportunity; fields = '__all__'

class CompetitorIntelSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    class Meta: model = CompetitorIntel; fields = '__all__'

class AnimalCategorySerializer(serializers.ModelSerializer):
    class Meta: model = AnimalCategory; fields = '__all__'

class SpeciesSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    class Meta: model = Species; fields = '__all__'

class SpeciesInventorySerializer(serializers.ModelSerializer):
    species_name = serializers.CharField(source='species.name', read_only=True)
    class Meta: model = SpeciesInventory; fields = '__all__'

class DrugTypeConfigSerializer(serializers.ModelSerializer):
    class Meta: model = DrugTypeConfig; fields = '__all__'

class QuoteTemplateSerializer(serializers.ModelSerializer):
    class Meta: model = QuoteTemplate; fields = '__all__'

class QuoteTemplateItemSerializer(serializers.ModelSerializer):
    class Meta: model = QuoteTemplateItem; fields = '__all__'

class PricingTierSerializer(serializers.ModelSerializer):
    class Meta: model = PricingTier; fields = '__all__'

class PricingConfigSerializer(serializers.ModelSerializer):
    tiers = PricingTierSerializer(many=True, read_only=True)
    class Meta: model = PricingConfig; fields = '__all__'

class QuoteLineItemSerializer(serializers.ModelSerializer):
    class Meta: model = QuoteLineItem; fields = '__all__'

class QuoteSerializer(serializers.ModelSerializer):
    items = QuoteLineItemSerializer(many=True, read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    class Meta: model = Quote; fields = '__all__'

class PaymentMilestoneSerializer(serializers.ModelSerializer):
    class Meta: model = PaymentMilestone; fields = '__all__'

class ContractSerializer(serializers.ModelSerializer):
    milestones = PaymentMilestoneSerializer(many=True, read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    collection_rate = serializers.ReadOnlyField()
    receivable = serializers.ReadOnlyField()
    class Meta: model = Contract; fields = '__all__'


class TaskSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    class Meta: model = Task; fields = '__all__'
