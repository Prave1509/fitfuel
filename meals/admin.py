from django.contrib import admin
from .models import Category, Meal, CookingOption


class CookingOptionInline(admin.TabularInline):
    model = CookingOption
    extra = 2


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price_per_100g', 'protein_per_100g', 'is_available']
    list_filter = ['category', 'is_available', 'is_customizable']
    search_fields = ['name']
    list_editable = ['is_available']
    inlines = [CookingOptionInline]
