from django.contrib import admin
from .models import SubscriptionPlan, UserSubscription


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'plan_type', 'price_per_week', 'meals_per_day', 'is_active']
    list_editable = ['is_active']


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['customer', 'plan', 'start_date', 'end_date', 'is_active']
    list_filter = ['is_active', 'plan']
